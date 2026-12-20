// Chapter 3, Merchandise Mart to Corporate. One serialized handler per map.
// Buttons are one-shot Thing_Activate lines. All shutters open permanently.
class CityShift : EventHandler {
 int plugged;
 bool safeDown, paid;
 Array<int> windows;
 bool On(int n) const { return (plugged & (1<<n))!=0; }
 void Open(int n) {
  level.ExecuteSpecial(11,players[0].mo,null,false,n,32,0);
 }
 void SwitchOn(int n) {
  if(On(n)) return;
  plugged|=1<<n;
  LMRouteLamp.SetGroup(n,1);
  players[0].mo.A_StartSound("lm/bell",CHAN_AUTO,0,.76,ATTN_NONE);
  switch(level.levelnum) {
   case 12: Open(73); break;
   case 13: Open(70+n); break;
   case 14:
    if(n<3) {
     let booth=level.PointInSector((n==1 ? -960 : 960,512));
     booth.SetLightLevel(242);
     if(On(1) && On(2)) Open(74);
    } else Open(75);
    break;
   case 15:
    if(On(1) && On(2) && On(3)) {
     let hr=SwitchboardHR(ThinkerIterator.Create("SwitchboardHR").Next());
     if(hr) hr.Disconnect();
    }
    break;
   case 16:
    players[0].mo.GiveInventory("CellPack",1);
    Open(72);
    break;
  }
 }
 override void WorldTick() {
  if(level.levelnum!=13 && level.levelnum!=16) return;
  Actor hero=players[0].mo;
  if(!hero || hero.health<=0) return;
  if(level.levelnum==16) {
   if(!On(1) && hero.pos.y> -470 && (level.time%84==18 || level.time%84==26))
    hero.A_StartSound("lm/bell",CHAN_AUTO,0,.34,ATTN_NONE,1.23);
   return;
  }
  if(!windows.Size()) {
   let sky=TexMan.CheckForTexture("LM13B",TexMan.Type_Any);
   for(int i=0;i<level.lines.Size();i++) {
    let wall=level.lines[i].sidedef[0];
    if(wall && wall.GetTexture(Side.mid)==sky) windows.Push(i);
   }
  }
  // The two windows in each bay move in opposite UV directions. Stopping
  // at a platform also kills its moving strap hazards for good.
  for(int i=0;i<windows.Size();i++) {
   let wall=level.lines[windows[i]].sidedef[0];
   double x=wall.V1().p.x;
   if(x<1024 ? On(1) : x<1536 ? On(2) : paid) continue;
   wall.AddTextureXOffset(Side.mid,wall.V1().p.y<wall.V2().p.y ? 3 : -3);
  }
 }
}

class CityControl : Actor {
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY RenderStyle "None"; }
 override void Activate(Actor activator) {
  let board=CityShift(EventHandler.Find("CityShift"));
  if(board) board.SwitchOn(args[0]);
 }
 States { Spawn: TNT1 A -1; Stop; }
}

class PriceTag : FastProjectile {
 Default {
  Radius 4; Height 5; Speed 68; Damage 7; DamageType "Marked";
  Obituary "%o went on clearance.";
 }
 States {
 Spawn: C3PT A -1 Bright; Stop;
 Death: PUFF AB 3 Bright; Stop;
 }
}
class PriceGun : Weapon {
 Default {
  Weapon.SlotNumber 4; Weapon.SelectionOrder 540;
  Weapon.AmmoType "Clip"; Weapon.AmmoUse 1; Weapon.AmmoGive 64;
  Inventory.PickupMessage "Pneumatic price gun. Everything must fucking go.";
  Tag "Price gun"; Obituary "%o went on clearance.";
 }
 States {
 Spawn: C3PG A -1 Bright; Stop;
 Ready: C2NG D 1 A_WeaponReady; Loop;
 Deselect: C2NG D 1 A_Lower; Loop;
 Select: C2NG D 1 A_Raise; Loop;
 Fire:
  C2NG E 2 Bright { A_StartSound("c2/nail",CHAN_WEAPON); A_FireProjectile("PriceTag",0,true,0,4); }
  C2NG F 3;
  C2NG D 3 A_ReFire;
  Goto Ready;
 }
}

class CitySafe : Actor {
 Vector3 center;
 Default {
  Health 96; Radius 33; Height 80; Mass 10000; Tag "Rolling safe";
  +SHOOTABLE +SOLID +NOBLOOD +DONTTHRUST +NOGRAVITY
 }
 override void PostBeginPlay() {
  Super.PostBeginPlay();
  center=pos;
 }
 override void Tick() {
  Super.Tick();
  if(health>0 && !IsFrozen()) SetOrigin(center+(142*sin(level.time*2),0,0),true);
 }
 override int DamageMobj(Actor inflictor, Actor source, int damage, Name mod, int flags, double angle) {
  if(!source || !source.player) return 0;
  // A price tag punches the lock in one hit. Ordinary guns are a fallback
  // for a player who spent all the clips in the loading dock.
  return Super.DamageMobj(inflictor,source,mod=='Marked' ? 200 : damage,mod,flags,angle);
 }
 override void Die(Actor source, Actor inflictor, int flags, Name cause) {
  let board=CityShift(EventHandler.Find("CityShift"));
  if(board) { board.safeDown=true; board.Open(72); }
  A_StartSound("tempo/crash",CHAN_BODY);
  Super.Die(source,inflictor,flags,cause);
 }
 States {
 Spawn: C3SF AB 7; Loop;
 Death: C3SF C 8 Bright A_NoBlocking; C3SF D -1; Stop;
 }
}

