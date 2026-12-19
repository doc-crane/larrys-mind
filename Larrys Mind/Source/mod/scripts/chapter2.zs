// ================================================================ Chapter 2: Regional
// New enemies, bosses and weapons. DoomEdNums are in mod/MAPINFO (12100-12112) and
// the build contract for the maps is Source/CHAPTER2.md. Every sheet uses the Chapter 1
// layout: A ready, B/C walk, D wind-up, E attack, F pain, G falling, H down.

// Lines the new crowd shouts. ShiftRadio rotates speakers the same way as Chapter 1.
class C2Lines {
 static const String Caption[]={
  // 5 Rent-a-Cop
  "SIR! SIR!","STOP RESISTING!","I'M CALLING IT IN!",
  // 6 Cart Guy
  "COMING THROUGH!","BEHIND! BEHIND!","WATCH YOUR ANKLES!",
  // 7 Lanyard Bro
  "LET'S CIRCLE BACK!","SYNERGY, BRO!","CAN I GET YOUR CARD?",
  // 8 Wench
  "HUZZAH, ASSHOLE!","EAT YOUR FUCKING CHICKEN!","NO FORKS, PEASANT!",
  // 9 Knight
  "FOR THE KING!","YIELD, KNAVE!","GET OFF MY HORSE!"
 };
 static const int Tics[]={56,60,62, 56,56,56, 58,62,64, 58,71,64, 56,59,66};
 static int Color(int speaker) {
  if(speaker==5) return Font.CR_SAPPHIRE;
  if(speaker==6) return Font.CR_BROWN;
  if(speaker==7) return Font.CR_GREEN;
  if(speaker==8) return Font.CR_PURPLE;
  if(speaker==9) return Font.CR_GRAY;
  if(speaker==10) return Font.CR_RED;      // District Manager
  if(speaker==11) return Font.CR_YELLOW;   // Regional
  if(speaker==12) return Font.CR_ORANGE;   // Joe D
  return Font.CR_GOLD;
 }
}

// Shared bits: every Chapter 2 regular is a ShiftLead, so it waits for the Tempo
// intro, counts for the hero's kill quips and talks through ShiftRadio.
class C2Foe : ShiftLead {
 virtual int Speaker() { return 3; }
 Default { +NOBLOOD }
}

// ---------------------------------------------------------------- Rent-a-Cop (12100)
// Doom's zombieman: a hitscan taser at mid range, drops a clip.
class RentACop : C2Foe {
 override int Speaker() { return 5; }
 Default {
  PainSound "cast/coppain"; DeathSound "cast/copdown";
  Health 50; Speed 8; Radius 18; Height 64; Scale 0.48;
  PainChance 200; Tag "Rent-a-Cop"; Obituary "%o got tased by a Rent-a-Cop.";
  DropItem "Clip";
  AttackSound "c2/taser";
 }
 States {
 Spawn:
  C2RC A 6 ArrivalLook;
  Loop;
 See:
  C2RC BBACCA 3 RangeFight(150,380,.8,.6,.7,40,70,520);
  Loop;
 Melee:
 Missile:
  C2RC D 10 A_FaceTarget;
  C2RC E 6 Bright A_CustomBulletAttack(16,0,1,random(1,4)*3,"TaserPuff",1100,CBAF_NORANDOM);
  C2RC D 6;
  Goto See;
 Pain:
  C2RC F 5 A_Pain;
  Goto See;
 Death:
 XDeath:
  C2RC F 5 A_Scream;
  C2RC G 6 A_NoBlocking;
  C2RC H -1;
  Stop;
 Raise:
  C2RC GF 4;
  Goto See;
 }
}
class TaserPuff : BulletPuff {
 Default { +PUFFONACTORS; DamageType "Electric"; RenderStyle "Add"; Alpha 0.9; SeeSound "c2/taser"; }
}

