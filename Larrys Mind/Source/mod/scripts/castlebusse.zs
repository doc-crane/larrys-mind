// Chapter 2, MAP07 Medieval Times and MAP08 Busse Woods (castle.py, busse.py,
// chase.py). Scenery and the few moving parts those two maps need:
//
//  12120 RegionalLimo   Regional's stretch limo. Follows MapSpots from tid arg0
//                       (arg1 of them). arg2 1 = pulls away on its own when the
//                       hero comes near (the one at the Busse Woods red gate).
//  12121 ParkedCar      A parked sedan. arg0 picks the paint: 0-3 civilian, 4 police.
//  12122 SwordStone     The sword in the stone in the Medieval Times gift shop.
//  12123 LMRelay        Runs its own thing special when activated, so one
//                       Thing_Activate can set off several things at once.
//  12124 MTTorch        Standing iron torch.
//  12125 BussePontoon   The Busse Lake pontoon: dock, island, dam. Leaves a stop
//                       only with the hero aboard, carries whoever stands on it.
//  12126 ChaseCue       The cut to the limo chase at the end of MAP08.
//  12127 SpillwayControl The spillway current. Activate it to close the floodgates.
//  12128 LakeWater      Deep water slows movement without replacing weapons.

class LMRelay : Actor {
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY +DONTSPLASH RenderStyle "None"; }
 override void Activate(Actor activator) {
  Level.ExecuteSpecial(special,activator,null,false,args[0],args[1],args[2],args[3],args[4]);
 }
 override void Deactivate(Actor activator) {}
 States { Spawn: TNT1 A -1; Stop; }
}

class MTTorch : Actor {
 Default { Radius 8; Height 56; +SOLID; }
 States { Spawn: MTTR ABCD 4 Bright; Loop; }
}

class SwordStone : Actor {
 Default { Radius 18; Height 36; +SOLID; }
 States { Spawn: MTSS A -1; Stop; }
}

class HighwaySign : Actor {
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY Scale 0.7; }
 override void PostBeginPlay() {
  Super.PostBeginPlay();
  frame=clamp(args[0],0,4);
  if(frame!=2) scale=(0.35,0.35);
 }
 States { Spawn: BWSD A -1; Stop; }
}

class ParkedCar : Actor {
 Default { Radius 40; Height 50; Mass 5000; Scale 0.5; +SOLID +DONTTHRUST +NOBLOOD +NOTAUTOAIMED; }
 override void PostBeginPlay() {
  Super.PostBeginPlay();
  frame=clamp(args[0],0,4);
 }
 // Only cruisers at the chase roadblock can be knocked aside.
 bool BreakAway(Actor driver, Vector2 dir, double speed) {
  if(!args[1] || !bSOLID || speed<8) return false;
  Vector2 edge=(-dir.y,dir.x);
  double side=(driver.Vec2To(self) dot edge)<0 ? -1 : 1;
  bSOLID=false;
  vel=(dir*speed*.70+edge*side*speed*.96,7);
  A_StartSound("tempo/crash",CHAN_BODY,0,.85);
  for(int i=0;i<8;i++) {
   let sparks=Spawn("BulletPuff",pos+(frandom(-30,30),frandom(-30,30),frandom(10,40)));
   if(sparks) sparks.vel=(edge*side*frandom(1,9),frandom(2,7));
  }
  return true;
 }
 States { Spawn: BWCR A -1; Stop; }
}

// Shared by the limo and the pontoon: walk a chain of MapSpots by tid.
mixin class LMRoute {
 int spot;
 Actor RouteSpot(int k) {
  if(args[1]<=0 || k<0 || k>=args[1]) return null;
  let it=Level.CreateActorIterator(args[0]+k);
  return it.Next();
 }
 // Move up to step units toward p. Returns true on arrival.
 bool StepTo(Actor p, double step, double turn) {
  Vector2 to=p.pos.xy-pos.xy;
  double len=to.Length();
  if(len>1) {
   double want=VectorAngle(to.x,to.y);
   angle+=clamp(DeltaAngle(angle,want),-turn,turn);
  }
  if(len<=step) {
   SetOrigin((p.pos.xy,pos.z),true);
   SetZ(floorz);
   return true;
  }
  SetOrigin((pos.xy+to/len*step,pos.z),true);
  SetZ(floorz);
  return false;
 }
}

