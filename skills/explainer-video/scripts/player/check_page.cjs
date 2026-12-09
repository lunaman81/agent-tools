// node check_page.cjs <built-page-dir> <out.png> <seconds> [stageX stageY]: open the page, seek, optionally hover a stage point, screenshot.
// Needs PLAYWRIGHT_MODULE and BROWSER_EXECUTABLE (see scripts/capture.cjs --help).
const {chromium}=require(process.env.PLAYWRIGHT_MODULE);const path=require('path');
(async()=>{const dir=process.argv[2],out=process.argv[3],t=+process.argv[4],hx=+process.argv[5]||0,hy=+process.argv[6]||0;
const b=await chromium.launch({executablePath:process.env.BROWSER_EXECUTABLE});const p=await b.newPage({viewport:{width:1600,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.goto('file://'+path.resolve(dir,'index.html'));await p.waitForTimeout(1500);
await p.evaluate(t=>{const a=document.getElementById('narration');a.currentTime=t;},t);await p.waitForTimeout(800);
if(hx){const r=await p.evaluate(()=>{const s=document.getElementById('stage').getBoundingClientRect();return [s.x,s.y,s.width,s.height]});const sx=r[0]+hx/1920*r[2],sy=r[1]+hy/1080*r[3];await p.mouse.move(sx,sy);await p.waitForTimeout(300);await p.mouse.move(sx+1,sy+1);await p.waitForTimeout(300)}
await p.screenshot({path:out});console.log('errors',errs.slice(0,5));await b.close()})();