// ---------------------------------------------------------------- Cart Guy (12101)
// Doom's pinky with a run-up: he lines up and shoves a cart train at you in a
// straight line. Sidestep and he slams into whatever is behind you.
class CartGuy : C2Foe {
 int charging;
 override int Speaker() { return 6; }
 Default {
  PainSound "cast/cartpain"; DeathSound "cast/cartdown";
  Health 110; Speed 10; Radius 24; Height 60; Scale 0.52; Mass 400;
  MeleeRange 70; PainChance 140; Tag "Cart Guy";
  Obituary "%o got run over by a Cart Guy."; HitObituary "%o got run over by a Cart Guy.";
  Damage 6;
 }
 States {
 Spawn:
  C2CG A 6 ArrivalLook;
  Loop;
 See:
  C2CG BBCC 3 A_Chase;
  Loop;
 Missile:
  C2CG D 14 A_FaceTarget;
  C2CG E 4 { A_StartSound("c2/cart",CHAN_BODY); A_SkullAttack(20); }
  C2CG E 4;
 Charge:
  C2CG E 3 { if(++charging>16 || vel.xy.Length()<4) { charging=0; vel=(0,0,0); bSKULLFLY=false; return ResolveState("See"); } return ResolveState(null); }
  Loop;
 Melee:
  C2CG D 8 A_FaceTarget;
  C2CG E 6 A_CustomMeleeAttack(random(3,8)*3,"c2/cart","","Melee",false);
  Goto See;
 Pain:
  C2CG F 5 A_Pain;
  Goto See;
 Death:
 XDeath:
  C2CG F 5 A_Scream;
  C2CG G 6 A_NoBlocking;
  C2CG H -1;
  Stop;
 Raise:
  C2CG GF 4;
  Goto See;
 }
}

// ---------------------------------------------------------------- Lanyard Bro (12102)
// The swarm. Conference sales reps, quick, flimsy, fling business cards.
class BusinessCard : Actor {
 Default { Projectile; Radius 5; Height 6; Speed 22; Damage 2; Scale 0.5; SeeSound "c2/flick"; Obituary "%o got networked to death."; }
 States {
 Spawn:
  C2BC AB 2;
  Loop;
 Death:
  C2BC B 4;
  Stop;
 }
}
class LanyardBro : C2Foe {
 override int Speaker() { return 7; }
 Default {
  PainSound "cast/bropain"; DeathSound "cast/brodown";
  Health 25; Speed 14; Radius 16; Height 62; Scale 0.46;
  PainChance 230; Tag "Lanyard Bro"; Obituary "%o got networked to death.";
 }
 States {
 Spawn:
  C2LB A 5 ArrivalLook;
  Loop;
 See:
  C2LB BBCC 2 A_Chase;
  Loop;
 Melee:
 Missile:
  C2LB D 6 A_FaceTarget;
  C2LB E 4 A_SpawnProjectile("BusinessCard",44,0,frandom(-4,4));
  C2LB D 3 A_FaceTarget;
  C2LB E 4 A_SpawnProjectile("BusinessCard",44,0,frandom(-4,4));
  Goto See;
 Pain:
  C2LB F 4 A_Pain;
  Goto See;
 Death:
 XDeath:
  C2LB F 4 A_Scream;
  C2LB G 5 A_NoBlocking;
  C2LB H -1;
  Stop;
 Raise:
  C2LB GF 4;
  Goto See;
 }
}

