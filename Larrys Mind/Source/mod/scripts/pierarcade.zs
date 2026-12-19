// The star door is a room in MAP14. The cabinet owns no inventory and
// doesn't change maps. Game state lives in this map's serialized handler.
class PierPortal : Actor {
 Default { +NOGRAVITY +NOBLOCKMAP +NOBLOOD Radius 28; Height 104; Scale .5; }
 States { Spawn: P1UP ABCDEFGH 3 Bright; Loop; }
 override void Tick() {
  Super.Tick();
  let p=players[0].mo;
  if(p && p.health>0 && Distance2D(p)<42 && abs(p.pos.z-pos.z)<60) {
   let a=PierArcade(EventHandler.Find("PierArcade"));
   if(a && !a.active) a.StartGame(p);
  }
 }
}

class PierArcade : EventHandler {
 const Deck=220;
 const EndX=2440;
 const Limit=3150;
 bool active, wasInvulnerable, jumpHeld, running;
 int age, lives, grace, points, wave, burst, reload, result, freeze, power;
 int boss, sting, impact, exitHold, best, releaseMask;
 double px, py, vy, cam, bossY, hitX, hitY;
 // World coordinates, except for the late boss which stays in the arena.
 int hp[15];
 double ex[15], ey[15];
 int owner[60];
 double bx[60], by[60], dx[60], dy[60];
 override void OnRegister() { SetOrder(200); }
 void StartGame(Actor p) {
  if(level.levelnum!=14 || !level.CreateActorIterator(1420).Next()) return;
  active=true; wasInvulnerable=p.bInvulnerable;
  p.bInvulnerable=true; p.vel=(0,0,0);
  players[0].cheats|=CF_TOTALLYFROZEN;
  px=46; py=Deck; cam=vy=0; age=points=power=exitHold=0;
  lives=5; grace=30; result=freeze=wave=reload=burst=sting=impact=0;
  jumpHeld=running=false;
  boss=26; bossY=144;
  for(int i=0;i<60;i++) owner[i]=0;
  for(int i=0;i<15;i++) {
   ex[i]=350+145*i+(i%4==2 ? 30 : 0);
   ey[i]=i%3==1 ? 130 : Deck-15;
   hp[i]=i%3==1 ? 3 : 2;
  }
  S_ChangeMusic("LMPIERST");
  p.A_StartSound("lm/coin",CHAN_AUTO,0,1,ATTN_NONE);
 }
 void ReturnToPier(Actor p) {
  let exitSpot=level.CreateActorIterator(1420).Next();
  active=false;
  releaseMask=players[0].original_cmd.buttons & (BT_ATTACK|BT_ALTATTACK|BT_USE);
  players[0].cheats&=~CF_TOTALLYFROZEN;
  p.bInvulnerable=wasInvulnerable;
  p.vel=(0,0,0);
  if(exitSpot) {
   p.SetOrigin(exitSpot.pos,false); p.angle=exitSpot.angle; p.pitch=0;
  }
  best=max(best,points);
  S_ChangeMusic("LMRUN14");
  let radio=ShiftRadio(EventHandler.Find("ShiftRadio"));
  if(radio) {
   radio.caption=String.Format("PIER PANIC   /   %s   /   %06d    BEST %06d",result>0 ? "CLEARED" : "GAME OVER",points,best);
   radio.isRanger=false; radio.speaker=4;
   radio.subtitleEnd=level.time+110; radio.nextTime=radio.subtitleEnd+30;
  }
 }
 void Fire(int from,double x,double y,double vx,double v) {
  for(int i=0;i<60;i++) if(!owner[i]) {
   owner[i]=from; bx[i]=x; by[i]=y; dx[i]=vx; dy[i]=v; return;
  }
 }
 void Pop(double x,double y) {hitX=x;hitY=y;impact=9;}
 void Hurt() {
  if(grace>0 || lives<=0) return;
  lives--; grace=52;
  players[0].mo.A_StartSound("tempo/thump",CHAN_AUTO,0,1.,ATTN_NONE);
 }
 // Raised catwalks carry a three-way shot. Larry can run under them.
 static clearscope int LedgeX(int n) {return 445+n*672;}
 void Move(UserCmd cmd) {
  bool jump=cmd.forwardmove>800 || (cmd.buttons & (BT_JUMP|BT_ALTATTACK|BT_USE));
  running=abs(cmd.sidemove)>600;
  if(running) px=clamp(px+(cmd.sidemove>0 ? 3.45 : -3.45),cam+17.,EndX+316.);
  cam=clamp(max(cam,px-146.),0.,double(EndX));
  if(cam>EndX-80) cam=EndX;
  if(jump && !jumpHeld && vy==0) {
   vy=-9.6;
   players[0].mo.A_StartSound("lm/coin",CHAN_AUTO,0,.45,ATTN_NONE,1.65);
  }
  jumpHeld=jump;
  double prev=py;
  vy+=.54; py+=vy;
  if(py>=Deck) {py=Deck;vy=0;}
  for(int n=0;n<3;n++) {
   int x=LedgeX(n);
   if(px<x || px>x+132) continue;
   if(prev<=164 && py>=164) {py=164;vy=0;}
   if(!(wave&(1<<n)) && abs(px-x-66)<24 && abs(py-151)<24) {
    wave|=1<<n; power=260; points+=250; lives=min(lives+1,5);
    players[0].mo.A_StartSound("lm/bell",CHAN_AUTO,0,.8,ATTN_NONE);
   }
  }
  if(reload>0) reload--;
  if((cmd.buttons & BT_ATTACK) && !reload) {
   reload=5; burst=3;
   Fire(1,px+14,py-18,9.6,0);
   if(power>0) { Fire(1,px+14,py-18,9.2,-2.6); Fire(1,px+14,py-18,9.2,2.6); }
   players[0].mo.A_StartSound("weapons/pistol",CHAN_6,0,.22,ATTN_NONE,1.8);
  }
 }
 void Monsters() {
  for(int i=0;i<15;i++) if(hp[i]>0 && ex[i]-cam<510) {
   bool drone=i%3==1;
   ex[i]-=drone ? .76 : .94;
   if(drone) ey[i]=140+38*sin(age*4+i*120);
   if(abs(ex[i]-px)<21 && abs(ey[i]-py+16)<26) Hurt();
   if(ex[i]>px+46 && (age+i*17)%(drone ? 84 : 109)==0) {
    Fire(2,ex[i]-12,ey[i],-2.7,drone ? clamp((py-18-ey[i])*2.7/(ex[i]-px),-1.8,1.8) : 0.);
   }
  }
  if(cam<EndX || boss<=0) return;
  bossY=146+20*sin(age*3);
  if(age%48==0) {
   Fire(2,EndX+325,202,-3.6,0);
   Fire(2,EndX+328,bossY,-3.1,-.25);
  }
 }
 void Bullets() {
  for(int i=0;i<60;i++) if(owner[i]) {
   bx[i]+=dx[i]; by[i]+=dy[i];
   double x=bx[i], y=by[i];
   if(x<cam-6 || x>cam+486 || y<0 || y>Deck) {owner[i]=0;continue;}
   if(owner[i]==2) {
    if(abs(px-x)<10 && abs(py-y-18)<17) {Hurt();owner[i]=0;}
    continue;
   }
   if(cam>=EndX && x>EndX+327 && abs(y-bossY)<71 && boss>0) {
    boss--; owner[i]=0; sting=3; points+=50; Pop(x,y);
    if(!boss) points+=2500;
    continue;
   }
   for(int k=0;k<15;k++) if(hp[k] && abs(ex[k]-x)<19 && abs(ey[k]-y)<17) {
    owner[i]=0; hp[k]--; Pop(x,y);
    if(!hp[k]) {
     points+=k%3==1 ? 300 : 150;
     players[0].mo.A_StartSound("tempo/splat",CHAN_AUTO,0,.5,ATTN_NONE,1.45);
    }
    break;
   }
  }
 }
 override void WorldTick() {
  if(!active) return;
  let p=players[0].mo;
  if(!p) return;
  UserCmd cmd=players[0].original_cmd;
  if(result) {
   if(--freeze<=0) ReturnToPier(p);
   return;
  }
  age++;
  if(grace>0)grace--;
  if(sting>0)sting--;
  if(burst>0)burst--;
  if(power>0)power--;
  if(impact>0)impact--;
  exitHold=cmd.forwardmove < -800 ? exitHold+1 : 0;
  if(age>35) {
   Move(cmd);
   Monsters();
   Bullets();
  }
  if(lives<=0 || boss<=0 || age>=Limit || exitHold>=40) {
   result=boss<=0 ? 1 : -1; freeze=78;
   p.A_StartSound(result>0 ? "lm/bell" : "tempo/crash",CHAN_AUTO,0,.8,ATTN_NONE);
  }
 }
 // 480 by 270, letterboxed even on ultrawide displays.
 ui void Rect(int x,int y,int w,int h,Color c) {
  double s=min(Screen.GetWidth()/480.,Screen.GetHeight()/270.);
  int l=int(Screen.GetWidth()*.5+(x-240)*s), t=int(Screen.GetHeight()*.5+(y-135)*s);
  Screen.Clear(l,t,l+int(ceil(w*s)),t+int(ceil(h*s)),c);
 }
 ui void Pic(String tex,double x,double y,int w,int h) {
  double s=min(Screen.GetWidth()/480.,Screen.GetHeight()/270.);
  Screen.DrawTexture(TexMan.CheckForTexture(tex,TexMan.Type_Any),false,Screen.GetWidth()*.5+(x-240)*s,Screen.GetHeight()*.5+(y-135)*s,DTA_DestWidthF,w*s,DTA_DestHeightF,h*s);
 }
 ui void TextAt(String label,int x,int y,int col,bool large=false) {
  Font f=large ? BigFont : SmallFont;
  double s=min(Screen.GetWidth()/480.,Screen.GetHeight()/270.);
  Screen.DrawText(f,col,Screen.GetWidth()*.5+(x-240-f.StringWidth(label)*.5)*s,Screen.GetHeight()*.5+(y-135)*s,label,DTA_ScaleX,s,DTA_ScaleY,s);
 }
 override void RenderOverlay(RenderEvent e) {
  if(!active) return;
  Color ink=Color(255,7,7,34), pink=Color(255,255,40,114), gold=Color(255,255,206,65), cyan=Color(255,45,250,244);
  Screen.Clear(0,0,Screen.GetWidth(),Screen.GetHeight(),ink);
  Pic("LMPIER",-cam*.13,0,810,270);
  Screen.Dim(Color(5,4,37),.33,0,0,Screen.GetWidth(),Screen.GetHeight());
  for(int i=0;i<19;i++) {
   int x=i*28-int(cam)%28;
   Rect(x,220,27,7,Color(255,188,90,64)); Rect(x,220,27,2,gold);
   Rect(x+1,224,2,2,ink);
   if(i%2==0) {Rect(x,227,8,28,ink);Rect(x,227,2,28,pink);}
  }
  for(int n=0;n<3;n++) {
   int x=LedgeX(n)-int(cam);
   if(x>480 || x< -145)continue;
   Rect(x,164,132,8,ink); Rect(x,164,132,2,cyan);
   for(int j=0;j<10;j++) Rect(x+j*13+2,168,7,2,pink);
   if(!(wave&(1<<n))) {
    int yy=132+int(sin(age*7)*3);
    Rect(x+54,yy,24,18,ink);Rect(x+56,yy+2,20,14,pink);
    TextAt("S",x+66,yy+5,Font.CR_WHITE);
   }
  }
  for(int i=0;i<15;i++) if(hp[i]>0 && ex[i]-cam> -23 && ex[i]-cam<510) {
   bool drone=i%3==1;
   Pic(drone ? "LMPIX6" : (age/9+i)%2 ? "LMPIX4" : "LMPIX5",ex[i]-cam-19,ey[i]-15,38,30);
  }
  if(cam>EndX-145 && boss>0) {
   Pic("LMPIX7",EndX-cam+320,bossY-73,146,146);
   if(sting) Rect(EndX-int(cam)+381,int(bossY)-17,19,5,cyan);
  }
  if(!grace || (age/3)%2 || result) {
   int k=vy!=0 ? 3 : running ? 1+(age/5)%2 : 0;
   Pic(String.Format("LMPIX%d",k),px-cam-18,py-41,42,41);
   if(burst) Rect(int(px-cam)+23,int(py)-24,9,6,cyan);
  }
  for(int i=0;i<60;i++) if(owner[i]) {
   int x=int(bx[i]-cam), y=int(by[i]);
   if(owner[i]==1) {Rect(x-7,y-2,12,4,cyan);Rect(x,y-1,5,2,Color(255,255,255,255));}
   else {Rect(x-5,y-5,10,10,ink);Rect(x-4,y-4,8,8,pink);Rect(x-2,y-2,4,4,gold);}
  }
  if(impact) for(int a=0;a<8;a++) {
   int d=3*(10-impact);
   Rect(int(hitX-cam+d*cos(a*45)),int(hitY+d*sin(a*45)),3,3,a%2 ? pink : gold);
  }
  Rect(0,0,480,29,ink); Rect(0,27,480,2,pink);
  TextAt("PIER PANIC",55,7,Font.CR_GOLD,true);
  for(int i=0;i<5;i++) Rect(120+i*13,10,10,8,i<lives ? pink : Color(255,64,39,87));
  TextAt(String.Format("%06d PTS",points),245,10,Font.CR_WHITE);
  TextAt(String.Format("%02d",max(0,(Limit-age+34)/35)),450,10,Font.CR_GOLD);
  if(cam>=EndX) {
   Rect(318,11,104,5,Color(255,84,18,54));
   if(boss>0)Rect(318,11,boss*4,5,pink);
  } else {
   Rect(318,11,104,5,Color(255,38,65,108));Rect(318,11,1+int(103*cam/EndX),5,cyan);
  }
  Rect(0,246,480,24,ink);
  TextAt("A/D MOVE     W OR RIGHT CLICK JUMP     HOLD FIRE     HOLD S TO LEAVE",240,254,Font.CR_WHITE);
  if(result || age<65) {
   Rect(76,84,328,52,ink);Rect(76,84,328,2,cyan);Rect(76,134,328,2,pink);
   TextAt(result ? (result>0 ? "WHEEL WRECKED" : "GAME OVER") : "PIER PANIC",240,94,Font.CR_GOLD,true);
   TextAt(result ? String.Format("%06d   /   BACK TO THE FERRIS WHEEL",points) : "RUN RIGHT   /   SHOOT THE WHEEL   /   GRAB SPREAD",240,117,Font.CR_WHITE);
  }
  double scale=min(Screen.GetWidth()/480.,Screen.GetHeight()/270.);
  int border=int(ceil((Screen.GetWidth()-480*scale)*.5));
  if(border>0) {
   Screen.Clear(0,0,border,Screen.GetHeight(),ink);
   Screen.Clear(Screen.GetWidth()-border,0,Screen.GetWidth(),Screen.GetHeight(),ink);
  }
 }
}
