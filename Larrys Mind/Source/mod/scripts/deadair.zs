// Dead Air. Keep the switches on the map so they survive an ordinary save.
class AirSwitch : Actor {
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY RenderStyle "None"; }
 override void Activate(Actor activator) {
  let show=AirShift(EventHandler.Find("AirShift"));
  if(show) show.Press(args[0]);
 }
 States { Spawn: TNT1 A -1; Stop; }
}

class AirShift : EventHandler {
 int mask;
 bool done, blue, red;
 int lineOut, song;
 void Open(int tag) {
  level.ExecuteSpecial(11,players[0].mo,null,false,tag,32,0);
 }
 void Press(int index) {
  int bit=1<<index;
  if(mask & bit) return;
  mask|=bit;
  let hero=players[0].mo;
  if(level.levelnum==23) {
   done=true; lineOut=level.time+35;
   Open(70); Open(75); Open(76);
   level.ReplaceTextures("DNBELA","DNBELB",0);
  } else if(level.levelnum==24) {
   // One last song. The whole crowd comes out, then the back door opens.
   song=level.time+35*30; lineOut=level.time+35;
   for(int tag=75; tag<=78; tag++) Open(tag);
   level.ReplaceTextures("ORDJA","ORDJB",0);
  } else if(level.levelnum==27) {
   // Every heart brings out that date's exes. The third raises the curtain.
   lineOut=level.time+35;
   Open(71+2*index); Open(72+2*index);
   if(mask==7) { done=true; Open(70); Open(77); Open(78); }
  } else if(level.levelnum==26) {
   if(index==0) Open(70);
   if(index==2) {
    // Pulling the main takes the station down, and the crew comes looking.
    lineOut=level.time+35;
    Open(72); Open(75); Open(76);
    level.ReplaceTextures("WXMAIA","WXMAIB",0);
   }
   // Either side booth can take the DJ's second speaker out of the mix.
  } else if(mask==3) {
   done=true; lineOut=level.time+35;
   Open(70);
  }
  hero.A_StartSound(done || level.levelnum==26 ? "lm/bell" : "lm/coin",CHAN_AUTO,0,.86,ATTN_NONE);
 }
 // Keys open closets behind the player. The bell half a beat later wakes them.
 override void WorldTick() {
  let hero=players[0].mo;
  int n=level.levelnum;
  if(n<23 || n>27 || !hero || hero.health<=0) return;
  if(lineOut && level.time==lineOut) hero.SoundAlert(hero);
  if(song && !done && level.time>=song) {
   done=true; Open(70);
   hero.A_StartSound("lm/bell",CHAN_AUTO,0,1.,ATTN_NONE);
  }
  if(!blue && hero.FindInventory("BlueCard")) {
   blue=true; lineOut=level.time+35; Open(n<25 ? 71 : 73); Open(n<25 ? 72 : 74);
  }
  if(!red && hero.FindInventory("RedCard")) {
   red=true; lineOut=level.time+35; Open(n==26 ? 77 : 73); Open(n==26 ? 78 : 74);
   if(n==25) Open(77);
  }
 }
 static ui String Hint(Actor hero) {
  let show=AirShift(EventHandler.Find("AirShift"));
  if(!show || !hero) return "";
  int n=level.levelnum;
  double x=hero.pos.x/128.,y=-hero.pos.y/128.;
  if(n==23) {
   if(show.done) return "GATE'S OPEN   /   NORTH FENCE, PAST THE TRUCKS";
   if(y<-12) return "RING THE DRIVER   /   DISPATCH SHACK, UP THE STEPS";
   if(show.red) return "OFFICE AND BACK DOOR   /   RED DOOR, NORTH END OF THE KITCHEN";
   if(show.blue) return y>2 ? "ORDER UP   /   BLUE KITCHEN DOOR, BEHIND THE COUNTER" : "BACK DOOR KEY   /   WALK-IN COOLER, EAST SIDE";
   if(y>11) return "MIDNIGHT GRILL   /   GO ON IN";
   return "ORDER 69   /   YOUR TICKET IS IN THE PARTY ROOM, EAST";
  }
  if(n==24) {
   if(show.done) return "SHOW'S OVER   /   BACK DOOR IS OPEN, NORTH END OF THE RINK";
   if(show.song) return String.Format("ALL SKATE   /   LAST SONG, %d SECONDS LEFT",(show.song-level.time+34)/35);
   if(y>14) return "ORBIT SKATE CENTER   /   GO ON IN";
   if(!show.blue) return "SIZE TWELVE   /   BLUE KEY BEHIND THE SKATE RENTAL, WEST SIDE";
   if(!show.red) return "LOCKER ROOM   /   BLUE DOOR, WEST SIDE OF THE RINK";
   return "ALL SKATE   /   RED DOOR, SOUND ROOM, EAST SIDE";
  }
  if(n==25) {
   if(show.done) return "SHOWTIME   /   CURTAIN'S UP, OUT THROUGH THE LOADING DOCK";
   if(y>14) return "B'GINNINGS   /   DOORS ARE OPEN";
   if(!show.blue) return "SOUND CHECK   /   BLUE KEY IN THE ARCADE, EAST SIDE OF THE STREET";
   if(!show.red) return "BAND'S KEY   /   BLUE DOOR IN THE TAVERN, UP TO THE EL PLATFORM";
   if(!(show.mask&1)) return "MIXER 1   /   RED STAGE DOOR, SOUND BOOTH IN THE BACK";
   return "MIXER 2   /   EAST EL PLATFORM, OVER THE ARCADE";
  }
  if(n==26) {
   if(show.mask&4) return "OFF THE AIR   /   GATE'S OPEN, PAST THE TOWER";
   if(show.done) return y<-24 ? "KILL THE SIGNAL   /   MAIN BREAKER, BRICK HUT ON THE EAST SIDE" : "HE'S DONE   /   OUT THE BACK, BEHIND THE STAGE";
   if(show.mask&1) return y<-7 ? (show.mask&2 ? "MONO   /   FINISH THE DJ" : "KILL THE DJ   /   E AT EITHER SIDE WALL CUTS HIS SPREAD") : "YOU'RE ON   /   BIG STUDIO, NORTH END OF THE HALL";
   if(show.red) return "ON AIR   /   RED BOOTH DOOR ACROSS THE HALL, THEN THE SWITCH";
   if(show.blue) return y>5 ? "BACKSTAGE   /   BLUE DOOR BEHIND THE LOBBY DESK" : "BOOTH KEY   /   PRODUCTION ROOM, WEST OFF THE HALL";
   if(y>12) return "WSEX 92.7   /   GO ON IN, THE DOOR'S OPEN";
   return "STAFF KEY   /   RECORD LIBRARY, EAST SIDE";
  }
  if(show.done) return "WE HAVE A WINNER   /   CURTAIN'S UP, TAKE THE STAGE";
  if(x<-10 && !(show.mask&1)) return "DATE ONE   /   DINNER, HEART BUTTON ON THE FAR WALL";
  if(y<0 && x>5 && !(show.mask&2)) return "DATE TWO   /   BUSSE WOODS, HEART BUTTON BY THE LAKE";
  if(x>10 && y>0 && !(show.mask&4)) return "DATE THREE   /   BUCKETS, HEART BUTTON BEHIND THE RING";
  int left=3-(show.mask&1)-((show.mask>>1)&1)-((show.mask>>2)&1);
  return String.Format("%d %s TO GO   /   %s%s%s",left,left==1 ? "DATE" : "DATES",show.mask&1 ? "" : "DOOR 1 WEST   ",show.mask&2 ? "" : "DOOR 2 NORTH   ",show.mask&4 ? "" : "DOOR 3 EAST");
 }
}

