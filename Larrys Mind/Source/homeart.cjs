// Original gameplay props. Rebuild with node homeart.cjs (@napi-rs/canvas).
const {createCanvas}=require('@napi-rs/canvas')
const fs=require('node:fs')
const path=require('node:path')
const tau=Math.PI*2
let canvas,ctx
const ink='#100d17'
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
// Target sprites and gate panels are imported in latecontrols.cjs.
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
