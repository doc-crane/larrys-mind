// Clock-out and the last drive home. All progress is local to this map.
// Both finish lines use Exit_Normal, so wrecking the Tempo never strands Larry.
class NightRide : EventHandler {
 const PinGoal=1500;
 int clocks, knocked, rackCount[7], flashUntil, strikes, pinPoints;
 int partyTic, partyRows;
 double nextRow;
 bool paradeOnDetour;
 String notice;
 bool gate;
 void Award(Actor mo, int count, String message) {
  let counter=TempoDrive(EventHandler.Find("TempoDrive"));
  if(counter) {counter.points+=count; counter.scoreTic=level.time;}
  if(message!="") {
   notice=message;
   flashUntil=level.time+60;
   mo.A_StartSound("lm/bell",CHAN_AUTO,0,.62,ATTN_NONE,1.18);
  }
 }
 void PinDown(Actor mo, int rack) {
  knocked++;
  int count=++rackCount[rack];
  bool bonus=NightHints.Detour(mo);
  if(count==10) strikes++;
  int earned=bonus ? 100 : 50;
  pinPoints+=earned;
  Award(mo,earned,count==10 ? (bonus ? "STRIKE   +1000" : "STRIKE   +500") : "");
  // This subtotal never includes roadkills or event awards. The timestamp
  // stays set even after the parade ends, including across a saved game.
  if(!partyTic && pinPoints>=PinGoal) {
   partyTic=level.time;
   paradeOnDetour=bonus;
   nextRow=mo.pos.x+305;
   Award(mo,1000,"GOLD RUSH!");
   mo.A_StartSound("lm/lovejeff0",CHAN_7,0,.95,ATTN_NONE);
   let radio=ShiftRadio(EventHandler.Find("ShiftRadio"));
   if(radio) {
    radio.caption="WE LOVE YOU JEFF!";
    radio.isRanger=false; radio.speaker=0;
    radio.subtitleEnd=level.time+72;
    radio.nextTime=max(radio.nextTime,level.time+112);
   }
  }
 }
 override void WorldTick() {
  if(level.levelnum!=20 || !partyTic) return;
  let mo=players[consoleplayer].mo;
  int elapsed=level.time-partyTic;
  if(!mo || mo.health<=0 || elapsed>102) return;
  // Build a short rising arpeggio from the gold room's own coin tones.
  if(elapsed<=20 && elapsed%4==0) {
   static const double tune[]={.72,.90,1.08,1.44,1.80,2.16};
   mo.A_StartSound("lm/coin",CHAN_AUTO,CHANF_OVERLAP,.75,ATTN_NONE,tune[elapsed/4]);
  }
  // Rows stay planted in the world. Only extend the procession as Larry
  // moves up to it, and leave the last stretch clear to see the garage.
  while(nextRow<mo.pos.x+835 && nextRow<14990 && partyRows<24) {
   double center=paradeOnDetour ? -clamp(nextRow-3840,0.,1920.)+clamp(nextRow-10496,0.,1920.) : 0;
   for(int side=-1;side<=1;side+=2) {
    double y=center+side*(137+(partyRows%2)*14);
    let dancer=PinDancer(Actor.Spawn("PinDancer",(nextRow,y,0)));
    if(dancer) dancer.Join((partyRows+(side==1 ? 0 : 1))%3,side,partyTic+114);
   }
   nextRow+=178;
   partyRows++;
  }
 }
 void ClockIn(Actor mo) {
  clocks++;
  if(clocks==3) Award(mo,500,"OVERTIME +500");
  else Award(mo,0,String.Format("PUNCHED   %d / 3",clocks));
 }
 // Move the score and pin counters clear of the dancers on both shoulders.
 static ui bool GoldRush() {
  if(level.levelnum!=20) return false;
  let ride=NightRide(EventHandler.Find("NightRide"));
  return ride && ride.partyTic && level.time-ride.partyTic<114;
 }
 override void RenderOverlay(RenderEvent e) {
  if((level.levelnum!=11 && level.levelnum!=20) || automapactive) return;
  let radio=ShiftRadio(EventHandler.Find("ShiftRadio"));
  if(radio && !radio.arrived) return;
  let mo=players[consoleplayer].mo;
  if(!mo || mo.health<=0) return;
  int vx,vy,vw,vh;
  [vx,vy,vw,vh]=Screen.GetViewWindow();
  double s=min(vw/480.,vh/218.);
  bool rush=GoldRush();
  if(rush) s*=.8;
  double x=vx+vw-128*s,y=vy+(rush ? 6 : 51)*s;
  bool job=level.levelnum==11;
  bool bonus=NightHints.Detour(mo);
  String msg=job ? String.Format("CLOCKS   %d / 3",clocks) : String.Format("PINS %d    /    %d FULL",knocked,strikes);
  bool flash=level.time<flashUntil;
  if(flash) msg=notice;
  else if(bonus && (level.time/70)%2==0) msg="BONUS LANE   X2";
  double progress=clamp((mo.pos.x-224)/15520.,0.,1.);
  Screen.Dim(Color(255,10,13,24),.9,int(x),int(y),int(121*s),int(28*s));
  Screen.DrawText(SmallFont,flash || bonus ? Font.CR_GOLD : Font.CR_WHITE,x+(121-SmallFont.StringWidth(msg))*.5*s,y+4*s,msg,DTA_ScaleX,s,DTA_ScaleY,s);
  x+=7*s; y+=19*s;
  Screen.DrawThickLine(x,y,x+107*s,y,3*s,Color(255,63,71,91));
  Screen.DrawThickLine(x,y,x+max(1.,107*progress)*s,y,3*s,
     job || bonus ? Color(255,252,149,28) : Color(255,35,235,207));
  if(job) {
   for(int i=0;i<3;i++) {
    double spot=x+(i==0 ? 11 : i==1 ? 50 : 88)*s;
    Screen.DrawThickLine(spot,y-3*s,spot,y+3*s,1.8*s,Color(255,248,237,203));
   }
  } else {
   // Separate pin-only meter below the route bar, visible during strike
   // popups and combat streaks as well as while the celebration runs.
   Screen.Dim(Color(255,15,9,24),.90,int(x-7*s),int(y+9*s),int(121*s),int(24*s));
   String meter=partyTic ? String.Format("PIN PTS  %d",pinPoints) : String.Format("PIN %d / %d",pinPoints,PinGoal);
   Screen.DrawText(SmallFont,Font.CR_GOLD,x+(107-SmallFont.StringWidth(meter))*.5*s,y+12*s,meter,DTA_ScaleX,s,DTA_ScaleY,s);
   Screen.DrawThickLine(x,y+27*s,x+107*s,y+27*s,3*s,Color(255,74,56,67));
   if(pinPoints) Screen.DrawThickLine(x,y+27*s,x+107*min(1.,pinPoints/double(PinGoal))*s,y+27*s,3*s,Color(255,255,190,24));
   int age=level.time-partyTic;
   if(partyTic && age<103) {
    double pulse=1.+.09*max(0.,1.-age/10.)+.018*sin(age*18);
    double w=174*s*pulse;
    Screen.DrawTexture(TexMan.CheckForTexture("NRRAIN",TexMan.Type_Any),false,vx+(vw-w)/2,vy+22*s,
      DTA_DestWidthF,w,DTA_DestHeightF,w*88./624.,DTA_Alpha,clamp((103-age)/14.,0.,1.));
   }
  }
 }
}