class AirWave : Actor {
 Default {
  Projectile; Speed 16; Radius 7; Height 8; Damage 3;
  Scale .34; RenderStyle "Add"; DeathSound "c2/glass";
  Obituary "%o got a shout-out on 92.7.";
 }
 States {
  Spawn: TXFX AB 3 Bright; Loop;
  Death: TXFX C 4 Bright; Stop;
 }
}

class DriveTimeDJ : C2Boss {
 bool spoke;
 Default {
  Health 1150; Speed 9; Radius 30; Height 96; Scale .58; Mass 900;
  PainChance 28; Tag "Drive Time Dick"; Obituary "%o called the request line.";
 }
 override void Die(Actor source, Actor inflictor, int flags, Name cause) {
  let show=AirShift(EventHandler.Find("AirShift"));
  if(show && !show.done) {
   show.done=true; show.Open(71);
   players[0].mo.A_StartSound("lm/bell",CHAN_AUTO,0,1.,ATTN_NONE);
  }
  Super.Die(source,inflictor,flags,cause);
 }
 States {
  Spawn: TXDJ A 5 ArrivalLook; Loop;
  See: TXDJ BBACCA 3 RangeFight(155,370,.75,.5,.42,48,67,1100); Loop;
  Melee:
  Missile:
   TXDJ D 18 Bright {
    A_FaceTarget();
    let radio=ShiftRadio(EventHandler.Find("ShiftRadio"));
    if(!spoke && radio && players[0].mo && level.time>=radio.subtitleEnd) {
     players[0].mo.A_StartSound("future/host",CHAN_7,0,1.,ATTN_NONE);
     radio.caption="DON'T TOUCH THAT FUCKING DIAL!";
     radio.isRanger=false; radio.speaker=10;
     radio.subtitleEnd=level.time+75; radio.nextTime=radio.subtitleEnd+42;
     spoke=true;
    }
    A_StartSound("c2/taser",CHAN_BODY,0,.75,ATTN_NORM,.62);
   }
   TXDJ E 9 Bright {
    if(target && target.health>0 && CheckSight(target)) {
     let show=AirShift(EventHandler.Find("AirShift"));
     if(!show || !(show.mask&2)) {
      A_SpawnProjectile("AirWave",48,0,-13);
      A_SpawnProjectile("AirWave",48,0,13);
     }
     A_SpawnProjectile("AirWave",48);
    }
   }
   TXDJ A 11; Goto See;
  Pain: TXDJ F 5; Goto See;
  Death:
  XDeath:
   TXDJ F 5 A_Scream;
   TXDJ G 7 A_NoBlocking;
   TXDJ H -1; Stop;
 }
}
