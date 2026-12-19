// OfficeBot lives outside the ShiftLead family, so the crowd radio can
// never give it a human voice. Its delivery alarm comes straight from the machine.
class OfficeBot : Actor {
 int reloadAt;

 Default {
  Monster;
  Health 125; Speed 7; Radius 23; Height 94; Scale .55; Mass 340;
  +NOBLOOD +NOINFIGHTING
  PainChance 74; PainSound "c2/shield";
  Tag "OfficeBot"; Obituary "%o signed for a special delivery.";
  DropItem "Clip";
 }

 void Standby() {
  let radio=ShiftRadio(EventHandler.Find("ShiftRadio"));
  if(!radio || radio.arrived) A_Look();
 }
 void Track() {
  if(target && target.health>0 && level.time>=reloadAt &&
     Distance2D(target)<1010 && CheckSight(target)) {
   // Commit to this bearing on the warning. A lateral step will save you
   // even after the muzzle lights up. No radius damage through the desks.
   A_FaceTarget();
   reloadAt=level.time+117;
   SetStateLabel("Dispatch");
   return;
  }
  if(!target || target.health<=0 || !CheckSight(target) || Distance2D(target)>512)
   A_Chase(null,null);
  else A_FaceTarget();
 }
 void Alarm() {
  A_StartSound("future/bot",CHAN_VOICE,0,.94,.65);
  let radio=ShiftRadio(EventHandler.Find("ShiftRadio"));
  if(!radio || level.time<radio.subtitleEnd || !target || !target.player) return;
  radio.caption="PACKAGE OUT!";
  radio.isRanger=false; radio.speaker=5;
  radio.subtitleEnd=level.time+36;
  radio.nextTime=max(radio.nextTime,radio.subtitleEnd+22);
 }
 override void Die(Actor source, Actor inflictor, int flags, Name cause) {
  if(source && source==players[0].mo) {
   let radio=ShiftRadio(EventHandler.Find("ShiftRadio"));
   if(radio) radio.PlayerKill();
   let score=TempoDrive(EventHandler.Find("TempoDrive"));
   if(score) score.TakeDown(source,cause);
  }
  Super.Die(source,inflictor,flags,cause);
 }
 States {
 Spawn: BOTX A 5 Standby; Loop;
 See: BOTX BBACCA 4 Track; Loop;
 Dispatch:
  BOTX D 16 Bright Alarm;
  BOTX D 7 A_StartSound("c2/forkbeep",CHAN_BODY,0,.55,1.,1.55);
  BOTX D 8 Bright;
  BOTX E 9 Bright {
   A_SpawnProjectile("SpecialDelivery",39,0,0,CMF_AIMDIRECTION|CMF_ABSOLUTEPITCH,0);
   A_StartSound("c2/whoosh",CHAN_WEAPON);
  }
  BOTX A 12;
  Goto See;
 Pain: BOTX F 5 A_Pain; Goto See;
 Death:
 XDeath:
  BOTX F 5 Bright { A_StartSound("c2/forkhorn",CHAN_VOICE,0,.52,1.,.68); }
  BOTX G 6 { A_NoBlocking(); Spawn("TempoBoom",pos+(0,0,27)); }
  BOTX H -1; Stop;
 }
}

// A single straight, relatively slow gag missile. The blast is cosmetic.
class SpecialDelivery : Actor {
 Default {
  Projectile; Radius 6; Height 7; Speed 14; Damage 2; Scale .27;
  DeathSound "weapons/rocklx";
  Obituary "%o got shafted by OfficeBot.";
 }
 States {
 Spawn:
  DKRK A 2 Bright;
  DKRK B 2 Bright A_SpawnItemEx("SmokeWisp",0,0,0,0,0,.4);
  DKRK C 2 Bright;
  Loop;
 Death:
  MISL BCD 4 Bright;
  Stop;
 }
}
