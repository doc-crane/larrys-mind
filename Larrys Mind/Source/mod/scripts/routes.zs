// Map-specific machinery. All latches live on the map's serialized handler.
class LMRouteLamp : Actor {
 Default { +NOBLOCKMAP +NOINTERACTION +NOGRAVITY Scale .76; }
 static void SetGroup(int group, int color) {
  let all=ThinkerIterator.Create("LMRouteLamp");
  LMRouteLamp lamp;
  while((lamp=LMRouteLamp(all.Next()))) {
   if(lamp.args[0]!=group) continue;
   if(color==1) lamp.SetState(lamp.FindState("Green"));
   else if(color==2) lamp.SetState(lamp.FindState("Amber"));
   else lamp.SetState(lamp.FindState("Spawn"));
  }
 }
 States {
 Spawn: LMLP A -1 Bright; Stop;
 Green: LMLP B -1 Bright; Stop;
 Amber: LMLP C -1 Bright; Stop;
 }
}

class LMRouteLogic : EventHandler {
 // A lift can be used from above even when the player can't see its face.
 // Reuse the map's actual control, including its speed and wait time.
 Array<int> liftLines;
 bool foundLifts, useHeld;
 bool onLift;
 void LiftControl(Actor hero) {
  if(!foundLifts) {
   foundLifts=true;
   for(int i=0;i<level.lines.Size();i++)
    if(level.lines[i].special==62) liftLines.Push(i);
  }
  bool pressed=!!(players[0].original_cmd.buttons & BT_USE);
  bool tapped=pressed && !useHeld;
  useHeld=pressed;
  onLift=false;
  if(!hero.CurSector || !hero.CurSector.CountTags() || hero.FindInventory("TempoSeat")) return;
  int tag=hero.CurSector.GetTag(0);
  for(int i=0;i<liftLines.Size();i++) {
   let control=level.lines[liftLines[i]];
   if(control.args[0]!=tag) continue;
   onLift=true;
   if(tapped) level.ExecuteSpecial(62,hero,null,false,tag,control.args[1],control.args[2]);
   break;
  }
 }
 bool plank, freight;
 bool drained;
 bool calledLift, mirrors, staff, reversed, retreated;
 void Rotary(Actor hero) {
  if(!staff && hero.FindInventory("YellowCard")) {
   staff=true;
   LMRouteLamp.SetGroup(6,1);
  }
  if(!mirrors && hero.FindInventory("BlueCard")) {
   mirrors=true;
   level.ExecuteSpecial(11,hero,null,false,108,32,0);
   LMRouteLamp.SetGroup(7,1);
   hero.A_StartSound("lm/bell",CHAN_AUTO);
  }
  if(!reversed && Opening((-1920,2540))>0) {
   reversed=true;
   let cars=ThinkerIterator.Create("LMLaneCar");
   LMLaneCar car;
   while((car=LMLaneCar(cars.Next()))) {
    if(car.args[0]==5) car.ReverseLane();
   }
  }
 }
 static double Opening(Vector2 pt) {
  return level.PointInSector(pt).ceilingplane.ZatPoint(pt);
 }
 void Arizona(Actor hero) {
  if(drained || Opening((1940,-385))<=0) return;
  drained=true;
  // The compiler shares each tagged basin sector across disconnected pieces.
  let basin=level.PointInSector((1800,-740));
  let grate=level.PointInSector((1940,-740));
  basin.damageamount=0;
  grate.damageamount=0;
  basin.SetTexture(Sector.floor,TexMan.CheckForTexture("RMDECK",TexMan.Type_Any));
  grate.SetTexture(Sector.floor,TexMan.CheckForTexture("LMGRATE",TexMan.Type_Any));
  grate.SetLightLevel(244);
  level.ExecuteSpecial(20,hero,null,false,103,6,12);
  level.ExecuteSpecial(23,hero,null,false,104,8,24);
  LMRouteLamp.SetGroup(1,1);
 }
 void Grove(Actor hero) {
  if(!plank && hero.FindInventory("BlueCard")) {
   plank=true;
   level.ExecuteSpecial(20,hero,null,false,101,24,108);
   // Backstop for a player who got the key from the edge of the dais.
   level.ExecuteSpecial(11,hero,null,false,62,16,0);
  }
  if(!freight && Opening((2454,407))>0) {
   freight=true;
   level.ExecuteSpecial(20,hero,null,false,102,32,144);
   LMRouteLamp.SetGroup(2,1);
  }
 }
 // Keep the optional shop hint in sync with each breakable pane, including
 // when returning to the mall after opening the second way into the shop.
 Array<int> vinylPanes;
 bool checkedPanes;
 LMRunaway deckCar;
 void Woodfield(Actor hero) {
  if(!deckCar) deckCar=LMRunaway(ThinkerIterator.Create("LMRunaway").Next());
  if(!checkedPanes) {
   checkedPanes=true;
   for(int i=0;i<level.lines.Size();i++) {
    let lineRef=level.lines[i];
    if(lineRef.special==49) vinylPanes.Push(i);
   }
  }
  // GlassBreak clears the impact special and collision, but leaves our
  // custom glass overlay on both sides unless we explicitly remove it.
  for(int i=vinylPanes.Size()-1;i>=0;i--) {
   let pane=level.lines[vinylPanes[i]];
   if(pane.special==49) continue;
   for(int sideNo=0;sideNo<2;sideNo++)
    pane.sidedef[sideNo].SetTexture(Side.mid,TexMan.CheckForTexture("-",TexMan.Type_Any));
   vinylPanes.Delete(i);
  }
  // Call the platform once on entering the arcade, then leave it available
  // to call again manually. Only the lower landing trips this sensor.
  bool lower=hero.pos.x>1110 && hero.pos.x<1412 && hero.pos.y>982 && hero.pos.y<1198 && hero.pos.z<40;
  if(lower && !calledLift) level.ExecuteSpecial(62,hero,null,false,105,40,105);
  calledLift=lower;
 }
 override void WorldTick() {
  Actor hero=players[0].mo;
  if(!hero || hero.health<=0) return;
  if(level.levelnum>=2 && level.levelnum<=9) LiftControl(hero);
  switch(level.levelnum) {
   case 1: Arizona(hero); break;
   case 2: Grove(hero); break;
   case 3: Woodfield(hero); break;
   case 4: Rotary(hero); break;
  }
 }
}