class StrapHazard : Actor {
 Vector3 pivot;
 int nextHit;
 Default { +NOGRAVITY +NOINTERACTION +NOBLOCKMAP }
 override void PostBeginPlay() { Super.PostBeginPlay(); pivot=pos; }
 override void Tick() {
  Super.Tick();
  if(IsFrozen()) return;
  let board=CityShift(EventHandler.Find("CityShift"));
  bool still=board && board.On(args[0]);
  double swing=still ? 0 : sin(level.time*5+args[1]);
  // The carriage slides along a level overhead track. Keep the mounting
  // plate on its underside at z=201, including at the ends of the run.
  SetOrigin(pivot+(104*swing,0,34),true);
  let hero=players[0].mo;
  if(!still && hero && hero.health>0 && level.time>nextHit && Distance2D(hero)<26) {
   nextHit=level.time+46;
   hero.DamageMobj(self,self,5,'Strap');
   hero.A_StartSound("lm/bump",CHAN_AUTO);
   hero.Thrust(3,swing>0 ? 0 : 180);
  }
 }
 States { Spawn: C3ST A -1; Stop; }
}

// The punch lands where the red ticket appeared, not where its target ran.
class TicketStamp : Actor {
 Default { +NOGRAVITY +NOINTERACTION +NOBLOCKMAP RenderStyle "Add"; }
 States { Spawn: C3TM ABABABAB 3 Bright; Stop; }
}
class FareInspector : C2Boss {
 Vector3 mark;
 bool spoke;
 Default {
  PainSound "cast/suptpain"; DeathSound "cast/suptdown";
  Health 760; Speed 10; Mass 900; Radius 29; Height 98; Scale .65;
  PainChance 26; Tag "Fare Inspector"; Obituary "%o didn't pay the fare.";
  DamageFactor "Marked",1.65;
 }
 void PunchIn() {
  if(!target) return;
  if(!spoke) {
   Talk();
   spoke=true;
  }
  mark=target.pos;
  Spawn("TicketStamp",mark);
  A_StartSound("lm/bell",CHAN_BODY);
 }
 override void Die(Actor source, Actor inflictor, int flags, Name cause) {
  let board=CityShift(EventHandler.Find("CityShift"));
  if(board) { board.paid=true; board.Open(74); }
  Super.Die(source,inflictor,flags,cause);
 }
 States {
 Spawn: LMFI A 5 ArrivalLook; Loop;
 See: LMFI BBACCA 3 RangeFight(95,270,.7,.42,.55,36,60,890); Loop;
 Melee:
 Missile:
  LMFI D 23 Bright { A_FaceTarget(); PunchIn(); }
  LMFI E 7 {
   if(!target || !CheckSight(target)) return ResolveState("Jammed");
   if((mark.xy-target.pos.xy).Length()<64) target.DamageMobj(self,self,20,'Fare');
   Spawn("TeleportFog",mark);
   A_StartSound("lm/bump",CHAN_BODY);
   return ResolveState(null);
  }
  LMFI A 7; Goto See;
 Jammed: LMFI F 43 A_StartSound("c2/glass",CHAN_BODY); Goto See;
 Pain: LMFI F 4 A_Pain; Goto See;
 Death:
 XDeath:
  LMFI F 0 A_Scream;
  LMFI F 6 A_StartSound("lm/coin",CHAN_BODY);
  LMFI G 7 A_NoBlocking;
  LMFI H -1; Stop;
 }
}

