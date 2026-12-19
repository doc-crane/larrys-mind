// Import the chapter's venue and character masters. The regular build uses indexed/.
const sharp=require('sharp'),path=require('node:path')
const {title,gfx,canvas,dest}=require('./afterhours.cjs')
const source=i=>path.resolve(process.argv[2],'txart'+i+'.png')
const names=[['Midnight Grill','Order 69'],['Video Hell','Return both tapes'],['The Empty Bottle','Sound check'],['Dead Air','101.9 FM'],['Tracking Error','Secret broadcast']]
const tex=(key,pic,w,h)=>sharp(pic).resize(w,h,{fit:'fill'}).png({palette:true,colours:255,dither:0}).toFile(dest('textures',key))
const draw=g=>g.canvas.toBuffer('image/png')
function print(g,s,y,size,width,color){
 g.font=size+'px Impact';g.fillStyle=color;g.lineWidth=5;g.lineJoin='round';g.strokeStyle='#090811'
 g.textAlign='center';g.textBaseline='middle'
 g.strokeText(s,g.canvas.width/2,y,width);g.fillText(s,g.canvas.width/2,y,width)
}
async function board(id,text,sub,c,door=false){
 const w=512,h=256,g=canvas(w,h),light=g.createLinearGradient(0,0,0,h)
 for(const [n,k] of [[0,'#393641'],[.18,'#141222'],[.77,'#060810'],[1,'#352c39']]) light.addColorStop(n,k)
 g.fillStyle=light;g.fillRect(0,0,w,h)
 for(let i=4;i<256;i+=6){g.fillStyle='#fff1';g.fillRect(0,i,w,2)}
 for(let i=0;i<2;i++) {
  g.strokeStyle=c;g.shadowBlur=13;g.shadowColor=c;g.lineWidth=i?3:6;let b=10+11*i
  g.strokeRect(b,b,w-2*b,h-2*b)
 }
 for(let y of [16,240])for(let x=32;x<w-24;x+=28){g.fillStyle='#fffdd1';g.beginPath();g.arc(x,y,3,0,Math.PI*2);g.fill()}
 if(id.startsWith('TXDATE')){
  g.fillStyle=c
  for(let x of [106,406]){
   g.beginPath();g.moveTo(x,166);g.bezierCurveTo(x-104,72,x-21,50,x,97)
   g.bezierCurveTo(x+21,50,x+104,72,x,166);g.fill()
  }
 }
 print(g,text,sub?101:124,sub?105:154,432,sub?'#fff7de':c)
 if(sub)print(g,sub,191,52,415,c)
 let pic=draw(g)
 if(door){
  const t=canvas(w,576)
  for(let y=0;y<320;y+=32){
   const slat=t.createLinearGradient(0,y,0,y+32)
   for(const [n,k] of [[0,'#090914'],[.09,'#666070'],[.22,'#433f50'],[.8,'#242033'],[1,'#090914']])slat.addColorStop(n,k)
   t.fillStyle=slat;t.fillRect(0,y,w,32)
   for(const x of [12,w-20]){t.fillStyle='#171621';t.fillRect(x-4,y,16,32);t.fillStyle=c;t.fillRect(x,y+8,8,16)}
  }
  t.drawImage(g.canvas,0,320)
  pic=draw(t)
 }
 await tex(id,pic,door?256:128,door?288:64)
 await sharp(pic).png().toFile(dest('hires',id))
}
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
 const mint='#48ffb5',ice='#4ad8ff',pink='#ff4278',yellow='#ffbf2e'
 for(const [id,text,sub,color,on] of [['TXHOR','HORROR','E   RETURN',pink,'CHECKED IN'],['TXSCI','SCI-FI','E   RETURN',ice,'CHECKED IN'],
   ['TXMIX','MIXER','E   POWER',yellow,'LIVE'],['TXLIVE','ON AIR','E   BROADCAST',pink,'LIVE'],['TXMUTE','MONO','E   CUT FEED',ice,'MUTED']]){
  await board(id,text,sub,color);await board(id+'ON',on,'OK',mint)
 }
 await board('TXEXIT','EXIT','E   LEAVE',mint)
 await board('TXPLAY','PLAY','E   SECRET',pink)
 await board('TXLOCK','STANDBY','STAFF ONLY',yellow,true)
 await board('TXBLUE','KITCHEN','E   BLUE PASS',ice,true)
 for(const [i,color] of [pink,ice,yellow].entries())await board('TXDATE'+(i+1),String(i+1),'',color,true)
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
