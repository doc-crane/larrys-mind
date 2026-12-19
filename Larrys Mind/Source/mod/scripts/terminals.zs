// MAP05 / MAP06 hazards (ohare.py, rosemont.py). DoomEdNums 12130-12139 in
// mod/MAPINFO. Like the Chapter 1 hazards they hit players and enemies alike
// and warn before they bite.

// A 737 engine at idle on stand C17. Every few seconds it spools up (whine,
// heat shimmer out the back), then blasts: anything in the lane behind it,
// west of the engine, gets shoved west and scorched until it spools down.
class JetEngine : Hazard {
 const Idle=140; const Spool=50; const Blast=80;
 const Reach=1300; const Half=260;
 Default { +NOBLOCKMAP +NOGRAVITY +NOINTERACTION RenderStyle "None"; }
 override void Tick() {
  Super.Tick();
  if(IsFrozen()) return;
  int t=(level.maptime+args[0]*17)%(Idle+Spool+Blast);
  if(t==Idle) A_StartSound("c2/jetspool",CHAN_BODY,0,1.0,0.35);
  if(t<Idle) return;
  bool blasting=t>=Idle+Spool;
  if(!(t%(blasting ? 2 : 5))) {
   let h=Spawn("JetHeat",Vec3Offset(-8,frandom(-30,30),frandom(16,48)));
   if(h) h.vel=(blasting ? -frandom(18,26) : -frandom(5,9),frandom(-1,1),frandom(-.2,.4));
  }
  if(!blasting || t%5) return;
  BlockThingsIterator near=BlockThingsIterator.Create(self,Reach);
  while(near.Next()) {
   Actor a=near.thing;
   if(!a || a.health<=0) continue;
   double dx=pos.x-a.pos.x, dy=a.pos.y-pos.y;
   if(dx<0 || dx>Reach || abs(dy)>Half+a.radius || a.pos.z>pos.z+96) continue;
   // At C17 the blast volume overlaps the bottom of the stairs, even
   // with the yellow door shut. Only the marked outdoor apron is live.
   if(!a.CurSector.CountTags() || a.CurSector.GetTag(0)!=80 || !CheckSight(a,SF_IGNOREVISIBILITY)) continue;
   double k=1-dx/Reach;
   Hit(self,a,int(2+4*k),'JetBlast',0);
   a.vel.x-=(a.player ? 4.0 : 2.5)*(.4+k);
  }
 }
}
class JetHeat : Actor {
 Default {
  +NOBLOCKMAP +NOGRAVITY +NOINTERACTION +DONTSPLASH
  RenderStyle "Add"; Alpha 0.35; Scale 0.6;
 }
 States { Spawn: PUFF ABCD 4 { A_FadeOut(0.05); scale*=1.15; } Loop; }
}

// The dock forklift at Rosemont runs a loop up and down the dock lane, back
// and forth along x. It beeps the whole time it reverses. Get caught in front
// of the forks and it runs you over. args[0] is the lane length in units.
class Forklift : Hazard {
 Vector2 home; double dir; int pauseUntil;
 Default {
  Radius 40; Height 88; Mass 10000;
  +SOLID +DONTTHRUST +NOGRAVITY +NOTAUTOAIMED +NOBLOOD +DONTSPLASH +NOTONAUTOMAP
 }
 override void PostBeginPlay() {
  Super.PostBeginPlay();
  home=pos.xy; dir=1;
 }
 override void Tick() {
  Super.Tick();
  if(IsFrozen() || level.maptime<pauseUntil) return;
  double len=args[0]>0 ? args[0] : 1600;
  double x=pos.x+dir*5;
  if(x>home.x+len || x<home.x) {
   dir=-dir; pauseUntil=level.maptime+35;
   A_StartSound(dir<0 ? "c2/forkbeep" : "c2/forkhorn",CHAN_VOICE);
   angle=dir>0 ? 0 : 180;
   return;
  }
  if(dir<0 && !(level.maptime%18)) A_StartSound("c2/forkbeep",CHAN_VOICE,0,.6);
  SetOrigin((x,pos.y,floorz),true);
  BlockThingsIterator near=BlockThingsIterator.Create(self,96);
  while(near.Next()) {
   Actor a=near.thing;
   if(!a || a==self || a.health<=0) continue;
   if(abs(a.pos.y-pos.y)>radius+a.radius-4) continue;
   double ahead=(a.pos.x-pos.x)*dir;
   if(ahead<0 || ahead>radius+a.radius+6) continue;
   Hit(self,a,a.player ? 20 : 40,'Forklift',0,4);
   a.vel.x+=dir*12; a.vel.y+=(a.pos.y>=pos.y ? 8 : -8);
   A_StartSound("lm/bump",CHAN_AUTO);
  }
 }
 States { Spawn: C2FK A -1; Stop; }
}

// Suite 1420's giant bong. It only stands there and bubbles: the secret exit
// is on the use lines of the glass around it (rosemont.py).
class BongBubbles : Actor {
 Default { +NOBLOCKMAP +NOGRAVITY +NOINTERACTION RenderStyle "Add"; Alpha .5; Scale .4; }
 override void Tick() {
  Super.Tick();
  if(IsFrozen()) return;
  if(!(level.maptime%9)) {
   let s=Spawn("JetHeat",Vec3Offset(frandom(-20,20),frandom(-20,20),frandom(4,30)));
   if(s) { s.vel=(frandom(-.3,.3),frandom(-.3,.3),frandom(.5,1.2)); s.A_SetRenderStyle(.25,STYLE_Translucent); }
  }
  if(!(level.maptime%70)) A_StartSound("c2/bubble",CHAN_BODY,0,.6,1.2);
 }
}
