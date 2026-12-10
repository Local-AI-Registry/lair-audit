// Live scans don't pay twice: a place already scanned opens its saved audit (lair-api mocked), a place being scanned
// right now opens that scan, and "Stop this scan" cancels a running one. Run from _build: tests/serve.sh node tests/saved.js
const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();let bad=0;const fail=(...a)=>{bad++;console.log('FAIL',...a)};
const U='http://localhost:9314/ai-audit-story/',D=__dirname+'/shots/',SET=JSON.parse(fs.readFileSync(__dirname+'/../../../ai-audit-story/sets/illume-med-spa.json','utf8'));
const CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'};
async function page(audit){const p=await b.newPage({viewport:{width:1440,height:810}});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.errs=errs;
 await p.route('**/places/**',r=>r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({full:'Illumé Med Spa',short:'Illumé Med Spa',lat:39.003,lng:-94.359})}));
 await p.route('**/audits/**',r=>r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({id:'RUN1',status:'running'})}));
 await p.route(/\/audit\?/,audit);await p.goto(U);await p.evaluate(()=>localStorage.setItem('lair-team','test-key'));return p}
// 1. saved audit: no scan, presented as a live scan (questions, then 15 seconds of analyzing), its answers come back; ?fresh=1 asks for a new scan
let seen='';let p=await page(r=>{seen=r.request().url();if(/fresh=1/.test(seen))return r.fulfill({status:503,headers:CORS,contentType:'application/json',body:'{"detail":"fresh"}'});
 r.fulfill({status:200,headers:CORS,contentType:'application/x-ndjson',body:JSON.stringify({id:'NEW',reused:true,finished:'2026-11-20T10:00:00+00:00',answers:{spend:400,visits:2.5}})+'\n'+JSON.stringify({id:'NEW',slug:'illume-med-spa',d:SET})+'\n'})});
await p.goto(U+'?id=ChIJplace1#scan');await p.waitForTimeout(2500);
let t=await p.$eval('#stage',e=>e.innerText);
// the saved audit is presented as if it were scanning now: steps and questions, no word that it was saved, then 15 seconds of analyzing
if(/Saved audit|didn't use a scan/.test(t))fail('presenting a saved audit says it was saved:',t.slice(0,300));
if(!/Building your AI visibility audit/i.test(t)||!(await p.$('.qcard')))fail('saved audit did not replay with questions:',t.slice(0,300));
for(let i=0;i<20&&await p.$('.qcard .qskip');i++){await p.click('.qcard .qskip');await p.waitForTimeout(800)}
await p.waitForTimeout(1500);t=await p.$eval('#stage',e=>e.innerText);if(!/Analyzing your results/i.test(t))fail('no analyzing step after the last question:',t.slice(0,300));
const ta=Date.now();while(Date.now()-ta<25000&&!/Your audit is ready/.test(await p.$eval('#stage',e=>e.innerText)))await p.waitForTimeout(500);
const secs=(Date.now()-ta)/1000+1.5;if(secs<13||secs>19)fail('analyzing took',secs,'seconds, not about 15');
t=await p.$eval('#stage',e=>e.innerText);if(/Saved audit|didn't use a scan/.test(t))fail('finished screen says it was saved');
if(!/audit=NEW/.test(p.url()))fail('url not the saved audit:',p.url());
await p.screenshot({path:D+'saved-reused.png'});
await p.evaluate(()=>{location.hash='worth'});await p.waitForTimeout(900);const tw=await p.$eval('#stage',e=>e.innerText);
if(!/\$400/.test(tw)||!/what you told us/.test(tw))fail('saved answers not loaded:',JSON.stringify(tw.slice(-1500)));
await p.evaluate(()=>{location.hash='scan'});await p.waitForTimeout(900);if(/Building your AI/i.test(await p.$eval('#stage',e=>e.innerText)))fail('scan replayed a second time');
await p.goto(U+'?id=ChIJplace1&fresh=1#scan');await p.waitForTimeout(1500);if(!/fresh=1/.test(seen))fail('fresh scan not requested:',seen);
if(p.errs.length)fail('errors',p.errs);await p.close();
// 2. already being scanned: open that scan instead
p=await page(r=>r.fulfill({status:409,headers:CORS,contentType:'application/json',body:JSON.stringify({detail:'busy',audit_id:'RUN1'})}));
await p.goto(U+'?id=ChIJplace2#scan');await p.waitForTimeout(2500);
if(!/audit=RUN1/.test(p.url()))fail('409 did not open the running scan:',p.url());
t=await p.$eval('#stage',e=>e.innerText);if(!/still being built/.test(t))fail('running scan page:',t.slice(0,200));await p.close();
// 3. stop a running scan
let aborted=false;p=await page(r=>{r.request().frame();/* hold the request open like a running scan */});
p.on('requestfailed',r=>{if(/\/audit\?/.test(r.url()))aborted=true});
await p.goto(U+'?id=ChIJplace3#scan');await p.waitForTimeout(2000);
if(!await p.$('[data-scstop]'))fail('no stop button');else{p.once('dialog',d=>d.accept());await p.click('[data-scstop]');await p.waitForTimeout(800);
 t=await p.$eval('#stage',e=>e.innerText);if(!/Scan stopped\./.test(t))fail('stopped message missing:',t.slice(0,200));if(!aborted)fail('request was not cancelled');await p.screenshot({path:D+'saved-stopped.png'})}
if(p.errs.length)fail('errors',p.errs);await p.close();
console.log(bad?bad+' problems':'all good');await b.close();process.exit(bad?1:0)})();
