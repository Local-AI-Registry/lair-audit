// Team only: "Adjust searches" on What it's worth recounts a saved audit's searches with extra towns, services or a
// metro (lair-api mocked), shows a low-count warning, and says "places near you". Run from _build: tests/serve.sh node tests/adjust.js
const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();let bad=0;const fail=(...a)=>{bad++;console.log('FAIL',...a)};
const D=__dirname+'/shots/',SET=JSON.parse(fs.readFileSync(__dirname+'/../../sets/illume-med-spa.json','utf8'));
SET.vol_loc={level:'area',name:'Fairfax County, Arlington County, VA',towns:['Fairfax County','Arlington County'],check:{low:true,floor:200,close:120}};
const CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'GET,POST,OPTIONS'};
for(const [U,name] of [['http://localhost:9314/ai-audit/','main'],['http://localhost:9314/ai-audit-story/','story']]){
 const p=await b.newPage({viewport:{width:1440,height:810}});const errs=[];p.on('pageerror',e=>errs.push(e.message));let posted=null;
 await p.route('**/audits/ADJ123/refresh-searches',r=>{if(r.request().method()==='OPTIONS')return r.fulfill({status:204,headers:CORS});posted=JSON.parse(r.request().postData()||'{}');
  r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({id:'ADJ123',searches_before:70,searches_after:730})})});
 await p.route('**/audits/ADJ123',r=>r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({id:'ADJ123',status:'done',slug:'live-ADJ123',d:SET,answers:{}})}));
 await p.goto(U);await p.evaluate(()=>{localStorage.setItem('lair-team','test-key')});
 await p.goto(U+'?audit=ADJ123');await p.waitForTimeout(2500);
 if(name==='main'){await p.evaluate(()=>{location.hash='value'});await p.waitForTimeout(1200)}else{await p.waitForTimeout(2500);await p.getByText('See your score').first().click();await p.waitForTimeout(2500);await p.evaluate(()=>{const e=document.querySelector('.adj');e&&e.scrollIntoView({block:'center'})});await p.waitForTimeout(1500)}
 const btn=await p.$('[data-adj]');if(!btn){fail(name,'no Adjust searches button');await p.close();continue}
 await btn.scrollIntoViewIfNeeded();
 const t=await p.$eval('.adj',e=>e.parentElement.innerText);
 if(name==='main'&&!/places near you/.test(await p.$eval('.adj',e=>e.closest('.card').innerText)))fail(name,'no "places near you"');
 if(!/Few searches counted/.test(t))fail(name,'no low-count warning:',t);
 await btn.click();await p.waitForSelector('.adjpop');await p.fill('[data-adjt]','Fairfax, Reston');await p.fill('[data-adjs]','Morpheus8');await p.fill('[data-adjm]','Washington, DC');
 await p.keyboard.press('ArrowRight');  // typing in the form must not move the deck
 if(!await p.$('[data-adjgo]'))fail(name,'arrow key left the screen while typing');
 await p.screenshot({path:D+'adjust-'+name+'.png'});
 await p.click('[data-adjgo]');await p.waitForTimeout(600);
 if(!posted||posted.towns.join('|')!=='Fairfax|Reston'||posted.services[0]!=='Morpheus8'||posted.metro!=='Washington, DC')fail(name,'wrong recount request:',JSON.stringify(posted));
 const m=await p.$eval('.adjmsg',e=>e.innerText).catch(()=>'');if(!/70 before, 730 now/.test(m))fail(name,'no before/after message:',m);
 if(errs.length)fail(name,'errors',errs);await p.close();
 // a demo (no saved audit) never shows it
 const q=await b.newPage({viewport:{width:1440,height:810}});await q.goto(U);await q.evaluate(()=>localStorage.setItem('lair-team','test-key'));
 await q.goto(U+'?b=illume-med-spa'+(name==='main'?'#value':''));await q.waitForTimeout(1500);if(await q.$('[data-adj]'))fail(name,'Adjust searches shown on a demo');await q.close()}
await b.close();console.log(bad?bad+' failed':'adjust: all passed');process.exit(bad?1:0)})();