class SwitchboardHR : C2Boss {
 override int Speaker() { return 4; }
 bool live, spoke;
 Default {
  PainSound "cast/vibepain"; DeathSound "cast/vibedown";
  Health 1450; Speed 10; Mass 2000; Radius 32; Height 102; Scale .69;
  PainChance 24; Tag "Human Resources"; Obituary "%o was put on hold.";
  +DONTTHRUST
 }
 void Disconnect() {
  live=true;
  A_StartSound("c2/glass",CHAN_BODY);
  SetStateLabel("Exposed");
 }
 override int DamageMobj(Actor inflictor, Actor source, int damage, Name mod, int flags, double angle) {
  if(!live) return 0;
  return Super.DamageMobj(inflictor,source,damage,mod,flags,angle);
 }
 override void Die(Actor source, Actor inflictor, int flags, Name cause) {
  let board=CityShift(EventHandler.Find("CityShift"));
  if(board) { board.paid=true; board.Open(75); }
  Super.Die(source,inflictor,flags,cause);
 }
 States {
 Spawn: LMHR A 5 Bright ArrivalLook; Loop;
 See:
  LMHR A 4 Bright {
   if(live) return ResolveState("Hunt");
   if(!target || target.health<=0) return ResolveState("Spawn");
   A_FaceTarget();
   if(!spoke) {
    Talk();
    spoke=true;
   }
   return ResolveState(null);
  }
  LMHR D 9 Bright A_StartSound("lm/bell",CHAN_BODY);
  LMHR D 10 Bright A_StartSound("lm/bell",CHAN_BODY);
  LMHR E 8 Bright { if(target && CheckSight(target)) A_SpawnProjectile("Binder",58); }
  LMHR A 47 Bright; Loop;
 Exposed: LMHR F 42; Goto Hunt;
 Hunt: LMHR BBACCA 3 RangeFight(170,430,.7,.46,.5,42,68,960); Loop;
 Melee:
 Missile:
  LMHR D 10 A_StartSound("lm/bell",CHAN_BODY);
  LMHR D 10 A_FaceTarget;
  LMHR E 5 Bright {
   A_SpawnProjectile("Binder",58,0,-9);
   A_SpawnProjectile("Binder",58,0,9);
   if(health<660) A_SpawnProjectile("Binder",58);
  }
  LMHR A 9; Goto Hunt;
 Pain: LMHR F 6 A_Pain; Goto Hunt;
 Death:
 XDeath:
  LMHR F 0 A_Scream;
  LMHR F 6 A_StartSound("c2/binder",CHAN_BODY);
  LMHR G 8 A_NoBlocking;
  LMHR H -1; Stop;
 }
}

class CityHints {
 static String Get(Actor mo, int age, bool bossDown) {
  let stateNow=CityShift(EventHandler.Find("CityShift"));
  if(!stateNow) return "";
  double x=mo.pos.x/128., y=-mo.pos.y/128.;
  switch(level.levelnum) {
   case 12:
    if(!stateNow.safeDown) {
     if(x<6) return "SAMPLE SALE   /   FOLLOW THE YELLOW TAPE EAST";
     return "SLOT 4   /   SHOOT THE ROLLING SAFE BY THE SHUTTER";
    }
    if(y>=0) return "LOCK BLOWN   /   NORTH THROUGH THE SHUTTER";
    if(x<6) return stateNow.On(1) ? "COPY KEY WEST   /   E FOR A SECRET SHIFT" : "PLUG IN THE COPIER   /   E AT THE SOUTH WALL";
    return "EAST LIFT TO THE TRAIN   /   WEST TO THE COPY ROOM";
   case 13:
    if(!stateNow.On(1)) return x<4 ? "BOARD EAST   /   DODGE THE SWINGING HANDGRIPS" : "DODGE THE GRIPS   /   E AT STOP ON THE NORTH WALL";
    if(!stateNow.On(2)) return x<8 ? "CLARK   /   EAST TO THE NEXT CAR" : "LAKE   /   E AT STOP ON THE NORTH WALL";
    if(stateNow.paid) return "FARE PAID   /   E AT NAVY PIER IN THE NORTH CAB";
    return x<12 ? "BOARD THE FRONT CAR TO THE EAST" : "FARE INSPECTOR   /   KEEP MOVING OR HIDE BEHIND POLES";
   case 14:
    if(x< -14 && y>7) return "STEP INTO THE PORTAL   /   ARCADE";
    if(x< -13.5 && y>7) return "MIDWAY   /   AT THE GOLD STAR PRESS E";
    if(x< -5 && y>6) return "THE MIDWAY   /   FOLLOW THE STAR WEST";
    if(!stateNow.On(1) && !stateNow.On(2)) return "KILL BOTH PROJECTORS   /   EAST AND WEST BOOTHS";
    if(!stateNow.On(1)) return "ONE FEED LEFT   /   WEST BOOTH, E AT THE RED PANEL";
    if(!stateNow.On(2)) return "ONE FEED LEFT   /   EAST BOOTH, E AT THE RED PANEL";
    if(!stateNow.On(3)) return "GATE OPEN   /   E AT FOCUS ON THE FAR NORTH PIER";
    return "ADDRESS FOUND   /   EAST TO CORPORATE";
   case 15:
    if(stateNow.paid) return "HR IS DOWN   /   SLAM THE PHONE IN THE NORTH OFFICE";
    if(!stateNow.On(1)) return "HR SHIELDED   /   UNPLUG LINE 1 ON THE WEST WALL";
    if(!stateNow.On(2)) return "HR SHIELDED   /   UNPLUG LINE 2 ON THE EAST WALL";
    if(!stateNow.On(3)) return "HR SHIELDED   /   UNPLUG LINE 3 ON THE NORTH WALL";
    return "ALL LINES DEAD   /   FINISH HR";
   case 16:
    if(stateNow.On(1)) return "OFF HOLD   /   EAST LIFT TO THE TRAIN";
    return "CROSS THE BLACK TONER   /   ANSWER THE GOLD PHONE NORTH";
  }
  return "";
 }
}