// The roadside trio shares the four poses used in the gold rooms.
// No collision, targeting, item pickups or AI while the parade is active.
class PinDancer : Actor {
 int endTic, sideSign, lived;
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY Scale .63; }
 void Join(int look, int side, int deadline) {
  sideSign=side;
  endTic=deadline;
  if(look==1) SetStateLabel("Black");
  if(look==2) SetStateLabel("Aqua");
 }
 override void Tick() {
  Super.Tick();
  let mo=players[consoleplayer].mo;
  if(!mo || level.time>=endTic || mo.pos.x>pos.x+110 || mo.health<=0) {Destroy(); return;}
  lived++;
  double pop=min(1.,lived/5.);
  double size=.64*pop*min(1.,(endTic-level.time)/6.);
  scale=(size,size);
  SetOrigin((pos.xy,4+24*abs(sin(lived*11))),true);
  if(lived%10!=3 || Distance2D(mo)>840) return;
  for(int i=0;i<3;i++) {
   // Aim across the lane, leading the front bumper by about half a second.
   Vector3 hand=pos+(0,frandom(-18,18),68);
   let gold=Actor.Spawn("PinShowerCoin",hand);
   if(!gold) continue;
   double lead=clamp(mo.vel.x,0.,27.);
   double vx=clamp((mo.pos.x+lead*15-pos.x)/15.,-10.,5.);
   gold.vel=(vx+frandom(-4,4),-sideSign*frandom(5.,12.),frandom(1.5,5.8));
  }
 }
 States {
 Spawn: C2DA ABCD 5 Bright; Loop;
 Black: C2DB ABCD 5 Bright; Loop;
 Aqua: C2DC ABCD 5 Bright; Loop;
 }
}

