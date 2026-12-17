'use strict';
// 所有文案只作为文字处理，图片来自内置相册或浏览器重新编码的本地照片。
const $ = (selector, scope = document) => scope.querySelector(selector);
const $$ = (selector, scope = document) => Array.from(scope.querySelectorAll(selector));
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[c]));
const copyOf = value => JSON.parse(JSON.stringify(value));
const data = JSON.parse($('#data').textContent);
const root = document.documentElement, app = $('#app'), modal = $('#modal');
const editable = !!data.defaults;
let subset=null, origin=null;
let page = data.page, kind = data.kind, style = data.style, hero = 0, category = '', query = '', likedOnly = false;
let likes = new Set(), bag = {}, note = '', enquiry = '', timer, closeCallback;
const shop = () => kind === 'store' || kind === 'cafe';
const titleFor = () => data.labels[kind];
const money = n => '¥' + n.toLocaleString('zh-CN',{minimumFractionDigits:Number.isInteger(n)?0:2,maximumFractionDigits:2});
const two = n => String(n).padStart(2, '0');
const paths = {
  zoom:'M17 17l5 5M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0M7 10.5h7M10.5 7v7',
  arrow:'M4 12h16m-7-7 7 7-7 7', back:'M20 12H4m7 7-7-7 7-7', enter:'M6 18 18 6M7 6h11v11',
  down:'M12 3v18m7-7-7 7-7-7', up:'M12 21V3m7 7-7-7-7 7',
  close:'m6 6 12 12M6 18 18 6', add:'M4 12h16M12 4v16', minus:'M4 12h16',
  search:'M16.5 16.5 21 21M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0',
  bag:'m4 8-1 13h18L20 8ZM8 9V7a4 4 0 1 1 8 0v2',
  play:'M6 3v18l15-9Z', list:'M3 5h18M3 12h18M3 19h18', mail:'M3 5h18v14H3zM3 6l9 7 9-7',
  love:'M20 5Q15 1 12 7 9 1 4 5-1 10 12 21 25 10 20 5Z',
  copy:'M8 8h12v13H8zM4 16H3V3h12v1', download:'M4 16v5h16v-5M12 3v12m-5-5 5 5 5-5',
  edit:'m4 16 13-13 4 4-13 13-5 1zM14 6l4 4', screen:'M3 4h18v13H3zM8 21h8m-4-4v4',
  palette:'M12 3a9 9 0 1 0 0 18c3 0 1-3 2-5s7 2 7-4a9 9 0 0 0-9-9M7 11h.2m3-3h.2m4 0h.2m3 3h.2',
  check:'m4 13 5 5L20 6', menu:'M3 8h18M3 16h18', photo:'M3 4h18v16H3ZM3 16l5-5 4 4 4-6 5 6M9 8h.1',
  undo:'M3 11a9 9 0 1 1 2 7M3 4v7h7', swap:'m16 3 5 5-5 5M3 8h18M8 21l-5-5 5-5m13 5H3',
  eye:'M2 12Q12-3 22 12 12 27 2 12M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0'
};
function icon(k, n=19) {
  return `<svg aria-hidden="true" width="${n}" height="${n}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8"><path d="${paths[k]}"/></svg>`;
}
function stamp() {
  const m = kind==='blog'?'<path d="M1 5c6-.6 11 .4 14 3v21c-4-3-9-4-14-3zm30 0c-6-.6-11 .4-14 3v21c4-3 9-4 14-3z"/>':
    kind==='cafe'?'<path fill-rule="evenodd" d="M2 9h22v2c11-1 10 12-2 12-4 5-15 5-19-2ZM24 14l-1 6q10-4 1-6M0 28h28v2H0zM6 2h3v5H6zm7-2h3v7h-3zm7 3h3v4h-3z"/>':
    kind==='product'?'<circle cx="16" cy="16" r="15"/><circle cx="16" cy="16" r="7" fill="var(--bg)"/><circle cx="16" cy="16" r="3"/>':
    kind === 'company' ? '<path d="M3 29V16a13 13 0 1 1 26 0v13h-6V16a7 7 0 1 0-14 0v13z"/><circle cx="16" cy="24" r="4"/>' :
    kind === 'music' ? [8,17,28,17,24,11].map((h,i)=>`<rect rx="2" x="${1+i*5.25}" y="${16-h/2}" width="3.8" height="${h}"/>`).join('') :
    Array.from({length:shop()?6:10},(_,i)=>`<rect x="${shop()?12:13.5}" y="0" width="${shop()?8:5}" height="18" rx="${shop()?4:1}" transform="rotate(${i*(shop()?60:36)} 16 16)"/>`).join('');
  return `<svg class="mark" aria-hidden="true" viewBox="0 0 32 32" fill="currentColor">${m}</svg>`;
}
function button(action, text, css='', extra='') {
  return `<button type="button" class="${css}" data-act="${action}" ${extra}>${text}</button>`;
}
function circle(action, name, ico, extra='') {
  return button(action,icon(ico), 'round', `aria-label="${esc(name)}" ${extra}`);
}
function notify(message,saveHint=false) {
  const bar = $('#notice');
  (modal.open?modal:document.body).append(bar);
  bar.hidden = false;
  bar.textContent = message;
  if(saveHint){
    const btn=document.createElement('button');btn.type='button';btn.dataset.act='save';btn.textContent='去保存';
    bar.append(btn);
  }
  clearTimeout(timer);
  timer = setTimeout(()=>bar.hidden=true, saveHint?5700:3300);
}
function imageOf(item) { return item.photo || data.art[item.image]; }
function picture(item, more='') {
  return `<img alt="${esc(item.title)}" src="${esc(imageOf(item))}" ${more}>`;
}
// 对背景、正文、辅助字、按钮分别检查实际调色后的对比度。
function rgb(hex) { return hex.replace('#','').match(/../g).map(c=>parseInt(c,16)); }
function mix(a,b,t) {
  return a.map((v,i)=>Math.round(v+(b[i]-v)*t));
}
function color(a) { return '#'+a.map(v=>v.toString(16).padStart(2,'0')).join(''); }
function lum(a) {
  const l=a.map(c=>c/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);
  return l[0]*.2126+l[1]*.7152+l[2]*.0722;
}
function contrast(a,b) { const x=lum(a)+.05,y=lum(b)+.05;return Math.max(x/y,y/x); }
const B=[0,0,0],W=[255,255,255];
function legible(base, planes, target=4.6) {
  const score=a=>Math.min(...planes.map(p=>contrast(a,p)));
  if (score(base)>=target) return base;
  const end=score(B)>score(W)?B:W;
  for(let i=1;i<32;i++) {const c=mix(base,end,i/32); if(score(c)>=target) return c;}
  return end;
}
const groups = {
  air:'glass y2k aurora ocean orbit',
  grid:'minimal swiss bento eink fold',
  book:'news ink minimaljp botanic linen',
  pop:'bauhaus brut memphis pop print',
  soft:'soft jelly clay pastel paper',
  machine:'metal blueprint circuit hud cyber',
  night:'terminal pixel synth neon film',
  craft:'analog cork ticket wood deco'
};
function applyStyle() {
  const [label,bg0,surface0,text0,accent0]=data.styles[style];
  const family=Object.keys(groups).find(k=>groups[k].split(' ').includes(style));
  const surface=rgb(surface0), text=rgb(text0), dark=lum(surface)<.27;
  const bg=style==='glass'?rgb('eff4ff'):mix(rgb(bg0),surface, family==='pop'?.17:(['analog','cork','ticket'].includes(style)?.87:.55));
  const paper=mix(bg,surface,.74);
  const panels=[bg,surface,paper];
  const fg=legible(text,panels,6), accent=legible(rgb(accent0),panels);
  const vals={bg,surface,paper,fg,accent,raw:rgb(accent0),muted:legible(mix(bg,fg,dark?.83:.74),panels,5.25),
     'on-accent':legible(lum(accent)>.18?B:W,[accent],4.5),'on-ink':legible(bg,[fg]),line:mix(bg,fg,.22),wash:mix(bg,fg,.06)};
  root.dataset.family=family; root.dataset.style=style; root.dataset.kind=kind;
  root.dataset.dark=dark?'yes':'no';root.dataset.shop=shop()?'yes':'no';
  root.style.colorScheme=dark?'dark':'light';
  for(const [key,v] of Object.entries(vals)) root.style.setProperty('--'+key,color(v));
  return vals;
}
function show(title, html, css='', afterClose=null) {
  $('#notice').hidden=true;
  if (modal.open) {modal.scrollTop=0; cleanup();}
  else if(!origin&&document.activeElement?.matches('button,a,input'))origin=document.activeElement;
  modal.className=css;
  modal.innerHTML=`<div class="modal-head"><h2 id="dialogTitle">${esc(title)}</h2>${circle('close','关闭','close','autofocus')}</div><div class="modal-body">${html}</div>`;
  closeCallback=afterClose;
  if (!modal.open) modal.showModal();
  else $('.modal-head button',modal).focus({preventScroll:true});
  modal.scrollTop=0;
}
function cleanup() {
  if($('#notice',modal)){ const bar=$('#notice');bar.hidden=true;document.body.append(bar); }
  const cb=closeCallback; closeCallback=null;
  if(cb) cb();
  modal.replaceChildren();
}
function dismiss(force=false) { if(modal.open){ if(!force&&editable&&modal.classList.contains("editing-box")&&!existsCheck())return; modal.close(); cleanup();restoreFocus(); } }
function restoreFocus(){
  const last=origin;origin=null;
  if(!last)return;
  if(last.isConnected)last.focus({preventScroll:true});
  else if(last.dataset.act){
    const item=last.dataset.i;
    const dest=$$('button[data-act]').find(t=>t.dataset.act===last.dataset.act&&t.dataset.i===item&&!t.matches('[aria-hidden=true]'));
    (dest||$('[data-act=only]')||$('.primary'))?.focus({preventScroll:true});
  }
}
modal.addEventListener('cancel', e=>{ e.preventDefault();dismiss(); });
modal.addEventListener('click', e=>{
  if(e.target!==modal)return;
  const bounds=modal.getBoundingClientRect();
  if(e.clientX<bounds.left||e.clientX>bounds.right||e.clientY<bounds.top||e.clientY>bounds.bottom) dismiss();
});
function nav() {
  const where=kind==='portfolio'?'作品':kind==='company'?'业务':kind==='product'?'细节':kind==='blog'?'文章':kind==='music'?'曲目':kind==='cafe'?'菜单':'选物';
  const about=kind==='portfolio'?'关于我':kind==='company'?'合作流程':kind==='blog'?'关于作者':kind==='product'?'设计笔记':'关于';
  const nav=`<a href="#top">首页</a><a href="#collection">${where}</a><a href="#about">${about}</a>`;
  const contact=shop()?button('bag',icon('bag')+'<span>购物袋</span><b class="count">0</b>','pill top-action'):
    kind==='blog'?button('likes',icon('love')+'收藏夹','pill top-action'):
    kind==='music'?button('play',icon('play')+'收听','pill top-action'):
    !page.contact?'<a class="pill top-action" href="#collection">'+where+icon('down',16)+'</a>':button('contact',(kind==='portfolio'?'联系我':kind==='company'?'聊聊项目':'联系咨询')+icon('enter',16),'pill top-action');
  return `<header id="top" class="limit"><a href="#top" class="brand">${stamp()}<span>${esc(page.name)}</span></a>
    <nav class="links" aria-label="主导航">${nav}</nav><div class="nav-actions">${contact}${button('menu',icon('menu',23),'small-menu round','aria-label="展开菜单" aria-expanded="false" aria-controls="short"')}</div>
    <nav id="short" aria-label="窄屏导航" hidden>${nav}</nav></header>`;
}
function mainButton() {
  const label={portfolio:'看我的作品',company:'了解业务',product:'看看细节',store:'逛逛小店',cafe:'看菜单',blog:'读这篇文章',music:'打开播放器'}[kind];
  if(kind==='music')return '<a class="pill primary" href="#collection">选择曲目'+icon('down')+'</a>';
  if(kind==='blog')return button('detail',label+icon('arrow'),'pill primary','data-i="0"');
  return `<a href="#collection" class="pill primary">${label}${icon('down')}</a>`;
}
function media() {
  const row=page.items[hero],n=page.items.length;
  if(kind==='music')return '<iframe id="listen" title="落日邮局音乐播放器" sandbox="allow-scripts"></iframe>';
  const label=`<span class="series">${two(hero+1)} / ${two(n)}</span><strong>${esc(row.title)}</strong>`;
  const pic=`<div class="art"><button class="open-art" data-act="detail" data-i="${hero}" aria-label="查看${esc(row.title)}">${picture(row,'fetchpriority="high"')}<span class="enlarge">${icon('zoom',21)}</span></button></div>`;
  if(shop()){
    return pic+`<div class="offer"><button type="button" data-act="detail" data-i="0" class="offer-name"><span>${kind==='cafe'?'今日推荐':'本期精选'} · ${esc(row.tag)}</span><strong>${esc(row.title)}</strong></button><b>${money(row.price)}</b>${addButton(0)}</div>`;
  }
  if(kind==='blog')return pic+`<figcaption class="issue"><span>${esc(row.tag)}</span><span>${Array.from(row.text).length} 字</span>${heart(0)}</figcaption>`;
  if(kind==='product'&&n>1){
    return pic+`<figcaption class="variants" aria-label="选择产品视图">${page.items.map((it,i)=>button('variant',picture(it)+'<span>'+esc(it.title)+'</span>','view-opt',`data-i="${i}" aria-pressed="${hero===i}"`)).join('')}</figcaption>`;
  }
  return pic+`<div class="fig-foot"><div class="fig-label" aria-live="polite">${label}</div>${n<=1?'':`<div class="pager">${circle('prev','上一张','back')}${circle('next','下一张','arrow')}</div>`}</div>`;
}
function move(delta) {
  if(!['portfolio','product','company'].includes(kind))return;
  hero=(hero+delta+page.items.length)%page.items.length;
  const box=$('.featured'), focus=document.activeElement?.dataset?.act;
  box.innerHTML=media();
  if(focus==='prev'||focus==='next') $(`[data-act="${focus}"]`,box)?.focus({preventScroll:true});
  if(focus==='variant')$(`[data-act="variant"][data-i="${hero}"]`,box)?.focus({preventScroll:true});
}
function lead() {
  const longest=Math.max(...page.headline.split('\n').map(x=>[...x].length));
  const tag=page.caption?`<div class="kicker"><i></i>${esc(page.caption)}</div>`:'';
  const scale=longest<=5?'xl':longest<=8?'lg':longest<=16?'md':'sm';
  return `<section class="lead limit"><div class="copy" style="--line-size:${Math.max(3,Math.min(longest,8))}">${tag}<h1 class="${scale}">${esc(page.headline)}</h1><p class="intro">${esc(page.intro)}</p><div class="calls">${mainButton()}${kind==='company'&&page.contact?button('contact','预约咨询'+icon('enter'),'text-btn'):kind==='music'?'<a href="#about" class="text-btn">收听说明</a>':kind==='blog'?'<a href="#collection" class="text-btn">全部文章</a>':''}</div></div>
    <figure class="featured">${media()}</figure></section>`;
}
function addButton(i) {
  return button('add',icon('add',17)+'加入购物袋','pill small',`data-i="${i}" aria-label="加入购物袋，${esc(page.items[i].title)}"`);
}
function heart(i) {
  return button('like',icon('love')+(likes.has(i)?'已收藏':'收藏'),'heart pill small',`data-i="${i}" aria-pressed="${likes.has(i)}"`);
}
function toolsForList() {
  const tags=Array.from(new Set(page.items.map(t=>t.tag)));
  let allName='全部';
  if(tags.includes(allName))allName='所有分类';
  for(let j=1;tags.includes(allName);j++)allName='所有分类 · '+j;
  const filter=tags.length<2||['product','company','music'].includes(kind)?'':
    `<div class="filters" aria-label="筛选分类">${['',...tags].map(t=>button('filter',esc(t||allName),'chip',`data-tag="${esc(t)}" aria-pressed="${category===t}"`)).join('')}</div>`;
  const placeholder=shop()?(kind==='cafe'?'搜索菜单':'搜索商品'):'搜索标题和正文';
  const only=kind==='blog'?button('only',icon('love')+'只看收藏','chip',`aria-pressed="${likedOnly}"`):'';
  const search=kind==='blog'||shop()?`<div class="search"><label>${icon('search')}<input type="search" id="find" placeholder="${placeholder}" aria-label="${placeholder}" value="${esc(query)}" maxlength="120"></label>${only}</div>`:'';
  return `<div class="selection">${filter}${search}</div>`;
}
function cards() {
  let html='';
  page.items.forEach((item,i)=>{
    if(category&&category!==item.tag)return;
    if((kind==='blog'||shop())&&((likedOnly&&!likes.has(i))||![item.title,item.text,item.tag].join(' ').toLowerCase().includes(query.toLowerCase().trim())))return;
    const detail=`data-from="list" data-act="detail" data-i="${i}"`;
    const extra=shop()?`<div class="row price"><b>${money(item.price)}</b>${addButton(i)}</div>`:
        kind==='blog'?heart(i):kind==='music'&&i<3?button('play',icon('play')+'打开第 '+(i+1)+' 首','pill small',`data-i="${i}"`):'';
    const summary=['company','blog','product','music'].includes(kind)?`<p>${esc(item.text.split('\n')[0])}</p>`:'';
    html+=`<article><button type="button" class="thumb" ${detail} tabindex="-1" aria-hidden="true">${picture(item,'loading="lazy"')}</button>
      <div class="metadata"><div class="tag">${esc(item.tag)}<i></i> ${two(i+1)}</div>
      <h3><button type="button" ${detail}>${esc(item.title)}${icon('enter',20)}</button></h3>${summary}${extra}</div></article>`;
  });
  $('#cards').innerHTML=html||`<div class="empty"><h3>${likedOnly&&!likes.size?'收藏夹还是空的':'没找到匹配的内容'}</h3><p>可以换个关键词，或回到全部内容。</p>${button('resetFilter','显示全部','pill primary')}</div>`;
}