// ---------------------------------------------------------------- Gull (12103) / Falcon (12105)
// The flyer. Circles, then dives at you beak first.
class Gull : C2Foe {
 Default {
  Health 30; Speed 10; Radius 14; Height 24; Scale 0.42; Mass 40;
  +FLOAT +NOGRAVITY +DONTFALL; FloatSpeed 4;
  MeleeRange 56; PainChance 220; Tag "Gull";
  Obituary "%o got picked apart by a gull."; HitObituary "%o got picked apart by a gull.";
  Damage 3; SeeSound "c2/gull"; PainSound "c2/gull"; DeathSound "c2/gull"; ActiveSound "c2/gull";
 }
 States {
 Spawn:
  C2GU AB 6 ArrivalLook;
  Loop;
 See:
  C2GU AABB 3 A_Chase;
  Loop;
 Missile:
  C2GU C 8 A_FaceTarget;
  C2GU D 4 A_SkullAttack(16);
  C2GU CD 4;
  Goto See;
 Melee:
  C2GU C 6 A_FaceTarget;
  C2GU D 6 A_CustomMeleeAttack(random(2,5)*2,"c2/gull","","Melee",false);
  Goto See;
 Pain:
  C2GU E 4 A_Pain;
  Goto See;
 Death:
 XDeath:
  C2GU E 4 A_Scream;
  C2GU F 6 { A_NoBlocking(); bNOGRAVITY=false; bFLOAT=false; }
  C2GU G 6;
  C2GU H -1;
  Stop;
 Raise:
  C2GU GF 4;
  Goto See;
 }
}
class Falcon : Gull {
 Default { Health 30; Speed 13; Tag "Falcon"; Obituary "%o got hunted by the falconer's bird."; HitObituary "%o got hunted by the falconer's bird."; SeeSound "c2/falcon"; ActiveSound "c2/falcon"; PainSound "c2/falcon"; DeathSound "c2/falcon"; }
 States {
 Spawn:
  C2FA AB 6 ArrivalLook;
  Loop;
 See:
  C2FA AABB 3 A_Chase;
  Loop;
 Missile:
  C2FA C 6 A_FaceTarget;
  C2FA D 4 A_SkullAttack(20);
  C2FA CD 4;
  Goto See;
 Melee:
  C2FA C 5 A_FaceTarget;
  C2FA D 5 A_CustomMeleeAttack(random(2,5)*2,"c2/falcon","","Melee",false);
  Goto See;
 Pain:
  C2FA E 4 A_Pain;
  Goto See;
 Death:
 XDeath:
  C2FA E 4 A_Scream;
  C2FA F 6 { A_NoBlocking(); bNOGRAVITY=false; bFLOAT=false; }
  C2FA G 6;
  C2FA H -1;
  Stop;
 }
}

// ---------------------------------------------------------------- Wench (12104)
// Lobs turkey legs in an arc from the aisles. Grease splat when they land.
class TurkeyLeg : Actor {
 Default { Projectile; -NOGRAVITY; Gravity 0.55; Radius 6; Height 8; Speed 16; Damage 5; Scale 0.55; DeathSound "c2/splat"; Obituary "%o choked on a turkey leg."; }
 States {
 Spawn:
  C2TL ABCD 3;
  Loop;
 Death:
  C2TL E 6;
  C2TL F 6;
  Stop;
 }
}
class Wench : C2Foe {
 override int Speaker() { return 8; }
 Default {
  PainSound "cast/wenchpain"; DeathSound "cast/wenchdown";
  Health 80; Speed 8; Radius 17; Height 62; Scale 0.48;
  PainChance 150; Tag "Wench"; Obituary "%o choked on a turkey leg.";
 }
 States {
 Spawn:
  C2WN A 6 ArrivalLook;
  Loop;
 See:
  C2WN BBACCA 3 RangeFight(220,460,.7,.9,.7,50,80,420);
  Loop;
 Melee:
 Missile:
  C2WN D 10 A_FaceTarget;
  C2WN E 8 {
   if(!target) return;
   double d=Distance2D(target);
   A_SpawnProjectile("TurkeyLeg",50,0,0,CMF_AIMDIRECTION|CMF_ABSOLUTEPITCH,-clamp(d/40.0,8,32));
  }
  C2WN A 8;
  Goto See;
 Pain:
  C2WN F 5 A_Pain;
  Goto See;
 Death:
 XDeath:
  C2WN F 5 A_Scream;
  C2WN G 6 A_NoBlocking;
  C2WN H -1;
  Stop;
 Raise:
  C2WN GF 4;
  Goto See;
 }
}

