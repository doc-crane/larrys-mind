// Original gameplay props. Rebuild with node homeart.cjs (@napi-rs/canvas).
const {createCanvas}=require('@napi-rs/canvas')
const fs=require('node:fs')
const path=require('node:path')
const tau=Math.PI*2
let canvas,ctx
const ink='#100d17',silver=['#38404d','#ffffed','#a1abae','#57586a','#212434']
function start(w,h){canvas=createCanvas(w,h);ctx=canvas.getContext('2d')}
function save(id,texture=false){
  const folder=texture?'textures':'sprites'
  fs.writeFileSync(path.join(__dirname,'indexed',folder,id+'.png'),canvas.toBuffer('image/png'))
}
function ramp(gradient,colors){
  colors.forEach((c,i)=>gradient.addColorStop(i/(colors.length-1),c))
  return gradient
}
function grad(x,y,X,Y,...colors){return ramp(ctx.createLinearGradient(x,y,X,Y),colors)}
function rect(x,y,w,h,c){ctx.fillStyle=c;ctx.fillRect(x,y,w,h)}
function line(x,y,X,Y,c,size=1){
  ctx.strokeStyle=c;ctx.lineWidth=size;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(X,Y);ctx.stroke()
}
function oval(x,y,w,h,c) {
  ctx.fillStyle=c;ctx.beginPath();ctx.ellipse(x,y,w,h,0,0,tau);ctx.fill()
}
function sphere(x,y,r,...colors){
  oval(x,y,r,r,ramp(ctx.createRadialGradient(x-r*.32,y-r*.42,r*.06,x,y,r),colors))
}
function glow(x,y,r,c){
  oval(x,y,r,r,ramp(ctx.createRadialGradient(x,y,0,x,y,r),[c+'ee',c+'77',c+'00']))
}
function plate(x,y,w,h,base='#383643'){
  rect(x,y,w,h,ink)
  rect(x+2,y+2,w-4,h-4,grad(x,y,x+w,y+h,...silver))
  rect(x+4,y+4,w-8,h-8,base)
  for(let a of [x+5,x+w-6])for(let b of [y+5,y+h-6])
    sphere(a,b,1.6,'#fff9c0','#584f53',ink)
}
function label(text,x,y,size,color,maxWidth) {
  ctx.fillStyle=color;ctx.textAlign='center';ctx.textBaseline='middle';ctx.font='bold '+size+'px Impact'
  ctx.fillText(text,x,y,maxWidth)
}
function target(x,y,r,on,i){
  const red=['#fa2b12','#ff8904','#13d38b'][i]
  glow(x,y,r+13,red)
  sphere(x,y,r,'#fff','#a3a2a8','#575263',ink)
  sphere(x,y,r-3,'#fffa97',red,red,ink)
  oval(x,y,r-6,r-6,ink)
  if(on){
    glow(x,y,r,'#07ee7c')
    line(x-9,y-1,x-1,y+7,'#fff7b7',5);line(x-2,y+7,x+10,y-7,'#fff7b7',5)
  }else{
    sphere(x,y,r-8,'#fffad2',red,'#94241d')
    oval(x,y,4,4,'#ffe7cb')
  }
}

