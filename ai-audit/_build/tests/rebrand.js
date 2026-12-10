// A name change our team researched (lair-api PUT /audits/<id>/rebrand) shows as "Your name change" in the story, with its
// insight; an audit without one shows neither. Run from _build: tests/serve.sh node tests/rebrand.js
const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();let bad=0;const fail=(...a)=>{bad++;console.log('FAIL',...a)};
const U='http://localhost:9314/ai-audit-story/',D=__dirname+'/shots/',SET=JSON.parse(fs.readFileSync(__dirname+'/../../sets/illume-med-spa.json','utf8'));
const CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'};
const months=[],old=[],nw=[];for(let i=0;i<12;i++){months.push('2025-'+String(i+1).padStart(2,'0'));old.push(i<5?1000:i<7?400:0);nw.push(i<4?0:i*20)}
const RB={old:'Old Name Spa',new:'New Name Clinic',old_site:'oldname.com',new_site:'newname.com',asof:'Dec 1, 2025',
 ai:{engine:'ChatGPT',linked:false,old:{name:'Old Name Spa',site:'oldname.com',address:'1 Old St',phone:'(555) 000-0001'},new:{name:'New Name Clinic',site:'newname.com',address:'2 New St',phone:'(555) 000-0002'},stale_sources:['a directory','a social profile'],src:'ChatGPT, asked about each name.'},
 visits:{months,series:[{site:'oldname.com',role:'old',v:old},{site:'newname.com',role:'new',v:nw}],src:'Google visits: DataForSEO.'},
 search:{kw:'old name spa',vol:50,loc:'Testland',others:['Look Alike Spa','Similar Name Med'],own_panel:true,src:'Searches: DataForSEO.'},
 links:{domains:120,dead_pages:9,dead_links:30,home_forwards:true,dead_examples:['A University'],ok_examples:['A Magazine'],src:'Links: DataForSEO.'}};
async function run(rec,w){const p=await b.newPage({viewport:{width:w,height:900},reducedMotion:'reduce'});const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.route('**/audits/**',r=>r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify(rec)}));
 await p.goto(U);await p.evaluate(()=>localStorage.setItem('lair-team','test-key'));await p.goto(U+'?audit=RBTEST1#story');await p.waitForTimeout(2500);p.errs=errs;return p}
const base={id:'RBTEST1',status:'done',slug:'illume-med-spa',finished:'2025-12-01T10:00:00+00:00',d:SET};
for(const w of [1280,390]){const p=await run(Object.assign({rebrand:RB},base),w);
 const el=await p.$('#st-rebrand');if(!el){fail(w,'no name change section');await p.close();continue}
 const t=await el.evaluate(e=>e.textContent);
 for(const x of ['Your name change','Old Name Spa','New Name Clinic','Never connected','1 Old St','(555) 000-0001','old name spa','Look Alike Spa','120','9 old pages are a dead end','A University','formerly Old Name Spa','a directory and a social profile','Researched by our team, Dec 1, 2025'])
  if(!t.includes(x))fail(w,'missing',JSON.stringify(x));
 if(!/down 80% since May 2025/.test(t)||!t.includes('a month in December 2025'))fail(w,'no visits drop in',t.slice(0,300));
 if(/undefined|NaN|null/.test(t))fail(w,'bad value in',t);
 if(/—/.test(t))fail(w,'em dash');
 const ins=await p.$eval('.stwhy3 a[href="#st-rebrand"]',e=>e.innerText).catch(()=>'');if(!/−80%/.test(ins)||!/Google visits since May 2025/.test(ins))fail(w,'no rebrand finding in the short version:',ins);
 const sw=await p.evaluate(()=>document.documentElement.scrollWidth);if(sw>w)fail(w,'page scrolls sideways',sw);
 const bx=await el.boundingBox();await p.evaluate(()=>{const n=document.querySelector('.stnav,.stbar,nav');if(n)n.style.display='none'});await p.screenshot({path:D+'rebrand-'+w+'.png',fullPage:true,clip:{x:0,y:bx.y-20,width:w,height:bx.height+40}});
 if(p.errs.length)fail(w,'errors',p.errs);await p.close()}
const p=await run(base,1280);if(await p.$('#st-rebrand'))fail('section shown without a name change');
if(await p.$('.stwhy3 a[href="#st-rebrand"]'))fail('insight without a name change');if(p.errs.length)fail('errors',p.errs);await p.close();
console.log(bad?bad+' problems':'all good');await b.close();process.exit(bad?1:0)})();