// ---------------------------------------------------------------- Knight (12106)
// The heavy, Doom's Hell Knight. Mace up close, and his shield soaks most of
// what hits him from the front while he isn't swinging.
class CastleKnight : C2Foe {
 bool swinging;
 override int Speaker() { return 9; }
 override int DamageMobj(Actor inflictor, Actor source, int damage, Name mod, int flags, double angle) {
  Actor from=inflictor ? inflictor : source;
  if(from && !swinging && health>0 && !(flags&DMG_FORCED)) {
   double diff=abs(DeltaAngle(self.angle,AngleTo(from)));
   if(diff<55) {
    damage=max(1,damage*35/100);
    A_StartSound("c2/shield",CHAN_AUTO,CHANF_NOSTOP);
   }
  }
  return Super.DamageMobj(inflictor,source,damage,mod,flags,angle);
 }
 Default {
  PainSound "cast/knightpain"; DeathSound "cast/knightdown";
  Health 260; Speed 8; Radius 24; Height 72; Scale 0.56; Mass 600;
  MeleeRange 80; PainChance 60; Tag "Knight";
  Obituary "%o was knighted. Hard."; HitObituary "%o was knighted. Hard.";
 }
 States {
 Spawn:
  C2KN A 8 ArrivalLook;
  Loop;
 See:
  C2KN BBCC 4 A_Chase;
  Loop;
 Missile:
  Stop;
 Melee:
  C2KN D 10 { swinging=true; A_FaceTarget(); }
  C2KN E 6 A_CustomMeleeAttack(random(5,10)*3,"c2/mace","c2/whoosh","Melee",false);
  C2KN D 6 { swinging=false; }
  Goto See;
 Pain:
  C2KN F 6 { swinging=false; A_Pain(); }
  Goto See;
 Death:
 XDeath:
  C2KN F 6 { swinging=false; A_Scream(); }
  C2KN G 8 A_NoBlocking;
  C2KN H -1;
  Stop;
 Raise:
  C2KN GF 5;
  Goto See;
 }
}

// ---------------------------------------------------------------- Bosses
// A boss line cuts in over the crowd, same as the Superintendent's finale.
class C2Boss : C2Foe {
 int lineAt;
 void Say(String clip, String text, int tics, int who) {
  let radio=ShiftRadio(EventHandler.Find("ShiftRadio"));
  Actor hero=players[0].mo;
  if(!radio || !hero || level.time<lineAt) return;
  hero.A_StartSound(clip,CHAN_7,0,1.0,ATTN_NONE);
  radio.caption=text; radio.isRanger=false; radio.speaker=who;
  radio.subtitleEnd=level.time+tics; radio.nextTime=radio.subtitleEnd+40;
  lineAt=level.time+tics+70;
 }
 Default { +BOSS +NOINFIGHTING +DONTRIP; }
}

class Binder : Actor {
 Default { Projectile; Radius 8; Height 8; Speed 17; Damage 6; Scale 0.6; DeathSound "c2/binder"; Obituary "%o was written up by the District Manager."; }
 States {
 Spawn:
  C2BN ABCD 3;
  Loop;
 Death:
  C2BN E 6;
  Stop;
 }
}
// District Manager (12107): the red-key holder on MAP05, MAP06 and MAP08.
// The round follows the map (05, 06, 08): 800, 1000, 1200 health. Thing args
// are left free for the map's own death special.
class DistrictManager : C2Boss {
 int round;
 static const String DMCap[]={"YOU'RE NOT ON MY SCHEDULE.","LET'S TALK ABOUT YOUR ATTITUDE.","CLOCK OUT. PERMANENTLY."};
 static const int DMTics[]={62,75,70};
 override void PostBeginPlay() {
  Super.PostBeginPlay();
  round=level.levelnum>=8 ? 3 : (level.levelnum>=6 ? 2 : 1);
  int hp=600+200*clamp(round,1,3);
  health=hp; StartHealth=hp;
 }
 void Talk() { int n=random(0,2); Say(String.Format("c2/dm%d",n),DMCap[n],DMTics[n],10); }
 Default {
  PainSound "cast/dmpain"; DeathSound "cast/dmdown";
  Health 800; Speed 9; Radius 30; Height 100; Scale 0.65; Mass 800;
  PainChance 40; Tag "District Manager"; Obituary "%o got a final written warning from the District Manager.";
  DropItem "RedCard",255;
 }
 States {
 Spawn:
  C2DM A 6 ArrivalLook;
  Loop;
 See:
  C2DM BBACCA 3 RangeFight(160,420,.65,.3,.45,48,76,700);
  Loop;
 Melee:
 Missile:
  C2DM A 0 A_Jump(80,"Charge");
  C2DM D 10 { A_FaceTarget(); if(random(0,3)==0) Talk(); }
  C2DM E 0 A_SpawnProjectile("Binder",60,0,-10);
  C2DM E 0 A_SpawnProjectile("Binder",60,0,10);
  C2DM E 8 A_SpawnProjectile("Binder",60);
  C2DM D 6 A_FaceTarget;
  C2DM E 0 { if(round>=2) { A_SpawnProjectile("Binder",60,0,-20); A_SpawnProjectile("Binder",60,0,20); } }
  C2DM E 8 A_SpawnProjectile("Binder",60);
  Goto See;
 Charge:
  // Round 2 and 3 shove the projector cart at you.
  C2DM D 12 { A_FaceTarget(); if(round<2) return ResolveState("See"); A_StartSound("c2/cart",CHAN_BODY); return ResolveState(null); }
  C2DM E 3 A_SkullAttack(18);
  C2DM EEEEEEEE 3;
  C2DM A 2 { vel=(0,0,0); bSKULLFLY=false; }
  Goto See;
 Pain:
  C2DM F 6 A_Pain;
  Goto See;
 Death:
 XDeath:
  C2DM F 8 A_Scream;
  C2DM G 8 A_NoBlocking;
  C2DM H -1;
  Stop;
 }
}

