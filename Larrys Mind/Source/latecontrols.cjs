// One-off art import. Run node latecontrols.cjs <control> <gate> <wall> <prop> <freight>
// with Sharp 0.34 and Windows fonts. Only the indexed results are build inputs.
const sharp = require('sharp'), path = require('node:path')
const [control,gate,wall,prop,freight] = process.argv.slice(2)
const dest = (dir,id) => path.join(__dirname,'indexed',dir,id+'.png')
const png = im => im.png().toBuffer()
const resize = (im,w,h) => im.resize(w,h,{fit:'fill'})
const svg = (w,h,s) => Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}">${s}</svg>`)
async function crop(sheet,cols,rows,i,pad=2) {
  const im=sharp(sheet),{width,height}=await im.metadata()
  return im.extract({left:Math.round(width*(i%cols)/cols)+pad,top:Math.round(height*Math.floor(i/cols)/rows)+pad,
    width:Math.floor(width/cols)-2*pad,height:Math.floor(height/rows)-2*pad})
}
async function save(name,data,w,h,m=2) {
  for(const [dir,k] of [['textures',1],['hires',m]]) {
    if(!k)continue
    await resize(sharp(data).removeAlpha(),w*k,h*k).png({palette:true,colours:256,dither:0,effort:8}).toFile(dest(dir,name))
  }
}
const red='#ff6047',green='#5dffc5',amber='#ffcc45',blue='#56d6ff',pink='#ff4870'
const face='#fff3d4'
async function letters(txt,col,max,high,font='Impact') {
  const name=font==='Impact'?'impact':'arialbd'
  const text={text:'<span foreground="'+col+'">'+txt+'</span>',font:font+' 92',fontfile:'C:/Windows/Fonts/'+name+'.ttf',rgba:true}
  const im=sharp({text}),meta=await im.metadata()
  const width=Math.round(Math.min(max,high*meta.width/meta.height))
  return {input:await png(resize(im,width,high)),width}
}
// Objects and labels are adjacent. Reading the action should not hide the device.
async function placard(id,index,title,action,accent,height=80,activated=false) {
  const h=height*2, w=256, side=Math.min(h,124), x=side+4
  const a=activated?green:accent, titleH=Math.round(h*.29), actionH=Math.round(h*.16)
  const panel=svg(w,h,`<defs>
    <linearGradient id="chrome" x1="0" y1="0" x2=".85" y2="1">
     <stop stop-color="#f7b96c"/><stop offset=".14" stop-color="#56403c"/><stop offset=".24" stop-color="#fdede1"/><stop offset=".38" stop-color="#705054"/><stop offset=".6" stop-color="#302435"/><stop offset=".87" stop-color="#e2b79f"/><stop offset="1" stop-color="#210f10"/>
    </linearGradient>
    <linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop stop-color="${a}" stop-opacity=".38"/><stop offset=".55" stop-color="${a}" stop-opacity=".04"/><stop offset=".56" stop-color="#05030f" stop-opacity=".8"/><stop offset="1" stop-color="${a}" stop-opacity=".17"/></linearGradient></defs>
    <rect width="100%" height="100%" fill="#110b19"/>
    <rect x="2" y="2" width="252" height="${h-4}" stroke="url(#chrome)" stroke-width="4" fill="none"/>
    <rect x="${x}" y="7" width="${w-x-7}" height="${h-14}" fill="url(#glass)"/>
    <path d="M${x+4} 12H245M${x+4} ${h-12}H245" stroke="${a}" stroke-width="4"/>
    <path d="M${x+3} ${Math.round(h*.59)}H245" stroke="url(#chrome)" stroke-width="3"/>`)
  const [file,n,i]=index>=16?[gate,3,index-16]:[control,4,index]
  const device=await png(resize(await crop(file,n,n,i),side,Math.min(h,side+20)))
  const layers=[{input:device,left:0,top:0}]
  if(h>side+20)layers[0].top=Math.round((h-side-20)/2)
  for(const [t,col,size,y] of [[title,activated?green:face,titleH,.35],[action,a,actionH,.74]]) {
    const r=await letters(t,col,w-x-20,size)
    layers.push({input:r.input,left:Math.round((x+w-r.width-7)/2),top:Math.round(h*y-size/2)})
  }
  await save(id,await png(sharp(panel).composite(layers)),128,height)
}
async function controls() {
  for(const [id,...fields] of [
    ['SAFE',3,'LOCKED','SHOOT SAFE',red,72],['LIFT',1,'FREIGHT','E  THE LOOP',green],
    ['COPY',2,'COPY','E  × 80',green],['PLUG',0,'POWER','E  PLUG IN',amber],
    ['PULL',4,'STOP','E  PULL CORD',red],['PIER',24,'NAVY PIER','E  GET OFF',green],
    ['FOCUS',5,'FOCUS','E  AIM BEAM',amber],['KILL',6,'ON AIR','E  CUT FEED',red],
    ['HR',7,'CORPORATE','E  LINE ONE',green],['SLAM',7,'HANG UP','E  SLAM IT',red],
    ['BUSY',10,'BUSY','STAY ON THE LINE',red],['GOLD',9,'PICK UP','E  FREE CALL',amber],
    ['TRAIN',1,'THE LOOP','E  TO TRAIN',green],
    ...[1,2,3].map(i=>['LINE'+i,8,'LINE '+i,'E  UNPLUG',red])]) await placard('C3'+id,...fields)
  for(const [id,i,title,action,color,status] of [
    ['TXHOR',12,'HORROR','E  RETURN',pink,'CHECKED IN'],['TXSCI',12,'SCI-FI','E  RETURN',blue,'CHECKED IN'],
    ['TXMIX',14,'MIXER','E  POWER',amber,'LIVE'],['TXLIVE',13,'ON AIR','E  BROADCAST',pink,'LIVE'],
    ['TXMUTE',11,'MONO','E  CUT FEED',blue,'MUTED'],['TXEXIT',1,'EXIT','E  LEAVE',green],
    ['TXPLAY',15,'PLAY','E  SECRET',pink],['HCEXIT',1,'EXIT','E  LEAVE',green],
    ['HCBAR',23,'LANES','09 – 17',blue]
  ]){
    await placard(id,i,title,action,color,id.startsWith('HC')?48:64)
    if(status)await placard(id+'ON',i,status,'OK',green,64,true)
  }
}
async function signs(){
  for(const [id,title,sub,color,h=80] of [
    ['C3BRD','Board  →','Clark  /  Lake','#b21835'], ['C3LOOP','The Loop','Eastbound  →','#11624e'],
    ['C3CLRK','Clark','Red Line','#b21835',56],['C3LAKE','Lake','Red Line','#b21835',56],
    ['C3BOTH','Freight  →','←  Copy Room','#315270',72],['C3SALE','Sample Sale','Air tools  →','#ad381c']
  ]){
    const height=h*2
    const base=svg(256,height,`<defs><linearGradient id="edge" x1="0" y1="0" x2=".25" y2="1">
      <stop stop-color="#b59283"/><stop offset=".2" stop-color="#f9f8ec"/><stop offset=".26" stop-color="#99837c"/>
      <stop offset=".6" stop-color="#473942"/><stop offset=".9" stop-color="#f7e3b3"/><stop offset="1" stop-color="#3a2934"/></linearGradient>
      <linearGradient id="shine" x1="0" x2="1" y1=".2" y2=".7"><stop stop-color="#fff" stop-opacity=".2"/><stop offset=".6" stop-color="#000" stop-opacity=".05"/><stop offset="1" stop-color="#000" stop-opacity=".25"/></linearGradient></defs>
      <rect width="100%" height="100%" fill="url(#edge)"/><rect x="6" y="5" width="244" height="${height-10}" fill="#10141d"/>
      <rect x="8" y="7" width="240" height="${height*.55}" fill="${color}"/>
      <rect x="8" y="7" width="240" height="${height-14}" fill="url(#shine)"/>`)
    const layers=[]
    for(let [t,size,y] of [[title,.33,.32],[sub,.19,.77]]){
      const hh=Math.round(height*size),r=await letters(t,'#fffff4',218,hh,'Arial Bold')
      layers.push({input:r.input,left:17,top:Math.round(height*y-hh/2)})
    }
    await save(id,await png(sharp(base).composite(layers)),128,h)
  }
  await placard('C3WHEEL',24,'← MIDWAY','WHEEL + ARCADE',amber)
}
async function scenery(){
  // Upper door textures here are anchored at the sill. Keep text
  // below the shortest header and use extra neutral slats for the tallest.
  for(const [id,i,w,h,k,legend,baseline] of [
    ['TXDATE1',0,256,288,1.5],['TXDATE2',1,256,288,1.5],['TXDATE3',2,256,288,1.5],
    ['TXBLUE',3,256,212,1.5],['TXLOCK',5,256,280,1.5,'STANDBY',118],
    ['TXSTORE',4,256,208,0,'STAFF ONLY',110],['TXSTAGE',5,320,240,0,'EXIT',110],
    ['HCGATE',4,384,288,0,'EXIT',106],['HCARCADE',4,256,224,0,'ARCADE',109]
  ]){
    const im=resize(await crop(gate,3,3,i),w,h)
    if(legend){
      const p=legend==='ARCADE'?await png(resize(sharp(dest('textures','WMARCADE')),184,46)):null
      const label=await letters(legend,'#ffedb6',137,23)
      const backing=svg(166,42,'<rect width="166" height="42" rx="5" fill="#10151c" stroke="#df9a4f" stroke-width="5"/>')
      im.composite(p?[{input:p,left:(w-184)/2,top:baseline}]:[
        {input:backing,left:(w-166)/2,top:h-baseline},
        {input:label.input,left:Math.floor((w-label.width)/2),top:h-baseline+9}])
    }
    await save(id,await png(im),w,h,k)
  }
  const emblem=await png(resize(await crop(gate,3,3,6),256,256))
  // Use just the top course of bricks above the single hidden star.
  const brick=await png(sharp(emblem).extract({left:0,top:0,width:256,height:36})
    .extend({top:92,bottom:0,left:0,right:0,extendWith:'mirror'}))
  await save('C3STAR',await png(sharp(emblem).extend({top:128,bottom:0,left:0,right:0})
    .composite([{input:brick,left:0,top:0}])),128,192)
  for(const [id,i,w,h] of [
    ['HCLANE',0,704,192],['HCCTR',1,218,36],['HCGRID',2,744,224],['HCLNGE',3,704,224],
    ['HCSTORE',4,712,208],['HCVHS',5,422,83],['HCTVW',6,712,208],['HCCRT',7,304,64]
  ]){
    const left=i%2?891:4, top=[4,239,456,685][i>>1], bottom=[224,446,670,883][i>>1]
    const data=await png(sharp(wall).extract({left,top,width:876,height:bottom-top}))
    await save(id,data,w,h,0)
  }
}
async function sprites(){
  // Frame sizes include transparent padding. Build.py sets the foot anchors.
  const tiles=[[54,0,326,410],[470,0,320,410],[950,0,204,410],
    [7,418,403,395],[426,418,403,395],[950,418,196,395],
    [62,817,306,437],[474,817,306,437],[872,817,348,437]]
  for(const [id,frames,w,h,W,H] of [
    ['C3SF',[0,0,1,1],82,88,74,88],['C3ST',[5],62,180,62,174],
    ['HCPR',[3,3,4,4],96,107,92,96],['HCSP',[6,6,7],80,114,80,114],
    ['HCRM',[2,2],92,106,49,91],['HCBO',[8,8,8],96,104,83,94]
  ])for(const [j,i] of frames.entries()){
    const [left,top,width,height]=tiles[i]
    const im=sharp(prop).extract({left,top,width,height})
    const {data,info}=await resize(im,W,H).ensureAlpha().raw().toBuffer({resolveWithObject:true})
    for(let k=0;k<data.length;k+=4){
      data[k+3]=data[k+3]>=124?255:0
      const red=data[k]>data[k+1]*1.6 && data[k]>data[k+2]*1.45
      const made=id==='HCBO'&& j===2 && Math.floor(k/4/W)<H*.34
      if(made && red) [data[k],data[k+1],data[k+2]]=[35,235,108]
      else if(j===1 && red)data[k+1]=Math.min(255,data[k+1]+data[k]*.36)
      else if((j===1||j===3)&&id==='HCPR' && data[k+1]>data[k]*1.6)data[k+1]*=.8
    }
    const extraW=w-W,extraH=h-H
    await sharp(data,{raw:info}).extend({left:Math.floor(extraW/2),right:Math.ceil(extraW/2),top:extraH,bottom:0,background:'#0000'})
       .png({palette:true,colours:256,dither:0}).toFile(dest('sprites',id+'ABCD'[j]+'0'))
  }
}
async function transport(){
  for(const [id,i,w,h] of [['C3CRATE',0,128,92],['C3SKID',0,128,60],['C3LID',1,128,128],
      ['C3CAR',2,256,224],['C3OFFICE',3,192,256],['C3LOBBY',3,256,224]]) {
    await save(id,await png(await crop(freight,2,2,i)),w,h,0)
  }
  const shutter=await png(await crop(gate,3,3,4))
  await save('C3DOCK',shutter,256,224,0)
  // The pier shutter has one indoor approach and a tall open sky face.
  const base=await png(resize(sharp(shutter),256,144))
  const trim=await png(resize(sharp(dest('textures','ILPLANK')),256,304))
  await save('C3KIOSK',await png(sharp(base).extend({top:304,bottom:0,left:0,right:0})
    .composite([{input:trim,left:0,top:0}])),256,448,0)
}
async function main(){
  await transport()
  await controls()
  await signs()
  await scenery()
  await sprites()
}
main().catch(e=>{console.error(e);process.exitCode=1})
