// 统一逻辑画幅，随机序列按题材固定。运动来自显式时间。
const W=1600,H=900,PI=Math.PI,TAU=PI*2,{sin,cos,abs,pow,sqrt,exp,floor,min,max}=Math
let g,seed
const R=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296),mod=(x,n)=>((x%n)+n)%n,mix=(a,b,u)=>a+(b-a)*u
function rect(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function line(x,y,a,b,c,w=1){g.beginPath();g.moveTo(x,y);g.lineTo(a,b);stroke(c,w)}
function stroke(c,w=1){g.strokeStyle=c;g.lineWidth=w;g.stroke()}
function fill(c){g.fillStyle=c;g.fill()}
function oval(x,y,a,b,c,r=0){g.beginPath();g.ellipse(x,y,max(.01,a),max(.01,b),r,0,TAU);fill(c)}
function dot(x,y,a,c){oval(x,y,a,a,c)}
function ring(x,y,a,c,w=1,s=0,e=TAU){g.beginPath();g.arc(x,y,a,s,e);stroke(c,w)}
function stops(a,C){C.forEach((k,i)=>a.addColorStop(i/(C.length-1),k));return a}
function grad(x,y,a,b,...C){return stops(g.createLinearGradient(x,y,a,b),C)}
function glow(x,y,r,c){rect(x-r,y-r,2*r,2*r,stops(g.createRadialGradient(x,y,0,x,y,r),[c,c.slice(0,7)+'00']))}
function bg(...C){rect(0,0,W,H,grad(0,0,0,H,...C))}
function local(x,y,r,fn){g.save();g.translate(x,y);g.rotate(r);fn();g.restore()}
function poly(C,...points){g.beginPath();for(let i=0;i<points.length;i+=2)g.lineTo(points[i],points[i+1]);g.closePath();fill(C)}
function tree(x,y,r,c){for(let j=0;j<4;j++){let h=y-r+j*r*.2,a=r*(.13+j*.04);poly(c,x,h,x+a,h+r*.45,x,h+r*.38,x-a,h+r*.45)}}
function row(y,h,c,f){g.beginPath();g.moveTo(-5,H+5);for(let x=-5;x<=W+5;x+=5)g.lineTo(x,y+f(x)*h);g.lineTo(W+5,H+5);fill(c)}
function stars(t,n=350){for(let i=0;i<n;i++){let x=R()*W,y=R()*H;g.globalAlpha=.45+.36*sin(t*1.4+i);dot(x,y,.3+R()**6*2,'#fffcf1');if(i%37===0)glow(x,y,14,'#c5dcff88')}g.globalAlpha=1}
function birds(t,x,y,c){for(let i=0;i<8;i++){let a=8+R()*15;local(x+i*55+20*t%1960-290,y+R()*90-45,.1,()=>{for(let k of [-1,1]){g.beginPath();g.moveTo(0,2);g.quadraticCurveTo(a*k/2,-a*.4,k*a,a*.46*sin(4*t+i));stroke(c,2.4)}})}}
function sea(t,y,x,a,b,c){
 rect(0,y,W,H-y,grad(0,y,0,H,a,b))
 for(let i=0;i<1200;i++){let u=R(),xx=R()*W+21*sin(.9*t+R()*33),yy=y+u*(H-y),s=R(),l=4+u*90*s
 g.globalAlpha=.05+.32*(.5+.5*sin(t*2+i))**2
 rect(xx-l/2,yy,l,.7+u*4,abs(xx-x)<(56+u*132)*s?c:i%3?'#ffffff77':'#00061d66')}
 g.globalAlpha=1
}
function paint(ctx,k,t){
 g=ctx;seed=5401+Object.keys(cfg.scenes).indexOf(k)*179;g.save();g.lineCap='round';g.lineJoin='round';bg('#060d23','#152646')
 if(k==='aurora'){
 bg('#041028','#0b3951','#428da0');stars(t,520)
 g.globalCompositeOperation='screen'
 for(let j=0;j<3;j++)for(let i=-60;i<580;i++){
 let x=i*3,y=220+73*j+93*sin(x*.005+t*.37+j*.8)+43*cos(x*.008-t*.27)+9*sin(x*.021-t*.79+j),h=197+142*(.5+.5*cos(x*.012+t))+R()*52
 let a=j===2?'#9778ff':'#24f9bf';g.globalAlpha=.26+.43*sin(i*.012+j+t*.42)**2
 line(x,y,x-65,y-h,grad(x,y,x-65,y-h,a+'00',a+'ad',a+'30',a+'00'),4.6)}
 g.globalCompositeOperation='source-over';g.globalAlpha=1
 for(let j=0;j<3;j++){const c=['#104056','#09273c','#050f21'][j]
 for(let i=0;i<205;i++){let x=R()*W;tree(x,763+j*88+57*cos(.005*x+j),55+R()**4*(90+j*96),c)}
 row(754+j*86,52,c,x=>cos(.005*x+j))}
 }else if(k==='tide'||k==='sail'){
 let sun=k==='tide';bg(...(sun?['#673664','#ed8479','#ffd598','#ffc873']:['#458bd0','#a9ddef','#f9faf1']))
 let x=sun?825:1050;glow(x,405,530,'#fff6babb');dot(x,400,sun?202:85,'#fff4c4')
 if(!sun)for(let i=0;i<38;i++){let u=mod(R()*1950+t*9,1950)-150,y=130+R()*254;oval(u,y,65+R()*175,11+R()*26,'#fff7da46')}
 sea(t,505,x,sun?'#ffba87':'#55b8c4',sun?'#742d56':'#07447b','#fffdb9')
 for(let i=0;i<174;i++){let y=506+R()*361;rect(x+(R()-.5)*(90+y*.26)+12*sin(t+i),y,11+R()*79,1+R()*4,'#fff8c085')}
 if(!sun)local(590+145*sin(.1*t),623+6*sin(1.4*t),.048*sin(1.2*t),()=>{
 poly('#f8f6e8',-3,-323,-3,-18,-143,-18);poly('#fff2be',6,-275,6,-18,120,-18);poly('#123f59',-160,-7,162,-7,122,20,-81,20);line(0,0,0,-330,'#2f4f68',4);poly('#ff793b',0,-330,-55,-313,0,-303)})
 birds(t,375,230,'#293846c0')
 }else if(k==='ink'||k==='dunes'||k==='canyon'){
 let ink=k==='ink',sand=k==='dunes'
 let colors=ink?['#dde8e0','#95ada8','#739194','#435d67','#213843']:sand?['#ffcf8a','#ef9957','#b95039','#81352f','#412431']:['#c4ece8','#74aab8','#427092','#234169','#101833']
 bg(ink?'#e3eae5':sand?'#692d59':'#193556',colors[0],colors[1])
 if(k==='canyon'){
 glow(815,329,459,'#ebfcfc');for(let j=0;j<16;j++)oval(800+270*cos(t*.18+j),240+R()*210,432+103*R(),R()*24,'#faffff34')
 }else{
 let x=sand?530:1050;glow(x,265,270,ink?'#fffaf0bb':'#ffca7888');dot(x,265,ink?81:131,ink?'#cb4337':'#ffedb1')
 if(sand)dot(x-41,230,125,'#bc7358')}
 for(let i=0;i<5;i++){
 let f=a=>{let s=a*.004+i*4+.17*sin(t*.25+i);return ink?sin(s)+.4*sin(s*3.8)+.16*cos(s*9)+.076*sin(s*24):sand?sin(s)+.36*sin(s*1.75+i):.14*sin(s*8)+.1*sin(s*15)-abs(a-800)/390+.35*Math.sign(cos(s))}
 row(443+i*101,84,grad(0,387+i*102,0,634+i*102,colors[i],ink?'#f5f4ee':colors[min(i+1,4)]),f)
 if(!ink)for(let j=0;j<11;j++){g.beginPath();for(let a=-5;a<1610;a+=4)g.lineTo(a,443+i*101+84*f(a)+j*(4+1.25*cos(a*.009+i)));stroke(!sand?'#c6f8ff28':j?'#ffdc9d30':'#ffd698ac',j?1:2)}
 }
 if(ink)birds(t,632,285,'#273332')
 }else if(k==='bamboo'){
 bg('#0d3444','#38705b','#082c32');glow(984,355,517,'#b6e48788');dot(984,355,200,'#fffadc')
 for(let j=0;j<14;j++)local(j%2?R()*360:1540-R()*300,940,.37*(j%2?1:-1)+.17*cos(j)+.026*sin(.9*t+j),()=>{
 let c=j<6?'#295a4a':'#05252a'
 for(let y=0;y>-1400;y-=146){line(0,y,0,y-142,c,18);line(-10,y,10,y,c,6);let d=(R()-.5)*400;line(0,y,d,y-119,c,3)
 for(let m=0;m<5;m++)oval(d+(R()-.5)*85,y-127,62,6,c,m*.55+.15*sin(2*t+j))}})
 }else if(k==='lotus'){
 bg('#225e57','#103f44','#042332')
 for(let i=0;i<7;i++){
 let a=i*.914+t*.28+.066*sin(i+t*1.12),x=800+425*cos(a),y=438+245*sin(a)
 local(x,y,Math.atan2(245*cos(a),-425*sin(a)),()=>{
 let col=i%2?'#f67646':'#ffbf65',d=22*sin(t*6+i)
 oval(0,12,67,22,'#001c2680');glow(0,0,108,'#ffff9714')
 for(let n of [-1,1]){
 g.beginPath();g.moveTo(21,n*16);g.quadraticCurveTo(22,n*49,-17,n*39);g.lineTo(-4,n*18);fill('#ffe5accc')
 g.beginPath();g.moveTo(-39,5);g.quadraticCurveTo(-70,-3,-96,d+n*25);g.quadraticCurveTo(-93,d,-48,-4);fill('#ffaf6fdd')}
 g.beginPath();g.moveTo(-65,d*.27);g.bezierCurveTo(-9,-32,54,-37,60,0);g.bezierCurveTo(54,37,-9,32,-65,d*.27);fill(grad(0,-22,0,22,'#fbd997','#fff6d7','#f6c87c'))
 for(let [k,h,r] of [[-26,-2,11],[-8,6,12],[3,-7,9],[31,-4,13]])dot(k,h,r,col)
 for(let n of [-1,1])dot(47,n*10,3,'#3e2b19')
 })}
 for(let i=0;i<13;i++){let x=R()*W,y=i%2?40+R()*115:H-R()*155,r=38+R()*103;local(x,y,t*.06+i,()=>{g.beginPath();g.moveTo(0,0);g.arc(0,0,r,.5,TAU);fill(grad(-r,0,r,0,'#34775b','#74a568'));for(let a=.5;a<TAU;a+=.5)line(0,0,cos(a)*r,sin(a)*r,'#e4ffaa42',2)})}
 for(let i=0;i<5;i++){let r=mod(t*50+i*68,340);g.globalAlpha=sin(PI*r/340);ring(802,450,r,'#edecc15c',1.8);ring(802,450,r+6,'#bce9d330',1)}
 }else if(k==='grove'){
 bg('#bfe2a6','#6c9b77','#112925');glow(915,300,490,'#fffccd')
 for(let i=0;i<46;i++){let x=R()*W;line(x,0,x+R()*210-105,928,i<25?'#17443235':'#102f29ba',7+i*.5+R()*49)}
 for(let i=0;i<46;i++){let x=850+R()*518+sin(t*.3+i)*36;poly('#fff8ba0c',x,0,x+R()*39,0,x-510,900,x-718,900)}
 for(let i=0;i<390;i++)dot(R()*W,sin(t+i)*34+R()*103,20+R()*77,'#1549294f')
 for(let i=0;i<120;i++)dot(mod(R()*W+t*9,W),R()*H+8*sin(t+i),1+R()*3,'#fff2adad')
 }else if(k==='alpine'){
 bg('#121d49','#697ea5','#f9e1cc');stars(t);dot(976,256,106,'#fffbe8')
 for(let i=0;i<13;i++){let x=R()*W,y=221+R()*315;poly('#304870',x-435,745,x,y,x+452,745);poly('#bacee4',x-435,745,x,y,x-67,505,x-186,670);poly('#f3fafb',x,y,x+119,y+(745-y)*.267,x+52,y+61,x+18,y+114)}
 row(670,50,'#d4e8fa',x=>sin(.005*x))
 for(let i=0;i<49;i++){let x=R()*W;if(abs(x-729)>154)tree(x,730+sin(.005*x)*76,125+R()*280,'#16304b')}
 rect(651,580,167,119,'#502f2a');poly('#ffffff',614,590,735,484,857,590);rect(710,604,51,55,'#ffc166');glow(740,635,145,'#ffba5077')
 for(let j=0;j<34;j++)glow(R()*W,mod(R()*H+t*145,H),R()*51+7,'#fffaff70')
 for(let i=0;i<630;i++)dot(R()*W+24*sin(i+t*.8),mod(R()*H+t*(35+R()*75),H),R()**3*5+.6,'#ffffffa6')


 }else if(k==='silk'||k==='fiber'){
 let silk=k==='silk';bg(...(silk?['#351b4f','#722e60','#2b1039']:['#021a25','#002737','#030c27']))
 g.globalCompositeOperation='lighter'
 for(let i=0;i<183;i++){
 let u=i/182,a=t*.52,s=sin(a+i*.013),x=0,y=0;g.beginPath()
 if(silk)for(x=-30;x<W+40;x+=16){y=444+184*sin(x*.004+a+u*2)+92*cos(x*.009-a+u)+285*(u-.5);g.lineTo(x,y)}
 else{let w=u*820+390+74*sin(u*11+a);g.moveTo(-10,300+u*223);g.bezierCurveTo(900,-39+u*744,560+u*800,118+u*339, w,901)}
 stroke(silk?'#ff956a29':'#26d6fe34',1.3+1.1*s)
 if(!silk){let m=mod(R()+t*.19,1),z=1-m,v=u*820+390+74*sin(u*11+a)
 x=-10*z**3+2700*z*z*m+3*z*m*m*(560+u*800)+m**3*v;y=(300+223*u)*z**3+3*z*z*m*(-39+u*744)+3*z*m*m*(118+u*339)+m**3*901;glow(x,y,14,'#55ccffad');dot(x,y,1.6,'#cdfafa')}
 }
 }else if(k==='prism'){
 bg('#a8b7d5','#959cd3','#606c9a')
 for(let i=0;i<14;i++)local(R()*W+180*sin(t*.37+i),450,i*1.1+t*.05,()=>{
 let r=96+R()*367;rect(-r,-1300,2*r,2600,grad(-r,0,r,0,'#ffffff00','#5760d422','#fdabcb63','#ffffff9a','#838ccd85','#fafafa00'));line(0,-1190,0,1190,'#fffacf',1.4)})
 for(let i=0;i<220;i++)dot(R()*W,R()*H,.8+1.7*sin(t+i),'#fffe')
 }else if(k==='bokeh'||k==='rain'||k==='reed'){
 let rain=k==='rain',reed=k==='reed'
 bg(...(reed?['#191e4c','#235b63','#0a111b']:rain?['#03071d','#422342','#120a2a']:['#2a143e','#941e43','#361e45']))
 if(rain)for(let i=0;i<68;i++){let x=R()*W,y=R()*565;rect(x,y,54,850,'#08091a81');for(let j=0;j<9;j++)rect(x+10,y+56*j,14,6,'#edbd8359')}
 if(reed)for(let i=0;i<280;i++){let x=R()*W,h=R()*415;g.beginPath();g.moveTo(x,H);g.quadraticCurveTo(x-16,H-.74*h,x+39*sin(i+.7*t),H-h);stroke('#031d27b3',3)}
 if(k==='bokeh')for(let i=0;i<14;i++)local(800,450,.29,()=>{
 let y=R()*930-430+120*cos(t*.72+i)
 rect(-1150,y-90,2300,180,grad(0,y-90,0,y+90,'#ff654000',i%2?'#f2a25285':'#8d63c267','#ff654000'))})
 for(let i=0;i<(k==='bokeh'?31:122);i++){
 let r=reed?R()*19+5:R()**2*106+14,x=mod(R()*W+28*cos(i+t*.46),W),y=mod(R()*H+45*sin(i*.4+t*.64),H)
 let c=reed?'#ffe162':rain&&i%3?'#4bbfff':i%2?'#ff974c':'#fa456e'
 g.globalAlpha=.52+.46*cos(i+t);glow(x,y,r*1.6,c+'a9');dot(x,y,r,c+'42');if(reed)dot(x,y,2.2,'#fff9a2');else ring(x,y,r,'#ffd69952',1.6)}
 g.globalAlpha=1
 if(rain)for(let i=0;i<797;i++){let x=mod(R()*W-t*133,W),y=mod(R()*H+t*(419+R()*150),H);line(x,y,x-11,y+R()*64,'#bce9ff55',.2+R()*1.6)}
 }else if(k==='warp'||k==='portal'){
 const warp=k==='warp',x=798+170*sin(t*.41),y=434+90*cos(t*.62)
 bg('#020a1d','#0d0d2a');glow(x,y,405,'#5e34decc');if(warp){glow(x,y,135,'#4d9effdd');glow(x,y,42,'#fff7fdff')}
 for(let i=0;i<(warp?1100:39);i++){
 let a=i*5.71,r=27+930*(mod(R()+(warp?.35:.17)*t,1)**3),z=r/970
 if(warp)line(x+cos(a)*r,y+sin(a)*r,x+cos(a)*r*(1.02+z*.37),y+sin(a)*r*(1.02+z*.37),i%3?'#77faffda':'#ffc6ffe5',1.03+z*4.7)
 else{let b=grad(x-r,0,x+r,0,'#3feaff','#2a6fff','#a269ff','#ff2c8a');ring(x,y,r,b,1+z*13,t*.41+a,t*.41+a+4.7);ring(x,y,r+12*z,'#f6f6ffb9',.6)}
 }
 }else if(k==='fireworks'){
 bg('#050d20','#1b0e30');stars(t,140)
 for(let i=0;i<6;i++){
 let u=mod(t*.26+i*.168,1),x=236+R()*1106,y=213+R()*296,a=i%3===0?'#ffc269':i%3===1?'#ff7bbc':'#6fbefe'
 if(u<.16)line(x,900-(900-y)*u/.16,x,991-(900-y)*u/.16,a,4)
 let q=max(0,(u-.16)/.84);glow(x,y,251,a+'52');glow(x,y,51,'#fff1c587')
 for(let j=0;j<111;j++){let b=R()*TAU,r=(268+134*R())*(1-exp(-3*q)),xx=x+cos(b)*r,yy=y+sin(b)*r+190*q*q
 g.globalAlpha=min(1,q*13)*(1-q**3);line(xx,yy,xx-cos(b)*(4+26*(1-q)),yy-sin(b)*(4+22*(1-q))-13*q,a,3.3);dot(xx,yy,3.8,'#fff8d9')}
 g.globalAlpha=1}
 }else if(k==='galaxy'){
 bg('#100a25','#020d1f');stars(t,350);glow(800,450,516,'#714dba8a')
 local(800,450,-.39,()=>{for(let i=0;i<3600;i++){
 let r=R()**1.26*871,a=TAU*(i%4)/4+.005*r+t*.27+(R()+R()-1)*1.3
 let x=cos(a)*r,y=sin(a)*r*.46+R()*48-24;dot(x,y,.7+1.9*R(),i%3?'#a4bbfb88':'#ffe1bd9f')
 if(i%26===0)glow(x,y,23,'#5b88ffaa')}})
 glow(800,450,175,'#ffd5aaff');glow(800,450,94,'#fffbd0')
 }else if(k==='eclipse'||k==='saturn'){
 bg('#08081b','#180f2e');stars(t);const sat=k==='saturn'
 local(800,450,-.39,()=>{
 if(sat)for(let i=0;i<94;i++){g.beginPath();g.ellipse(0,0,377+2.75*i,97+i*.62,0,PI,TAU);stroke(i%8?'#edbe9e91':'#2f243966',1.57)}
 glow(0,0,523,sat?'#d78168b5':'#ff6f1788')
 if(!sat){for(let i=0;i<1080;i++){let a=i*.013,r=251+R()**4*(163+65*sin(t*1.2+i));line(238*sin(a),238*cos(a),r*sin(a),r*cos(a),'#ff995522',2)}}
 let dx=sin(t*.37)*106
 dot(0,0,251,sat?grad(-208,-213,257,167,'#ffebbd','#d47954','#543052','#160e2a','#060c22'):'#fff2ba')
 if(!sat){dot(dx,6,249,'#07091a');glow(253*cos(t*.54),252*sin(t*.54),97,'#ffe5adba')}
 if(sat){g.save();g.clip();for(let i=0;i<118;i++)rect(-280,mod(R()*530+t*3,530)-265,560,R()*6,'#fed07818');g.restore()
 for(let i=0;i<94;i++){g.beginPath();g.ellipse(0,0,377+2.75*i,97+i*.62,0,0,PI);stroke(i%8?'#edbe9e91':'#2f243966',1.57)}
 let a=t*.31,x=687*cos(a),y=199*sin(a);dot(x,y,26,grad(x-16,y-16,x+12,y+26,'#ffe2b1','#957d81','#1b1b33'))}})
 }else if(k==='meteor'){
 bg('#030319','#11284c','#d0867b');stars(t,690)
 for(let i=0;i<38;i++){let a=mod(R()+t*.39,1),x=R()*2150+610-a*2080,y=a*1200-180;line(x,y,x+351,y-202,grad(x,y,x+351,y-202,'#fcfbd7','#a5ffff00'),.7+R()*3);glow(x,y,22,'#b1f8ffdb')}
 row(804,75,'#080b20',x=>sin(x*.005)+.22*sin(x*.029)+.12*sin(x*.09))
 }else if(k==='jelly'){
 bg('#021532','#072747','#070f25');stars(t,161)
 for(let j=0;j<3;j++)local([293,806,1301][j]+63*sin(t*.37+j),[422,290,499][j]+36*cos(t*1.71+j),.14*cos(t*.6+j),()=>{
 let a=1+.09*sin(t*2.6+j),r=j===1?237:122,c=j===1?'#61edff':'#a288ff';glow(0,0,r*1.7,c+'42')
 for(let i=-13;i<=13;i++){g.beginPath();for(let h=0;h<r*2.3;h+=8)g.lineTo(i*r*.056+sin(h*.028+t*2+i*.27)*(16+h*.06),h);stroke(c+'72',.6+R()*1.5)}
 for(let i=0;i<34;i++){g.beginPath();g.ellipse(0,0,r*a*(1-.027*i),r*.81/a,0,PI,TAU);stroke(c+'9b',1.4)}
 oval(0,0,r*a,35,c+'48');for(let i=0;i<119;i++)dot(r*a*cos(i*2.393),35*sin(i*2.393),2,'#dcffff')})
 }else if(k==='coral'){
 bg('#0c5368','#092442','#131235')
 for(let j=0;j<8;j++)local(173+j*186,960,0,()=>{
 let col=j%2?'#fc8f76':'#ffbf88'
 function branch(x,y,r,a,n){let u=x+cos(a)*r,v=y+sin(a)*r;line(x,y,u,v,col+'b5',r*.088)
 if(n)for(let d of [-1,1])branch(u,v,r*(.58+R()*.31),a+d*(.22+R()*.42)+.12*sin(t+j+n),n-1);else dot(u,v,2.6,'#ffecce')}
 branch(0,0,132+87*R(),-1.57+.09*cos(t+j),7)})
 for(let i=0;i<120;i++)ring(R()*W,mod(R()*H-t*47,H),1+R()*7,'#82f5f55b')
 }else if(k==='seed'){
 bg('#273c66','#527697','#efb98c')
 line(424,941,479,426,'#393f39',6)
 function plume(x,y,r,a){line(x,y,x+r*cos(a),y+r*sin(a),'#fffce899',1.1)
 for(let j=-5;j<6;j++){let b=a+j*.22;line(x+r*cos(a),y+r*sin(a),x+r*cos(a)+20*cos(b),y+r*sin(a)+20*sin(b),'#fffde6a4',1)}}
 for(let j=0;j<224;j++){let a=R()*TAU;plume(479,426,sqrt(R())*209,a)}
 for(let j=0;j<46;j++)plume(501+mod(R()*1190+t*79,1190),469-390*R()+62*sin(t+j),32,-.7+.4*cos(t+j))


 }else if(k==='atom'){
 bg('#140934','#101a46');stars(t);glow(800,450,490,'#602eabcf')
 for(let i=0;i<6;i++)local(800,450,.53*i+.09*t,()=>{
 let a=t*1.27+i*2.44;g.beginPath();g.ellipse(0,0,424,115,0,0,TAU);stroke('#afaff49b',1.7)
 for(let j=0;j<36;j++){let x=424*cos(a-.018*j),y=115*sin(a-.018*j);dot(x,y,11-j*.3,i%2?'#47d9ff':'#ef91fe');if(j===0)glow(x,y,56,'#e4fcff')}})
 glow(800,450,142,'#cd95ff');dot(800,450,27,'#fff')
 }else if(k==='grid'){
 bg('#23113c','#823579','#140930');stars(t);dot(800,412,244,grad(800,156,800,518,'#fffeb4','#ff575c','#c92477'))
 for(let i=0;i<14;i++)rect(540,297+i*17,520,i*.77,'#7f3267')
 rect(0,492,1600,420,'#190e3b');for(let i=-29;i<=29;i++)line(800,492,800+i*163,900,'#ec3274',2)
 for(let i=0;i<17;i++){let y=492+420*(mod(i+t*2.4,17)/17)**3;line(0,y,1600,y,'#ed3ba9',2)}
 }else if(k==='hypno'){
 bg('#ffefd0','#f9eed8')
 for(let i=0;i<38;i++){g.beginPath()
 for(let j=0;j<58;j++){let r=j*20,a=i*TAU/38+.003*r+.3*sin(r*.006-t*.73)+.13*t;g.lineTo(800+r*cos(a),450+r*sin(a))}
 for(let j=57;j>=0;j--){let r=j*20,a=(i+.58)*TAU/38+.003*r+.3*sin(r*.006-t*.73)+.13*t;g.lineTo(800+r*cos(a),450+r*sin(a))}
 fill(i%18?'#575763':'#d66355')}
 }else if(k==='fold'){
 bg('#fbdcb4','#e98772')
 for(let i=0;i<36;i++)local(mod(R()*2020+t*(50+R()*44),2020)-210,R()*H+56*sin(t+i),-.24+.24*cos(t*.86+i),()=>{
 let r=39+R()**3*140,a=r*(.24+.37*sin(t*3+i));poly('#fffaed',-r,-a,r,0,-r*.3,r*.1);poly('#aa365a',-r*.3,r*.1,r,0,-r*.5,r*.51);poly('#ffaea0',-r*.75,r*.4,r,0,-r*.3,r*.1)})
 }else if(k==='chrome'){
 bg('#292b4c','#9996d6','#fde5da')
 for(let i=0;i<26;i++){
 let x=R()*W+64*sin(t*.9+i),y=R()*H+77*cos(t*.63+i),r=31+R()**2*127
 dot(x,y,r,stops(g.createRadialGradient(x-r*.42,y-r*.48,3,x,y,r),['#ffffff','#c6dddd','#88a2bb','#697bad','#756ead','#fae1ed']))
 g.save();g.clip();oval(x-r*.25,y-r*.6,r*.56,r*.21,'#fffef55a',-.48);oval(x+r*.22,y+r*.67,r*.58,r*.16,'#ffebca3d',-.3);g.restore()}
 }else if(k==='bauhaus'){
 bg('#f2e6ca','#dcd2b8')
 for(let i=0;i<6;i++)for(let j=0;j<4;j++)local(100+280*i,48+280*j,PI*.5*(j-i)+t*.29,()=>{
 let c=['#d63e26','#1b389d','#171915','#f4b931'][(i+j)%4];if(i===j){dot(0,0,107,c);dot(-27,-36,39,'#f2e6ca')}else for(let n=1;n<9;n++)ring(0,0,n*14,c,10,0,PI*1.35)})
 }else if(k==='ribbon'){
 bg('#ffeed9','#e6e4e7')
 for(let j=0;j<7;j++)for(let x=-20;x<1631;x+=3){let a=x*.004+j+t*.61,y=450+265*sin(a+1.6*j),w=109*cos(a)
 g.globalAlpha=.7+.3*abs(cos(a));rect(x,y,4,w,['#17378e','#ee514e','#faa532','#8f62bd','#269793','#f47b67','#22233b'][j]);rect(x,y,4,4,'#fff8')}
 }else if(k==='cube'||k==='honey'){
 let cube=k==='cube';bg('#032633','#041229')
 for(let y=-2;y<12;y++)for(let x=-1;x<15;x++)local(122*x+61*(y%2),106*y,0,()=>{
 let r=63,a=.5+.5*cos(t*1.76+Math.hypot(x-6,y-4)),l=r*.865
 if(cube){g.translate(0,-41*a);poly('#105566',-l,-r*.5,0,0,0,r,-l,r*.5);poly('#082137',l,-r*.5,0,0,0,r,l,r*.5);poly('#78bfba',0,-r,l,-r*.5,0,0,-l,-r*.5);g.globalAlpha=a**4;poly('#dbff92',0,-r,l,-r*.5,0,0,-l,-r*.5)}
 else{g.beginPath();for(let j=0;j<6;j++)g.lineTo(sin(j*PI/3)*r,cos(j*PI/3)*r);g.closePath();stroke('#3a9ba8',2);g.globalAlpha=a**8;fill('#21d9ae86');dot(0,0,21*a,'#6ffdb5')}})
 if(cube)rect(0,0,W,H,stops(g.createRadialGradient(800,430,100,800,430,860),['#0a102100','#081126dc']))
 }else if(k==='wave'||k==='radar'){
 let radar=k==='radar';bg('#020d19','#041d26')
 if(radar){for(let j=0;j<9;j++)ring(800,450,50+j*56,'#3a996e',1.6)
 for(let j=0;j<48;j++){let a=j*TAU/48;line(800,450,800+476*cos(a),450+476*sin(a),'#36d4944f')}
 for(let j=0;j<200;j++){g.globalAlpha=(1-j*.005)*.5;let a=t*1.25-j*.009;line(800,450,800+447*cos(a),450+447*sin(a),'#49fc96',5)}
 for(let j=0;j<18;j++){let a=R()*TAU,r=R()*401,x=800+r*cos(a),y=450+r*sin(a);g.globalAlpha=1-.9*mod(t*1.25-a,TAU)/TAU;dot(x,y,6,'#cbff7e');ring(x,y,24+18*sin(t*2+j),'#e8fca8')}}
 else{glow(800,450,548,'#8242ab9c');for(let j=0;j<21;j++){
 g.beginPath();for(let i=0;i<=220;i++){let a=i*TAU/220,r=398+j*17+49*cos(4*a+t*1.4+j*.12)+28*cos(7*a-t*2+j*.19);g.lineTo(800+r*cos(a),450+r*sin(a))}stroke('#8d8ae348',1.4)}for(let i=0;i<216;i++){
 let a=i*TAU/216+.14*t,r=275+61*sin(7*a+t*2)+58*cos(3*a-t*4)+22*sin(i*7+t*5)
 line(800+159*cos(a),450+159*sin(a),800+r*cos(a),450+r*sin(a),'hsl('+(198+100*cos(a))+',80%,66%)',4);dot(800+1.08*r*cos(a),450+1.08*r*sin(a),2,'#fff')}}
 }else if(k==='dna'){
 bg('#0b1230','#31194d')
 local(800,450,-.29,()=>{for(let j=-64;j<=64;j++){let a=j*.16+t*1.44,h=213*sin(a),x=j*14;line(x,h,x,-h,'#9389ee8a',3)
 for(let d of [-1,1]){let r=10+7*d*cos(a),c=d===1?'#eb8ff8':'#50d4ff';glow(x,d*h,r*2,c+'6e');dot(x,d*h,r,c)}}})
 }else if(k==='iris'){
 bg('#35162e','#7d3745');for(let j=9;j>=0;j--)for(let i=0;i<22;i++)local(800,450,i*TAU/22+j*.34+t*.038*(j-4),()=>{
 let r=71+54*j;oval(0,-r*.68,18+r*.079,r*.48,grad(0,0,0,-r,'#621748','#c53267','#ffba79cc'),.15)})
 glow(800,450,123,'#ffc941');dot(800,450,23,'#fff1ac')
 }else if(k==='sand'){
 bg('#1c1420','#341a2c');glow(800,430,359,'#df884821')
 for(let i=0;i<3200;i++){let u=mod(R()+t*.15,1),y=66+764*u,r=552*Math.pow(abs(2*u-1),1.71),v=(R()-.5)*2
 let x=800+r*v+14*sin(9*u+t*2)*(.1+abs(v));dot(x,y,R()*2.1+.5,i%4?'#ebb458':'#fff1d9')}
 for(let d of [-1,1]){g.beginPath();for(let j=0;j<=60;j++)g.lineTo(800+d*(12+577*pow(abs(j/30-1),1.71)),66+764*j/60);stroke('#f8c489af',3)}}
 g.restore()
}