// Red Knight (12108): MAP07's champion, mounted. Charges with the lance like a
// cavalry Baron, then wheels round. Lance thrusts and fireball tilts at range.
class Lancefire : DoomImpBall { Default { Speed 14; Damage 5; } }
class RedKnight : C2Boss {
 int charges;
 static const String RKCap[]={"FOR REGIONAL!","THE CROWD LOVES ME!","YIELD!"};
 static const int RKTics[]={56,63,50};
 Default {
  PainSound "cast/redpain"; DeathSound "cast/reddown";
  Health 1600; Speed 12; Radius 40; Height 120; Scale 0.7; Mass 2000;
  MeleeRange 110; PainChance 25; Tag "The Red Knight";
  Obituary "%o was unhorsed by the Red Knight."; HitObituary "%o was skewered by the Red Knight.";
  DropItem "RedCard",255; Damage 12;
 }
 States {
 Spawn:
  C2RK A 6 ArrivalLook;
  Loop;
 See:
  C2RK BBCC 3 A_Chase;
  Loop;
 Missile:
  C2RK A 0 A_Jump(140,"Charge");
  C2RK D 10 A_FaceTarget;
  C2RK E 0 A_SpawnProjectile("Lancefire",90,0,-8);
  C2RK E 8 A_SpawnProjectile("Lancefire",90,0,8);
  Goto See;
 Charge:
  C2RK D 14 { A_FaceTarget(); int n=random(0,2); Say(String.Format("c2/rk%d",n),RKCap[n],RKTics[n],9); A_StartSound("c2/horse",CHAN_BODY); }
  C2RK E 3 A_SkullAttack(24);
  C2RK EEEEEEEEEE 3;
  C2RK A 6 { vel=(0,0,0); bSKULLFLY=false; }
  Goto See;
 Melee:
  C2RK D 8 A_FaceTarget;
  C2RK E 6 A_CustomMeleeAttack(random(6,12)*4,"c2/mace","c2/whoosh","Melee",false);
  Goto See;
 Pain:
  C2RK F 5 A_Pain;
  Goto See;
 Death:
 XDeath:
  C2RK F 10 A_Scream;
  C2RK G 10 A_NoBlocking;
  C2RK H -1;
  Stop;
 }
}