// A separate physics prop keeps the garage stunt independent of the player's
// drivable Tempo and its dashboard. Follow the stair-stepped ramp floor.
class LMRunaway : Hazard {
 int warning;
 bool rolling, released;
 Array<Actor> struck;
 Default { +NOGRAVITY +NOBLOCKMAP +DONTSPLASH Radius 32; Height 45; Scale .5; }
 void ReleaseCar() {
  if(released) return;
  released=true; warning=35;
  A_StartSound("tempo/horn",CHAN_BODY);
  SetStateLabel("Flash");
 }
 override void Tick() {
  Super.Tick();
  if(!released || IsFrozen()) return;
  if(warning>0) {
   if(warning%5==0) LMRouteLamp.SetGroup(3,warning%10==0 ? 2 : 0);
   if(--warning>0) return;
   rolling=true;
   A_StartSound("tempo/engine",CHAN_6,CHANF_LOOPING,.65);
   SetStateLabel("Spawn");
  }
  if(!rolling) return;
  Vector2 pt=(min(6020.,pos.x+min(22.,7.+(pos.x-4734)*.025)),pos.y);
  SetOrigin((pt,level.PointInSector(pt).floorplane.ZatPoint(pt)),true);
  let it=BlockThingsIterator.Create(self,116);
  while(it.Next()) {
   Actor t=it.thing;
   if(!t || !t.bSHOOTABLE || t.health<=0 || (!t.bISMONSTER && !t.player)) continue;
   if(abs(t.pos.x-pos.x)>56+t.radius || abs(t.pos.y-pos.y)>32+t.radius || t.pos.z>pos.z+60) continue;
   if(struck.Find(t)<struck.Size()) continue;
   struck.Push(t);
   Hit(self,t,t.player ? 28 : 260,'Tempo',14,6);
   A_StartSound("tempo/thump",CHAN_AUTO);
  }
  if(pos.x>=6020) {
   rolling=false;
   A_StopSound(CHAN_6);
   A_StartSound("tempo/crash",CHAN_BODY);
   LMRouteLamp.SetGroup(3,1);
   SetStateLabel("Wreck");
  }
 }
 States {
 Spawn: LMTV A -1; Stop;
 Flash: LMTV A 4 Bright; LMTV A 4; Loop;
 Wreck: LMTV B -1; Stop;
 }
}
class LMWheelChock : Actor {
 Default {
  Health 1; Radius 20; Height 28; Mass 10000; Tag "Wheel chock";
  +SHOOTABLE +NOBLOOD +DONTTHRUST +NOGRAVITY
 }
 override void Die(Actor source, Actor inflictor, int flags, Name cause) {
  let car=LMRunaway(ThinkerIterator.Create("LMRunaway").Next());
  if(car) car.ReleaseCar();
  Super.Die(source,inflictor,flags,cause);
 }
 States {
 Spawn: LMCH A -1 Bright; Stop;
 Death: TNT1 A 1; Stop;
 }
}