class RegionalLimo : Actor {
 mixin LMRoute;
 bool going, parked;
 double speed;
 Default {
  Radius 44; Height 54; Mass 10000; Scale 0.5; Tag "Regional's limo";
  +SOLID +DONTTHRUST +NOBLOOD +NOTAUTOAIMED +NODAMAGE;
 }
 override void Activate(Actor activator) { going=true; }
 override void Tick() {
  Super.Tick();
  if(parked || isFrozen()) return;
  let mo=players[consoleplayer].mo;
  double d=mo ? Distance2D(mo) : 99999;
  if(!going && args[2]==1 && d<1100) going=true;
  if(!going) return;
  // Keep just out of reach: run when the Tempo closes in, wait when it drops back.
  double want;
  if(args[2]==1) want=7;
  else if(d<480) want=27;
  else if(d<900) want=21;
  else if(d<1500) want=13;
  else want=0; // Stay in reach if the driver parks or gets spun around.
  speed+=clamp(want-speed,-1.2,0.7);
  if(!IsActorPlayingSound(CHAN_6)) A_StartSound("tempo/engine",CHAN_6,CHANF_LOOPING,0.35,ATTN_NORM,0.55);
  let p=RouteSpot(spot);
  if(!p) {
   // Out of road: the one at the park gate drives off into the trees.
   if(args[2]==1) {A_StopSound(CHAN_6); Destroy();}
   else parked=true;
   return;
  }
  if(StepTo(p,speed,6)) {
   if(p.args[0]==1) {
    // Into Regional's garage. The door comes down behind it.
    parked=true;
    A_StopSound(CHAN_6);
    if(p.args[1]) Level.ExecuteSpecial(10,null,null,false,p.args[1],24);
    return;
   }
   spot++;
  }
 }
 States { Spawn: BWLM A -1; Stop; }
}