// Regional (12109): MAP09's final boss, three phases.
//  1. At his desk: golf balls in a spread and the desk phone.
//  2. At 2300 he smashes his window (Door_Open on sector tag 71) and goes to the
//     roof spot (MapSpot TID 901).
//  3. At 1100 his helicopter comes in over the helipad (MapSpot TID 902).
//     He fights from the door, floating, while the rotor wash shoves you around.
// His thing special (the map's) fires when he dies; MAP09 uses it to open the exit.
class GolfBall : Actor {
 Default { Projectile; Radius 4; Height 4; Speed 24; Damage 4; Scale 0.4; BounceType "Doom"; BounceCount 2; SeeSound "c2/golf"; Obituary "%o got hit in the head with a Titleist."; }
 States {
 Spawn:
  C2GB A -1;
  Stop;
 }
}
class RegionalChopper : Actor {
 Default { +NOGRAVITY +NOBLOCKMAP +NOINTERACTION; Scale 1.0; }
 States {
 Spawn:
  C2HC AB 2 Bright;
  Loop;
 }
}
class Regional : C2Boss {
 int phase;
 Actor chopper;
 static const String RGCap[]={"LET'S TAKE THIS OFFLINE.","YOU'RE BEING LET GO.","I FLEW IN FOR THIS?","CORPORATE WILL HEAR ABOUT THIS."};
 static const int RGTics[]={62,57,56,73};
 void Talk(int n) { lineAt=0; Say(String.Format("c2/rg%d",n),RGCap[n],RGTics[n],11); }
 override int DamageMobj(Actor inflictor, Actor source, int damage, Name mod, int flags, double angle) {
  // A big hit can't skip a phase.
  if(phase==0 && health-damage<2300) damage=max(0,health-2300);
  else if(phase==1 && health-damage<1100) damage=max(0,health-1100);
  return Super.DamageMobj(inflictor,source,damage,mod,flags,angle);
 }
 override void Tick() {
  Super.Tick();
  if(health<=0) return;
  if(phase==0 && health<=2300) { phase=1; SetStateLabel("Window"); }
  else if(phase==1 && health<=1100) { phase=2; SetStateLabel("Chopper"); }
  if(phase==2) {
   // Rotor wash pushes the hero away from the pad.
   Actor hero=players[0].mo;
   if(hero && chopper && hero.Distance2D(chopper)<420 && level.time%4==0) hero.Thrust(1.2,chopper.AngleTo(hero));
   if(chopper) { chopper.SetOrigin(pos+(0,0,70),true); }
  }
 }
 override void Die(Actor source, Actor inflictor, int flags, Name cause) {
  Talk(3);
  if(chopper) { chopper.Destroy(); chopper=null; }
  Super.Die(source,inflictor,flags,cause);
 }
 Default {
  PainSound "cast/regionalpain"; DeathSound "cast/regionaldown";
  Health 3500; Speed 10; Radius 30; Height 100; Scale 0.65; Mass 1000;
  PainChance 30; Tag "Regional"; Obituary "%o was let go by Regional.";
 }
 States {
 Spawn:
  C2RG A 6 ArrivalLook;
  Loop;
 See:
  C2RG BBACCA 3 { if(phase==2) A_Chase(null,"Missile"); else RangeFight(180,460,.6,.3,.5,40,66,900); }
  Loop;
 Melee:
 Missile:
  C2RG D 9 { A_FaceTarget(); if(random(0,4)==0) Talk(random(0,2)); }
  C2RG E 0 A_SpawnProjectile("GolfBall",62,0,-12);
  C2RG E 0 A_SpawnProjectile("GolfBall",62,0,12);
  C2RG E 6 A_SpawnProjectile("GolfBall",62);
  C2RG D 4 { if(phase>=1) { A_SpawnProjectile("DoomImpBall",62,0,-6); A_SpawnProjectile("DoomImpBall",62,0,6); } }
  C2RG E 6 { if(phase>=2) for(int i=0;i<8;i++) A_SpawnProjectile("DoomImpBall",62,0,i*45,CMF_AIMDIRECTION); }
  Goto See;
 Window:
  C2RG F 20 { Talk(1); bNOPAIN=true; A_StartSound("c2/glass",CHAN_AUTO); Door_Open(71,64); }
  C2RG F 10 {
   {
    let it=level.CreateActorIterator(901);
    Actor spot=it.Next();
    if(spot) { SetOrigin(spot.pos,false); angle=spot.angle; }
   }
   bNOPAIN=false;
  }
  Goto See;
 Chopper:
  C2RG F 20 {
   Talk(2); bNOPAIN=true; A_StartSound("c2/rotor",CHAN_6,CHANF_LOOPING);
   {
    let it=level.CreateActorIterator(902);
    Actor spot=it.Next();
    if(spot) SetOrigin(spot.pos+(0,0,96),false);
   }
   bNOGRAVITY=true; bFLOAT=true; FloatSpeed=3; Speed=8;
   chopper=Spawn("RegionalChopper",pos+(0,0,70));
  }
  C2RG A 6 { bNOPAIN=false; }
  Goto See;
 Pain:
  C2RG F 5 A_Pain;
  Goto See;
 Death:
 XDeath:
  C2RG F 10 { A_Scream(); A_StopSound(CHAN_6); bNOGRAVITY=false; bFLOAT=false; }
  C2RG G 10 A_NoBlocking;
  C2RG H -1;
  Stop;
 }
}

