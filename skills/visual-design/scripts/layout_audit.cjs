// Run with the project's Playwright. No installation or remote upload.
const fs = require('node:fs'), path = require('node:path');
const {pathToFileURL} = require('node:url');
const [input, dir, sizes='320,390,768,940,941,1024,1440,1920'] = process.argv.slice(2);
if (!input || !dir) throw Error('Usage: node layout_audit.cjs URL_OR_HTML NEW_DIR [WIDTH,...]');
const {chromium} = require(process.env.VISUAL_DESIGN_PLAYWRIGHT_MODULE ||
  require.resolve('playwright',{paths:[process.cwd()]}));
const widths = [...new Set(sizes.split(',').map(Number))];
if (!widths.every(w=>Number.isInteger(w)&&w>=240&&w<=4096)) throw Error('Invalid viewport');
const target = /^https?:|^file:/i.test(input)?input:pathToFileURL(path.resolve(input)).href;
(async()=>{
  fs.mkdirSync(dir);
  const browser=await chromium.launch({executablePath:process.env.VD_BROWSER_PATH || undefined});
  try {
    const results=[];
    for(const width of widths){
      const page=await browser.newPage({viewport:{width,height:900},hasTouch:width<768,reducedMotion:'reduce'});
      const issues=[];
      page.on('pageerror',()=>issues.push({type:'runtime'}));
      const response=await page.goto(target,{waitUntil:'load'});
      if(response && !response.ok()) throw Error('HTTP '+response.status());
      await page.evaluate(()=>document.fonts.ready);
      await page.waitForTimeout(300);
      issues.push(...await page.evaluate(()=>{
        const out=[], seen=new Map();
        if(document.documentElement.scrollWidth>innerWidth+1) out.push({type:'page-overflow'});
        if(!document.body.childElementCount&&!document.body.innerText.trim()) out.push({type:'empty'});
        document.querySelectorAll('body *').forEach((e,index)=>{
          const r=e.getBoundingClientRect(), s=getComputedStyle(e);
          if(!r.width||!r.height||s.visibility==='hidden'||e.closest('[hidden],[inert],[aria-hidden=true]'))return;
          const flag=(type,details={})=>out.push({type,index,tag:e.localName,...details});
          if(e.clientWidth && e.scrollWidth>e.clientWidth+1 && ['clip','hidden'].includes(s.overflowX) && e.innerText?.trim()) flag('check-clipping');
          if(matchMedia('(pointer: coarse)').matches&&e.matches('button,a[href],select,input,[role=button]')&&Math.min(r.width,r.height)<43.9)flag('check-target');
          const group=e.dataset?.vdAlign;
          if(group){
            if(!seen.has(group))seen.set(group,r.left);
            if(Math.abs(seen.get(group)-r.left)>1)flag('alignment');
          }
          for(const [key,prop] of [['vdGap','rowGap'],['vdPadding','paddingLeft'],['vdRadius','borderTopLeftRadius']]){
            const name=e.dataset?.[key];
            if(name){
              const expected=s.getPropertyValue(name).trim();
              if(!expected||expected!==s[prop])flag('check-token',{prop,actual:s[prop]});
            }
          }
        });
        return out;
      }));
      await page.screenshot({path:path.join(dir,width+'.png'),fullPage:true,animations:'disabled'});
      results.push({width,issues});
      await page.close();
    }
    fs.writeFileSync(path.join(dir,'audit.json'),JSON.stringify(results,null,2));
    const count=results.reduce((n,r)=>n+r.issues.length,0);
    console.log(JSON.stringify({screens:results.length,findings:count}));
    if(count)process.exitCode=1;
  }finally{await browser.close()}
})().catch(e=>{console.error(e.message);process.exitCode=2});