function more() {
  const contact=shop()?'查看购物袋':kind==='blog'?'给作者写信':kind==='company'?'生成咨询单':kind==='music'?'打开播放器':kind==='product'?'咨询产品':'与我联系';
  const title={company:'怎么开始合作',portfolio:'关于我',product:'设计笔记',store:'关于小店',blog:'关于作者',music:'收听说明',cafe:'点单说明'}[kind];
  const action=shop()?'bag':kind==='music'?'play':'contact';
  const steps=kind==='company'?`<ol class="steps">${['说明需求','讨论方案','确认交付'].map((v,i)=>`<li><span>${two(i+1)}</span>${v}</li>`).join('')}</ol>`:'';
  const info=kind==='product'&&page.items.length>1?`<div class="answers"><details><summary>怎样查看不同角度？</summary><p>点主图下方的缩略图可切换画面，点图片能打开详情。</p></details></div>`:'';
  return `<section class="extra limit" id="about"><div><div class="section-no">02 / ABOUT</div><h2>${title}</h2>${steps}</div><div class="prose"><p>${esc(page.about||page.intro)}</p>${info}${action==='contact'&&!page.contact?'':button(action,contact+icon('enter'),'pill primary')}</div></section>
    <footer class="limit"><a class="brand" href="#top">${stamp()}<span>${esc(page.name)}</span></a>${page.contact?button('contact',icon('mail',16)+esc(page.contact),'text-btn contact-link'):''}<a href="#top" class="round" aria-label="回到顶部">${icon('up')}</a></footer>`;
}
function render(reset=false) {
  clearTimeout(timer);$('#notice').hidden=true;
  applyStyle(); document.title=page.name;
  if(reset){hero=0;category='';query='';likedOnly=false;likes.clear();bag={};note='';enquiry='';}
  if(hero>=page.items.length)hero=0;
  app.innerHTML=nav()+`<main>${lead()}<section class="collection limit" id="collection">
      <div class="section-head"><div><div class="section-no">01 / ${({music:'TRACKS',portfolio:'PROJECTS',company:'SERVICES',blog:'JOURNAL',product:'DETAILS',cafe:'MENU',store:'OBJECTS'})[kind]}</div><h2>${esc(page.section)}</h2></div>${toolsForList()}</div>
      <div class="cards" id="cards"></div></section>${more()}</main>`;
  cards(); updateBag();mountPlayer();
  if(reset) {app.scrollTop=0;window.scrollTo(0,0);}
}
function visibleItems(){
  return $$('#cards article h3 button').map(x=>Number(x.dataset.i));
}
function readItem(i,focus) {
  const ids=subset||page.items.map((t,id)=>id);
  const at=ids.indexOf(i), item=page.items[i],n=ids.length;
  const extra=shop()?`<div class="row price"><strong>${money(item.price)}</strong>${addButton(i)}${button('bag','查看购物袋','pill small')}</div>`:
    kind==='blog'?heart(i):kind==='music'?button('play',icon('play')+'去听音乐','pill primary',`data-i="${i%3}"`):
    !page.contact?'':button('contact',(kind==='company'?'咨询这项业务':kind==='portfolio'?'聊聊这件作品':'咨询这一款')+icon('enter'),'pill primary',`data-i="${i}"`);
  show(item.title,`<div class="reader"><div class="photo">${picture(item)}</div>
      <div class="row"><span class="tag">${esc(item.tag)} · ${two(at+1)} / ${two(n)}</span>${n<2?'':`<div class="pager">${circle('before','上一项','back',`data-i="${ids[(at+n-1)%n]}"`)}${circle('after','下一项','arrow',`data-i="${ids[(at+1)%n]}"`)}</div>`}</div>
      <div class="prose"><p>${esc(item.text)}</p>${extra}</div></div>`,'detail');
  if(focus)$(`[data-act="${focus}"]`,modal)?.focus({preventScroll:true});
}
function mountPlayer() {
  const frame=$('#listen');if(!frame)return;
  frame.title=page.name+' · 音乐播放器';
  // 只给音乐站内嵌副本增加选曲与封面的同步。文字通过结构化消息交给播放器。
  const size='@media(max-width:660px){header{padding:10px 5%}footer{padding:7px 5% 10px}main{min-height:0;padding:0 0 6px}.glass{padding:16px}.info{gap:9px}.art{top:16px;left:16px;width:54px;height:54px}.track{height:55px;padding-left:65px}.track p{font-size:12px}.track h2{font-size:21px}.controls .disc{width:49px;height:49px}.pill{padding:10px 11px}#like{width:42px;height:42px}}@media(max-width:315px){h1 svg{display:none}.glass{width:94vw;padding:12px}.art{left:12px;top:13px;width:48px;height:48px}.track{padding-left:55px}h2{font-size:19px}}@media(min-width:661px){main{min-height:0;padding-bottom:6px}footer{padding:8px 4% 12px}}';
  const bridge=`
    let stationArt=[];
    function refreshArt(){
      const art=$('cover'),url=stationArt[index];
      art.style.opacity=url?'0':'';
      art.parentElement.style.backgroundImage=url?'url("'+url+'")':'';
      art.parentElement.style.backgroundSize='cover';
      art.parentElement.style.backgroundPosition='center';
    }
    window.addEventListener('message',event=>{
      if(event.source!==window.parent)return;
      const d=event.data;
      if(d.station){
        document.title=d.station;
        document.querySelector('header h1 span').textContent=d.station;
        stationArt=d.art;
        d.titles.forEach((name,i)=>songs[i].title=name);
        $('name').textContent=songs[index].title;
        $('name').title=songs[index].title;
        refreshArt();buttons();updateLiked();
      }
      if(Number.isInteger(d.pick)&&d.pick>=0&&d.pick<3){
        if($('queue').open)$('queue').close();
        change(d.pick);$('play').focus({preventScroll:true});
      }
    });`;
  frame.onload=()=>{
    if(!frame.isConnected||kind!=='music')return;
    frame.contentWindow.postMessage({station:page.name,titles:page.items.map(x=>x.title),
      art:page.items.map((x,i)=>x.photo||(['sea','dawn','night'][i]===x.image?'':data.art[x.image]))},'*');
  };
  frame.srcdoc=data.player.replace('</style>',size+'</style>').replace('songs.forEach((s,i)=>s.buf=compose(i));',()=>bridge+'songs.forEach((s,i)=>s.buf=compose(i));').replace('scene();buttons();','scene();buttons();refreshArt();');
}
function openPlayer(index) {
  dismiss();
  const frame=$('#listen');if(!frame)return;
  frame.scrollIntoView({block:'center'});frame.focus({preventScroll:true});
  if(Number.isInteger(index)&&index>=0&&index<3)frame.contentWindow.postMessage({pick:index},'*');
}
function updateBag() {
  if(!shop()) return;
  const total=Object.values(bag).reduce((a,b)=>a+b,0);
  $('.count').textContent=total;
  $('.top-action').setAttribute('aria-label','购物袋，共 '+total+' 件');
}
function receipt() {
  let n=0,sum=0;
  const lines=Object.entries(bag).map(([id,q])=>{
    const t=page.items[id];n+=q;sum+=q*Math.round(t.price*100);
    return `${t.title} × ${q}   ${money(q*t.price)}`;
  });
  sum/=100;
  return {n,sum,text:[page.name,...lines,`共 ${n} 件，合计 ${money(sum)}`, note.trim()?'备注　'+note.trim():''].filter(Boolean).join('\n')};
}
function openBag(index,act) {
  const total=receipt();
  const rows=Object.entries(bag).map(([id,q])=>{
    const t=page.items[id],attr=`data-i="${id}"`;
    return `<div class="order-row">${picture(t)}<div><strong>${esc(t.title)}</strong><p>${money(t.price*q)}</p></div>
     <div class="pager">${circle('less',q===1?'移除'+t.title:'减少'+t.title,'minus',attr)}<span>${q}</span>${circle('more','增加'+t.title,'add',attr+(q>=99?' disabled':''))}</div></div>`;
  }).join('');
  const title=kind==='cafe'?'点单清单':'购物袋';
  show(title,rows?rows+`<div class="row total"><span>共 ${total.n} 件</span><b>${money(total.sum)}</b></div>
     <label class="stack">备注<input id="note" maxlength="140" value="${esc(note)}" placeholder="可选"></label>
     <p class="hint">仅整理本地清单，不会下单或扣款。复制后请自行发给店主确认。关闭网页后清单会清空。</p>
     <div class="buttons">${button('receipt','生成清单'+icon('arrow'),'pill primary')}${button('close','继续挑选','pill')}</div>`:
     `<div class="empty">${icon('bag',40)}<h3>还没选东西</h3>${button('shop','去挑一挑','pill primary')}</div>`,'basket');
  if(act)$(`[data-act="${act}"][data-i="${index}"]`,modal)?.focus({preventScroll:true});
}
function showText(title,text,back) {
  const contact=page.contact&&!page.contact.endsWith('@example.com')?`<p class="hint">联系信息　${esc(page.contact)}</p>`:'';
  show(title,`<p class="hint">内容保留在这台设备，尚未发送。可直接修改以下文字。</p><textarea id="result" rows="7" aria-label="可复制内容">${esc(text)}</textarea>${contact}
    <div class="buttons">${button('copy',icon('copy')+'复制文字','pill primary')}${button('txt',icon('download')+'保存文字','pill')}${button(back,'返回','text-btn')}</div>`);
}
function ask(i) {
  const contact=page.contact;
  const placeholder=contact.endsWith('@example.com');
  const address=contact?`<div class="address"><span>${placeholder?'示例联系地址':'联系方式'}</span><strong>${esc(contact)}</strong>${!placeholder?circle('address','复制联系方式','copy'):''}</div>`:'';
  const label=kind==='company'?'项目咨询':kind==='blog'?'给作者写信':'整理一条留言';
  if(i!==undefined)enquiry='想了解「'+page.items[i].title+'」。';
  show(label,`${address}<label class="stack">留言内容<textarea maxlength="1200" id="message" rows="5" placeholder="${kind==='company'?'想做什么、地点、预算范围和期望时间':'写下你想说的话…'}">${esc(enquiry)}</textarea></label>
    <p class="hint">此页只生成可复制的文字。${placeholder?'请先换成真实的联系信息。':'请自行发送给对方。'}</p>
    ${button('compose','生成文字'+icon('arrow'),'pill primary')}<p class="hint" id="required" role="status"></p>`);
}
function fileName(s) {
  return (s.replace(/[\x00-\x1f\\/:*?"<>|]/g,'-').trim().replace(/^\.+|\.+$/g,'')||'我的网页').slice(0,64);
}
function download(text,filename,type) {
  const url=URL.createObjectURL(new Blob([text],{type}));
  const a=document.createElement('a');
  a.href=url;a.download=filename;a.hidden=true;
  (modal.open?modal:document.body).append(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),60000);
}
async function clipboard(s,el) {
  try {await navigator.clipboard.writeText(s);notify('已复制到剪贴板');}
  catch {
    if(!el) { el=document.createElement('textarea');el.value=s;el.setAttribute('aria-label','联系方式');$('.modal-body').append(el); }
    el.focus();el.select();
    let ok=false;try {ok=document.execCommand('copy');} catch {}
    notify(ok?'已复制到剪贴板':'已选中文字，请长按或按复制快捷键');
  }
}
function updateFilters() {
  $$('.filters button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.tag===category));
  if($('#find')){$('#find').value=query;$('[data-act=only]')?.setAttribute('aria-pressed',likedOnly);}
  cards();
}
function goCards(){dismiss();$('#collection').scrollIntoView();}
function setMenu(open) {
  $('#short').hidden=!open;
  const b=$('[data-act=menu]');b.setAttribute('aria-expanded',open);
  b.setAttribute('aria-label',open?'收起菜单':'展开菜单');b.innerHTML=icon(open?'close':'menu',23);
}

document.addEventListener('click', e=>{
  const b=e.target.closest('[data-act]'),a=b?.dataset.act;
  if(a!=='menu'&&!$('#short').hidden)setMenu(false);
  if(!b||b.disabled) return;
  if(!modal.open)origin=b;
  const i=b.hasAttribute('data-i')?Number(b.dataset.i):undefined;
  switch(a) {
    case 'menu': setMenu($('#short').hidden);break;
    case 'close': dismiss();break;
    case 'prev':move(-1);break;
    case 'next':move(1);break;
    case 'after': case 'before': readItem(i,a);break;
    case 'detail':subset=b.dataset.from==='list'?visibleItems():null;readItem(i);break;
    case 'variant':move(i-hero);break;
    case 'play':openPlayer(i);break;
    case 'contact':ask(i);break;
    case 'address':clipboard(page.contact);break;
    case 'filter':category=b.dataset.tag;updateFilters();break;
    case 'likes':likedOnly=true;category='';query='';updateFilters();goCards();break;
    case 'only':likedOnly=!likedOnly;updateFilters();break;
    case 'resetFilter':category='';query='';likedOnly=false;updateFilters();break;
    case 'like':
      if(likes.has(i))likes.delete(i);else likes.add(i);
      notify(likes.has(i)?'已加入本次阅读的收藏夹，关闭网页后清空':'已取消收藏');
      const focused=!modal.open&&!!b.closest('#cards');
      if(likedOnly&&!likes.has(i)){cards();if(subset)subset=visibleItems();}
      $$('.heart').filter(el=>Number(el.dataset.i)===i).forEach(el=>{
        el.setAttribute('aria-pressed',likes.has(i));el.innerHTML=icon('love')+(likes.has(i)?'已收藏':'收藏');
      });
      if(focused&&!b.isConnected)$('[data-act=only]')?.focus({preventScroll:true});
      if(modal.open&&subset&&!subset.includes(i))dismiss();
      break;
    case 'less':case 'more':case 'add':
      if(a!=='less'&&bag[i]>=99){notify('同一款最多选择 99 件');break;}
      bag[i]=(bag[i]||0)+(a==='less'?-1:1);
      if(!bag[i])delete bag[i];
      updateBag();
      if(a==='add')notify('已加入购物袋，共 '+receipt().n+' 件');
      else openBag(i,a);
      break;
    case 'bag': openBag();break;
    case 'shop':goCards();break;
    case 'receipt': showText('确认清单',receipt().text,'bag');break;
    case 'compose':
      enquiry=$('#message').value.trim();
      if(!enquiry){$('#required').textContent='先写下你想说的话。';$('#message').focus();break;}
      showText('整理好的留言',page.name+'，你好！\n'+enquiry,'contact');break;
    case 'copy':clipboard($('#result').value,$('#result'));break;
    case 'txt': download($('#result').value,fileName(page.name)+'-文字.txt','text/plain;charset=utf-8');break;
  }
});
document.addEventListener('input',e=>{
  if(e.target.id==='find'){query=e.target.value;cards();}
  if(e.target.id==='note')note=e.target.value;
  if(e.target.id==='message')enquiry=e.target.value;
});
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&!$('#short').hidden)setMenu(false);
  if(modal.open&&!e.target.matches('input,textarea,select')&&modal.classList.contains('detail')){
    if(e.key==='ArrowLeft')$('[data-act=before]',modal)?.click();
    if(e.key==='ArrowRight')$('[data-act=after]',modal)?.click();
  }
});
let startX=0,startY=0,swiping=false;
app.addEventListener('touchstart',e=>{
  swiping=!!e.target.closest('.open-art')&&e.touches.length===1;
  startX=e.touches[0].clientX;startY=e.touches[0].clientY;
},{passive:true});
app.addEventListener('touchend',e=>{
  if(!swiping||page.items.length<2)return;
  swiping=false;
  const dx=e.changedTouches[0].clientX-startX, dy=e.changedTouches[0].clientY-startY;
  if(Math.abs(dx)>52&&Math.abs(dx)>Math.abs(dy)*1.6)move(dx<0?1:-1);
},{passive:true});
render();
