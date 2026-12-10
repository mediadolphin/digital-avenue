const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({proxy:{server:'http://127.0.0.1:40311'}});
  const url = process.argv[2], out = process.argv[3];
  for (const [w,name,dark] of [[1440,'d',false],[390,'m',false],[1440,'dk',true]]) {
    const ctx = await b.newContext({viewport:{width:w,height:900}, userAgent:'curl/8.5.0', ignoreHTTPSErrors:false, colorScheme: dark?'dark':'light'});
    const p = await ctx.newPage();
    if (dark) await p.addInitScript(()=>localStorage.setItem('brx_mode','dark'));
    await p.goto(url, {waitUntil:'networkidle', timeout:60000});
    await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=600){window.scrollTo(0,y);await new Promise(r=>setTimeout(r,120));}window.scrollTo(0,0);});
    await p.waitForTimeout(800);
    await p.screenshot({path:`${out}-${name}.png`, fullPage:true});
    await ctx.close();
  }
  await b.close();
})();