class BussePontoon : Actor {
 mixin LMRoute;
 int waitTics, boardTics;
 bool useHeld;
 Default {
  Radius 72; Height 24; Mass 10000; Tag "Pontoon";
  +SOLID +ACTLIKEBRIDGE +DONTTHRUST +NOBLOOD +NOTAUTOAIMED +NODAMAGE +NOGRAVITY;
 }
 override void PostBeginPlay() {
  Super.PostBeginPlay();
  SetZ(floorz);
 }
 bool OnDeck(Actor a) const {
  return a && a!=self && a.bSOLID && abs(a.pos.z-(pos.z+height))<=2
   && abs(a.pos.x-pos.x)<=radius+a.radius*0.5 && abs(a.pos.y-pos.y)<=radius+a.radius*0.5;
 }
 bool HeroAboard() {
  for(int i=0;i<MAXPLAYERS;i++) if(playeringame[i] && players[i].mo && OnDeck(players[i].mo)) return true;
  return false;
 }
 // The boat stops if the rider slips. Let them climb back on from the
 // water, or step straight aboard from any landing without aiming down.
 bool InReach(Actor mo) const {
  return mo && mo.health>0 && Distance2D(mo)<=150 && abs(mo.pos.z-pos.z-height)<=32
   && !mo.FindInventory("TempoSeat") && CheckSight(mo);
 }
 void Board(Actor mo) {
  if(!InReach(mo) || OnDeck(mo)) return;
  Vector3 before=mo.pos;
  mo.SetOrigin((pos.xy,pos.z+height),false);
  if(!mo.CheckPosition(mo.pos.xy)) {
   mo.SetOrigin(before,false);
   return;
  }
  mo.vel=(0,0,0);
  mo.player.vel=(0,0);
  mo.A_StartSound("misc/w_pkup",CHAN_AUTO,0,.45);
 }
 override void Tick() {
  Super.Tick();
  if(isFrozen()) return;
  bool pressed=!!(players[0].original_cmd.buttons & BT_USE);
  if(pressed && !useHeld) Board(players[0].mo);
  useHeld=pressed;
  let p=RouteSpot(spot);
  if(!p) {spot=0; return;}
  bool hero=HeroAboard();
  // At the center of the deck the rider's camera can be inside the
  // billboard as the boat turns. Keep the solid deck, hide its sprite
  // for the rider and show it again as soon as they step off.
  bINVISIBLE=OnDeck(players[consoleplayer].mo);
  // Wait at a stop until the hero has been aboard a moment.
  if(waitTics>0 || (p.args[0]==1 && Distance2D(p)<1)) {
   // Wait at the dam for the rider to get off. Only a new boarding
   // should start the return trip to the original dock.
   if(waitTics==2 && hero) return;
   if(waitTics==2) waitTics=1;
   boardTics=hero ? boardTics+1 : 0;
   // Give the player time to step off and get the badge. Don't
   // leave the island for the dam until the badge is aboard.
   if(boardTics<65) return;
   if(spot==3 && (!players[consoleplayer].mo || !players[consoleplayer].mo.FindInventory("YellowCard"))) return;
   waitTics=0; boardTics=0;
   spot=(spot+1)%args[1];
   p=RouteSpot(spot);
   A_StartSound("misc/w_pkup",CHAN_AUTO,0,0.4);
  }
  if(!hero) { A_StopSound(CHAN_6); return; }
  // Gather the riders, move, set them down where they stood.
  Array<Actor> riders;
  let it=BlockThingsIterator.Create(self,radius+64);
  while(it.Next()) if(OnDeck(it.thing)) riders.Push(it.thing);
  Vector2 from=pos.xy;
  bool there=StepTo(p,5,3);
  Vector2 delta=pos.xy-from;
  for(int i=0;i<riders.Size();i++) {
   let r=riders[i];
   r.SetOrigin((r.pos.xy+delta,pos.z+height),true);
  }
  if(!IsActorPlayingSound(CHAN_6)) A_StartSound("tempo/engine",CHAN_6,CHANF_LOOPING,0.25,ATTN_NORM,0.4);
  if(there && p.args[0]==1) {waitTics=spot==6 ? 2 : 1; A_StopSound(CHAN_6);}
  else if(there) spot=(spot+1)%args[1];
 }
 States { Spawn: BWPN A -1; Stop; }
}

class ChaseCue : Actor {
 bool used;
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY RenderStyle "None"; }
 override void Activate(Actor activator) {
  if(used) return;
  Actor who=players[consoleplayer].mo;
  if(activator && activator.player) who=activator;
  let mo=PlayerPawn(who);
  if(!mo) return;
  used=true;
  Actor car=Level.CreateActorIterator(args[0]).Next();
  Actor limo=Level.CreateActorIterator(args[1]).Next();
  // Already driving: bring the Tempo along. Otherwise the one left at the lot goes away.
  let seat=TempoSeat(mo.FindInventory("TempoSeat"));
  if(seat) {
   if(car) {
    mo.SetOrigin(car.pos,false); mo.angle=car.angle; mo.vel=(0,0,0); mo.player.vel=(0,0);
    seat.speed=seat.lastSpeed=seat.steer=seat.sway=seat.swayVel=0;
    seat.tracking=false; seat.enterTic=level.time;
    car.Destroy();
   }
  } else {
   let old=Level.CreateActorIterator(args[2]).Next();
   if(old) old.Destroy();
   if(car) {
    mo.SetOrigin(car.pos,false); mo.angle=car.angle; mo.vel=(0,0,0); mo.player.vel=(0,0);
    car.Used(mo);
   }
  }
  let drive=TempoDrive(EventHandler.Find("TempoDrive"));
  if(drive) { drive.limo=limo; drive.wreckTic=0; }
  mo.A_SetBlend("00 00 00",0.85,24);
  mo.A_StartSound("tempo/horn",CHAN_AUTO,0,.7,ATTN_NONE,1.15);
  if(limo) limo.Activate(mo);
 }
 States { Spawn: TNT1 A -1; Stop; }
}

