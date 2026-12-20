const {createCanvas} = require('@napi-rs/canvas');
const path=require('node:path'), fs=require('node:fs');
let cv, c, seed;
function rng(){seed=(seed*16807)%2147483647; return seed/2147483647;}
function start(w,h){cv=createCanvas(w,h); c=cv.getContext('2d');}
const ink='#110e16', gold='#ffb637', white='#fff9db';
function box(x,y,w,h,color){c.fillStyle=color;c.fillRect(x,y,w,h);}
function disc(x,y,r,color){c.fillStyle=color;c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill();}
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
// Preserve the original grain sequence after moving signs to latecontrols.cjs.
seed=325816803;
start(128,128);box(0,0,128,128,'#110d27');
for(let i=0;i<240;i++)disc(rng()*128,rng()*128,1+rng()*6,rng()>.5?'#1b1828':'#080813');
for(let i=0;i<24;i++)box(rng()*128,rng()*128,rng()*23,1,'#7353be');
save('C3TONER');
// Ticket targets and projectile. The labeler itself is authored in indexed.
seed=1512855711;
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
