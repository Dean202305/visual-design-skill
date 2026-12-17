'use strict';
// 当前页是唯一导出对象。各站的未导出修改只暂存在当前标签，关闭网页前需另存。
let sessions=new Map(), unsaved=new Set(), undo=null, draft=null, fieldTab=-1, working=false, changed=false, draftUndo=null;
const dock=document.createElement('aside');
dock.id='workbench';dock.setAttribute('aria-label','网页编辑工具');
document.body.append(dock);
const fast=document.createElement('button');
fast.id='restore';fast.type='button';fast.hidden=true;fast.dataset.act='restore';
fast.innerHTML=icon('edit')+'恢复编辑';document.body.append(fast);
const updateDockSize=()=>root.style.setProperty('--dock-height',dock.hidden?'0px':dock.offsetHeight+'px');
new ResizeObserver(updateDockSize).observe(dock);
document.body.classList.add('editing');
function dirty() {
  unsaved.add(kind);
  const tag=$('.modified',dock);
  if(tag)tag.textContent='有修改，请保存';dock.classList.add('dirty');
}
function memo() {
  return {page,style,hero,category,query,likedOnly,likes,bag,note,enquiry,undo};
}
function remember() {
  undo={page:copyOf(page),style};
  dirty();
}
function setKind(k) {
  dismiss();
  if(k===kind)return;
  sessions.set(kind,memo());
  kind=k;
  if(sessions.has(k)) {
    ({page,style,hero,category,query,likedOnly,likes,bag,note,enquiry,undo}=sessions.get(k));
    sessions.delete(k);render();
  } else {
    page=copyOf(data.defaults[k]);style=data.choices[k][0];undo=null;
    likes=new Set(); render(true);
  }
  app.scrollTop=0;bar();
}
function bar() {
  dock.classList.toggle('dirty',unsaved.has(kind));
  dock.innerHTML=`<div class="work-row">
     <div class="work-info"><strong>${esc(titleFor())}</strong><span class="modified">${unsaved.has(kind)?'有修改，请保存':'示例可改 · 本地编辑'}</span></div>
     <div class="work-buttons">${button('kinds',icon('swap',18)+'换用途','tool')+
     button('styles',icon('palette',18)+'换风格','tool','aria-expanded="false"')+
     button('edit',icon('edit',18)+'改内容','tool')+
     button('save',icon('download',18)+'保存网页','tool save-site')+
     button('hide',icon('eye',19)+'<span>预览</span>','tool preview','aria-label="隐藏工具栏，预览网页" title="预览"')}</div>
     <div class="work-status">${esc(data.styles[style][0])}</div>
   </div>`;
  updateDockSize();
}
function hiddenTools(on) {
  dock.hidden=on;fast.hidden=!on;updateDockSize();
  (on?fast:$('[data-act=hide]',dock)).focus({preventScroll:true});
}
function showKinds() {
  const cards=Object.keys(data.defaults).map(k=>{
    const old=sessions.get(k)?.page||data.defaults[k];
    const selected=kind===k, t=selected?page:old;
    const sub=unsaved.has(k)?'有未保存的修改':t.name;
    return button('chooseKind',`${picture(t.items[0])}<div><strong>${esc(data.labels[k])}</strong><span>${esc(sub)}</span></div>${selected?icon('check'):icon('arrow')}`,'option',`data-key="${k}" aria-pressed="${selected}"`);
  }).join('');
  show('想做哪种网站？',`<p class="hint">共 7 种，可上下滚动。切回原用途，修改还在。关闭前请分别保存。</p><div class="kinds">${cards}</div>`,'design chooser');
}
const groupNames={air:'通透光感',grid:'利落网格',book:'书刊排印',pop:'几何撞色',soft:'柔软触感',machine:'精密科技',night:'夜色屏幕',craft:'手作材质'};
function swatch(k,short=false) {
  const [name,b,s,t,a]=data.styles[k];
  return button('chooseStyle',`<i style="--base:#${b};--detail:#${a};--surface-color:#${s};--ink:#${t}"></i><span>${esc(name)}</span>`,'option swatch'+(short?' mini':''),`data-key="${k}" aria-pressed="${k===style}"`);
}
function recommendations() {
  const open=$('.quick',dock);
  if(open){open.remove();$('[data-act=styles]',dock).setAttribute('aria-expanded','false');updateDockSize();return;}
  const choices=data.choices[kind];
  const list=choices.map(k=>swatch(k,true)).join('');
  dock.insertAdjacentHTML('afterbegin',`<div class="quick"><div class="recommend">${list}</div>${button('allStyles','全部 40 种','more-styles')}</div>`);
  $('[data-act=styles]',dock).setAttribute('aria-expanded','true');
  updateDockSize();
}
function allStyles(){
  const list=Object.entries(groups).map(([key,match])=>`<section class="style-group"><h3>${esc(groupNames[key])}</h3><div class="sample-row">${match.split(' ').map(k=>swatch(k)).join('')}</div></section>`).join('');
  show('全部风格',`<p class="hint">上下滚动看 8 组排版、40 种配色与质感。切换后保留内容和交互。</p>${list}`,'design chooser');
}
function chooseStyle(k) {
  const wasDialog=modal.open;
  if(wasDialog)dismiss();
  if(k!==style){remember();style=k;applyStyle();}
  const quick=!wasDialog&&!!$('.quick',dock);
  bar();if(quick)recommendations();
  const target=$(`[data-key="${k}"]`,dock)||$('[data-act=styles]',dock);
  target.focus({preventScroll:true});
  if(!window.matchMedia('(prefers-reduced-motion: reduce)').matches)app.animate([{opacity:.75},{opacity:1}],{duration:230,easing:'ease-out'});
}
const fieldNames={name:'站名',headline:'首页大标题',intro:'首页介绍',contact:'联系信息',caption:'标题上方小字',about:'关于这页',section:'内容区标题',title:'标题',tag:'分类',text:'正文',price:'单价（元）'};
function inputField(key,value,max,rows,required=true) {
  const attr=`data-field="${key}" id="field-${key}" data-max="${max}" ${required?'required':''}`;
  const el=rows?`<textarea ${attr} rows="${rows}">${esc(value)}</textarea>`:`<input type="text" value="${esc(value)}" ${attr} ${key==='price'?'inputmode="decimal"':''}>`;
  return `<label class="stack"><span>${fieldNames[key]}<small aria-hidden="true">${[...String(value)].length} / ${max}</small>${required?'':'（可选）'}</span>${el}</label>`;
}
function currentRow() { return fieldTab<0?draft:draft.items[fieldTab]; }
function editPage(tab=-1) {
  draft=copyOf(page);draft.items.forEach((t,i)=>{t.sourceIndex=i;});changed=false;working=false;fieldTab=tab;draftUndo=null;
  const actions=`<div class="design-actions">${button('cancelEdit','取消','action-btn')}${button('apply','应用修改'+icon('check',17),'action-btn main-action')}</div>`;
  show('改内容和图片',`<p class="hint tip">先应用，再点「保存网页」留一份。本页不会上传文字和照片。</p><div id="editBody"></div><p id="editError" role="alert"></p>${actions}`,
    'design editing-box',()=>{draft=null;changed=false;draftUndo=null;});
  fillPanel();
}
function entryName() {return {portfolio:'作品',blog:'文章',store:'商品',company:'业务',product:'展示图',music:'曲目介绍',cafe:'饮品'}[kind];}
function fillPanel() {
  if(!draft)return;
  const item=currentRow();
  const home=button('baseFields','网站信息','choice',`aria-pressed="${fieldTab===-1}"`);
  const list=button('itemFields',entryName()+'和图片','choice',`aria-pressed="${fieldTab!==-1}"`);
  let body='';
  if(fieldTab===-1) {
    body=['name','headline','intro','caption','section','about','contact'].map(key=>
      inputField(key,item[key],data.fields[key],({headline:2,intro:3,about:4})[key],!['contact','caption','about'].includes(key))).join('');
    body+=`<div class="buttons">${undo?button('undoEdit',icon('undo',17)+'撤销上次应用或换风格','action-btn'):''}${button('resetSite','恢复本页示例','action-btn')}</div>`;
  } else {
    const title=entryName();
    const options=draft.items.map((t,i)=>`<option value="${i}" ${i===fieldTab?'selected':''}>${two(i+1)} · ${esc(t.title||'未命名')}</option>`).join('');
    body=`<div class="picker"><label>选择${title}<select id="pickEntry">${options}</select>${icon('down',16)}</label>${kind!=='music'&&draft.items.length>1?button('remove','移除','action-btn','aria-label="移除此项"'):''}${kind!=='music'&&draft.items.length<12?button('append',icon('add',16)+'新增','action-btn'):''}</div>
    <div class="image-controls">${picture(item)}<div><label for="upload" class="action-btn">${icon('photo',17)}换本地图</label><input id="upload" type="file" accept="image/png,image/jpeg,image/webp">
    ${button('album','从图册选','action-btn','aria-expanded="false"')}</div></div>
    <p class="hint" id="imgTip">${kind==='music'?'图片会同步到曲目封面，海面背景保留。':fieldTab===0?'这张也是首页主图。':''}可用 JPG、PNG、WebP，单张不超过 16 MB。图片会自动压缩。</p>
    <div id="album" hidden></div>${inputField('title',item.title,60)}${inputField('tag',item.tag,16)}
    ${shop()?inputField('price',item.price,9):''}${inputField('text',item.text,8000,5)}
    <div class="buttons">${kind==='music'?'<p class="hint">站名、曲名与封面同步到播放器。内置三段音乐保持不变。</p>':
      ((fieldTab>0?button('first','移到首位并作主图','action-btn'):'')+(draftUndo?button('undoItem','撤销移除','action-btn'):''))}</div>`;
  }
  $('#editBody').innerHTML=`<div class="tabs">${home}${list}</div>${body}`;
  $('#editError').textContent='';
  modal.scrollTop=0;
  for(const el of document.querySelectorAll('[data-field]'))countText(el);
}
function countText(el){
  const limit=Number(el.dataset.max),n=Array.from(el.value).length;
  const box=el.closest('label'),s=box.querySelector('small');
  s.textContent=n>limit?'超出 '+(n-limit)+' 字':n+' / '+limit;
  el.setAttribute('aria-invalid',String(n>limit));
  box.classList.toggle('over',n>limit);
}
function missing() {
  for(const [k,n] of Object.entries(data.fields))if(Array.from(draft[k]).length>n)return [-1,k,n];
  for(const [i,row] of draft.items.entries()){
    for(const k of ['title','tag','text'])if(Array.from(row[k]).length>data.limits[k])return [i,k,data.limits[k]];
  }
  const bad=(row,key)=> !String(row[key]??'').trim();
  for(const k of ['name','headline','intro','section'])if(bad(draft,k))return [-1,k];
  for(let i=0;i<draft.items.length;i++){
    const row=draft.items[i];
    for(const k of ['title','text','tag'])if(bad(row,k))return [i,k];
    if(shop()&&(!/^(0|[1-9]\d{0,5})(\.\d{1,2})?$/.test(String(row.price))||Number(row.price)<.01))return [i,'price'];
  }
  return null;
}
function applyChanges() {
  if(working)return;
  const error=missing();
  if(error){
    fieldTab=error[0];fillPanel();
    const k=error[1];$('#editError').textContent=error[2]?fieldNames[k]+'超过 '+error[2]+' 字，请精简。原文保留在输入框。':k==='price'?'请填 0.01 到 999999.99，最多两位小数。':'还需要填写'+fieldNames[k]+'。';
    const f=$('#field-'+k);f.setAttribute('aria-invalid','true');f.focus();f.scrollIntoView({block:'center'});return;
  }
  if(!changed){dismiss(true);return;}
  if(shop())draft.items.forEach(t=>t.price=Number(t.price));
  const changedOrder=draft.items.map(t=>t.sourceIndex);
  const keepBag={},keepLikes=new Set();
  changedOrder.forEach((old,i)=>{
    if(old!==undefined&&bag[old])keepBag[i]=bag[old];
    if(likes.has(old))keepLikes.add(i);
  });
  const removed=Object.keys(bag).length>Object.keys(keepBag).length||likes.size>keepLikes.size;
  if(removed&&!confirm('移除的条目也会从购物袋或收藏中移除，继续应用？'))return;
  draft.items.forEach(t=>{delete t.sourceIndex;for(const k of ['title','text','tag'])t[k]=t[k].trim();});
  for(const k of Object.keys(data.fields))draft[k]=draft[k].trim();
  const replaced=JSON.stringify(page.items)!==JSON.stringify(draft.items);
  remember();page=draft;dismiss(true);
  if(replaced){hero=0;category=query='';likedOnly=false;bag=keepBag;likes=keepLikes;}
  render();bar();app.scrollTop=0;
  notify('已应用，还没存成文件',true);
}
function imageControls(busy) {
  working=busy;
  $$('.editing-box :is(button,select,input,textarea)').forEach(el=>el.disabled=busy);
}
async function readFile(file) {
  if(!file||working)return;
  if(!['image/png','image/jpeg','image/webp'].includes(file.type)||file.size>16777216){
    $('#imgTip').textContent='请选择不超过 16 MB 的 JPG、PNG 或 WebP。';return;
  }
  imageControls(true);$('#imgTip').textContent='正在本地压缩图片…';
  const src=URL.createObjectURL(file);
  try {
    const img=new Image();img.src=src;await img.decode();
    if(!img.width||!img.height||img.width*img.height>52000000)throw Error('尺寸');
    const c=document.createElement('canvas'),ctx=c.getContext('2d');
    let scale=Math.min(1,1600/Math.max(img.width,img.height)),url='';
    for(let j=0;j<8;j++){
      c.width=Math.max(1,Math.round(img.width*scale));c.height=Math.max(1,Math.round(img.height*scale));
      ctx.fillStyle='#f4f4f2';ctx.fillRect(0,0,c.width,c.height);ctx.drawImage(img,0,0,c.width,c.height);
      url=c.toDataURL('image/webp',.86);
      if(!url.startsWith('data:image/webp;'))url=c.toDataURL('image/jpeg',.85);
      if(url.length<365000)break;
      scale*=.78;
    }
    if(!url.startsWith('data:image/')||url.length>=365000)throw Error('读取');
    currentRow().photo=url;changed=true;
    $('.image-controls img').src=url;
    $('#imgTip').textContent='已嵌入本地照片，约 '+Math.ceil(url.length*.75/1024)+' KB。记得应用并保存网页。';
  } catch {
    $('#imgTip').textContent='这张图片无法读取，请换一张较小的 JPG、PNG 或 WebP。原图还在。';
  } finally {URL.revokeObjectURL(src);imageControls(false);}
}

