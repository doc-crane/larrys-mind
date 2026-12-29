// Chapter 3 in the suburbs. One handler, saved with each map.
class LMBumper : Actor {
 int hurt,flash,push;
 bool beaten;
 Default {
  Health 100; Radius 44; Height 72; Mass 100000; Scale 1.3; Tag "Pop bumper";
  +SOLID +SHOOTABLE +DONTTHRUST +NOBLOOD +NOGRAVITY
 }
 override int DamageMobj(Actor inflictor, Actor source, int damage, Name mod, int flags, double angle) {
  if(beaten || !source || !source.player) return 0;
  hurt+=damage;
  Flare();
  if(hurt>=110) {
   beaten=true;
   SetStateLabel("Beaten");
   let shift=SuburbShift(EventHandler.Find("SuburbShift"));
   if(shift) shift.Bumper(args[0]);
  }
  return 0;
 }
 void Flare() {
  flash=5;
  if(!beaten) SetStateLabel("Lit");
  A_StartSound("lm/bell",CHAN_BODY,0,.6,ATTN_NORM,frandom(1.1,1.4));
 }
 // Anything that touches a live bumper gets thrown off it, both sides alike.
 override void Tick() {
  Super.Tick();
  if(IsFrozen() || beaten) return;
  if(flash && --flash==0) SetStateLabel("Spawn");
  if(push) { push--; return; }
  let near=BlockThingsIterator.Create(self,96);
  while(near.Next()) {
   Actor m=near.thing;
   if(!m || m.health<=0 || (!m.player && !m.bISMONSTER) || Distance2D(m)>m.radius+radius+9) continue;
   m.Thrust(m.player ? 17 : 11,AngleTo(m));
   push=9;
   Flare();
  }
 }
 States {
 Spawn: IPBM A -1; Stop;
 Lit: IPBM B -1 Bright; Stop;
 Beaten: IPBM C -1 Bright; Stop;
 }
}

// Rolls the orbit around the table and stops for nobody.
class LMSteelBall : Actor {
 double turn;
 int nextHit;
 Default { Radius 34; Height 70; +NOINTERACTION +NOBLOCKMAP +NOGRAVITY; }
 static Vector3 Lane(double a) { return (2816+1056*cos(a),1804+1030*sin(a),0); }
 override void Tick() {
  Super.Tick();
  if(IsFrozen()) return;
  turn+=.62;
  SetOrigin(Lane(turn),true);
  if(level.time%14==0) A_StartSound("c2/cart",CHAN_BODY,CHANF_OVERLAP,.5,ATTN_NORM,.6);
  let near=BlockThingsIterator.Create(self,80);
  while(near.Next()) {
   Actor m=near.thing;
   if(!m || m.health<=0 || Distance2D(m)>m.radius+38) continue;
   if(m.bISMONSTER) m.DamageMobj(self,self,120,'Crush',DMG_THRUSTLESS);
   else if(m.player && level.time>nextHit) {
    nextHit=level.time+40;
    m.DamageMobj(self,self,22,'Crush');
    m.Thrust(13,AngleTo(m));
    m.A_StartSound("lm/bump",CHAN_AUTO);
   }
  }
 }
 States { Spawn: IPSB ABCD 3; Loop; }
}

