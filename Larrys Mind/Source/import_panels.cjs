// Import the two supplied texture atlases. Only needed when changing the art.
// node import_panels.cjs path/to/woodfield1.png path/to/rotaryfest.png
// Requires sharp. The PNGs in indexed/ are the build inputs.
const sharp = require('sharp');
const path = require('node:path');
const [wood,fest] = process.argv.slice(2);
const output = path.join(__dirname,'indexed','textures');
const crops = {};
function rect(file,x,y,w,h) {return [file,{left:x,top:y,width:w,height:h}]}
const mallRows = [2,208,412,616,820,1022];
['SEARS','JCP','FIELD','NORD','LORD','KB','EB','RADIO','BOOK','CAFE'].forEach((name,i)=>{
  const row=Math.floor(i/2);
  crops[name]=rect(wood,i%2?770:2,mallRows[row],764,mallRows[row+1]-mallRows[row]-3);
});
['BEEF','CAKE','LEMO','TIX','WIN','BEER','GAME','TOY','CD','ROSE','SHELF','TV'].forEach((name,i)=>{
  const c=i%3,r=Math.floor(i/3),x=[7,306,607],y=[20,170,320,470],end=[301,599,898];
  crops[name]=rect(fest,x[c],y[r],end[c]-x[c],[147,146,144,144][r]);
});
function fascia(w,h,woodTone) {
  const rgb=Buffer.alloc(w*h*3);
  const base=woodTone?[59,40,37]:[92,72,65];
  for (let y=0;y<h;y++)for(let x=0;x<w;x++) {
    let v=((x*193+y*317+x*y%337)%13)-6;
    const a=x%57,b=y%38;
    if(!a||!b)v-=32;
    if(a===1||b===1)v+=19;
    if(y===h-4||y===h-8)v+=64;
    if(y>h-4)v-=26;
    for(let ch=0;ch<3;ch++)rgb[(y*w+x)*3+ch]=Math.max(0,base[ch]+v);
  }
  return {input:rgb,raw:{width:w,height:h,channels:3}};
}
async function panel(key,tile,w,h,artH=h,band=0) {
  const [src,box]=crops[tile];
  const front=await sharp(src).extract(band?{...box,height:band}:box).resize(w,artH,{fit:'fill',kernel:'lanczos3'}).removeAlpha().png().toBuffer();
  let result=sharp(front);
  if(artH<h) {
    const frame=fascia(w,h,src===fest);
    result=sharp(frame.input,{raw:frame.raw}).composite([{input:front,left:0,top:src===fest?0:h-artH}]);
  }
  await result.png({compressionLevel:9}).toFile(path.join(output,key+'.png'));
}
async function main() {
  for(const [file,w,h] of [[wood,1536,1024],[fest,919,631]]) {
    const info=await sharp(file).metadata();
    if (info.width!==w||info.height!==h)throw Error('Unexpected atlas dimensions for '+file);
  }
  // Sizes are wall lengths and visible spans in map units. Shop fascias fill
  // tall wall sections without stretching the mannequins to two-storey height.
  const stores=[
    ['WSSEARS','SEARS',456,272,151],['WSJCP','JCP',456,272,151],
    ['WSFIELD','FIELD',512,216,157],['WSNORD','NORD',528,144],
    ['WSLORD','LORD',624,176],['WSLORDH','LORD',208,48,48,65],
    ['WSKB','KB',544,130],['WSEB','EB',628,130],
    ['WSRADIO','RADIO',260,144,94],['WSBOOK','BOOK',304,272,106],
    ['WSBOOK2','BOOK',348,272,112],['WSCAFE','CAFE',454,156,137],
    ['WSTOYS','KB',456,60,60,68],['WSGAME','EB',456,60,60,68],
    ['WSKBEND','KB',658,142],['WSEBEND','EB',577,142]
  ];
  for(const spec of stores)await panel(...spec);
  for(const name of ['BEEF','CAKE','LEMO','TIX','WIN']) {
    await panel('FS'+name,name,252,117);
    if(name!=='TIX')await panel('FT'+name,name,132,104,68);
  }
  await panel('FSBEER','BEER',330,154);
  await panel('FSROSE','ROSE',224,128,112);
  await panel('FSTV','TV',144,72);
  for(const name of ['GAME','TOY','CD','SHELF'])await panel('FS'+name,name,120,117,61);
  // Keep the full-size lettering and detail at close range. The texture
  // underneath each override defines the physical size of the panel.
  const hires=path.resolve(output,'../hires');
  require('node:fs').mkdirSync(hires,{recursive:true});
  async function hd(name,file,box){
    await sharp(file).extract(box).removeAlpha().png().toFile(path.join(hires,name+'.png'));
  }
  for(const [name,tile,w,h,artH=h,band=0] of stores) {
    if(h!==artH)continue;
    const [file,box]=crops[tile];
    await hd(name,file,band ? {...box,height:band} : box);
  }
  // Unlettered stock inside the walk-in shops and along shelf fronts.
  for(const [name,left,top,width,height] of [
    ['WFBOOK',130,891,161,125],['WFCRT',1021,708,212,104],
    ['WFSHELF',1304,494,183,111],['WFBOX',474,711,154,96]
  ])await hd(name,wood,{left,top,width,height});
  console.log('Imported 10 Woodfield storefronts and 12 Rotary Fest panels.');
}
main().catch(e=>{console.error(e);process.exitCode=1});
