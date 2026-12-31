const {chromium}=require(process.argv[2]),assert=require('node:assert/strict'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.argv[3]});
 try{
 const p=await browser.newPage({offline:true,viewport:{width:1300,height:900}});
 const errors=[];p.on('request',req=>{if(!req.url().startsWith('file:'))errors.push(req.url())});p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(4000);
 const goto=f=>p.goto(pathToFileURL(path.resolve(f)).href);
 const controls=async file=>{
  const motion=()=>p.locator('.flow li').evaluateAll(nodes=>nodes.map(e=>e.getAnimations().map(a=>a.playState).join(',')));
  const matches=async value=>{const states=await motion();return states.length>0&&states.every(x=>x===value)};
  await p.emulateMedia({reducedMotion:'no-preference'});
  if(!await matches('running'))return 'start';
  const toggle=async()=>{await p.locator('#pause').focus();await p.keyboard.press('Space')};
  await toggle();
  if(!await matches('paused'))return 'pause';
  await toggle();
  if(!await matches('running'))return 'resume';
  await p.emulateMedia({reducedMotion:'reduce'});
  if(!await matches(''))return 'reduce';
  await p.emulateMedia({reducedMotion:'no-preference'});
  return p.evaluate(expected=>{
   const rows=[...document.querySelectorAll('#evidence>li')];
   const visible=e=>e&&e.checkVisibility({opacityProperty:true,visibilityProperty:true})&&
    [...e.getClientRects()].some(r=>r.width>0&&r.height>0);
   if(rows.length!==38||!rows.every(visible))return 'register';
   if(document.querySelectorAll('#evidence q').length!==expected)return 'quotes';
   if(![...document.querySelectorAll('#evidence li *')].every(visible))return 'content';
   for(const tag of ['q','strong','span','code']){
    if(!rows.filter(row=>tag==='strong'||row.querySelector('strong').textContent==='VERIFIED').every(row=>visible(row.querySelector(tag))))return tag;
   }
   const links=[...document.querySelectorAll('a')];
   if(links.length!==47||!links.every(visible))return 'links';
   return 'pass';
  },file==='overview'?37:35);
 };
 const cases=[
  ['pause','#pause:checked ~ .flow li { animation-play-state: running }'],
  ['reduce','@media (prefers-reduced-motion: reduce) { .flow li { animation: trace 14s infinite } }'],
  ['register','#evidence { display: none }'],
  ['content','#evidence q { visibility: hidden }'],
  ['register','#evidence li { opacity: 0 }'],
  ['register','#evidence li { display: none }'],
  ['register','#evidence { visibility: hidden }']
 ];
 for(const file of ['overview','architecture']){
  await goto(path.join(process.argv[4] || path.resolve(__dirname,'..'),'docs',file+'.html'));
  const original=await p.content();
  assert.equal(await controls(file),'pass',file);
  const n=await p.evaluate(()=>{
   const rows=[...document.querySelectorAll('#evidence>li')];
   if(!rows.every(el=>el.innerText.includes(el.id)&&getComputedStyle(el).listStyleType==='none'))throw Error('ID');
   const links=[...document.querySelectorAll('a')];
   if(!links.every(el=>document.querySelector(el.hash)&&el.textContent.endsWith(el.hash.slice(1))))throw Error('broken link');
   return [rows.length,links.length]
  });
  assert(await p.locator('.flow li').evaluateAll(ls=>ls.length>0&&ls.every(e=>getComputedStyle(e).animationName!=='none'&&e.getAnimations().length>0)));
  const pause=p.locator('#pause');await pause.focus();await p.keyboard.press('Space');assert(await pause.isChecked());
  assert(await p.locator('.flow li').evaluateAll(ls=>ls.every(e=>getComputedStyle(e).animationPlayState==='paused')));
  for(const id of Array.from({length:38},(_,i)=>'E'+(i+1))){
   const link=p.locator('a[href="#'+id+'"]').first();await link.focus();
   await p.keyboard.press('Tab');await p.keyboard.press('Shift+Tab');
   assert(await link.evaluate(e=>document.activeElement===e&&getComputedStyle(e).outlineStyle!=='none'));
   await p.keyboard.press('Enter');await p.waitForSelector('#'+id+':target');
   assert((await p.innerText('#'+id)).includes(id));
   assert((await p.locator('#'+id).ariaSnapshot()).includes(id));await p.goBack();assert(!p.url().includes('#'));
  }
  await p.emulateMedia({reducedMotion:'reduce'});assert(await p.locator('.flow li').evaluateAll(ls=>ls.every(e=>getComputedStyle(e).animationName==='none')));
  for(const w of [650,390,320]){await p.setViewportSize({width:w,height:800});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))}
  await p.emulateMedia({reducedMotion:'no-preference'});await p.setViewportSize({width:1300,height:900});
  console.log('PASS',file,n,'IDs, links, Space, Enter, Back, reduced motion, reflow')

 for(const [expected,rule] of cases){
  await p.setContent(original.replace('</style>',rule.replace('trace',file==='overview'?'scan':'trace')+'</style>'));
  assert.equal(await controls(file),expected,rule);
 }
 console.log('PASS',file,cases.length,'individual browser controls');
 }
 assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
