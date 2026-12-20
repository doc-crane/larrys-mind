// Import the chapter's venue and character masters. The regular build uses indexed/.
const sharp=require('sharp'),path=require('node:path')
const {title,gfx,canvas,dest}=require('./afterhours.cjs')
const source=i=>path.resolve(process.argv[2],'txart'+i+'.png')
const names=[['Midnight Grill','Order 69'],['Video Hell','Return both tapes'],['The Empty Bottle','Sound check'],['Dead Air','101.9 FM'],['Tracking Error','Secret broadcast']]
const tex=(key,pic,w,h)=>sharp(pic).resize(w,h,{fit:'fill'}).png({palette:true,colours:255,dither:0}).toFile(dest('textures',key))
const draw=g=>g.canvas.toBuffer('image/png')
// Control and door art lives in latecontrols.cjs.
async function main(){
 const keys=['LM23A','LM23B','LM23C','LM24A','LM24B','LM24C','TXFLY','TXDECK',
             'LM25A','LM25B','LM25C','LM26A','LM26B','LM26C','LM27A','LM27B']
 const road=await sharp(dest('graphics','LMROAD8')).extract({left:0,top:344,width:1024,height:196}).png().toBuffer()
 for(let i=0;i<16;i++){
  const sheet=sharp(source(i>>3)),{width:w,height:h}=await sheet.metadata(),key=keys[i]
  const pic=await sheet.extract({left:Math.round((i%2)*w/2)+3,top:Math.round((i%8>>1)*h/4)+3,width:Math.floor(w/2)-6,height:Math.floor(h/4)-6}).removeAlpha().png().toBuffer()
  await tex(key,pic,384,192)
  await sharp(pic).resize(768,384,{fit:'fill'}).toFile(dest('hires',key))
  if(key==='TXDECK')await tex('LM27C',pic,384,192)
  if(key.endsWith('A')){
   const n=Number(key.slice(2,4)),view=await sharp(pic).resize(1024,344,{fit:'fill'}).png().toBuffer()
   await gfx('LMROAD'+n,sharp({create:{width:1024,height:540,channels:3,background:'#080814'}}).composite([{input:view,top:0,left:0},{input:road,top:344,left:0}]))
   await title(n,names[n-23])
  }
 }
 const pink='#ff4278'
 const g=canvas(128,128)
 for(let i=0;i<8;i++)for(let j=0;j<8;j++){g.fillStyle=(i+j)%2?'#14242c':'#d9cebb';g.fillRect(i*16,j*16,16,16);g.strokeStyle='#524d53';g.strokeRect(i*16,j*16,16,16)}
 await tex('TXCHECK',draw(g),128,128)
 for(let i=0;i<3;i++){
  let c=canvas(112,112)
  c.shadowBlur=9;c.shadowColor=pink
  for(let j=0;j<3;j++){c.lineWidth=4;c.strokeStyle=[pink,'#fc6e30','#fff5cd'][j];c.beginPath();c.arc(56,56,41-10*j+i*3,0,Math.PI*2);c.stroke()}
  await sharp(draw(c)).png().toFile(dest('sprites','TXFX'+'ABC'[i]+'0'))
 }
 const sheet=sharp(source(2)),{width:w,height:h}=await sheet.metadata()
 for(let i=0;i<8;i++){
  const left=Math.round(i%4*w/4),top=Math.round((i>>2)*h/2),width=Math.floor(w/4),height=Math.floor(h/2)
  const data=await sheet.clone().extract({left,top,width,height}).ensureAlpha().raw().toBuffer()
  for(let j=3;j<data.length;j+=4)data[j]=data[j]<128?0:255
  let tile=await sharp(data,{raw:{width,height,channels:4}}).resize(188).raw().toBuffer({resolveWithObject:true})
  for(let j=3;j<tile.data.length;j+=4)tile.data[j]=tile.data[j]<128?0:255
  await sharp(tile.data,{raw:tile.info}).png({palette:true,colours:255,dither:0}).toFile(dest('sprites','TXDJ'+'ABCDEFGH'[i]+'0'))
 }
}
main().catch(e=>{console.error(e);process.exitCode=1})
