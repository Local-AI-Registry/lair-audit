// Ask AI: every search is tagged with its kind (Your town, Near me, Big city), services from the website say so, and
// "How we searched" explains the method. Demo data only (lair-api mocked). Run from _build: tests/serve.sh node tests/askhow.js
const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();let bad=0;const fail=(...a)=>{bad++;console.log('FAIL',...a)};
const U='http://localhost:9314/ai-audit/',D=__dirname+'/shots/',SET=JSON.parse(fs.readFileSync(__dirname+'/../../sets/illume-med-spa.json','utf8'));
const CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'};
const town=String(SET.biz.city||'').split(',')[0];
async function open(d,w,h){const p=await b.newPage({viewport:{width:w||1440,height:h||810}});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.errs=errs;
 await p.route('**/audits/**',r=>r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({id:'ASKHOWT01',status:'done',d})}));
 await p.goto(U);await p.evaluate(()=>localStorage.setItem('lair-team','test-key'));await p.goto(U+'?audit=ASKHOWT01#ask');await p.waitForTimeout(2500);return p}
// 1. a new-style audit: rd[].k and how from lair-api
const d=JSON.parse(JSON.stringify(SET));const svc=['botox','lip filler'];
d.rd.forEach((r,i)=>{if(r.t!=='Brand')r.k=['town','near','metro'][i%3]});d.rd[1].q='botox near me';
d.how={metro:'kansas city',services:svc,services_from:'website',near_as:SET.biz.city};
let p=await open(d);let t=await p.$eval('#stage',e=>e.innerText);
for(const w of ['Your town','Near me','Big city','From your site','How we searched'])if(!t.includes(w))fail('missing',w);
await p.click('.ahow summary');await p.waitForTimeout(300);t=await p.$eval('.ahow',e=>e.innerText);
for(const w of ['incognito','fresh chat','web search on','Kansas City','Botox and Lip filler','menu on your website'])if(!t.includes(w))fail('how box missing',w,'|',t);
if(/—/.test(t))fail('em dash in how box');
await p.screenshot({path:D+'askhow.png'});
const over=await p.evaluate(()=>[...document.querySelectorAll('.ahow li,.aq')].filter(e=>e.scrollWidth>e.clientWidth+2).length);if(over)fail(over,'elements overflow');
if(p.errs.length)fail('errors',p.errs);await p.close();
// 2. an older audit (no k, no how): searches naming the town are tagged as such, no services line, no empty lines
const o=JSON.parse(JSON.stringify(SET));o.rd.forEach(r=>{delete r.k});delete o.how;
p=await open(o);await p.click('.ahow summary');await p.waitForTimeout(300);t=await p.$eval('#stage',e=>e.innerText);
// without k a search is tagged only when its words say so: "near me", or the town; anything else (a metro search) gets no tag
const tagged=await p.$$eval('.ar',(rows,town)=>rows.map(r=>{const k=r.querySelector('.aq .akd:not(.sv)');return [r.querySelector('.aq').childNodes[0].textContent,k?k.textContent:'']}),town);
for(const [q,k] of tagged){const ql=q.toLowerCase(),want=ql.includes('near me')?'Near me':ql.includes(town.toLowerCase())?'Your town':'';if(k!==want)fail('wrong tag',q,k,'want',want)}
if(/Which services|From your site|undefined|null/.test(t))fail('older audit shows services or blanks:',t.slice(-600));
if(p.errs.length)fail('errors',p.errs);await p.close();
// 2b. places: rd[].rp shows numbers; a named answer without a saved place shows a tick, never a number
const q=JSON.parse(JSON.stringify(SET));const nb=q.rd.filter(r=>r.t!=='Brand');
nb.forEach((r,i)=>{r.rp=r.r.map((x,k)=>x?(i===0&&k===1?null:k+1):null)});
p=await open(q);
const cells=await p.$$eval('.ar',rows=>rows.map(r=>[...r.querySelectorAll('.ac')].map(c=>[c.className,c.textContent])));
const first=cells[0]||[];
if(!cells.flat().some(c=>/r1|r2|r4/.test(c[0])&&/^\d+$/.test(c[1])))fail('no rank numbers shown');
if(cells.flat().some(c=>/ n$| u$/.test(c[0])&&/\d/.test(c[1])))fail('a number on a left-out cell');
const grow=nb[0].r[1]&&(await p.$$eval('.ac.k',e=>e.length))===0;if(grow)fail('named without a place should show a tick');
t=await p.$eval('#stage',e=>e.innerText);for(const w of ['ranked first','above you on google','who takes your spot'])if(!t.toLowerCase().includes(w))fail('missing',w);
if(p.errs.length)fail('errors',p.errs);await p.close();
// 3. phone
p=await open(d,390,844);await p.click('.ahow summary').catch(()=>fail('no how box on phone'));await p.waitForTimeout(300);
const pw=await p.evaluate(()=>document.documentElement.scrollWidth);if(pw>392)fail('phone overflows',pw);await p.screenshot({path:D+'askhow-phone.png',fullPage:true});
if(p.errs.length)fail('errors',p.errs);await p.close();
await b.close();console.log(bad?bad+' FAILED':'askhow OK');process.exit(bad?1:0)})();