// Santa's Village props and the switch both parks and malls use. The star waits for the tree.
class LMParkProp : Actor {
 Default { Radius 15; Height 90; Mass 100000; +SOLID +NOGRAVITY }
}
class LMToadstool : LMParkProp { States { Spawn: SVTD A -1; Stop; } }
class LMCandyCane : LMParkProp { Default { Radius 9; Scale .95; } States { Spawn: SVCC A -1; Stop; } }
class LMSnowman : LMParkProp { States { Spawn: SVSN A -1; Stop; } }
class LMToySoldier : LMParkProp { States { Spawn: SVNC A -1; Stop; } }
class LMJackBox : LMParkProp { Default { Radius 22; } States { Spawn: SVJB A -1; Stop; } }
class LMTreeStar : Actor {
 Default { +NOINTERACTION +NOGRAVITY Scale .8; RenderStyle "Translucent"; Alpha .35; }
 void Light() { A_SetRenderStyle(1.,STYLE_Normal); bBRIGHT=true; }
 States { Spawn: SVST A -1; Stop; }
}
// The pennants along the roof of One Schaumburg Place. args[0] is the color.
class LMPennant : Actor {
 Default { +NOINTERACTION +NOGRAVITY Scale 1.5; }
 override void PostBeginPlay() {
  Super.PostBeginPlay();
  if(args[0]) SetStateLabel("Blue"); else SetStateLabel("Orange");
  tics=random[Wind](1,6);
 }
 States {
 Spawn: OSFO A 1; Loop;
 Orange: OSFO ABCD 6; Loop;
 Blue: OSFB ABCD 6; Loop;
 }
}
class LMParkSwitch : Actor {
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY RenderStyle "None"; }
 override void Activate(Actor activator) {
  let shift=SuburbShift(EventHandler.Find("SuburbShift"));
  if(!shift) return;
  if(level.levelnum==15) shift.HangUp(args[0]);
  else if(level.levelnum==14) shift.PowerOn(); else shift.LightTree();
 }
 States { Spawn: TNT1 A -1; Stop; }
}

