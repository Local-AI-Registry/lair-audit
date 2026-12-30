// Multi-location brands: ?audits=<id>,<id>&brand=<name> opens one saved audit per location (lair-api mocked with two demo sets),
// with a location picker, a Locations chapter, a brand total on Worth, and the plan priced per location with no checkout.
// Run from _build: bash tests/serve.sh node tests/brand.js
const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();let bad=0;const fail=(...a)=>{bad++;console.log('FAIL',...a)};
const U='http://localhost:9314/ai-audit/',D=__dirname+'/shots/',CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'};
const SET={AAAA1:'illume-med-spa',BBBB2:'esthetixmd-bend',CCCC3:'illume-med-spa'};
for(const vp of [{width:1440,height:810},{width:390,height:844}]){
const p=await b.newPage({viewport:vp});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.route('**/audits/**',r=>{const id=r.request().url().split('/audits/')[1].split(/[/?]/)[0];if(!SET[id])return r.fulfill({status:404,headers:CORS,body:'{}'});
 r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({id,status:'done',d:JSON.parse(fs.readFileSync(__dirname+'/../../sets/'+SET[id]+'.json','utf8')),answers:{}})})});
await p.goto(U);await p.evaluate(()=>localStorage.setItem('lair-team','test-key'));
await p.goto(U+'?audits=AAAA1,BBBB2&brand=Test%20Group#brand');await p.waitForTimeout(1500);
let t=await p.$eval('#stage',e=>e.innerText);const w=vp.width>500?'d':'m';
if(!(await p.$('[data-locsel]')))fail(w,'no location picker');
if((await p.$$eval('[data-locsel] option',o=>o.length))!==2)fail(w,'picker should list 2 locations');
if(!/2 locations\. 2 local races/.test(t)||!/All 2/.test(t))fail(w,'scoreboard step missing:',t.slice(0,300));
if(!/Locations/.test(await p.$eval('.chap',e=>e.innerText)))fail(w,'no Locations chapter');
await p.screenshot({path:D+'brand-'+w+'0.png'});
await p.keyboard.press('ArrowRight');await p.waitForTimeout(500);t=await p.$eval('#stage',e=>e.innerText);if(!/mostly names someone else|closest behind/i.test(t))fail(w,'rivals step missing:',t.slice(0,200));await p.screenshot({path:D+'brand-'+w+'1.png'});
await p.keyboard.press('ArrowRight');await p.waitForTimeout(500);t=await p.$eval('#stage',e=>e.innerText);if(!/Google profiles/.test(t)||!/\(\d{3}\)/.test(t))fail(w,'profiles step missing:',t.slice(0,200));await p.screenshot({path:D+'brand-'+w+'2.png'});
// a row opens that location (profiles step: its 11 checks)
const name2=await p.$$eval('[data-loc]',r=>r[1].querySelector('th').innerText);await p.click('[data-loc="1"]');await p.waitForTimeout(800);
if(!/#checks/.test(p.url()))fail(w,'row did not open the checks:',p.url());if((await p.$eval('[data-locsel]',s=>s.value))!=='1')fail(w,'row did not switch location');
// switching keeps the chapter
await p.selectOption('[data-locsel]','0');await p.waitForTimeout(600);if(!/#checks/.test(p.url()))fail(w,'switch left the chapter');
// worth: brand total line
await p.evaluate(()=>{location.hash='worth'});await p.waitForTimeout(900);t=await p.$eval('#stage',e=>e.innerText);if(!/All 2 locations/.test(t))fail(w,'no brand total on worth:',t.slice(0,300));await p.screenshot({path:D+'brand-'+w+'w.png'});
// plan: per location vs 9 vendors, no checkout, call instead
await p.click('.ptabs [data-step-set="0"]');await p.waitForTimeout(900);t=await p.$eval('#stage',e=>e.innerText);
if(!/\$14,250/.test(t)||!/\$28,500/.test(t)||!/\$10,000/.test(t))fail(w,'plan not per location:',t.slice(0,400));
if(!/per location/.test(t))fail(w,'price not marked per location');if(await p.$('[data-ckx="open"]'))fail(w,'checkout still offered');
if(!/combined rate/i.test(t))fail(w,'no combined-rate call');await p.screenshot({path:D+'brand-'+w+'p.png'});
const ov=await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1);if(ov)fail(w,'sideways scroll');
if(errs.length)fail(w,'errors',errs);await p.close()}
// two locations in the same metro: shared searches are counted once in the brand total
{const p=await b.newPage({viewport:{width:1440,height:810}});await p.route('**/audits/**',r=>{const id=r.request().url().split('/audits/')[1].split(/[/?]/)[0];
 r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({id,status:'done',d:JSON.parse(fs.readFileSync(__dirname+'/../../sets/'+SET[id]+'.json','utf8')),answers:{}})})});
 await p.goto(U);await p.evaluate(()=>localStorage.setItem('lair-team','k'));await p.goto(U+'?audits=AAAA1,CCCC3#brand');await p.waitForTimeout(1500);
 const f=await p.$eval('.bt tfoot',e=>e.innerText),r1=await p.$$eval('.bt tbody tr',r=>r[0].innerText);
 const tot=f.match(/([\d,]+)\s+\$/),one=r1.match(/([\d,]+)\s+\$/);if(!/counted once/.test(f)||!tot||!one||tot[1]!==one[1])fail('overlap not counted once:',JSON.stringify(f),JSON.stringify(r1));await p.close()}
// wide screens: every chapter and the Next button fit in the top bar (a brand has one more chapter)
for(const [w,h] of [[1280,720],[1767,1000],[1920,1080]]){const p=await b.newPage({viewport:{width:w,height:h}});await p.route('**/audits/**',r=>{const id=r.request().url().split('/audits/')[1].split(/[/?]/)[0];
 r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({id,status:'done',d:JSON.parse(fs.readFileSync(__dirname+'/../../sets/'+SET[id]+'.json','utf8')),answers:{}})})});
 await p.goto(U);await p.evaluate(()=>localStorage.setItem('lair-team','k'));await p.goto(U+'?audits=AAAA1,BBBB2#how');await p.waitForTimeout(1500);
 const r=await p.evaluate(()=>{const c=document.querySelector('.top .chap'),n=document.querySelector('.top [data-nav="next"]');return {clip:c.scrollWidth>c.clientWidth+1,off:n.getBoundingClientRect().right>innerWidth}});
 if(r.clip||r.off)fail(w,'top bar does not fit:',JSON.stringify(r));await p.close()}
// one audit not found: says which
const p=await b.newPage();await p.route('**/audits/**',r=>r.fulfill({status:404,headers:CORS,body:'{}'}));await p.goto(U);await p.evaluate(()=>localStorage.setItem('lair-team','k'));
await p.goto(U+'?audits=AAAA1,ZZZZ9');await p.waitForTimeout(1200);if(!/ZZZZ9/.test(await p.$eval('#stage',e=>e.innerText)))fail('missing audit not named');
await b.close();console.log(bad?bad+' problems':'brand: all good')})();
