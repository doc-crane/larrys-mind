// Offline, with sharp 0.34. Run node terminal.cjs checkin.png lobby.png locks.png fixtures.png props.png
// The game loads the finished indexed assets. Original sheets stay outside the project.
const sharp=require('sharp'), path=require('node:path');
const [checkin,lobby,locks,fixtures,props]=process.argv.slice(2);
const tile=(src,left,top,width,height)=>sharp(src).extract({left,top,width,height});
const png=(im,w,h)=>im.resize(w,h,{fit:'fill'}).removeAlpha().png().toBuffer();
async function write(id,im,w,h,scale=2) {
  const high=await png(im,w*scale,h*scale);
  for(const [folder,size] of [['textures',1],['hires',scale]]) {
    await sharp(high).resize(w*size,h*size).png({palette:true,colours:256,dither:0,compressionLevel:9})
      .toFile(path.join(__dirname,'indexed',folder,id+'.png'));
  }
}
function svg(w,h,content) {
  return Buffer.from('<svg width="'+w*3+'" height="'+h*3+'" viewBox="0 0 '+w+' '+h+'" xmlns="http://www.w3.org/2000/svg">'+content+'</svg>');
}
async function furnishings() {
  for(const [i,id] of ['OHKEYB','OHKEYY','OHKEYR','ROKEYB','ROKEYY','ROKEYR'].entries()){
    await write(id,tile(locks,3+i%2*627,[3,421,839][Math.floor(i/2)],621,411),128,128,3);
  }
  await write('OHUNITED',tile(checkin,2,1,1250,430),512,168);
  await write('OHPOSTER',tile(checkin,2,433,1250,404),512,168);
  await write('OHAGENT',tile(checkin,1,839,1252,414),512,120);
  await write('OHCHECK',tile(checkin,365,980,842,271),224,44);
  await write('OHTUG',tile(fixtures,3,100,618,286),115,40,3);
  await write('OHTUGEND',tile(fixtures,633,40,614,345),64,40,3);
  await write('ROSVCD',tile(fixtures,3,396,620,383),256,112);
  await write('ROREGD',tile(fixtures,3,789,620,461),128,44,3);
  await write('ROBARW',tile(fixtures,632,786,618,465),224,224);
  await write('RODESK',tile(lobby,2,459,1250,367),160,44,3);
  await write('ROBARF',tile(lobby,2,837,1250,414),160,44,3);
  await write('OHBARF',tile(lobby,2,837,1250,414),160,44,3);
  const keys=await png(tile(lobby,2,1,1250,454),1280,488);
  const base=await png(tile(lobby,2,458,1250,367),1280,88);
  const reception=sharp({create:{width:1280,height:576,channels:3,background:'#240e12'}})
    .composite([{input:keys,left:0,top:0},{input:base,left:0,top:488}]);
  await write('ROKEYS',reception,640,288);
  for(const [id,label] of [['ROCARP','14'],['RORETURN','L']]) {
    const plate=await png(tile(fixtures,634,395,610,380),153,96);
    const digit=svg(51,32,'<text x="19" y="18.5" font-size="8" font-weight="bold" font-family="Arial" text-anchor="middle" fill="#361602">'+label+'</text>');
    const steel=await png(sharp(path.join(__dirname,'indexed/textures/ROCARW.png')),153,384);
    const panel=sharp(steel).composite([{input:plate,left:0,top:188},{input:digit,left:0,top:188}]);
    await write(id,panel,51,128,3);
  }
}
const icons={
 bag:'M-12 -6H12V10H-12ZM-5 -6V-11H5V-6M-8 -6V10M8 -6V10',
 air:'M0 -13V11M-12 3L0 -4L12 3M-5 12L0 9L5 12',
 check:'M-11 0L-3 8L12 -9',
 shop:'M-10 -4H10L12 11H-12ZM-5 0V-6A5 5 0 0 1 5 -6V0',
 up:'M0 12V-11M-10 -1L0 -11L10 -1',
 left:'M12 0H-11M-1 -10L-11 0L-1 10',
 right:'M-12 0H11M1 -10L11 0L1 10',
 stair:'M-12 6H-6L6 -6H12M-12 11H-4L8 -1H12M-4 2V-4M-4 -9V-10',
 ticket:'M-12 -7H12V-2Q7 0 12 2V7H-12V2Q-7 0 -12 -2ZM5 -7V7',
};
async function sign(id,w,label,symbol,arrow) {
  const hotel=id.startsWith('RO'), ink=hotel?'#ffe6a2':'#f8fcff';
  const colors=hotel?['#4a2308','#f8b950','#fff3bc','#955421','#341200','#aa6723']:['#1d243a','#bcc6d5','#f6f4fc','#667189','#20202b','#8796ac'];
  const edge=colors.map((c,i)=>'<stop offset="'+i/5+'" stop-color="'+c+'"/>').join('');
  const face=hotel?['#270915','#782325','#370914']:['#08162c','#154980','#071d4c'];
  const pict=(name,x)=>name?'<g transform="translate('+x+' 24)"><rect x="-17" y="-17" width="34" height="34" rx="3" fill="'+(hotel?'#46121c':'#002451')+'" stroke="'+ink+'"/><path d="'+icons[name]+'" fill="none" stroke="'+ink+'" stroke-width="'+(['air','up','left','right','check'].includes(name)?3.6:2.2)+'" stroke-linejoin="round" stroke-linecap="round"/></g>':'';
  const first=arrow==='left'?arrow:symbol,last=arrow==='left'?symbol:arrow;
  const bg=svg(w,48,`<defs><linearGradient id="edge">${edge}</linearGradient>
  <linearGradient id="face" x2="0" y2="1"><stop stop-color="${face[0]}"/><stop offset=".38" stop-color="${face[1]}"/><stop offset="1" stop-color="${face[2]}"/></linearGradient></defs>
  <rect width="${w}" height="48" fill="#090a12"/>
  <rect x="1" y="1" width="${w-2}" height="45" fill="url(#edge)"/>
  <rect x="5" y="3" width="${w-10}" height="40" fill="url(#face)" stroke="#191013"/>
  <path d="M7 5h${w-14} M7 42h${w-14}" stroke="${hotel?'#f8bd66':'#79a9de'}" stroke-width=".7"/>
  ${[3,w-3].map(x=>[7,40].map(y=>'<circle cx="'+x+'" cy="'+y+'" r="1" fill="#242226" stroke="#e8ebf2" stroke-width=".4"/>').join('')).join('')}
  ${pict(first,27)}${pict(last,w-27)}
  ${hotel&&!arrow?[17,w-17].map(x=>'<path d="M'+x+' 11l6 13-6 13-6-13Z" fill="#deae56"/>').join(''):''}`);
  const text=svg(660,48,`<text x="9" y="35" font-family="${hotel?'Georgia':'Arial'}" font-weight="bold" font-size="32" fill="${ink}">${label}</text>`);
  const {data,info}=await sharp(text).trim({threshold:2}).png().toBuffer({resolveWithObject:true});
  const l=first?51:30,r=last?51:30;
  const tw=Math.min((w-l-r)*3,Math.round(info.width*84/info.height)),th=Math.min(84,Math.round(tw*info.height/info.width*1.13));
  const letters=await pngAlpha(data,tw,th);
  const left=Math.round((w+l-r)*1.5-tw/2),top=Math.round((140-th)/2);
  const shadow=await sharp(letters).linear([0,0,0,1],[10,5,12,0]).png().toBuffer();
  const combined=await sharp(bg).composite([{input:shadow,left:left+3,top:top+4},{input:letters,left,top}]).png().toBuffer();
  await write(id,sharp(combined),w,48);
}
const pngAlpha=(data,w,h)=>sharp(data).resize(w,h,{fit:'fill'}).png().toBuffer();
async function run() {
  await keynote(); if(checkin)await furnishings(); if(props)await details(props);
  for(const row of [
    ['OHSCLM',256,'Baggage Claim','bag'],['OHSARR',256,'Arrivals','air'],
    ['OHSTKU',384,'Ticketing  /  All Gates','stair','up'],['OHSTKT',256,'Ticketing','ticket'],
    ['OHSSEC',256,'Security','check','up'],['OHSCLD',384,'Baggage Claim','stair','up'],
    ['OHSGTS',256,'Gates B + C','air','up'],['OHSB',512,'Concourse B  /  B1–B22','air'],
    ['OHSDF',256,'Duty Free','shop'],['OHSC',512,'Concourse C  /  C1–C32','air'],
    ['OHSCWAY',256,'C Gates','air','up'],['OHSC17',512,'Gate C17','air','right'],
    ['OHSC17L',512,'Gate C17','air','left'],['OHGATE17',256,'C17','air'],
    ['OHSMKP',256,'Baggage Sorting','bag'],
    ['ROSFD',256,'Front Desk'],['ROSSKY',384,'Convention Center',null,'right'],
    ['ROSSKYL',384,'Convention Center',null,'left'],['ROSVAL',384,'Valet Parking'],
    ['ROSREG',256,'Registration'],['ROSEXP',256,'Expo Hall A',null,'up'],
    ['ROSBAL',384,'Grand Ballroom'],['ROSDCK',384,'Loading Dock']
  ]) await sign(...row);
}