class SuburbShift : EventHandler {
 bool blue,red,rolling,complete,lit,riding;
 int downs,lineOut,rang;
 void Open(int tag) { level.ExecuteSpecial(11,players[0].mo,null,false,tag,32,0); }
 void Ball(double at) {
  let b=LMSteelBall(Actor.Spawn("LMSteelBall",LMSteelBall.Lane(at)));
  if(b) { b.turn=at; b.A_StartSound("c2/mace",CHAN_AUTO,0,1.,ATTN_NONE); }
 }
 void Bumper(int n) {
  downs++;
  rang=level.time;
  lineOut=level.time+35;
  players[0].mo.A_StartSound("lm/coin",CHAN_AUTO,0,1.,ATTN_NONE);
  if(downs==1) Open(76);
  if(downs==2) { Open(77); Ball(90); }        // multiball
  if(downs<3) return;
  complete=true;
  Open(70);
  LMRouteLamp.SetGroup(9,1);
  let all=ThinkerIterator.Create("LMSteelBall");
  Actor b;
  while((b=Actor(all.Next()))) { b.Spawn("TeleportFog",b.pos); b.Destroy(); }
  players[0].mo.A_StartSound("lm/bell",CHAN_AUTO,0,1.,ATTN_NONE);
 }
 void TreeLamps(int light) {
  for(int i=0;i<8;i++) {
   int sec=level.CreateSectorTagIterator(140+i).Next();
   if(sec<0) continue;
   level.sectors[sec].SetLightLevel(light-(level.time/9+i)%3*22);
  }
 }
 // The button on the factory catwalk. Everybody in the park sees it work.
 void LightTree() {
  if(lit) return;
  lit=true; lineOut=level.time+35; rang=level.time;
  players[0].mo.A_StartSound("lm/bell",CHAN_AUTO,0,1.,ATTN_NONE);
  let all=ThinkerIterator.Create("LMTreeStar");
  LMTreeStar star;
  while((star=LMTreeStar(all.Next()))) star.Light();
  for(int i=71;i<=75;i++) if(i!=74) Open(i);
 }
 void BossDown() {
  complete=true; rang=level.time;
  Open(70);
  LMRouteLamp.SetGroup(9,1);
 }
 void Park(Actor hero) {
  if(!blue && hero.FindInventory("BlueCard")) {
   blue=true; lineOut=level.time+35;
   Open(74);
  }
  if(lit && level.time%9==0) TreeLamps(255);
  // Snow, only where there is sky to fall from.
  for(int i=0;i<5;i++) {
   Vector2 at=hero.pos.xy+(frandom(-620,620),frandom(-620,620));
   let sec=level.PointInSector(at);
   if(!sec || sec.GetTexture(Sector.ceiling)!=skyflatnum) continue;
   hero.A_SpawnParticle("f4f8ff",SPF_FULLBRIGHT,95,frandom(2,5),0,at.x-hero.pos.x,at.y-hero.pos.y,frandom(130,280),frandom(-.7,.7),frandom(-.7,.7),-2.4,0,0,0,.9);
  }
 }
 // Stratford Square. The breaker brings back everything on the mall's circuit.
 void PowerOn() {
  if(lit) return;
  lit=true; lineOut=level.time+35; rang=level.time;
  players[0].mo.A_StartSound("lm/bell",CHAN_AUTO,0,1.,ATTN_NONE);
  level.ReplaceTextures("SQBRK0","SQBRK1",0);
  level.ReplaceTextures("SQDRY","SQFAL1",0);
  level.ReplaceTextures("SQBED","SQWAT1",0);
  let it=level.CreateSectorTagIterator(150);
  int sec;
  while((sec=it.Next())>=0) level.sectors[sec].SetLightLevel(min(236,level.sectors[sec].lightlevel+58));
  level.ExecuteSpecial(21,players[0].mo,null,false,90,16);
  Open(73); Open(78);
 }
 void Mall(Actor hero) {
  double x=hero.pos.x/128., y=-hero.pos.y/128.;
  if(!blue && hero.FindInventory("BlueCard")) { blue=true; lineOut=level.time+35; Open(71); }
  if(!red && hero.FindInventory("RedCard")) { red=true; lineOut=level.time+35; Open(76); Open(77); }
  // The glass elevator comes to whoever waits for it.
  if(lit) {
   bool inside=x>5.4 && x<7.2 && y>-7.2 && y< -5.5;
   int car=level.CreateSectorTagIterator(91).Next();
   double z=level.sectors[car].floorplane.ZatPoint((0,0));
   if(!inside) riding=false;
   if(z>158 && ((hero.pos.z<60 && x>4.8 && x<7.8 && y> -5.6 && y< -4.2) || (inside && !riding))) {
    if(inside) riding=true;
    level.ExecuteSpecial(62,hero,null,false,91,32,50);
   }
   if(inside && z<150) riding=true;
  }
  if(!rolling && x<11 && x>0 && y< -23 && y> -30) {
   rolling=true; lineOut=level.time+35; rang=level.time;
   level.ReplaceTextures("SQSCR0","SQSCR1",0);
   hero.A_StartSound("lm/bell",CHAN_AUTO,0,1.,ATTN_NONE,.7);
   Open(74); Open(75);
  }
  if(rolling && !complete && level.time%17==0) {
   let it=level.CreateActorIterator(880);
   Actor a;
   while((a=it.Next())) if(a.health>0) return;
   complete=true; Open(70); LMRouteLamp.SetGroup(9,1);
  }
 }
 // One Schaumburg Place. HR takes calls on three pay phones in the club.
 void HangUp(int n) {
  if(downs&(1<<n)) return;
  downs|=1<<n;
  lineOut=level.time+35; rang=level.time;
  LMRouteLamp.SetGroup(n,1);
  players[0].mo.A_StartSound("lm/bell",CHAN_AUTO,0,.76,ATTN_NONE);
  level.ReplaceTextures("OSPH"..n,"OSPX"..n,0);
  Open(n==1 ? 77 : 77+n);
  if(downs!=14) return;
  let boss=SwitchboardHR(ThinkerIterator.Create("SwitchboardHR").Next());
  if(boss) boss.Disconnect();
 }
 int Lines() const { return !!(downs&2)+!!(downs&4)+!!(downs&8); }
 void Place(Actor hero) {
  double x=hero.pos.x/128., y=-hero.pos.y/128.;
  if(!blue && hero.FindInventory("BlueCard")) { blue=true; lineOut=level.time+35; Open(71); Open(72); }
  if(!red && hero.FindInventory("RedCard")) {
   red=true; lineOut=level.time+35; rang=level.time;
   level.ReplaceTextures("OSSCR0","OSSCR1",0);
   Open(73); Open(74); Open(75);
  }
  // Once you have found the long way up, the short way is open.
  if(!lit && hero.pos.z>150 && x>10 && x<19.5 && y<58 && y>26) {
   lit=true; rang=level.time;
   level.ExecuteSpecial(21,hero,null,false,90,16);
  }
  if(!riding && x>15.2 && y<25.8 && y>13.5 && hero.pos.z<200) {
   riding=true; lineOut=level.time+35;
   Open(76); Open(78);
  }
  // The phones ring until somebody hangs them up.
  if(Lines()<3 && y<1.5 && level.time%84==18) hero.A_StartSound("lm/bell",CHAN_AUTO,0,.34,ATTN_NONE,1.23);
 }
 override void WorldTick() {
  if(level.levelnum<12 || level.levelnum>15) return;
  let hero=players[0].mo;
  if(!hero) return;
  // Guests behind a shutter hear about it once it has opened.
  if(lineOut && level.time==lineOut) hero.SoundAlert(hero);
  if(level.levelnum==13) { Park(hero); return; }
  if(level.levelnum==14) { Mall(hero); return; }
  if(level.levelnum==15) { Place(hero); return; }
  if(hero.health<=0) return;
  if(!blue && hero.FindInventory("BlueCard")) {
   blue=true; lineOut=level.time+35;
   Open(75); Open(78);
  }
  if(!red && hero.FindInventory("RedCard")) {
   red=true; lineOut=level.time+35;
   for(int i=71;i<=74;i++) Open(i);
  }
  if(!rolling && !complete && hero.pos.y>870) { rolling=true; Ball(90); }
 }
}