for(let i=0;i<3;i++){
  start(96,104)
  const on=i==2
  rect(44,40,8,64,grad(44,0,52,0,...silver))
  for(const [w,h,c] of [[69,49,ink],[65,45,'#ffffeb'],[59,39,'#153a30'],[53,33,'#0d1c23']])
    rect(48-w/2,40-h/2,w,h,c)
  for(let k=0;k<11;k++){
    let s=26+k*4.4
    line(s,61,48+(s-48)*.58+3,85,'#ece4d6')
    line(s,61,48+(s-48)*.58-3,85,'#a59e94')
  }
  oval(48,60,27,6,'#6d2a15');oval(48,58,27,6,'#ff6322');oval(48,58,23,3,ink)
  target(48,36,22,on,i)
  save('HCBO'+'ABC'[i]+'0')
}
for(let i=0;i<4;i++){
  start(96,107)
  const on=i>=2
  plate(23,68,50,39,'#2a2933')
  for(let k=0;k<5;k++)rect(33,79+k*4,30,2,ink)
  plate(16,38,64,39,'#585464')
  for(const x of [29,67]){
    sphere(x,26,19,ink,ink)
    sphere(x,26,17,'#e8ddb3','#696765','#aaa9a1','#3b3a4a')
    for(let k=0;k<6;k++){
      let angle=(k+i*.5)*tau/6
      oval(x+10.8*Math.sin(angle),26+10.8*Math.cos(angle),4.25,4.25,ink)
    }
    sphere(x,26,4,'#ffffe9','#61616a',ink)
  }
  target(48,56,22,on,on?2:i)
  if(on)glow(48,56,45,'#ffffcd')
  save('HCPR'+'ABCD'[i]+'0')
}
for(let i=0;i<3;i++){
  start(80,114)
  const broken=i==2
  plate(5,5,70,109,'#1f1c2b')
  for(let q=13;q<69;q+=4)for(let y=10;y<110;y+=4)rect(q,y,2,2,ink)
  for(let y of [38,85]){
    const c=broken?'#37303b':i?'#ff620e':'#f11b08'
    if(!broken)glow(40,y,38,c)
    sphere(40,y,24,'#ddd3ba','#585868',ink)
    sphere(40,y,21,c,c)
    sphere(40,y,18,'#13111e','#272337','#5d6076',ink)
    sphere(40,y,8,'#ffecc1',c,ink)
    if(broken)for(let k of [0,1,2,3,4]){
      line(40, y,40+20*Math.cos(k*1.2),y+20*Math.sin(k*1.2),ink,5)
    }
  }
  save('HCSP'+'ABC'[i]+'0')
}
for(let i=0;i<2;i++){
  start(92,106)
  glow(46,59,i?46:34,'#ffb323')
  ctx.translate(46,58);ctx.rotate(.4)
  rect(-17,-36,34,76,ink)
  rect(-15,-34,30,72,grad(-15,0,15,0,'#ffe48d','#db7f0b','#fff5bd','#c66816'))
  rect(-11,-28,22,16,ink)
  label('<<',0,-20,12,'#b2ffd2',22)
  for(let k=0;k<5;k++)for(let j=0;j<3;j++)sphere((j-1)*8,k*8-4,3,'#f9dfa7',k?'#3c3942':'#f12917',ink)
  save('HCRM'+'AB'[i]+'0')
}
for(let i=0;i<5;i++){
  start(64,59);ctx.translate(32,35+i*3);ctx.rotate(i*Math.PI/8)
  for(let y=-22;y<21;y++){
    const r=Math.round(4+5*Math.exp(-(((y-9)/8)**2))+1.8*Math.exp(-(((y+18)/4)**2)))
    rect(-r-1,y,2*r+2,1,ink)
    rect(-r,y,2*r,1,(y>=-12&&y<=-10)||(y>=-8&&y<=-6)?
      grad(-r,0,r,0,'#c51d07','#ff6255','#93150e'):
      grad(-r,0,r,0,'#a69a7b','#fffbdc','#eeeeeb','#927668'))
  }
  save('HCPN'+'ABCDE'[i]+'0')
}
for(let i=0;i<4;i++){
  start(38,35)
  sphere(19,18,16,'#fff7ce','#89faf5','#1881b4','#160829','#831d69')
  for(let k=0;k<3;k++){
    let a=(k*2+i*3)*tau/12
    oval(19+5*Math.sin(a),18+5*Math.cos(a),2,2,ink)
  }
  save('HCBL'+'ABCD'[i]+'0')
}
for(let [id,text] of [['HCEXIT','USE   /   EXIT'],['HCBAR','LANES   09-17']]){
  start(128,48);plate(0,0,128,48,'#0e211d')
  rect(7,7,114,34,'#096355')
  label(text,64,25,24,'#fff4b6',108);save(id,true)
}
start(384,192)
for(let i=0;i<12;i++)rect(0,16*i,384,16,grad(0,16*i,0,16*(i+1),'#545461','#262c37','#2b2c35','#111320'))
plate(112,56,160,80,'#101d2b')
label('EXIT',192,86,36,'#ffd76c',132)
label('STAND CLEAR',192,113,18,'#d2ba95',132)
for(let x of [0,336]){
  rect(x,0,48,192,ink)
  for(let k=0;k<6;k++)line(x+7,32*k,x+42,32*k+25,'#d99e31',13)
}
save('HCGATE',true)
for(let id of ['HCBOWL','HCPAD','HCECHO','HCTAPE']){
  start(128,128)
  if(id=='HCTAPE'){
    rect(0,0,128,128,'#49ffc3')
    for(let y=0;y<128;y+=4)rect(0,y,128,2,'#aededd')
  }else{
    const c=id=='HCBOWL'?'#ffc11d':'#ec2b16'
    rect(0,0,128,128,'#181325')
    for(let y=0;y<128;y+=4)rect(0,y,128,2,'#2c2631')
    for(let k of [4,118])rect(k,0,6,128,c)
    if(id=='HCBOWL'){
      for(let y=13;y<110;y+=39){
        line(19,y+24,66,y,c,10);line(62,y,109,y+24,c,10)
      }
    }else{
      for(let r of [38,30,20]){oval(64,64,r,r,c);oval(64,64,r-5,r-5,ink)}
    }
  }
  save(id,true)
}
