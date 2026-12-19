// Draw the Tempo instrument cluster and CD receiver at 3x HUD resolution.
// Requires @napi-rs/canvas to regenerate. The checked-in PNGs are game ready.
const {createCanvas,Path2D,GlobalFonts}=require('@napi-rs/canvas');
const path=require('node:path'),fs=require('node:fs');
GlobalFonts.registerFromPath(path.join(__dirname,'fonts/Anton-Regular.ttf'),'LMCondensed');
let canvas,g,seed=2002;
function rand(){seed=(seed*16807)%2147483647;return seed/2147483647}
const save=n=>fs.writeFileSync(path.join(__dirname,'indexed/graphics',n+'.png'),canvas.toBuffer('image/png'));
function begin(w,h){canvas=createCanvas(3*w,3*h);g=canvas.getContext('2d');g.scale(3,3)}
function band(y,h,...inks){const a=g.createLinearGradient(0,y,0,y+h);inks.forEach((v,i)=>a.addColorStop(i/(inks.length-1),v));return a}
function box(x,y,w,h,c,r=0){g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()}
function pathFill(p,c){g.fillStyle=c;g.fill(new Path2D(p))}
function dot(x,y,r,c){g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,7);g.fill()}
function line(x,y,X,Y,c,t=.5){g.strokeStyle=c;g.lineWidth=t;g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.stroke()}
function text(s,x,y,z,col,font='LMCondensed',w=300,bold=false){g.fillStyle=col;g.font=(bold?'bold ':'')+z+'px '+font;g.textAlign='center';g.textBaseline='middle';g.fillText(s,x,y,w)}
const black='#08090d',steel='#8b919e',white='#fff8dc',blue='#61efff';
begin(480,240);
// Paint just the lower edge of the white hood. The road fills the center.
pathFill('M0 202 Q92 170 240 174 Q407 171 480 202 L480 228 H0Z',band(174,19,'#343442','#e2ebf6','#95abbf','#4b5264'));
for(const x of [174,326]){line(x,175,x+(x-250)*.34,193,'#667a98',1);line(x+2,175,x+2+(x-250)*.34,193,'#f4f8fd',.65)}
for(let i=0;i<4;i++)line(228+i*6,177+i*1.25,323-i*10,178+i*1.25,'#eaeefa88',.7);
pathFill('M0 185 Q165 181 239 184 Q368 181 480 188 L480 240 L0 240Z',band(183,57,'#11121b','#535260','#282730','#151723'));
for(let i=0;i<12500;i++){let x=rand()*480,y=187+rand()*53;box(x,y,.46,.4,rand()>.5?'#a3aaac31':'#0707146a')}
for(let i=0;i<19;i++)box(208+i*8,186,5,1.6,'#181820',.5)
for(const [a,b] of [[15,172],[219,339]]){line(a,189,b,182,black,2.8);line(a,188,b,181,'#515361',.8)}
// Hooded gauge cluster. Draw the three needles in ZScript.
pathFill('M34 227 Q48 168 115 168 Q172 168 194 221 L187 240 H35Z',band(168,46,'#0a0a0e','#575864','#14141b'));
box(54,180,122,54,black,16);
for(const [x,y,r] of [[115,205,24],[73,211,13],[157,211,13]]){
 dot(x,y,r,band(y-r,r*2,'#dae1e5','#303340','#8d8d99'));
 dot(x,y,r-1.25,band(y-r,r*2,'#10141e','#212533','#07090d'));
 const big=r>20;
 for(let i=0;i<=(big?17:4);i++){
  const a=(big?210-i*240/17:150-i*30)*Math.PI/180;
  let u=Math.cos(a),v=-Math.sin(a);
  line(x+(r-2)*u,y+(r-2)*v,x+(r-(big&&i%2?3.5:5))*u,y+(r-(big&&i%2?3.5:5))*v,x===157&&i===4?'#ff4837':white,.8)
  if(big&&i%4===0)text(''+(i*5),x+u*15,y+v*15,4.4,white);
 }
 dot(x,y,2.6,steel);dot(x,y,2,black);
}
text('MPH',115,213,4.8,'#c7e4f2');
text('E    F',73,214,4.8,white);text('C    H',157,214,4.8,white);
box(105,217,20,4.7,'#2e4036',.4);text('087246',115,219.2,4.1,'#c3fa9e','Consolas');
for(const [x,w] of [[6,33],[198,22],[438,36]]) {
 box(x,205,w,23,steel,3);box(x+1,206,w-2,21,black,2);
 for(let i=0;i<6;i++)box(x+3,208+i*3,w-6,1.25,'#3e404c');
}
box(368,219,66,30,'#111119',4);box(370,221,62,30,'#302e39',3);box(391,223,21,4,'#0c0d11',1);
// Early-2000s single-DIN head unit, polished aluminium and electric-blue LCD.
box(222,189,144,55,black,6);
box(224,191,140,47,band(191,47,'#f7effe','#727282','#20222c','#626571','#c6ced8','#434657'),4);
box(226,193,136,43,'#0c1019',3);box(253,195,100,2,black,1);line(254,197,350,197,'#536878',.55);
box(253,199,100,25,'#216b98',2);box(254,200,98,23,band(200,23,'#164366','#041632','#030914'),1.6);
for(const [r,c] of [[13.4,'#1b334b'],[12.2,'#14a0fc'],[11.6,blue],[10.6,black],[9.4,band(202,18,'#e7eefa','#3f495d','#bdc9da')],[7.2,'#161b2a']])dot(239,212,r,c);
line(239,205,239,208,white,1);text('VOL',239,213,3.6,'#c4eefe');
text('CD • MP3',239,197,4,blue);text('50W x 4',239,230,4,white);
for(let i=0;i<6;i++){
 let x=254+i*14;box(x,226,12,7,'#393c4e',1);line(x+1,232,x+11,232,blue,1);text(''+(i+1),x+6,228.8,4.1,white);
}
box(340,226,17,6,'#104769',1);text('>>|',348.5,228.5,4.8,blue,'Arial');
for(let i=0;i<3;i++)box(355,200+8*i,4,5,i===0?'#ff643b':blue,.7);
// Passenger-side dash clutter, anchored under the glass.
g.save();g.translate(373,174);g.rotate(-.13);
box(-2,4,36,39,'#080910aa',2);
for(let x of [5,12]){box(x,-5,4,13,white,.6);box(x,-6,4,5,'#cf873d');line(x,-6,x+4,-6,'#ffddb5',.8)}
box(0,1,30,40,band(1,39,'#ffe3a1','#f9c977','#fdf0c8','#daa660'),1.4);box(29,1,4,40,'#a96531',.8);
line(0,10,29,10,'#8c4e27',.6);text('CAMEL',14.5,7,9.1,'#542716','LMCondensed',27);
pathFill('M1 30 L9 18 L19 30 L23 20 L29 31Z','#c89d62');
pathFill('M2 24 L5 22 L8 22 Q12 12 16 21 L19 21 L21 14 L25 13 L28 15 L27 17 L24 17 L23 24 L20 26 L20 33 L18 33 L17 27 L11 27 L8 33 L6 33 L7 26 L5 24 L3 29Z','#704226');
text('FILTERS',15,36,4.3,'#974929');g.restore();
function bag(x,y,a){
 g.save();g.translate(x,y);g.rotate(a);box(1,3,29,26,'#02031370',2);
 box(0,0,29,26,'#becfe763',1.5);
 for(let i=0;i<25;i++){const u=5+rand()*19,v=10+rand()*12;dot(u,v,2+rand()*1.9,'#354620');dot(u-1,v-1,1.75,'#698335');dot(u-1.5,v-1.4,.78,rand()>.75?'#e2964b':'#a8b557')}
 line(0,0,29,0,'#dcf8ff',1);line(0,3,29,3,'#d14440',.85);line(0,4.5,29,4.5,'#a2c5e0',.8);line(0,0,0,26,'#cedcec',1);line(29,0,29,26,'#afc6d5',.6);line(0,26,29,26,'#cedcec',.9);
 pathFill('M1 6L7 8L3 21Z M27 24L24 21L27 8Z M4 25L22 24L15 22Z','#edf9ff9e');g.restore();
}
bag(407,175,.21);bag(435,177,-.19);save('LMCOCK');
for(const [n,s1,s2] of [['LMSONG','THA CROSSROADS','BONE THUGS-N-HARMONY'],['LMDRIVE','TEMPO FM','ARLINGTON HEIGHTS']]){
 begin(76,22);text(s1,38,6.2,9.7,'#adffff','LMCondensed',74);
 text(s2,38,16.4,6.5,'#55c9ff','LMCondensed',74);save(n);
}
for(let k=0;k<8;k++){
 begin(17,19);
 for(let i=0;i<6;i++)for(let j=0;j<1+Math.floor(7*Math.abs(Math.sin(k*.82+i*.73)));j++)box(i*2.9,17-j*2.1,2,1.52,j>5?'#ffeea1':'#3deaff');
 save('LMEQ'+k);
}
// Dash score and impact award. Displayed only at the left edge of the view.
begin(107,23);
pathFill('M1 1H106L99 22H1Z','#070919dc');
pathFill('M1 1H7L2 18H1Z','#ff5326');
pathFill('M1 21H100L99 22H1Z','#ffc245');
text('SCORE',22,10.6,9,'#ffe080','LMCondensed',29);
for(let i=0;i<6;i++)box(39+9.45*i,3,8.8,15,'#060911');
save('LMPTS');
for(let i=0;i<10;i++){
 begin(10,16);text(String(i),5,8.7,13,'#066e83');text(String(i),5,7.7,13,'#edffff');save('LMPT'+i);
}
begin(117,47);
pathFill('M2 10L113 1L104 18L115 16L97 38L75 37L67 44L13 43L17 36L0 37L7 24L2 24Z','#0c0615');
pathFill('M6 11L109 3L95 27L5 34L17 19L8 19Z',band(3,31,'#ffdf38','#ff6413','#cb1833'));
pathFill('M11 25L108 17L93 34L10 41Z','#981b27');
g.save();g.translate(56,15);g.rotate(-.075);g.transform(1,0,-.15,1,0,0);
function punch(s,y,h,c,w){
 g.lineJoin='round';g.textAlign='center';g.textBaseline='middle';g.font=h+'px LMCondensed';
 g.lineWidth=2.8;g.strokeStyle='#180914';g.strokeText(s,0,y+1,w);g.strokeText(s,0,y,w);
 g.fillStyle=c;g.fillText(s,0,y,w);
}
punch('DOUBLE POINTS',.4,15.5,'#fff3cc',91);
punch('+200',17,19,band(10,16,'#fffcca','#ffdf15','#fc9322'),52);
g.restore();
for(const [x,y] of [[5,21],[107,24],[92,4],[24,9]]){
 pathFill('M'+x+' '+(y-4)+'l1 3l3 1l-3 1l-1 4l-1 -4l-3 -1l3 -1Z','#fff9d8');
}
save('LM2X');
begin(101,18);
pathFill('M1 1H100L95 17H1Z','#0b0b17ec');
pathFill('M1 1H5L1 15Z','#ff5729');save('LMCHAIN');
