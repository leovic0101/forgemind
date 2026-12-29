"""Render a deterministic, local-only planning snapshot. Never change the backlog."""
from pathlib import Path
import argparse, base64, hashlib, json, os, re, tempfile

ROOT=Path(__file__).resolve().parents[1]
SPEC=ROOT/'specs/001-local-print'
OUTPUT=ROOT/'docs/task-map.html'
TITLES={'M0-S1':'Benchmark GPT-OSS','M0-S2':'Isolate the mesh worker','M0-S3':'Measure login primitives'}
for prefix,items in [('M0-',"""Record owner decisions|Define security boundaries|Check requirement links|Test offline documents|Track job revisions|Inspect STL geometry|Rank orientations|Export a synthetic pair|Refuse device commands|Bound the planner|Connect local inference|Build terminal review|Build web review|Test both interfaces|Write recovery runbook|Explain the architecture|Write the user manual|Challenge the design|Reconcile findings|Rehearse with a user|Compare bracket poses|Suggest a pose|Explain the tradeoffs|Review in the browser"""),('T',"""Verify offline startup|Separate development|Protect the console|Verify offline bundles|Check slicer licensing|Negotiate MCP tools|Reject untrusted input|Compare local models|Rebuild job history|Measure test geometry|Check orientation and fit|Qualify carriage mapping|Validate profile changes|Rehearse manual slicing|Simulate G-code|Check safety limits|Verify controller trust|Bind one-time consent|Verify upload and start|Recover job control|Restore stored evidence|Qualify one tool|Review trust changes|Confine workers|Rehearse incident mode|Test human review|Block unsafe approvals|Reconcile withdrawal|Verify trace coverage|Reject stale evidence|Replay procedures|Qualify independent dual|Scope future extensions""")]:
    TITLES.update({prefix+str(i).zfill(2):s for i,s in enumerate(items.split('|'),1)})

# Editorial reminders for existing development notes. A newer explicit Next wins.
FOLLOW={'01':'Recheck development separation before startup. Owner inputs are recorded. Independent host verification remains separate.',
'S1':'Preserve the full trial archive, warm-up outcomes and memory pressure history before qualification.',
'S2':'Evaluate the proposed offline guest on paper. Isolation remains unproven. No guest provisioning is authorized.',
'S3':'Review the selected cost and fresh salt handling on the target interpreter before console use.',
'03':'Maintain the partial trace links. T29 still requires separate evidence.',
'04':'Retain the offline checks and verify accessibility and browser behavior separately.',
'05':'Check authenticated integration, stale evidence and dependency invalidation beyond internal storage.',
'09':'Verify the refusal path through both interfaces in M0-14.',
'16':'Complete the assistive technology review and keep the two pages aligned with the backlog.',
'21':'Keep this fixed-shape rehearsal separate from STL inspection and the worker isolation gate.',
'22':'Only scripted and fake responses are evidenced. Live behavior remains unverified.',
'23':'The new priority prompts still lack live model evidence.',
'24':'Assistive technology and the complete M0-14 replay remain open.'}
def clean(s):
    s=s.replace('/Volumes/dev/development/3DPrint/export','local export directory')
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'\1 (\2)',s).replace('**','').replace(chr(96),'').strip()

def dependencies(s):
    if s=='none':return []
    if s=='T18–T21 and all simulation gates':return ['T18','T19','T20','T21','SIM']
    if re.fullmatch(r'P\d+ exit',s):return [s.split()[0]]
    if not re.fullmatch(r'(?:M0-S?\d+|T\d+)(?: (?:M0-S?\d+|T\d+))*',s):
        raise ValueError('Unrecognized dependency: '+s)
    return s.split()

