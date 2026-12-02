// The 1200x630 preview image for a share link: node card.js <out.png> <name> <city> <fonts dir> <logo svg>
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
const [out,name,city,fonts,logo]=process.argv.slice(2);
const LOGO='data:image/svg+xml;base64,'+fs.readFileSync(logo).toString('base64');
const f=n=>'data:font/woff2;base64,'+fs.readFileSync(path.join(fonts,n)).toString('base64');
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
const size=name.length>34?64:name.length>24?78:92;
const html=`<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:B;src:url(${f('bricolage.woff2')})}@font-face{font-family:H;src:url(${f('hanken.woff2')})}
html,body{margin:0;width:1200px;height:630px;background:#F4F1EA}
.c{position:absolute;inset:0;padding:72px 84px;display:flex;flex-direction:column;justify-content:space-between;color:#0B1A2E;font-family:H,system-ui,sans-serif;overflow:hidden}
.e{font:600 26px/1 B,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#1F4FE0;display:flex;align-items:center;gap:14px}
.n{font:500 ${size}px/1.04 H,sans-serif;letter-spacing:-.02em;margin:0 0 18px;text-wrap:balance;max-width:1000px}
.t{font:400 34px/1.3 H,sans-serif;color:#46526A}
.f{display:flex;justify-content:space-between;align-items:flex-end;font:500 26px/1 H,sans-serif;color:#6E7887}
.f .lgo{height:46px;width:auto;display:block}
.ring{position:absolute;right:-140px;top:-140px;width:520px;height:520px;border-radius:50%;border:2px solid rgba(31,79,224,.14)}
.ring.r2{right:-60px;top:-60px;width:360px;height:360px}.ring.r3{right:20px;top:20px;width:200px;height:200px;border-color:rgba(31,79,224,.22)}
</style></head><body><div class="ring"></div><div class="ring r2"></div><div class="ring r3"></div><div class="c">
<div class="e">AI Visibility Audit</div>
<div><h1 class="n">${esc(name)}</h1><div class="t">What AI assistants tell people searching${city?' in '+esc(city.split(',')[0]):' nearby'}</div></div>
<div class="f"><img class="lgo" src="${LOGO}" alt="Local AI Registry"><span>audit.localairegistry.com</span></div></div></body></html>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:630},deviceScaleFactor:1});
await p.setContent(html);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:out});await b.close()})();
