// A check lair-api couldn't score (st: null) reads "Not scored": counted on its own, grey on the wheel, left out of the fixes,
// and "N not scored" beside the totals (lair-api mocked). Run from _build: tests/serve.sh node tests/notscored.js
const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();let bad=0;const fail=(...a)=>{bad++;console.log('FAIL',...a)};
const U='http://localhost:9314/ai-audit/',D=__dirname+'/shots/',SET=JSON.parse(fs.readFileSync(__dirname+'/../../sets/illume-med-spa.json','utf8'));
const wm=SET.ct.find(c=>c.c==='Web management');wm.st=null;wm.i='Our speed test timed out, so this wasn\'t scored.';const WI=SET.ct.indexOf(wm);
const CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'};
const p=await b.newPage({viewport:{width:1440,height:810}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.route('**/audits/**',r=>r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({id:'NS1',status:'done',slug:'illume-med-spa',d:SET})}));
await p.goto(U);await p.evaluate(()=>{localStorage.clear()});
// full audits are team-only: without a key ?audit= goes to the preview (/a/<id>/) and never asks lair-api; a key lair-api refuses does the same
{let asked=0;const cnt=r=>{if(/\/audits\//.test(r.url()))asked++};p.on('request',cnt);
 await p.unroute('**/audits/**');await p.route('**/audits/**',r=>r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({id:'NS1',status:'done',slug:'illume-med-spa',d:SET})}));
 await p.goto(U+'?audit=NOTSCORED1#checks');await p.waitForTimeout(1200);if(!/\/a\/NOTSCORED1\/$/.test(p.url()))fail('no key did not open the preview:',p.url());if(asked)fail('no key still asked lair-api');
 await p.unroute('**/audits/**');await p.route('**/audits/**',r=>r.fulfill({status:401,headers:CORS,contentType:'application/json',body:'{"detail":"key"}'}));
 await p.goto(U);await p.evaluate(()=>localStorage.setItem('lair-team','bad-key'));await p.goto(U+'?audit=NOTSCORED1#checks');await p.waitForTimeout(1200);
 if(!/\/a\/NOTSCORED1\/$/.test(p.url()))fail('refused key did not open the preview:',p.url());
 await p.goto(U);if(await p.evaluate(()=>localStorage.getItem('lair-team')))fail('refused key was kept');p.off('request',cnt);await p.unroute('**/audits/**')}
await p.route('**/audits/**',r=>r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({id:'NS1',status:'done',slug:'illume-med-spa',d:SET})}));
await p.evaluate(()=>{localStorage.setItem('lair-team','test-key');localStorage.setItem('lair-intro:a:NOTSCORED1','1')});
await p.goto(U+'?audit=NOTSCORED1#checks');await p.waitForTimeout(1500);await p.keyboard.press('ArrowRight');await p.waitForTimeout(600);
const pills=await p.$$eval('#stage .chips .pill',e=>e.map(x=>x.textContent));
if(pills.join('|')!=='0 passed|8 need work|2 failed|1 not scored')fail('totals:',pills.join(' | '));
const col=await p.$eval('#stage .nd[data-i="'+WI+'"]',n=>{const c=n.querySelector('circle');return c?getComputedStyle(c).getPropertyValue('--b')||c.getAttribute('stroke'):''}).catch(()=>'');
await p.$eval('#stage .nd[data-i="'+WI+'"]',n=>n.dispatchEvent(new MouseEvent('click',{bubbles:true})));await p.waitForTimeout(500);
const card=await p.$eval('#stage .card.dt',e=>e.innerText);if(!/Not scored/.test(card)||/Needs work/.test(card))fail('check 05 card:',card.slice(0,160));
const html=await p.$eval('#stage .nd[data-i="'+WI+'"]',n=>n.outerHTML);if(!/8C94A3/i.test(html))fail('check 05 not grey on the wheel:',html.slice(0,300));
await p.screenshot({path:D+'notscored-checks.png'});
await p.goto(U+'?audit=NOTSCORED1#prop');await p.waitForTimeout(1200);const sum=await p.$eval('#stage',e=>e.innerText);if(/Web management/.test(sum))fail('summary lists the unscored check as a fix');
await p.keyboard.press('ArrowRight');await p.waitForTimeout(600);const prop=await p.$eval('#stage',e=>e.innerText);if(!/1\s*not scored/.test(prop))fail('proposal row has no "not scored":',prop.slice(0,400));
await p.goto(U+'?audit=NOTSCORED1&intro=1#scan');await p.waitForTimeout(1500);
for(let k=0;k<8&&await p.$('.lintro .lnext:not([hidden])');k++){const t=await p.$eval('.lintro .lscene',e=>e.innerText);if(/The 11 checks/i.test(t)){if(!/1 not scored/.test(t))fail('intro chips:',t);break}await p.click('.lintro .lnext');await p.waitForTimeout(400)}
if(errs.length)fail('script errors',errs);console.log(bad?bad+' problems':'all good');await b.close();process.exit(bad?1:0)})();
