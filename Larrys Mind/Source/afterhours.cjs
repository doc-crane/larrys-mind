// Import the six wall sheets, two boss sheets, pier actors and skyline.
// Run from Source with Node, sharp, @napi-rs/canvas and the numbered masters.
const fs=require('node:fs'),path=require('node:path'), sharp=require('sharp')
const {createCanvas}=require('@napi-rs/canvas')
process.chdir(__dirname)
const source=n=>path.resolve(process.argv[2],n+'.png')
const dest=(k,name)=>'indexed/'+k+'/'+name+'.png'
const cards=[["Lower Wacker","Under the city"],["Merchandise Mart","Freight entrance"],["Last Train","The Loop"],["Navy Pier","After dark"],["Corporate","Line one"],["Please Hold","Secret exchange"],["After the Bell","Elk Grove High"],["Gutterball","Lane thirteen"],["The Last Drive-In","Feature presentation"],["Arlington Heights","The long way home"],["One More Song","Off the clock"],["Channel 3","Secret tape"]]
const gfx=(n,img)=>img.png().toFile(dest('graphics',n))
const canvas=(w,h)=>{const c=createCanvas(w,h);return c.getContext('2d')}
function title(n,card=cards[n-11]){
 const g=canvas(960,540)
 const [name,where]=card
 g.fillStyle='#0c0c19';g.fillRect(0,0,960,54);g.fillRect(0,484,960,56)
 g.textAlign='center';g.textBaseline='middle';g.font='bold 25px Arial'
 g.fillStyle='#faba51';g.fillText(('CHAPTER  '+(n<17?3:n<23?4:5)+'      /      '+n+'      /      '+where).toUpperCase(),480,28)
 g.font='bold 23px Arial'; g.fillText(n===11||n===20?'DRIVE   /   FOLLOW THE LIGHTS':'LARRY\'S MIND',172,512,324)
 g.fillStyle='#fff3c4';g.fillText('[ E ]  SKIP',858,512)
 g.font='56px Impact'; g.strokeStyle='#0a0500';g.lineWidth=11;g.lineJoin='round';g.strokeText(name.toUpperCase(),480,100);g.fillText(name.toUpperCase(),480,100)
 return gfx('LMTAG'+n,sharp(g.canvas.toBuffer('image/png')))
}
async function venue(sheet){
 const sheetFile=source(sheet), {width:w,height:h}=await sharp(sheetFile).metadata()
 for(let i=0;i<6;++i){
  const n=11+sheet*2+Math.floor(i/3), sub='ABC'[i%3], key='LM'+n+sub
  const pic=await sharp(sheetFile).extract({left:Math.round(i%2*w/2)+4,top:Math.round(Math.floor(i/2)*h/3)+4,width:Math.floor(w/2)-8,height:Math.floor(h/3)-8}).removeAlpha().png().toBuffer()
  await sharp(pic).resize(384,192,{fit:'fill'}).png({palette:true,colours:255}).toFile(dest('textures',key))
  await sharp(pic).resize(768,384,{fit:'fill'}).png().toFile(dest('hires',key))
  if(sub===({11:'B',16:'A',20:'C',22:'C'}[n]||'A')){
    const view=await sharp(pic).resize(1024,344,{fit:'fill'}).png().toBuffer()
    const strip=await sharp(dest('graphics','LMROAD8')).extract({left:0,top:344,width:1024,height:196}).png().toBuffer()
    await gfx('LMROAD'+n,sharp({create:{width:1024,height:540,channels:3,background:'#10101b'}}).composite([{input:view,top:0,left:0},{input:strip,top:344,left:0}]))
    await title(n)
  }
 }
}
async function sprites(sheet){
 const file=source(sheet),{width:w,height:h}=await sharp(file).metadata()
 for(let i=0;i<8;i++){
  const arcade=sheet===8
  let left=Math.round(w*(i%4)/4),top=i<4?0:Math.round(h/2)
  let right=Math.round(w*(i%4+1)/4),bottom=i<4?Math.round(h/2):h
  if(arcade){
   if(i<4)bottom=400;else top=420
   if(i===6)right=1275
   if(i===7){left=1275;top=395}
  }
  let raw=await sharp(file).extract({left,top,width:right-left,height:bottom-top}).ensureAlpha().raw().toBuffer()
  let y0=bottom-top,y1=0
  for(let k=3;k<raw.length;k+=4){
   let y=Math.floor(k/4/(right-left))
   if(raw[k]<120)raw[k]=0
   else{raw[k]=255;y0=Math.min(y0,y);y1=Math.max(y1,y)}
  }
  let tile=sharp(raw,{raw:{width:right-left,height:bottom-top,channels:4}})
  if(arcade){
   await gfx('LMPIX'+i,tile.trim({threshold:8}).resize({width:200,height:200,fit:'inside'}))
  }else{
   await tile.extract({left:0,top:y0,width:right-left,height:y1-y0+1}).resize(176).png({palette:true}).toFile(dest('sprites',({6:'LMFI',7:'LMHR',10:'BOTX'})[sheet]+'ABCDEFGH'[i]+'0'))
  }
 }
}
async function gateway(){
 for(let f=0;f<8;f++){
  const g=canvas(180,228)
  g.translate(90,114);g.scale(.74,1)
  const halo=g.createRadialGradient(0,0,6,0,0,111)
  ;['#010319','#260670','#500cbd','#eb44ff','#fff4bf','#13d6ff','#130a6000'].forEach((c,i)=>halo.addColorStop([0,.35,.62,.74,.8,.83,1][i],c))
  g.fillStyle=halo;g.fillRect(-120,-114,240,228)
  for(let i=0;i<80;i++){
   const a=(i+f/8)*Math.PI/4+Math.floor(i/8)*.35, r=10+Math.floor(i/8)*9
   g.strokeStyle=['#41fff4','#fa7aff','#ffee9a','#a990ff'][i%4];g.lineWidth=i%3+1;g.beginPath();g.arc(0,0,r,a,a+.31);g.stroke()
  }
  g.scale(1/.74,1);g.textAlign='center';g.font='bold 24px Impact'
  g.fillStyle='#180625';g.fillRect(-54,-18,108,36);g.fillStyle=f<4?'#fff569':'#fffce0';g.fillText('1 PLAYER',0,8)
  await sharp(g.canvas.toBuffer('image/png')).png().toFile(dest('sprites','P1UP'+'ABCDEFGH'[f]+'0'))
 }
}
async function robot(){
 await sprites(10)
 // The launch cell contains a fully foreshortened missile. Crop it to
 // preserve the rubber highlight, ridges and nozzle flare in flight.
 const region=await sharp(source(10)).extract({left:0,top:640,width:238,height:247}).ensureAlpha().raw().toBuffer()
 for(let i=0;i<region.length;i+=4){
   const x=i/4%238,y=Math.floor(i/4/238)
   if((x<89 && y<132-x*.87) || (x>=89 && y<118-x*.72) || y>262-x*.19 || (x>145 && y>417-1.46*x))region[i+3]=0
 }
 for(const [j,ch] of [...'ABC'].entries()) {
  await sharp(region,{raw:{width:238,height:247,channels:4}}).resize(80).modulate({brightness:[1.05,1.45,1.2][j]}).png().toFile(dest('sprites','DKRK'+ch+'0'))
 }
}
async function run(){
 await robot()
 if(process.argv.includes('--bot'))return
 for(let i=0;i<6;i++) await venue(i)
 for(let i=6;i<=8;i++) await sprites(i)
 await gfx('LMPIER',sharp(source(9)).resize(1512,504))
 await gateway()
}
module.exports={title,gfx,canvas,dest}
if(require.main===module)run().catch(e=>{console.error(e);process.exitCode=1})