// Joe D's head (12110): the secret level's last boss, Doom 2's Icon of Sin played
// as a giant face in the wall. Only rockets (and the Gold Cannon) hurt him: three
// clean hits when his mouth is open. Every few seconds he spits a cube that turns
// into an enemy at a random BossTarget (87), like Doom 2's last boss.
// His thing special fires when he dies (MAP10 uses it to open the wake-up booth).
class JoeDCube : SpawnShot {
 Default { Speed 12; }
}
// The Superintendent here is a memory. The red pass belongs to the fountain.
class MineMemory : Superintendent {
 Default { DropItem "None"; -BOSS; RenderStyle "Translucent"; Alpha 0.72; }
}

class JoeDHead : Actor {
 int hits, nextLine, lineNo;
 bool MouthOpen() const { return frame==2 && health>0; }
 static const String JDCap[]={"I WORK FOR A FUCKING CLOWN, TONE.","WHAT THE FUCK IS THE MATTER WITH YOU?","THIS COCKSUCKER."};
 static const int JDTics[]={109,92,71};
 void Talk() {
  let radio=ShiftRadio(EventHandler.Find("ShiftRadio"));
  Actor hero=players[0].mo;
  if(!radio || !hero) return;
  hero.A_StartSound(String.Format("c2/jd%d",lineNo),CHAN_7,0,1.0,ATTN_NONE);
  radio.caption=JDCap[lineNo]; radio.isRanger=false; radio.speaker=12;
  radio.subtitleEnd=level.time+JDTics[lineNo]; radio.nextTime=radio.subtitleEnd+40;
  lineNo=(lineNo+1)%3;
  nextLine=level.time+JDTics[lineNo]+140;
 }
 override int DamageMobj(Actor inflictor, Actor source, int damage, Name mod, int flags, double angle) {
  bool big=inflictor && (inflictor is "Rocket" || inflictor is "BFGBall" || inflictor is "BFGExtra");
  if(!big || !MouthOpen() || health<=0) return 0;
  hits++; // Hurt or Death immediately closes the mouth, including splash damage.
  if(hits<3) A_StartSound("cast/joepain",CHAN_VOICE);
  if(hits>=3) return Super.DamageMobj(inflictor,source,health,mod,flags|DMG_FORCED,angle);
  SetStateLabel("Hurt");
  return 0;
 }
 Default {
  Health 3000; Radius 72; Height 126; Mass 100000; Scale 1.0;
  +SHOOTABLE +SOLID +NOGRAVITY +BOSS +DONTTHRUST +NOBLOOD;
  Tag "Joe D"; Obituary "%o got chewed out by Joe D.";
 }
 States {
 Spawn:
  C2JD A 10 A_Look;
  Loop;
 See:
  C2JD A 25 {
   if(level.time>=nextLine) Talk();
   Actor hero=players[0].mo;
   // A bad run of missed shots must not leave the boss unbeatable.
   if(hero && hero.health>0 && hero.pos.y> -1024 && CheckSight(hero)
      && hero.FindInventory("RocketLauncher") && hero.CountInv("RocketAmmo")==0)
    hero.GiveInventory("RocketAmmo",3);
  }
  C2JD G 8;
  C2JD B 8;
  C2JD H 7;
 Open:
  C2JD C 70 Bright {
   {
    Array<Actor> spots;
    Actor s;
    { ThinkerIterator ti=ThinkerIterator.Create("BossTarget"); while((s=Actor(ti.Next()))) spots.Push(s); }
    if(spots.Size()) {
     Actor to=spots[random(0,spots.Size()-1)];
     let cube=Spawn("JoeDCube",pos+(0,0,63));
     if(cube) { cube.target=to; cube.tracer=to; cube.angle=AngleTo(to); cube.VelFromAngle(12); cube.vel.z=(to.pos.z-cube.pos.z)/max(1.0,Distance2D(to)/12.0); }
    }
   }
   A_StartSound("c2/jdspit",CHAN_WEAPON);
  }
  C2JD B 10;
  Goto See;
 Hurt:
  C2JD D 22 Talk;
  C2JD F 13;
  Goto See;
 Death:
  C2JD D 30 A_StartSound("cast/joedown",CHAN_VOICE);
  C2JD E -1;
  Stop;
 }
}

