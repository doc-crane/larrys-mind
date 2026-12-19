// Regenerate Corporate's panels and pickup sprites with node cityart.cjs.
// These are authored in map pixels. C2NG D-F use the same screen anchors
// as the other pneumatic tool in build.py.
const {createCanvas} = require('@napi-rs/canvas');
const path=require('node:path'), fs=require('node:fs');
let cv, c, seed=7461;
function rng(){seed=(seed*16807)%2147483647; return seed/2147483647;}
function start(w,h){cv=createCanvas(w,h); c=cv.getContext('2d');}
const ink='#110e16', gold='#ffb637', white='#fff9db';
function box(x,y,w,h,color){c.fillStyle=color;c.fillRect(x,y,w,h);}
function disc(x,y,r,color){c.fillStyle=color;c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill();}
function metal(x,y,w,h,colors=['#292738','#c3bba8','#554f55','#22202d','#8e8480']){
 const f=c.createLinearGradient(x,y,x,y+h);
 colors.forEach((color,i)=>f.addColorStop(i/(colors.length-1),color));
 box(x,y,w,h,f);
}
function txt(x,y,size,t,color,max=114){
 c.font=size+'px Impact, Arial';c.textAlign='center';c.textBaseline='middle';
 c.fillStyle=color;c.fillText(t,x,y,max);
}
function save(name,sprite=false){
 const {width:w,height:h}=cv, a=c.getImageData(0,0,w,h);
 for(let j=0;j<h;j++)for(let i=0;i<w;i++){
  const k=(j*w+i)*4;
  const g=rng()*14-7-(j%2?5:0);
  for(let n=k;n<k+3;n++)a.data[n]=Math.round((a.data[n]+g)/5)*5;
  if(a.data[k+3]<60)a.data[k+3]=0;
 }
 c.putImageData(a,0,0);
 fs.writeFileSync(path.join(__dirname,'indexed',sprite?'sprites':'textures',name+'.png'),cv.toBuffer('image/png'));
}
const signs={
 SALE:['SAMPLE SALE','AIR TOOLS  >'], SAFE:['LOCKED','SHOOT SAFE'], BOTH:['FREIGHT  >','<  COPY ROOM'],
 LIFT:['FREIGHT','E    /    THE LOOP'], COPY:['COPY','E    /    x 80'], PLUG:['POWER','E    /    PLUG IN'],
 BRD:['BOARD   >','CLARK   /   LAKE'],LOOP:['THE LOOP','EASTBOUND  >'], CLRK:['CLARK','RED LINE'],LAKE:['LAKE','RED LINE'],
 PULL:['STOP','E    /    PULL STRAP'],PIER:['NAVY PIER','E    /    GET OFF'],
 WHEEL:['<  MIDWAY','WHEEL   *   ARCADE'], KILL:['ON AIR','E    /    CUT FEED'],
 FOCUS:['FOCUS','E    /    AIM BEAM'],HR:['CORPORATE','E    /    LINE ONE'],
 LINE1:['LINE 1','E    /    UNPLUG'],LINE2:['LINE 2','E    /    UNPLUG'],LINE3:['LINE 3','E    /    UNPLUG'],
 SLAM:['HANG UP','E    /    SLAM IT'],BUSY:['BUSY','STAY ON THE LINE'],GOLD:['PICK UP','E    /    FREE CALL']
};
for(const [id,[heading,sub]] of Object.entries(signs)){
 const high=['CLRK','LAKE'].includes(id)?56:['SAFE','BOTH'].includes(id)?72:80;
 start(128,high);
 const cold=['PIER','HR','LIFT','LOOP','COPY','SLAM'].includes(id);
 const warn=['PULL','PLUG','KILL','FOCUS','LINE1','LINE2','LINE3','SAFE','BUSY'].includes(id);
 const col=cold?'#46f5c3':warn?'#ff583d':gold;
 metal(0,0,128,high);
 box(3,3,122,high-6,ink);box(5,5,118,high-10,col);
 metal(6,6,116,high-12,warn?['#8d1715','#3d070b','#330604']:['#253648','#0b1220','#12141f']);
 box(6,high-26,116,19,ink);
 txt(64,high/2-6,high-42,heading,'#100b0c');
 txt(63,high/2-8,high-42,heading,white);
 txt(64,high-16,15,sub,col);
 for(const x of [9,118])for(const y of [9,high-10]){disc(x,y,2,ink);disc(x,y-1,1,col);}
 for(let x=11;x<120;x+=8)box(x,high-28,5,1,col);
 save('C3'+id);
}
start(128,192);
box(0,0,128,192,'#69584a');
for(let j=0;j<16;j++)for(let i=-1;i<5;i++){
 const x=i*32+(j%2)*16;
 metal(x,j*12,31,11,['#9d7050',rng()>.5?'#75412e':'#623628','#4b241f']);
}
disc(64,119,16,ink);disc(64,119,14,'#55311b');
c.beginPath();
for(let i=0;i<10;i++){
 const a=i*Math.PI/5-Math.PI/2,r=i%2?6:13;
 c.lineTo(64+r*Math.cos(a),119+r*Math.sin(a));
}
c.fillStyle=gold;c.fill();
box(0,190,128,1,gold);save('C3STAR');
start(128,128);box(0,0,128,128,'#110d27');
for(let i=0;i<240;i++)disc(rng()*128,rng()*128,1+rng()*6,rng()>.5?'#1b1828':'#080813');
for(let i=0;i<24;i++)box(rng()*128,rng()*128,rng()*23,1,'#7353be');
save('C3TONER');
for(const frame of 'ABCD'){
 start(82,88);
 for(let x of [16,66]){disc(x,80,7,ink);disc(x,80,4,'#7e7b82');}
 box(0,3,82,76,ink);metal(3,5,76,71);
 box(8,10,66,60,ink);metal(10,12,62,56,['#834637','#431e23','#150f21']);
 for(let y of [19,50])metal(5,y,10,12);
 if(frame<'C'){
  box(18,15,47,14,ink);
  txt(42,22,12,'MARK ME',frame=='A'?gold:white,45);
  disc(41,47,17,ink);disc(41,47,15,gold);disc(41,47,13,ink);
  for(let i=0;i<16;i++)disc(41+11*Math.cos(i*.3927),47+11*Math.sin(i*.3927),1,white);
  disc(41,47,8,'#6f737a');metal(39,38,4,18);metal(32,45,18,4);
  disc(61,39,3,frame=='A'?'#ff261e':'#9b1711');
 }else{
  box(14,14,54,52,'#04020a');
  for(let y of [57,44])metal(22,y,38,11,['#ffee72','#e09920','#714415']);
  if(frame=='C')for(let i=0;i<32;i++)disc(rng()*82,rng()*82,rng()*5,gold);
 }
 save('C3SF'+frame+'0',true);
}
start(62,180);
metal(25,0,12,136,['#530d15','#c82b17','#8d1218']);
for(let y=2;y<125;y+=5)box(27,y,8,1,'#ff7443');
metal(19,123,24,17);
disc(31,152,27,ink);disc(31,152,25,'#eb3422');disc(31,152,17,'#680e16');
c.clearRect(19,142,24,21);save('C3STA0',true);
for(const frame of 'AB'){
 start(104,82);
 const color=frame=='A'?'#ff1811':'#ff8335';
 for(let i=0;i<4;i++){
  let x=i%2==0?0:79,y=i<2?1:76;
  box(x,y,25,4,color);box(x==0?0:100,y==1?1:55,4,25,color);
 }
 txt(52,40,30,'PUNCH',color);
 save('C3TM'+frame+'0',true);
}
start(20,11);box(0,0,20,11,gold);txt(10,5,10,'99¢',ink);save('C3PTA0',true);
start(80,46);metal(3,15,68,14);box(48,24,16,20,ink);box(50,24,10,18,'#6c2918');
box(28,9,49,22,ink);box(30,11,44,18,gold);disc(59,10,10,ink);disc(59,10,8,white);
txt(52,19,14,'99¢',ink);save('C3PGA0',true);
for(const [i,f] of [...'DEF'].entries()){
 start(122,99);
 c.translate(0,[6,-2,12][i]);
 if(i===1)for(let k=0;k<60;k++)disc(61+rng()*44-22,19+rng()*22-11,rng()*5,k%2?gold:white);
 for(let x of [28,72])metal(x,75,22,27,['#371811','#a5683c','#e0a47c','#552720']);
 metal(47,17,28,51);box(51,14,20,14,ink);metal(54,16,14,3);
 metal(34,33,54,55,['#471815','#ea3d21','#f7941d','#712510','#1e1221']);
 for(let y of [34,39,44])metal(33,y,56,4);
 box(38,50,46,24,ink);box(40,52,42,20,'#f6d65d');txt(61,61,17,'$0.99',ink,39);
 for(let x of [32,86])metal(x,51,5,21);
 metal(42,76,38,4);metal(42,82,38,22);
 for(let x=45;x<78;x+=2)box(x,84,1+Math.floor(rng()*2),13,ink);
 save('C2NG'+f+'0',true);
}
