"""ForgeMind Verify offline evidence preflight, Python 3.9+. No network or device access."""
import argparse, datetime, hashlib, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent

def digest(data):
    return hashlib.sha256(data).hexdigest()

def require(ok, message):
    if not ok:
        raise ValueError(message)

def matrix(root):
    def prose(document):
        fence = None
        for line in document.splitlines():
            if fence:
                if re.fullmatch(r' {0,3}' + fence[0] + '{' + str(len(fence)) + r',}[ \t]*', line):
                    fence = None
                continue
            opening = re.fullmatch(r' {0,3}(`{3,}|~{3,})(.*)', line)
            if opening and (opening[1][0] == '~' or '`' not in opening[2]):
                fence = opening[1]
                yield opening[1]  # A fence is never a physical blank line.
            else:
                yield line
        require(fence is None, 'unclosed code fence')

    spec = '\n'.join(prose((root/'spec.md').read_text()))
    guide = (root/'VALIDATION.md').read_text()
    ids = re.findall(r'^- \*\*([A-Z]+-\d+)\*\*', spec, re.M)
    rows = []
    texts = {}
    for line in spec.splitlines():
        if not line.startswith('| AT-'):
            continue
        # Consume escaped pairs together so even backslash counts leave a delimiter.
        cells = ['']
        escaped = False
        for char in line:
            if char == '|' and not escaped:
                cells.append('')
            else:
                cells[-1] += char
            escaped = char == '\\' and not escaped
        case = cells[1].strip()
        require(len(cells)==5 and not cells[-1].strip() and re.fullmatch(r'AT-\d+', case),
                f'{case}: malformed test row')
        rows.append((case, cells[2]))
        texts[case] = cells[3].strip()
    require(ids and len(ids)==len(set(ids)), 'missing or duplicate requirements')
    require(rows and len(rows)==len(dict(rows)), 'missing or duplicate tests')
    require(set(ids)==set(' '.join(x for _,x in rows).split()), 'orphan or unknown requirement')
    # Parse canonical guide headings once. Never discard a malformed AT section
    # as preamble or let an unrelated peer inherit the preceding case ID.
    modes = {}
    scenarios = {}
    current = None
    marker = '**Scenario and expected result**'
    paragraph = None
    pending = None
    for line in prose(guide):
        # This template requires a single-line scenario followed by a blank
        # line or EOF. Never silently truncate a continued paragraph.
        if pending:
            require(not line.strip(), f'{pending}: expected blank line after scenario')
            pending = None
        # A Setext underline needs preceding paragraph text. A standalone
        # thematic break after a blank line does not start a new section.
        if paragraph and re.fullmatch(r' {0,3}(?:=+|-+)[ \t]*', line):
            require(not paragraph.startswith(marker) and
                    not paragraph.lstrip().upper().startswith('AT-'), 'invalid Setext case heading')
            current = paragraph = None
            continue
        # Only paragraph text can introduce a Setext heading. Lists, quoted
        # blocks and indented examples can precede a thematic break.
        block = re.match(r'^ {0,3}(?:>|#{1,6}(?:\s|$)|(?:[-+*]|[0-9]{1,9}[.)])(?:\s|$)|'
                         r'(?:[-_*][ \t]*){3,}$|[`~]{3,}$|=+\s*$)', line)
        indented = line.expandtabs(4).startswith('    ')
        paragraph = None if block or indented or not line.strip() else line
        heading = re.match(r'^ {0,3}(#{1,6})(?:[ \t]+|$)(.*)$', line)
        if heading:
            owner = current
            current = None
            if heading[2].upper().startswith('AT-'):
                case = re.fullmatch(r'### (AT-\d+) · (AUTO|HYBRID|MANUAL)', line)
                require(case and case[1] not in modes, f'{owner} / {heading[2]}: unexpected or duplicate scenario heading')
                current, mode = case.groups()
                modes[current] = mode
                scenarios[current] = []
        elif line.lstrip().startswith(marker):
            require(line.startswith(marker), f'{current}: indented scenario')
            require(current is not None, 'scenario outside acceptance section')
            pending = current
            scenarios[current].append(line[len(marker):].strip())
    require(set(dict(rows)) == set(modes), 'guide mismatch')
    for case_id, _ in rows:
        guide_texts = scenarios[case_id]
        require(texts[case_id], f"{case_id}: spec_text missing or empty")
        require(len(guide_texts)==1 and guide_texts[0], f"{case_id}: guide_text missing or empty")
        require(texts[case_id]==guide_texts[0], f"{case_id}: spec and guide texts differ")
    return {k:(modes[k], v.split()) for k,v in rows}