// ---------------------------------------------------------------- Weapons
// Nail Gun (12111): a fast, accurate nail stream on the chaingun's ammo, slot 4.
class Nail : FastProjectile {
 Default { Radius 3; Height 3; Speed 70; Damage 4; Scale 0.5; +BLOODSPLATTER; Obituary "%o got framed by %k's nail gun."; }
 States {
 Spawn:
  C2NL A -1 Bright;
  Stop;
 Death:
  PUFF A 3;
  Stop;
 }
}
class NailGun : Weapon {
 Default {
  Weapon.SlotNumber 4; Weapon.SelectionOrder 650;
  Weapon.AmmoType "Clip"; Weapon.AmmoUse 1; Weapon.AmmoGive 40;
  Inventory.PickupMessage "Picked up the Nail Gun. Framing crew won't need it.";
  Tag "Nail Gun"; Obituary "%o got framed by %k's nail gun.";
 }
 States {
 Spawn:
  C2NP A -1;
  Stop;
 Ready:
  C2NG A 1 A_WeaponReady;
  Loop;
 Deselect:
  C2NG A 1 A_Lower;
  Loop;
 Select:
  C2NG A 1 A_Raise;
  Loop;
 Fire:
  C2NG B 2 { A_StartSound("c2/nail",CHAN_WEAPON); A_FireProjectile("Nail",frandom(-1.5,1.5),true,0,6); }
  C2NG C 2;
  C2NG A 1 A_ReFire;
  Goto Ready;
 Flash:
  TNT1 A 2 A_Light1;
  TNT1 A 1 A_Light0;
  Stop;
 }
}
// Lance (12112): Medieval Times armory. Slot 1 melee with a running lunge.
class Lance : Weapon {
 Default {
  Weapon.SlotNumber 1; Weapon.SelectionOrder 2300; Weapon.Kickback 300;
  +WEAPON.MELEEWEAPON +WEAPON.NOALERT;
  Inventory.PickupMessage "Picked up the Lance. Joust, motherfucker.";
  Tag "Lance"; Obituary "%o got jousted by %k.";
 }
 States {
 Spawn:
  C2LP A -1;
  Stop;
 Ready:
  C2LN A 1 A_WeaponReady;
  Loop;
 Deselect:
  C2LN A 1 A_Lower;
  Loop;
 Select:
  C2LN A 1 A_Raise;
  Loop;
 Fire:
  C2LN B 4;
  C2LN C 3 { A_StartSound("c2/whoosh",CHAN_WEAPON); Thrust(9,angle); }
  C2LN C 3 A_CustomPunch(random(30,60),true,CPF_PULLIN,"LancePuff",110);
  C2LN B 6;
  C2LN A 4 A_ReFire;
  Goto Ready;
 }
}
class LancePuff : BulletPuff { Default { AttackSound "c2/mace"; SeeSound "c2/mace"; +PUFFONACTORS; } }

// Regional gold rooms share Chapter 1 coin physics and use the new cast.
class C2DancerA : CoinDancer {
 Default { Scale 0.39; }
 States {
 Spawn:
  C2DA A 0 NoDelay A_SetTics(random(1,26));
 Dance:
  C2DA A 7 Toss();
  C2DA B 7;
  C2DA C 7 Hop();
  C2DA D 7 Toss();
  Loop;
 }
}
class C2DancerB : CoinDancer {
 Default { Scale 0.39; }
 States {
 Spawn:
  C2DB A 0 NoDelay A_SetTics(random(1,26));
 Dance:
  C2DB A 7 Toss();
  C2DB B 7;
  C2DB C 7 Hop();
  C2DB D 7 Toss();
  Loop;
 }
}
class C2DancerC : CoinDancer {
 Default { Scale 0.39; }
 States {
 Spawn:
  C2DC A 0 NoDelay A_SetTics(random(1,26));
 Dance:
  C2DC A 7 Toss();
  C2DC B 7;
  C2DC C 7 Hop();
  C2DC D 7 Toss();
  Loop;
 }
}