def parse(src,plan):
    phases={};tasks={};phase=None;task=None;checkpoint=[]
    for no,line in enumerate(src.splitlines(),1):
        section=re.match(r'^## (M0|P\d+) · (.+)',line)
        if section:
            phase,title=section.groups()
            if phase in phases:raise ValueError('Duplicate phase '+phase)
            phases[phase]=title;task=None;continue
        if line.startswith('### Compass checkpoint'):
            task=None;checkpoint=[line[4:]];continue
        if line.startswith('- ['):
            m=re.fullmatch(r'- \[([ xX])\] \*\*((?:M0-S?|T)\d+)\*\* · (.+)',line)
            if not m or not phase:raise ValueError('Unsupported task at line '+str(no))
            done,key,tail=m.groups()
            if key in tasks:raise ValueError('Duplicate '+key)
            fields=tail.split(' · ')
            if len(fields)>=4 and fields[2].startswith('depends on '):
                deps=dependencies(fields[2][11:]);area=clean(fields[1]);refs=' · '.join(fields[3:]);goal=[]
            elif len(fields)==3 and re.fullmatch(r'after P\d+',fields[1]):
                deps=[fields[1][6:]];area='';refs=fields[2].split('.')[0];goal=[fields[2]]
            else:raise ValueError('Missing dependency for '+key)
            task=dict(id=key,phase=phase,owner=fields[0],deps=deps,area=area,refs=refs,goal=goal,notes=[],next='',title=TITLES.get(key,''),status='Open',line=no,checked=done.lower()=='x')
            tasks[key]=task;continue
        if task and line.startswith('  - '):
            item=line[4:];text=clean(item)
            if text.startswith('Next:'):task['next']=text[5:].strip()
            elif text.startswith('Title:'):task['title']=text[6:].strip()
            elif text.startswith('[ ] '):task['goal'].append(text[4:])
            elif re.match(r'^\[[xX]\] ',text) or item.startswith('**'):
                task['notes'].append(re.sub(r'^\[[xX]\] ','',text))
                if re.match(r'^Blocked\b',text):task['status']='Blocked'
                elif re.match(r'^Hold\b',text):task['status']='Hold'
                elif text.startswith('Resumed:'):task['status']='Progress'
                elif task['status']=='Open':task['status']='Progress'
            else:task['goal'].append(text)
        elif checkpoint and phase=='M0' and task is None:checkpoint.append(clean(line))
        elif re.match(r'^\s*[-*] \[[ xX]\]',line):raise ValueError('Unparsed row '+str(no))
    if not tasks or 'M0-02' not in tasks:raise ValueError('Missing ForgeMind review task')
    for k,t in tasks.items():
        if not t['goal']:raise ValueError('Missing goal '+k)
        t['goal']=' '.join(t['goal'])
        t['title']=t['title'] or t['goal'][:40]
        if t['checked']:t['status']='Checked'
        if k=='M0-02':
            t['status']='Hold'
            t['next']='Inspection only under Walk 2.1.8. Review the outstanding design findings separately. No approval, implementation, export or device action follows from this map.'
        elif t['checked']:t['next']='Top-level checkbox marked in the backlog. Check the independent acceptance record before relying on it.'
        elif not t['next']:t['next']=FOLLOW.get(k[3:],'') if k.startswith('M0-') and t['notes'] else ''
        if not t['next']:t['next']='Review the task criteria and outstanding prerequisites. Record evidence and remaining gaps.' if t['notes'] else t['goal']
    exits={p[0]:p[2] for line in plan.splitlines() if line.startswith('| P') for p in [[x.strip() for x in line.strip('|').split('|')]] if len(p)==3}
    gates={k for t in tasks.values() for k in t['deps'] if k in phases or k=='SIM'}
    for k in sorted(gates):
        text='All simulation gates require independent evidence before supervised qualification.' if k=='SIM' else exits[k]
        tasks[k]=dict(id=k,phase='Gate',owner='Gate',deps=[x for x,t in tasks.items() if t['phase']==k],area='',refs='plan.md',goal=text,notes=[],next=text,title='Simulation gates' if k=='SIM' else phases[k]+' exit',status='Gate',checked=False,line=None)
    seen=set()
    def visit(k,path):
        if k in seen:return
        if k in path or k not in tasks:raise ValueError('Invalid dependency chain '+str(path+[k]))
        if len(set(tasks[k]['deps']))!=len(tasks[k]['deps']):raise ValueError('Repeated dependency '+k)
        for dep in tasks[k]['deps']:visit(dep,path+[k])
        seen.add(k)
    for k in tasks:visit(k,[])
    return dict(tasks=tasks,phases=phases,checkpoint=' '.join(checkpoint))

"""Handoffs describe work. They cannot close a task or release a hold."""
import json

def apply_events(data, raw):
    for number,line in enumerate(raw.splitlines(),1):
        if not line.strip():
            continue
        e=json.loads(line)
        fields={'task','from','to','done','evidence','next','state','date'}
        if (not isinstance(e,dict) or set(e)!=fields or
            not all(isinstance(v,str) and v.strip() and len(v)<=1200 for v in e.values()) or
            e['state'] not in ('progress','blocked','hold') or e['task'] not in data['tasks']):
            raise ValueError('Invalid handoff at line '+str(number))
        t=data['tasks'][e['task']]
        if t['phase']=='Gate':
            raise ValueError('Handoffs must target tasks')
        t['notes'].append('{date} · {from} → {to} · {state} · {done} · Evidence: {evidence} · Next: {next}'.format(**e))
        if t['status'] not in ('Hold','Blocked','Checked'):
            t['status']=e['state'].title()
        if t['status']!='Hold' and not t['checked']:
            t['next']=e['to']+' · '+e['next']
        data['last']=t['id']
        data['date']=e['date']

def render(src,plan,events=''):
    data=parse(src,plan)
    apply_events(data,events)
    template=Path(__file__).with_name('task_map.template.html').read_text()
    js=template.split('<script>')[1].split('</script>')[0]
    digest=base64.b64encode(hashlib.sha256(js.encode()).digest()).decode()
    data['revision']=hashlib.sha256((src+'\0'+plan+events).encode()).hexdigest()[:12]
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('&','\\u0026')
    return template.replace('HASHVALUE',digest).replace('TASKDATA',payload)

def handoffs():
    path=SPEC/'handoffs.jsonl'
    if path.resolve()!=path or path.is_symlink():raise ValueError('Unsafe handoff file')
    return path.read_text() if path.exists() else ''

def refresh(check=False):
    html=render((SPEC/'tasks.md').read_text(),(SPEC/'plan.md').read_text(),handoffs()).encode()
    if OUTPUT.is_symlink() or OUTPUT.parent.resolve()!=OUTPUT.parent:raise ValueError('Unexpected report path')
    if OUTPUT.exists() and html==OUTPUT.read_bytes():
        print('Task map current.');return
    if check:raise SystemExit('Stale task map. Run python3 tools/task_map.py')
    with tempfile.NamedTemporaryFile(dir=OUTPUT.parent,delete=False) as f:
        f.write(html)
    try:os.replace(f.name,OUTPUT)
    finally:Path(f.name).unlink(missing_ok=True)
    print('Updated docs/task-map.html')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    refresh(parser.parse_args().check)
