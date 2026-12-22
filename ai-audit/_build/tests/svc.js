// The owner's top services: once saved on a live audit, lair-api's /service-searches adds their searches (mocked here) and
// Ask AI shows them first, tagged, while the AI count (score) stays the same. Run from _build: tests/serve.sh node tests/svc.js
const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();let bad=0;const fail=(...a)=>{bad++;console.log('FAIL',...a)};
const U='http://localhost:9314/ai-audit/',SET=JSON.parse(fs.readFileSync(__dirname+'/../../sets/illume-med-spa.json','utf8'));
const CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'};
const ROW={q:'hair restoration near me',v:50,t:'Transaction',svc:'hair restoration',g:null,r:[0,1,0,1,null,1],ai:[]};
const D2=JSON.parse(JSON.stringify(SET));D2.rd=[ROW].concat(D2.rd||[]);
for(const [tpl,url] of [['main',U],['story','http://localhost:9314/ai-audit-story/']]){
 const p=await b.newPage({viewport:{width:1440,height:810}});const errs=[];p.on('pageerror',e=>errs.push(e.message));let posted=null;
 await p.route('**/audits/SVC1/service-searches',r=>{posted=r.request().postDataJSON();r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({id:'SVC1',services:['hair restoration'],rows:1,with_volume:1,d:D2})})});
 await p.route('**/audits/SVC1',r=>r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({id:'SVC1',status:'done',slug:'illume-med-spa',d:SET,answers:{}})}));
 await p.route('**/audits/SVC1/answers',r=>r.fulfill({status:200,headers:CORS,contentType:'application/json',body:'{"ok":true}'}));
 await p.goto(url);await p.evaluate(()=>localStorage.setItem('lair-team','test-key'));
 await p.goto(url+'?audit=SVC1#scan');await p.waitForTimeout(2500);
 for(let i=0;i<14&&!(await p.$('.qcard[data-q="grow"]'));i++){const sk=await p.$$('.qcard .qskip');if(!sk.length)break;await sk[sk.length-1].click();await p.waitForTimeout(900)}
 if(!(await p.$('.qcard[data-q="grow"]'))){fail(tpl,'no services question');await p.close();continue}
 const pick=await p.$eval('.qcard[data-q="grow"] .qo',e=>e.dataset.v);await p.click('.qcard[data-q="grow"] .qo');await p.click('.qcard[data-q="grow"] .qgo');await p.waitForTimeout(1500);
 if(!posted||JSON.stringify(posted.services)!==JSON.stringify([pick]))fail(tpl,'service searches not requested:',posted,pick);
 if(tpl==='main'){await p.evaluate(()=>{location.hash='ask'});await p.waitForTimeout(1200);const t=await p.$eval('#stage',e=>e.innerText);
  if(!/hair restoration near me/i.test(t))fail('Ask AI does not show the service search:',t.slice(0,400))}
 if(errs.length)fail(tpl,'errors',errs);await p.close()}
console.log(bad?bad+' problems':'all good');await b.close();process.exit(bad?1:0)})();