// A short first encounter. He leaves the red pass at his post and retreats.
// Only the real boss in the back lot counts toward kills and the exit latch.
class LMArenaBoss : ShiftLead {
 Default {
  PainSound "cast/suptpain"; DeathSound "cast/suptdown";
  Health 320; Radius 32; Height 108; Mass 10000; Scale .85;
  Tag "Superintendent"; PainChance 32; Speed 0;
  +DONTTHRUST -COUNTKILL
 }
 override void Die(Actor source, Actor inflictor, int flags, Name cause) {
  let logic=LMRouteLogic(EventHandler.Find("LMRouteLogic"));
  if(logic) logic.retreated=true;
  Spawn("TeleportFog",pos);
  Spawn("RedCard",pos);
  Destroy();
 }
 States {
 See:
  RMFO A 23 A_FaceTarget;
  RMFO D 10 Bright A_FaceTarget;
  RMFO D 6 Bright {
   if(target && target.health>0 && CheckSight(target)) {
    A_SpawnProjectile("DoomImpBall",64,0,-6);
    A_SpawnProjectile("DoomImpBall",64,0,6);
   } else A_Look();
  }
  RMFO A 24;
  Loop;
 }
}

// Each lane charges independently. On REVERSE, turn around at the far end
// and curve the return trip up to the Superintendent's position.
class LMLaneCar : Hazard {
 int timer, travel, direction;
 bool armed, divert, initialized;
 double homeY;
 Array<Actor> struck;
 Default { +NOGRAVITY +NOINTERACTION +NOBLOCKMAP Radius 24; Height 32; Scale .78; }
 void Lights(int phase) {
  LMRouteLamp.SetGroup(args[0],phase);
  level.PointInSector((-2040,homeY)).SetLightLevel(phase ? 254 : 164);
 }
 void ReverseLane() {
  armed=true;
  if(!travel) timer=36;
 }
 override void Tick() {
  Super.Tick();
  if(IsFrozen()) return;
  if(!initialized) {
   initialized=true;
   homeY=pos.y;
   direction=pos.x< -2040 ? 1 : -1;
   timer=args[0]==4 ? 60 : 128;
  }
  Actor hero=players[0].mo;
  if(!travel) {
   if(!armed && timer>35 && (!hero || hero.pos.x> -1710 || hero.pos.y<2440 || hero.pos.y>3610)) return;
   timer--;
   if(timer==35) A_StartSound("lm/bell",CHAN_BODY,0,.9,.6);
   if(timer<=35 && timer%5==0) Lights(timer%10==0 ? 0 : (armed ? 1 : 2));
   if(timer>0) return;
   travel=23; divert=armed; armed=false;
   struck.Clear();
   Lights(divert ? 1 : 2);
   A_StartSound("tempo/horn",CHAN_AUTO,0,.5);
  }
  double progress=(24-travel)/23.;
  double x=-2040+direction*(progress*368-184);
  SetOrigin((x,homeY+(divert ? 78*sin(180*progress) : 0),1),true);
  let it=BlockThingsIterator.Create(self,100);
  while(it.Next()) {
   Actor t=it.thing;
   if(!t || !t.bSHOOTABLE || t.health<=0 || (!t.player && !t.bISMONSTER)) continue;
   if(abs(t.pos.x-pos.x)>32+t.radius || abs(t.pos.y-pos.y)>24+t.radius || t.pos.z>40) continue;
   if(t is "LMArenaBoss" && !divert) continue;
   if(struck.Find(t)<struck.Size()) continue;
   struck.Push(t);
   if(t is "LMArenaBoss") Hit(self,t,500,'BumperCar',0);
   else Hit(self,t,t.player ? 14 : 90,'BumperCar',12,3);
   A_StartSound("lm/bump",CHAN_AUTO);
  }
  if(--travel==0) {
   direction=-direction;
   Lights(0);
   timer=armed ? 36 : 112;
  }
 }
 States { Spawn: RFBC A -1; Stop; }
}