class PinShowerCoin : Actor {
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY Scale .80; }
 override void Tick() {
  Super.Tick();
  vel.z-=.57;
  let mo=players[consoleplayer].mo;
  if(!mo || pos.z<2 || Distance2D(mo)<26) {Destroy(); return;}
  // Keep a near coin from filling the windshield at highway speed.
  double k=min(.8,Distance2D(mo)/182.);
  scale=(k,k);
 }
 States { Spawn: LMCN ABCDABCDABCDABCD 2 Bright; Stop; }
}

class PunchClock : Actor {
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY Scale .60; }
 override void Tick() {
  Super.Tick();
  let mo=players[consoleplayer].mo;
  if(!mo || mo.health<=0 || Distance2D(mo)>88) return;
  let run=NightRide(EventHandler.Find("NightRide"));
  if(run) run.ClockIn(mo);
  mo.A_StartSound("lm/coin",CHAN_AUTO,0,.78,ATTN_NONE,1.4);
  Actor.Spawn("TempoBoom",pos+(0,0,38));
  Destroy();
 }
 States { Spawn: NRPC A -1 Bright; Stop; }
}

class RoadPin : Actor {
 int airborne;
 Vector3 kick;
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY +ROLLSPRITE Scale .38; }
 override void Tick() {
  Super.Tick();
  if(airborne) {
   kick.z-=.96;
   SetOrigin(pos+kick,true);
   roll+=kick.y*3;
   if(--airborne<=0 || pos.z<0) Destroy();
   return;
  }
  let mo=players[consoleplayer].mo;
  if(!mo || mo.health<=0) return;
  let seat=TempoSeat(mo.FindInventory("TempoSeat"));
  // A fast center hit sweeps the back row. Slow nudges still count per pin.
  double push=seat ? abs(seat.speed) : 0;
  double reach=seat ? 42+min(push*2.4,52.) : 29;
  if(Distance2D(mo)>reach) return;
  airborne=25;
  kick=(mo.vel.xy*.68+(frandom(1,4),pos.y>mo.pos.y ? frandom(3,8) : frandom(-8,-3)),frandom(7,11));
  let run=NightRide(EventHandler.Find("NightRide"));
  if(run) run.PinDown(mo,clamp(args[0],0,6));
  if(args[1]==0 || args[1]==3) mo.A_StartSound("tempo/thump",CHAN_AUTO,CHANF_NOSTOP,.54,ATTN_NONE,frandom(1.2,1.65));
 }
 States { Spawn: NRPN A -1 Bright; Stop; }
}

class NightLamp : Actor {
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY Scale .44; RenderStyle "Translucent"; }
 override void PostBeginPlay() {
  Super.PostBeginPlay();
  frame=clamp(args[0],0,6);
  if(frame==4 || frame==6) scale=(1.12,1.12);
  if(frame==2 || frame==3) scale=(.66,.66);
  if(frame==5) bINVISIBLE=true;
 }
 override void Tick() {
  Super.Tick();
  if(args[0]==5) {
   // An erupting miniature golf hazard, with no splash damage on either lane.
   if(level.time%7==0) Actor.Spawn("TempoFire",pos+(frandom(-66,66),frandom(-66,66),frandom(0,44)));
   if(level.time%5==0) Actor.Spawn("TempoSmoke",pos+(frandom(-58,58),frandom(-58,58),56));
  } else if(args[0]==2 || args[0]==3) {
   alpha=0.77+.23*sin(level.time*14);
  }
 }
 States { Spawn: NRLM A -1 Bright; Stop; }
}

class WackerBeam : Actor {
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY RenderStyle "Add"; Alpha .84; }
 States { Spawn: NRBM A -1 Bright; Stop; }
}

class WackerHawk : Actor {
 Actor beam;
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY Scale .24; }
 override void Tick() {
  Super.Tick();
  let mo=players[consoleplayer].mo;
  if(!mo) return;
  double x=clamp(mo.pos.x+688,920.,15648.);
  double y=clamp((x-3456)*.5,0.,1280.)-clamp((x-9216)*.5,0.,1280.);
  // The spotlight waits at every ramp if Larry spins out, parks or goes back.
  SetOrigin((x,y,100+sin(level.time*6)*3),true);
  if(!beam) beam=Actor.Spawn("WackerBeam",(x,y,1));
  if(beam) beam.SetOrigin((x,y,1),true);
 }
 States { Spawn: C2HC AB 2 Bright; Loop; }
}