// Collects the sectors carrying a tag once, so the per-tic checks are cheap.
mixin class LMTagged {
 Array<int> secs;
 void FindSectors(int tag) {
  let it=Level.CreateSectorTagIterator(tag);
  int s;
  while((s=it.Next())>=0) secs.Push(s);
 }
 bool InTagged(Actor a) {
  return a.CurSector && secs.Find(a.CurSector.Index())!=secs.Size();
 }
}

class SpillwayControl : Actor {
 mixin LMTagged;
 bool closed;
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY RenderStyle "None"; }
 override void PostBeginPlay() {
  Super.PostBeginPlay();
  FindSectors(args[0]);
 }
 override void Activate(Actor activator) {
  if(closed) return;
  closed=true;
  // Floodgates shut: the current dies and the channel drains to wet concrete.
  let tex=TexMan.CheckForTexture("BWSPILL",TexMan.Type_Any);
  for(int i=0;i<secs.Size();i++) level.sectors[secs[i]].SetTexture(Sector.floor,tex);
  A_StartSound("tempo/crash",CHAN_AUTO,0,0.5,ATTN_NONE,0.5);
  Console.MidPrint(SmallFont,"FLOODGATES CLOSED\nTHE SPILLWAY IS DRAINING");
 }
 override void Tick() {
  Super.Tick();
  if(closed || isFrozen()) return;
  for(int i=0;i<secs.Size();i++) level.sectors[secs[i]].AddYOffset(Sector.floor,3);
  // The current shoves anything standing in the channel back down it.
  let it=ThinkerIterator.Create("Actor");
  Actor a;
  while((a=Actor(it.Next()))) {
   if(!(a.player || a.bISMONSTER) || a.health<=0 || a.bNOGRAVITY) continue;
   if(a.pos.z>a.floorz+4 || !InTagged(a)) continue;
   a.vel.y-=1.15;
   if(a.vel.y<-14) a.vel.y=-14;
  }
 }
 States { Spawn: TNT1 A -1; Stop; }
}

// Keep the class readable for saves made with the original swim weapon.
// Never lock weapon switching while it is being put away.
class SwimHands : Weapon {
 Default {
  Weapon.SelectionOrder 9999; Weapon.AmmoUse 0; Weapon.UpSound ""; Tag "Swimming";
  +WEAPON.CHEATNOTWEAPON +WEAPON.NOALERT +WEAPON.NOAUTOFIRE +WEAPON.NO_AUTO_SWITCH +INVENTORY.UNDROPPABLE +INVENTORY.UNTOSSABLE
 }
 States {
 Ready: TNT1 A 1 A_WeaponReady(WRF_NOFIRE); Loop;
 Select: TNT1 A 1 A_Raise(36); Loop;
 Deselect: TNT1 A 1 A_Lower(36); Loop;
 Fire: TNT1 A 1; Goto Ready;
 }
}

class LakeWater : Actor {
 mixin LMTagged;
 Weapon was[MAXPLAYERS];
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY RenderStyle "None"; }
 override void PostBeginPlay() {
  Super.PostBeginPlay();
  FindSectors(args[0]);
 }
 override void Tick() {
  Super.Tick();
  if(isFrozen()) return;
  for(int i=0;i<MAXPLAYERS;i++) {
   if(!playeringame[i] || !players[i].mo) continue;
   let mo=players[i].mo;
   bool wet=mo.health>0 && !mo.FindInventory("TempoSeat") && mo.pos.z<=mo.floorz+2 && InTagged(mo);
   if(wet) {
    // Swimming changes speed only. Weapons and queued switches stay intact.
    double sp=mo.vel.xy.Length();
    if(sp>4.5) mo.vel.xy*=4.5/sp;
   }
   let h=Weapon(mo.FindInventory("SwimHands"));
   if(!h || mo.health<=0) continue;
   if(players[i].ReadyWeapon==h || players[i].PendingWeapon==h) {
    if(was[i] && was[i].Owner==mo) players[i].PendingWeapon=was[i];
    else mo.PickNewWeapon(null);
   } else h.Destroy();
  }
 }
 States { Spawn: TNT1 A -1; Stop; }
}
