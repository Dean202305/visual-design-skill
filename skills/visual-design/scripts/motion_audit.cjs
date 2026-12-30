// Local fixture only. Sample live state, never submit data to a remote service.
const fs=require('node:fs'), path=require('node:path'), {pathToFileURL}=require('node:url')
const [file,selector,out,delta='0',width='390',duration='500']=process.argv.slice(2)
if(!file||!selector||!out||!fs.statSync(file).isFile()||![delta,width,duration].every(v=>Number.isInteger(+v))||+width<240||+duration<40)
  throw Error('motion_audit.cjs LOCAL_HTML SELECTOR NEW_DIR [DRAG_X WIDTH DURATION_MS]')
const {chromium}=require(process.env.VISUAL_DESIGN_PLAYWRIGHT_MODULE||require.resolve('playwright',{paths:[process.cwd()]}))
async function audit(){
  fs.mkdirSync(out)
  const browser=await chromium.launch()
  try{
    const page=await browser.newPage({offline:true,viewport:{width:+width,height:844}})
    const errors=[],frames=[]
    page.on('pageerror',e=>errors.push(e.message))
    const control=page.locator(selector)
    async function reset(){
      await page.goto(pathToFileURL(path.resolve(file)).href)
      await control.scrollIntoViewIfNeeded({timeout:4000})
      await page.waitForTimeout(350)
    }
    async function sample(label){
      const info=await control.evaluate(el=>{
        const r=el.getBoundingClientRect()
        return {state:el.getAttribute('aria-checked')??el.getAttribute('aria-pressed'),x:r.x,width:r.width,
          overflow:document.documentElement.scrollWidth>innerWidth+1,
          animations:document.getAnimations().map(a=>[a.playState,a.effect?.getComputedTiming().progress])}
      })
      frames.push({label,...info})
      await page.screenshot({path:path.join(out,label+'.png'),animations:'allow'})
    }
    await reset()
    await sample('start')
    if(+delta){
      const r=await control.boundingBox(),y=r.y+r.height/2,x=r.x+(r.width-delta)/2
      if(Math.abs(+delta)>=r.width)throw Error('Drag must fit within control')
      await page.mouse.move(x,y)
      await page.mouse.down()
      for(const n of [25,50,75,100,75,50,25,0]){
        await page.mouse.move(x+delta*n/100,y,{steps:3})
        await page.waitForTimeout(35)
        await sample('drag-'+frames.length+'-'+n)
      }
      await page.mouse.up()
    }else{
      // Separate runs avoid screenshot time accumulating across checkpoints.
      for(const n of [25,50,75,100]){
        await reset()
        await control.click({timeout:3000})
        await page.waitForTimeout(duration*n/100)
        await sample('time-'+n)
      }
    }
    await page.waitForTimeout(+duration+120)
    await sample('settled')
    await reset()
    await control.click({clickCount:3,delay:35,timeout:3000})
    await page.waitForTimeout(+duration+150)
    await sample('rapid')
    fs.writeFileSync(path.join(out,'report.json'),JSON.stringify({selector,delta,width,duration,frames,errors},null,2))
    if(errors.length||frames.some(f=>f.overflow))process.exitCode=1
  }finally{await browser.close()}
}
audit().catch(e=>{console.error(e.message);process.exitCode=1})