def template(root, build):
    out = dict(build=build, baseline={n:digest((root/n).read_bytes()) for n in
               ['spec.md','VALIDATION.md','verify.py']}, cases={})
    for case,(mode,ids) in matrix(root).items():
        row = dict(mode=mode, requirements=ids)
        if mode!='MANUAL':
            row['automation']=dict(result='PENDING',file='',sha256='')
        if mode!='AUTO':
            row['human']=dict(reviewer='',reproducer='',utc='',actual='',rationale='',
                file='',sha256='',audit_id='',decisions={i:'PENDING' for i in ids})
        out['cases'][case]=row
    return out

def check(root,path,build):
    data=json.loads(path.read_text())
    expected=template(root,build)
    require(data['baseline']==expected['baseline'] and data['build']==build,'stale baseline or build')
    require(set(data['cases'])==set(expected['cases']),'case set mismatch')
    failures=[]
    for k,t in expected['cases'].items():
        try:
            row=data['cases'][k]
            require(set(row)==set(t) and all(row[x]==t[x] for x in ('mode','requirements')),'mapping changed')
            for part in ('automation','human'):
                if part not in t:
                    continue
                r=row[part]
                require(set(r)==set(t[part]),'incorrect fields')
                require(all(isinstance(v,str) and v.strip() for f,v in r.items() if f!='decisions'),part+' incomplete')
                f=(path.parent/r['file']).resolve()
                require(f.is_relative_to(path.parent.resolve()) and f.is_file() and f.stat().st_size>0,'invalid evidence')
                require(digest(f.read_bytes())==r['sha256'],'evidence digest mismatch')
                if part=='automation':
                    require(r['result']=='PASS','automation did not pass')
                    report=json.loads(f.read_text())
                    require(report['case']==k and report['build']==build and report['exit_code']==0 and
                            report['baseline']==expected['baseline'] and report['assertions'] and
                            all(a['result']=='PASS' and a['name'].strip() for a in report['assertions']) and
                            {a['requirement'] for a in report['assertions']}==set(t['requirements']),'invalid assertion report')
                else:
                    require(r['reviewer'].strip().casefold()!=r['reproducer'].strip().casefold(),'independent replay required')
                    stamp=datetime.datetime.strptime(r['utc'],'%Y-%m-%dT%H:%M:%SZ')
                    require(stamp<=datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None),'future decision')
                    require(r['decisions']=={i:'ACCEPTED' for i in t['requirements']},'human acceptance missing')
        except (ValueError,KeyError,OSError,TypeError,AttributeError) as exc:
            failures.append(f'{k}: {exc}')
    require(not failures,'\n'.join(failures))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['lint','init','check'])
    parser.add_argument('path',type=pathlib.Path,nargs='?')
    parser.add_argument('--build',help='SHA-256 of immutable release and environment manifest')
    args=parser.parse_args()
    try:
        rows=matrix(ROOT)
        print(len(set(i for _,ids in rows.values() for i in ids)),'requirements,',len(rows),'scenarios')
        if args.action!='lint':
            require(args.path and re.fullmatch('[0-9a-f]{64}',args.build or ''),'provide path and --build SHA-256')
            if args.action=='init':
                with args.path.open('x') as f:
                    json.dump(template(ROOT,args.build),f,indent=2)
            else:
                check(ROOT,args.path,args.build)
                print('Evidence preflight only. Authenticate decisions and verify runner provenance separately.')
    except (ValueError,KeyError,OSError,TypeError,AttributeError) as e:
        sys.exit('BLOCKED: '+str(e))
