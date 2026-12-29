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

class SuburbShift : EventHandler {
 bool blue,red,rolling,complete;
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
 override void WorldTick() {
  if(level.levelnum!=12) return;
  let hero=players[0].mo;
  if(!hero) return;
  // Guests behind a shutter hear about it once it has opened.
  if(lineOut && level.time==lineOut) hero.SoundAlert(hero);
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