// Twin arm light on the median, and jets on final for O'Hare crossing ahead.
class TollMast : Actor {
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY Scale 1.05; }
 States { Spawn: TWMS A -1 Bright; Stop; }
}

class TollJet : Actor {
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY +FORCEXYBILLBOARD RenderStyle "Translucent"; Alpha 0; Scale .85; }
 override void Tick() {
  Super.Tick();
  let mo=players[consoleplayer].mo;
  if(!mo) return;
  int t=level.time%350;
  if(t==0) {double x=clamp(mo.pos.x+1900,1700.,15200.); SetOrigin((x,0,330),false);}
  double mid=clamp((pos.x-3456)*.5,0.,1280.)-clamp((pos.x-9216)*.5,0.,1280.);
  double side=1420-t*14.;
  SetOrigin((pos.x,mid+side,330-t*.45),true);
  alpha=t>168 ? 0 : clamp(min(t,168-t)/14.,0.,1.);
  if(t==40) mo.A_StartSound("c2/jetspool",CHAN_AUTO,0,.3,ATTN_NONE,.8);
 }
 States { Spawn: TWJT A 14 Bright; TWJT B 4 Bright; Loop; }
}

class TollArm : Actor {
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY; }
 override void Tick() {
  Super.Tick();
  let mo=players[consoleplayer].mo;
  if(!mo || mo.health<=0 || mo.pos.x<pos.x-56) return;
  let run=NightRide(EventHandler.Find("NightRide"));
  if(run && !run.gate) {
   run.gate=true;
   run.Award(mo,250,"TOLL FREE +250");
   mo.A_StartSound("tempo/crash",CHAN_AUTO,0,.65);
   mo.A_QuakeEx(2,1,1,6,0,128,"",QF_SCALEDOWN);
   for(int i=-2;i<=2;i++) Actor.Spawn("TempoBoom",pos+(0,i*70,32));
  }
  Destroy();
 }
 States { Spawn: NRGT A -1 Bright; Stop; }
}

class HotlinePhone : Actor {
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY Scale .47; }
 override void Tick() {
  Super.Tick();
  let mo=players[consoleplayer].mo;
  if(!mo || !mo.FindInventory("TempoSeat")) return;
  Vector2 tail=mo.pos.xy-Actor.AngleToVector(mo.angle,115.);
  SetOrigin((tail+(0,sin(level.time*6)*20),abs(sin(level.time*24))*6),true);
  if(level.time%238==78 || level.time%238==91)
   A_StartSound("lm/bell",CHAN_AUTO,0,.36,ATTN_NORM,1.58);
 }
 States { Spawn: NRTL A -1 Bright; Stop; }
}

class NightHints {
 static bool Detour(Actor mo) {return level.levelnum==20 && mo && mo.pos.y < -520;}
 static String Get(Actor mo, int age, bool bossDown) {
  if(!mo) return "";
  double x=mo.pos.x;
  bool car=mo.FindInventory("TempoSeat")!=null;
  if(!car && x<13500) return "WALK EAST TO THE FINISH   /   E BY THE TEMPO TO DRIVE";
  if(level.levelnum==11) {
   if(x>14900) return "TOLL PAID   /   CROSS THE CHECKERED STRIPE";
   if(x>12900) return "NO EXACT CHANGE?   /   SMASH THE TOLL ARM";
   if(x>10500 && x<11900) return "STRAIGHTEN OUT   /   LAST CLOCK AHEAD";
   if(x>8230 && x<10500) return "RAMP BENDS RIGHT   /   FOLLOW THE LIGHT";
   if(x>5070 && x<6210) return "EASE RIGHT AT THE TOP OF THE RAMP";
   if(x>2450 && x<5070) return "RAMP BENDS LEFT   /   FOLLOW THE LIGHT";
   return "FOLLOW THE CHOPPER   /   HIT ALL 3 CLOCKS FOR +500";
  }
  if(x>12700) return "HOME AT LAST   /   DRIVE INTO THE OPEN GARAGE";
  if(Detour(mo)) return x>9550 ? "BEAR LEFT   /   REJOIN THE TEAL LIGHTS" : "BONUS LANE   /   DOUBLE PIN AND ROADKILL POINTS";
  if(x>2250 && x<5300) return "TEAL STRAIGHT HOME   /   RIGHT FOR DOUBLE POINTS";
  if(x>5300) return "FOLLOW THE TEAL LIGHTS HOME";
  return "GOLD RUSH AT 1500 PIN PTS   /   +50 PER PIN";
 }
}