class SuburbHints {
 static String Get(Actor mo,int age) {
  let s=SuburbShift(EventHandler.Find("SuburbShift"));
  if(!s) return "";
  double x=mo.pos.x/128., y=-mo.pos.y/128.;
  if(level.levelnum==13) {
   if(s.complete) return "ALL ABOARD   /   MAGIC TRAIN, NORTH OF THE RINK";
   if(s.lit) {
    if(level.time-s.rang<100) return "THE TREE IS LIT   /   POLAR DOME IS OPEN";
    return y<8 && x<25.5 ? "BEAT THE CONDUCTOR   /   MOVE WHEN HE MARKS THE ICE" : "POLAR DOME   /   NORTH END OF THE PARK";
   }
   if(s.blue) return y<12 && x>25.5 ? "LIGHT THE TREE   /   BUTTON ON THE CATWALK" : "TOY FACTORY   /   BLUE DOOR, NORTHEAST OF THE POLE";
   if(y>34) return "SANTA'S VILLAGE   /   THROUGH THE TICKET ARCH";
   if(x<7 && y>19 && y<26) return "ELF KEY   /   WORKBENCH IN THE BACK ROOM";
   return "ELF KEY   /   SANTA'S HOUSE, WEST OF THE POLE";
  }
  if(level.levelnum==14) {
   if(s.complete) return "SHOW'S OVER   /   FIRE DOOR RIGHT OF THE SCREEN";
   if(s.rolling) return level.time-s.rang<140 ? "NOW SHOWING   /   YOU" : "CLEAR THE AUDIENCE   /   SIDE DOORS BY THE SCREEN";
   if(s.red) return y< -16 && x<11 && x>0 ? "FRONT ROW   /   FEATURE STARTS WHEN YOU SIT DOWN" : "THEATRE 1   /   RED DOOR BEHIND THE NORTH BALCONY";
   if(s.lit) {
    if(level.time-s.rang<140) return "POWER IS ON   /   ESCALATORS ARE OPEN";
    return mo.pos.z<150 ? "UPPER LEVEL   /   ESCALATORS IN THE FESTIVAL COURT" : "RED KEY   /   MONTGOMERY WARD, END OF THE EAST WING";
   }
   if(s.blue) return x< -9 && y>9 ? "MALL POWER   /   BREAKER ON THE WEST WALL" : "MALL OFFICE   /   BLUE DOOR IN THE SOUTH HALL";
   if(y>19.2) return "STRATFORD SQUARE   /   CLOSED FOREVER, DOOR'S OPEN";
   if(x< -20) return "BLUE KEY   /   PRIZE COUNTER, NORTH WALL";
   return "BLUE KEY   /   ROUND ONE, WEST WING LOWER LEVEL";
  }
  if(level.levelnum==15) {
   if(s.complete) return "HR IS DOWN   /   NORTH GARAGE, PAST THE DANCE FLOOR";
   if(y<1.4) {
    if(s.Lines()==3) return "ALL LINES DEAD   /   FINISH HR";
    if(s.Lines() && level.time-s.rang<90) return s.Lines()==1 ? "LINE DEAD   /   TWO TO GO" : "LINE DEAD   /   ONE TO GO";
    return "HR IS SHIELDED   /   HANG UP THE 3 PAY PHONES";
   }
   if(s.riding) return "CLUB VENUS   /   RED DOOR IN THE BACK OF WARD'S";
   if(s.red) {
    if(mo.pos.z>370) return "ACROSS THE ROOF   /   DOOR AT THE EAST END";
    return "THE ROOF   /   STAIRS IN THE PROJECTION BOOTH";
   }
   if(s.lit) {
    if(level.time-s.rang<100) return "LEVEL 2   /   ESCALATOR IS OPEN NOW";
    return x< -9 ? "RED KEY   /   PROJECTION BOOTH, END OF THE CORRIDOR" : "RED KEY   /   MOVIES, BEHIND THE FOOD COURT";
   }
   if(s.blue) return y>73 ? "LEVEL 2   /   UP THE RAMP, OVER THE BRIDGE" : y<58 ? "LEVEL 2   /   OVER THE BRIDGE TO THE MALL" : "GARAGE RAMP   /   BLUE DOOR, BACK OF PHAR-MOR";
   if(x>24.4) return "ONE SCHAUMBURG PLACE   /   IN THROUGH THE ROUND TOWER";
   return y>58 ? "BLUE KEY   /   PHARMACY COUNTER, WEST WALL" : "BLUE KEY   /   PHAR-MOR, SOUTH END OF THE HALL";
  }
  if(s.complete) return "EXTRA BALL   /   EXIT RIGHT OF THE BACKGLASS";
  if(y<-4) {
   if(s.downs && level.time-s.rang<90) return s.downs==1 ? "ONE BUMPER DOWN   /   TWO TO GO" : "MULTIBALL   /   ONE BUMPER LEFT";
   return "KNOCK OUT 3 BUMPERS   /   MIND THE BALL";
  }
  if(s.red) return x<12 ? "RED BADGE   /   DOCK DOOR EAST, BACK TO ASSEMBLY" : "PROTOTYPE   /   RED DOOR, NORTH WALL OF ASSEMBLY";
  if(s.blue) {
   if(y>26 || x<-8.2) return "BLUE BADGE   /   FRONT DOOR, THEN ASSEMBLY";
   if(x>13.9 && y>17) return "ASSEMBLY   /   BLUE DOOR PAST THE FRONT DESK";
   if(x>12) return "RED BADGE   /   WEST THROUGH THE CABINET SHOP";
   if(y<8) return "RED BADGE   /   WAREHOUSE IS SOUTH OF THE SAWS";
   return "RED BADGE   /   FAR DOCK, WEST END OF THE RACKS";
  }
  if(y>17 && y<26 && x>13.9) return "ASSEMBLY IS LOCKED   /   BLUE BADGE IS ON THE RAIL SPUR";
  if(x<-8) return "BLUE BADGE   /   INSIDE THE BOXCAR";
  return "BLUE BADGE   /   BOXCAR ON THE RAIL SPUR, WEST SIDE";
 }
}
