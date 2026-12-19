// Offline atlas importer. Run with node import_scenery.cjs path/to/atlases
// Requires sharp. The normal build uses the checked-in run-time textures.
// Keep the logical wall size independent from the artwork's resolution.
const sharp=require('sharp'),fs=require('node:fs'),path=require('node:path');
const src=process.argv[2], dest=path.join(__dirname,'indexed');
const out=(folder,id)=>path.join(dest,folder,id+'.png');
fs.mkdirSync(path.join(dest,'hires'),{recursive:true});
const seen=new Set();
async function tile(sheet,i,r) {
  const wide=['arrivals','landmarks','route','airport2','convention'].includes(sheet);
  const nx=wide?2:3, ny=wide?4:3;
  const s=sharp(path.join(src,sheet+'.png'));
  const {width,height}=await s.metadata();
  if(width!==1254||height!==1254)throw Error('Expected a square 1254 atlas for '+sheet);
  const top=Math.round(Math.floor(i/nx)*height/ny)+3,left=(i%nx)*width/nx+3;
  let box={top,left,width:width/nx-6,height:Math.floor(height/ny)-6};
  if(r)box={left:left+r[0],top:top+r[1],width:r[2],height:r[3]};
  return s.extract(box).removeAlpha().png().toBuffer();
}
async function wall(id,data,w,h) {
  if(seen.has(id))throw Error('Repeated '+id);
  seen.add(id);
  const target=out('textures',id);
  let meta=fs.existsSync(target)?await sharp(target).metadata():{};
  if(!w && !meta.width)throw Error('Missing original '+id);
  if(w && (w!==meta.width || h!==meta.height || ['EGMART','EGGAS','LOBIAS','RFTRAIN','MTLION','MTENTRY','MTIRON','BWPICNIC','LODECK','LOP1'].includes(id)))
    await sharp(data).resize(w,h,{fit:'fill'}).png().toFile(target);
  await sharp(data).png({compressionLevel:8}).toFile(out('hires',id));
}
async function atlas(sheet,keys) {
  for(let [i,row] of keys.entries()) {
    if(!row)continue;
    let [name,w,h,clip]=typeof row==='string'?[row]:row;
    await wall(name,await tile(sheet,i,clip),w,h);
  }
}
async function run(){
  const perimeter=path.join(src,'perimeter.png');
  if(fs.existsSync(perimeter)){
    const sheet=sharp(perimeter);
    const {width,height}=await sheet.metadata();
    for(const [i,id] of ['LMCEDAR','LMYARD'].entries()){
      const panel=sheet.clone().extract({left:0,top:Math.floor(i*height/2)+3,width,height:Math.floor(height/2)-6});
      for(const [folder,w] of [['textures',i?176:144],['hires',i?704:576]]){
        await panel.clone().resize(w,w/2,{fit:'fill'}).png({palette:true,colours:256,dither:0}).toFile(out(folder,id));
      }
      seen.add(id);
    }
  }
  await atlas('landmarks',['RFENTRY',['RFSCHOOL',432,226],['EGGAS',250,120],'LMCLOSD',
    'FSTIX',null,['WFENT',208,128],'ILPARK']);
  await wall('RFTRAIN',await tile('landmarks',5),402,184);
  await wall('RFTIX',await tile('landmarks',4));
  await wall('LMGASS',await tile('landmarks',2,[0,8,621,74]),320,48);
  await atlas('airport',[['OHWALL',128,128],['OHGLASS',256,128],['OHWIND',256,192],
    'OHSHELF','OHBARW','OHJDOOR',['OHWALL2',128,128],'OHFLAP','OHNEON']);
  await atlas('airport2',[['OHFIDS',512,168],'OHXRAY',['OHSEATS',128,32,[0,104,621,200]],
    ['OHCART',96,44],['OHCNTR',192,44,[0,66,621,236]],['OHPOD',128,44,[0,70,621,234]],'OHCKPT','OH737']);
  await atlas('hotel',[['ROHOTEL',256,256],['ROREVOL',256,128],['ROWALL',304,288],
    'ROELEV','ROSUITW','ROSOFA',['ROBALLW',192,144],['ROKITW',160,128],'ROKITD']);
  await wall('ROHWALL',await tile('hotel',2),192,144);
  await wall('ROTOWER',await tile('hotel',0),256,256);
  await atlas('convention',['ROBTH1','ROBTH2','ROBTH3','ROBTH4','ROBTHC','ROVEGAS','LMGAME0','LMGAME1']);
  await atlas('castle',[['MTCASTL',384,384],'MTSIGN','MTDOOR','MTDUNG','MTTHRON',
    ['MTSTALL',128,128],'MTCASE','MTRACK','RFCURT']);
  await wall('MTSTONE',await tile('castle',0));
  await atlas('outdoor',[['BWTREES',512,384],['BWSHAK',160,128],'BWJOHND',
    ['BWBARN',128,128],'BWIVY','ILPLANK',['EGMART',240,148],'ILCARGO',['LMSTORE',250,120]]);
  await atlas('office',[['LOGLASS',512,256],'LOCOPY',['LOCUBE',128,64],['LORACK',128,128],
    ['LOWOOD',192,128],null,['LOWALL',128,128],['LOBIAS',224,112],['LXSMOK',256,256]]);
  await atlas('mine',['RMROCK','RMPIPE',null,'LMSHUT','LMGRATE',null,['RMSAND',128,128],'RMDECK',null]);
  await wall('LXSAND',await tile('mine',6));
  await wall('LXROCK',await tile('mine',0));
  await atlas('route',[null,null,null,null,'BWGARG',null,'LOLOBY','ROBANR']);
  await atlas('arrivals',[['ROSHOT',384,72,[0,49,621,209]],['MTENTRY',512,256],['MTIRON',512,128],
    null,['BWPICNIC',768,248,[0,0,621,222]],['LOP1',224,112],
    ['LODECK',256,112],['BWOFFC',440,260]]);
  const lion=await tile('arrivals',3,[112,0,395,307]);
  const pier=await sharp(await tile('castle',0)).resize(395,592,{fit:'fill'}).composite([{input:lion,top:145,left:0}]).png().toBuffer();
  await wall('MTLION',pier,256,384);
  // Make the park logo sit in the forest backdrop with the tree trunks below it.
  const trees=await tile('outdoor',0),logo=await tile('route',3);
  const park=await sharp(trees).resize(512,768,{fit:'fill'}).composite([
    {input:await sharp(logo).resize(512,264,{fit:'fill'}).png().toBuffer(),left:0,top:420}
  ]).png().toBuffer();
  await wall('BWGROVE',park);
  // The three signs have separate frames on one roadside actor.
  const pole=await sharp(out('sprites','BWSDC0')).resize(364,440,{fit:'fill'}).png().toBuffer();
  for (const [i,n] of [[0,'A'],[1,'B'],[2,'D'],[7,'E']]) {
    let face=await sharp(await tile(i===7?'landmarks':'route',i)).resize(352,172,{fit:'fill'}).png().toBuffer();
    await sharp(pole).composite([{input:face,left:6,top:8}]).png().toFile(out('sprites','BWSD'+n+'0'));
  }
  // The shot pans over each venue behind the existing animated Tempo.
  // Keep the 344px curb and the foreground lane in their original positions.
  for (let [atlas,first,edges] of [['village',2,[0,418,810,1254]],['city',5,[0,240,482,724]],['sequel',8,[0,241,483,724]]]){
    const sheet=path.join(src,atlas+'.png');
    const meta=await sharp(sheet).metadata();
    for(let i=0;i<3;i++){
      const level=first+i,top=level<5?82:126;
      const trim=level===5?352:level===7?300:level===9?220:0;
      const still=await sharp(sheet).extract({left:trim,top:edges[i]+3,width:meta.width-2*trim,height:edges[i+1]-edges[i]-6})
        .resize(1024,344-top,{fit:'fill'}).png().toBuffer();
      const file=out('graphics','LMROAD'+level);
      const road=await sharp(file).extract({left:0,top:344,width:1024,height:196}).png().toBuffer();
      const canvas=sharp({create:{width:1024,height:540,channels:3,background:'#10101b'}});
      const picture=await canvas.composite([{input:still,top,left:0},{input:road,top:344,left:0}]).png().toBuffer();
      fs.writeFileSync(file,picture);
    }
  }
  console.log(seen.size+' detailed surfaces imported and four road signs.');
}
run().catch(e=>{console.error(e);process.exitCode=1});