// 不序列化浏览器当前界面，防止把其他草稿、留言、购物袋、搜索或已删照片带进展示文件。
function bundle(withTools) {
  const siteData={kind,style,page,styles:{[style]:data.styles[style]},labels:{[kind]:titleFor()},art:{}};
  if(withTools) {
    for(const key of ['defaults','choices','styles','labels','art','fields','limits','player'])siteData[key]=data[key];
  } else {
    for(const t of page.items)if(!t.photo)siteData.art[t.image]=data.art[t.image];
    if(kind==='music')siteData.player=data.player;
  }
  const s=JSON.stringify(siteData).replace(/</g,'\\u003c').replace(/>/g,'\\u003e').replace(/&/g,'\\u0026');
  const comments=Array.from(document.head.childNodes).filter(n=>n.nodeType===8&&n.textContent.includes('MIT License')).map(n=>'<!--'+n.textContent+'-->').join('');
  const meta=$$('head meta').filter(n=>['viewport','referrer'].includes(n.name)||n.hasAttribute('charset')||n.hasAttribute('http-equiv')).map(n=>n.outerHTML).join('\n');
  // 重新构造白名单元素，不保留工具条、临时输入和浏览器附加节点。
  return ['<!doctype html>','<html lang="zh-CN"><head>',meta,'<title>'+esc(page.name)+'</title>',comments,
      $('#skin').outerHTML,withTools?$('#tools').outerHTML:'','</head><body>',
      '<noscript>请在允许 JavaScript 的浏览器中打开本地网页。</noscript>',
      '<div id="app"></div><dialog id="modal" aria-labelledby="dialogTitle"></dialog>',
      '<div id="notice" role="status" aria-live="polite" hidden></div>',
      '<script id="data" type="application/json">'+s+'<\/script>',$('#engine').outerHTML,
      withTools?$('#edit').outerHTML:'','</body></html>'].join('\n');
}
function showSave(){
  const sample=page.contact.endsWith('@example.com')?'还有示例联系地址，分享前建议替换或清空。':'请核对文案、联系信息和图片。';
  const others=Array.from(unsaved).filter(k=>k!==kind);
  const tip=others.length?'另有「'+others.map(k=>data.labels[k]).join('、')+'」的修改，请切回分别保存。':'';
  const size=withTools=>{const n=new Blob([bundle(withTools)]).size;return n>1024*1024?(n/1024/1024).toFixed(1)+' MB':Math.ceil(n/1024)+' KB';};
  const option=(mode,title,sub)=>button(mode,icon(mode==='clean'?'screen':'edit',24)+`<div><strong>${title}</strong><span>${sub} 约 ${size(mode==='editable')}</span></div>`+icon('download'),'option');
  show('保存网页',`<p class="hint">只保存当前的「${esc(page.name)}」。${sample}${esc(tip)} ${button('edit','去修改','text-btn direct-edit')}</p>
    <div class="file-choices">${option('editable','可编辑版 · 先留给自己','包含当前修改、编辑器、示例和风格，可重新打开接着改。')}${option('clean','展示版 · 发给别人','只保留当前页面和交互，去掉编辑栏。')}</div>
    <p class="hint file-status" aria-live="polite">先留可编辑版，再分享展示版。两份都包含当前照片。下载后请在浏览器打开，聊天窗口内预览可能受限。</p>`,'design');
}
function saveFile(withTools){
  const html=bundle(withTools);
  const name=fileName(page.name)+(withTools?'-可编辑版':'-展示版')+'.html';
  download(html,name,'text/html;charset=utf-8');
  if(withTools){unsaved.delete(kind);const tag=$('.modified',dock);if(tag)tag.textContent='已请求下载，请核对文件';dock.classList.remove('dirty');}
  $('.file-status').textContent='已请求下载「'+name+'」，请在下载记录中确认。若之后还想修改，请保留可编辑版。';
}
function existsCheck(){
  if(working)return false;
  return !changed||confirm('放弃还没有应用的修改？');
}
document.addEventListener('input',e=>{
  const key=e.target.dataset.field;
  if(!key||!draft||working)return;
  currentRow()[key]=e.target.value;
  countText(e.target);
  if(key==='title')$('#pickEntry').selectedOptions[0].textContent=two(fieldTab+1)+' · '+(e.target.value||'未命名');
  changed=true;
});
document.addEventListener('change',e=>{
  if(e.target.id==='pickEntry'){fieldTab=Number(e.target.value);fillPanel();}
  if(e.target.id==='upload'){const file=e.target.files[0];e.target.value='';readFile(file);}
});
document.addEventListener('click',e=>{
  const b=e.target.closest('[data-act]');
  if(!b||b.disabled||working)return;
  const k=b.dataset.key;
  switch(b.dataset.act){
    case 'kinds':showKinds();break;
    case 'chooseKind':setKind(k);break;
    case 'styles':recommendations();break;
    case 'allStyles':allStyles();break;
    case 'chooseStyle':chooseStyle(k);break;
    case 'edit':editPage();break;
    case 'hide':hiddenTools(true);break;
    case 'restore':hiddenTools(false);break;
    case 'save':showSave();break;
    case 'clean':saveFile(false);break;
    case 'editable':saveFile(true);break;
    case 'itemFields':fieldTab=Math.max(0,fieldTab);fillPanel();break;
    case 'baseFields':fieldTab=-1;fillPanel();break;
    case 'album':{
      const panel=$('#album');
      panel.hidden=!panel.hidden;
      b.setAttribute('aria-expanded',String(!panel.hidden));
      if(!panel.hidden)panel.innerHTML=Object.entries(data.art).map(([key,src],i)=>button('photo',`<img src="${src}" alt="图册第 ${i+1} 张">`,'photo-choice',`data-key="${esc(key)}"`)).join('');
      break;
    }
    case 'photo':
      currentRow().image=k;delete currentRow().photo;changed=true;fillPanel();break;
    case 'append':
      if(draft.items.length>=12)return;
      draft.items.push({title:'',tag:entryName(),text:'',image:Object.keys(data.art)[draft.items.length],...(shop()?{price:1}:{})});
      fieldTab=draft.items.length-1;draftUndo=null;changed=true;fillPanel();$('#field-title').focus();break;
    case 'remove':
      if(draft.items.length===1)break;
      draftUndo=[fieldTab,draft.items.splice(fieldTab,1)[0]];
      fieldTab=Math.min(fieldTab,draft.items.length-1);changed=true;fillPanel();break;
    case 'undoItem':
      if(draftUndo){fieldTab=draftUndo[0];draft.items.splice(fieldTab,0,draftUndo[1]);draftUndo=null;changed=true;fillPanel();}break;
    case 'first':
      draft.items.unshift(draft.items.splice(fieldTab,1)[0]);fieldTab=0;changed=true;fillPanel();break;
    case 'undoEdit':
      if(!undo||!existsCheck())return;
      {const prev=undo;remember();page=prev.page;style=prev.style;dismiss(true);render(true);bar();notify('已撤销，可再次切回');}break;
    case 'resetSite':
      if(!confirm('恢复当前网站的示例图文和推荐风格？已保存的文件不受影响。'))return;
      remember();page=copyOf(data.defaults[kind]);style=data.choices[kind][0];dismiss(true);render(true);bar();notify('已恢复示例，可在改内容里撤销');break;
    case 'apply':applyChanges();break;
    case 'cancelEdit':dismiss();break;
  }
});
window.addEventListener('beforeunload',e=>{
  if(!unsaved.size&&!changed)return;
  e.preventDefault();e.returnValue='';
});
bar();
