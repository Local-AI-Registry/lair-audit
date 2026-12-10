// Opens the story page (ai-audit-story/, where window.__teaserData lives) with a saved audit and asks it for the teaser's facts (window.__teaserData, only with ?_teaser=1),
// so the teaser's numbers always match the full audit. node extract.js <base url> <audit json file> <audit id>  → one JSON object
const {chromium}=require('playwright');const fs=require('fs');
const [BASE,JF,AID]=process.argv.slice(2);const J=fs.readFileSync(JF,'utf8');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.route('**/audits/**',r=>r.fulfill({status:200,contentType:'application/json',headers:{'Access-Control-Allow-Origin':'*'},body:J}));
await p.goto(BASE+'/ai-audit-story/?_teaser=1&team=x&audit='+encodeURIComponent(AID)+'#story');
await p.waitForFunction(()=>window.__teaserData&&document.querySelector('.story .stcov'),null,{timeout:60000});
const o=await p.evaluate(()=>window.__teaserData());o.errors=errs;console.log(JSON.stringify(o));await b.close()})();
