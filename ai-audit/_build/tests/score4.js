// (main page only: the story page shows the score but has no popup explaining it)
// The score popup says what the score is in plain words and never shows how it is worked out (clients don't see the
// formula): no parts, weights, places or math, for new audits (score.parts) and older audits alike. Run from _build: tests/serve.sh node tests/score4.js
const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();let bad=0;const fail=(...a)=>{bad++;console.log('FAIL',...a)};
const SET=JSON.parse(fs.readFileSync(__dirname+'/../../sets/illume-med-spa.json','utf8'));
const CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'};
// stand-in parts: made-up names and numbers, so this public repo holds nothing of the real score
const PARTS=[{k:'a',n:'Part A',w:50,v:40},{k:'b',n:'Part B',w:50,v:null}];
const NEW=JSON.parse(JSON.stringify(SET));NEW.score=Object.assign({},NEW.score,{you:41,parts:PARTS});
for(const [tpl,url] of [['main','http://localhost:9314/ai-audit/']])for(const [id,d,want] of [['NEW4',NEW,'monthly LAIR report'],['OLD6',SET,'how often AI assistants and Google name']])
 for(const vp of [{width:1440,height:810},{width:390,height:844}]){
 const p=await b.newPage({viewport:vp});const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.route('**/audits/'+id,r=>r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({id,status:'done',slug:'illume-med-spa',d,answers:{}})}));
 await p.route('**/audits/'+id+'/answers',r=>r.fulfill({status:200,headers:CORS,contentType:'application/json',body:'{"ok":true}'}));
 await p.goto(url);await p.evaluate(()=>localStorage.setItem('lair-team','test-key'));
 await p.goto(url+'?audit='+id+(tpl==='main'?'#score':''));await p.waitForTimeout(2500);
 const pop=await p.evaluate(()=>{const b=document.querySelector('[data-info]');if(!b)return null;b.click();const x=[...document.querySelectorAll('.pop')].find(e=>!e.hidden);return x&&x.innerText});
 const tag=tpl+' '+id+' '+vp.width;
 if(!pop)fail(tag,'no score popup');else{
  if(!pop.includes(want))fail(tag,'popup lacks',want,pop.slice(0,300));
  if(1){if(/6 places|\bof \d+ name you|ChatGPT|Gemini|Perplexity|Claude|Part A|Part B|weigh|formula|\b(40|50)\b/i.test(pop))fail(tag,'popup shows the formula or the old score',pop)}
  if(vp.width===390&&id==='NEW4'){await p.waitForTimeout(800);await p.screenshot({path:__dirname+'/shots/score4-'+tpl+'.png'})}}
 if(errs.length)fail(tag,'errors',errs);await p.close()}
console.log(bad?bad+' problems':'all good');await b.close();process.exit(bad?1:0)})();