async function keynote() {
  // Match WDC0A0, the actual Regional suit and recast Shift Lead face.
  const costume=await sharp(path.join(__dirname,'indexed/sprites/C2RGA0.png'))
    .composite([{input:path.join(__dirname,'indexed/graphics/wardrobe/WD00632.png'),left:42,top:0}]).png().toBuffer();
  const regional=await sharp(costume).extract({left:23,top:0,width:77,height:78})
    .resize(200,202,{kernel:'nearest'}).png().toBuffer();
  const skyline=await png(sharp(path.join(__dirname,'indexed/hires/LOGLASS.png')),220,232);
  const titles=svg(512,288,`<defs>
    <linearGradient id="studio" x2="0" y2="1"><stop stop-color="#0a1338"/><stop offset=".45" stop-color="#214a99"/><stop offset="1" stop-color="#08183c"/></linearGradient>
    <linearGradient id="target" x2="0" y2="1"><stop stop-color="#f6fee4"/><stop offset=".15" stop-color="#87dfff"/><stop offset="1" stop-color="#2d84ee"/></linearGradient>
    </defs>
    <g font-family="Arial" font-weight="bold">
    <rect x="232" y="8" width="272" height="232" fill="url(#studio)"/>
    <rect x="8" y="8" width="60" height="25" fill="#b01623"/>
    <text x="16" y="26" font-size="17" fill="#ffffff">LIVE</text>
    <text x="250" y="47" font-size="29" fill="#ffd35f">Q3 TARGETS</text>
    <path d="M250 57h235" stroke="#ffd35f" stroke-width="2"/>
    ${['SYNERGY','HEADCOUNT','RESULTS','LARRY'].map((s,i)=>`<text x="250" y="${88+i*41}" fill="#ffffff" font-size="15">${s}</text><rect x="356" y="${73+i*41}" width="130" height="18" fill="#030e2c"/><rect x="356" y="${73+i*41}" width="${[101,46,128,14][i]}" height="18" fill="${i==3?'#fa303b':'url(#target)'}"/>`).join('')}
    <path d="M8 241h496" stroke="#ffbf33" stroke-width="3"/>
    <text x="20" y="270" fill="#ffda6f" font-size="21">REGIONAL KICKOFF 2002</text>
    <text x="492" y="270" text-anchor="end" fill="#ffffff" font-size="18">ROSEMONT, IL</text></g>`);
  const screen=await sharp({create:{width:512,height:288,channels:3,background:'#050b21'}}).composite([
    {input:skyline,left:8,top:8},{input:regional,left:18,top:38},
    {input:await sharp(titles).resize(512,288).png().toBuffer(),left:0,top:0}
  ]).png({palette:true,colours:256,dither:0}).toBuffer();
  await sharp(screen).toFile(path.join(__dirname,'indexed/textures/ROSCRN.png'));
}
async function details(source) {
  const cells=[['OH737N',64,112],['OH737A',64,120],['OHENG',64,56],['OHARCH',64,128],
    ['ROTRLD',128,104],['ROTRLR',128,128],['ROLECT',64,80],['ROBONGC',64,48]];
  for (const [i,[id,w,h]] of cells.entries()){
    const part=tile(source,(i%3)*418+4,Math.floor(i/3)*418+4+(i===6?54:0),410,i===6?356:410);
    if(['OH737N','OHENG','ROLECT','ROTRLD'].includes(id)) await write(id,part,w,h,2);
    else await part.resize(w,h,{fit:'fill'}).png({palette:true,colours:256,dither:0})
      .toFile(path.join(__dirname,'indexed/textures',id+'.png'));
  }
}
run().catch(e=>{console.error(e);process.exitCode=1});
