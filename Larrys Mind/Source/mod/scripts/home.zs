// Off the Clock. Objective state belongs to each saved map, never to inventory.
class HomeTarget : Actor {
 bool lit;
 Default {
  Health 100; Radius 35; Height 80; Mass 100000;
  +SHOOTABLE +DONTTHRUST +NOBLOOD +NOGRAVITY
 }
 override void PostBeginPlay() {
  Super.PostBeginPlay();
  if(level.levelnum==19) {
   bCastSpriteShadow=true;
   SetStateLabel("Reels");
  }
  if(level.levelnum==21) SetStateLabel("Amp");
  if(level.levelnum==22) SetStateLabel("Remote");
 }
 void LightUp() {
  if(lit) return;
  lit=true;
  bSHOOTABLE=false;
  let show=HomeShow(EventHandler.Find("HomeShow"));
  if(!show) return;
  if(level.levelnum==17) {
   SetStateLabel("Made");
   // Each step is 16 units, so the whole bank slides into the floor.
   level.ExecuteSpecial(20,self,null,false,101+args[0],16,16);
  }
  if(level.levelnum==19) {
   SetStateLabel("Playing");
   CurSector.SetLightLevel(252);
   CurSector.SetTexture(Sector.floor,TexMan.CheckForTexture("ILWHITE",TexMan.Type_Any));
   RollFilm();
  }
  if(level.levelnum==21) {
   SetStateLabel("Broken");
   CurSector.SetLightLevel(115);
   A_StartSound("c2/glass",CHAN_BODY);
   for(int i=0;i<9;i++) {
    let b=Spawn("BulletPuff",pos+(frandom(-25,25),frandom(-25,25),frandom(12,77)));
    if(b) b.vel=(frandom(-6,6),frandom(-6,6),frandom(1,8));
   }
   // Basement: every broken amp opens one of the closets around the room.
   level.ExecuteSpecial(11,self,null,false,71+args[0],48,0);
   show.lineOut=level.time+35;
  }
  if(level.levelnum==22) {
   // The party guests were in the back rooms the whole time.
   SetStateLabel("Grabbed");
   level.ExecuteSpecial(11,self,null,false,71,48,0);
   level.ExecuteSpecial(11,self,null,false,73,48,0);
   show.lineOut=level.time+35;
  }
  show.Score(args[0]);
 }
 // Drive-in: the picture comes up on this projector's screen and the gate to
 // the next lot drops. The third one opens the big screen through Score().
 void RollFilm() {
  static const String films[]={"DISCR1","DISCR2","DISCR3"};
  int n=clamp(args[0],0,2);
  let film=TexMan.CheckForTexture(films[n],TexMan.Type_Any);
  let it=level.CreateLineIdIterator(80+n);
  int i;
  while((i=it.Next())>=0) {
   for(int k=0;k<2;k++) {
    let side=level.lines[i].sidedef[k];
    if(!side) continue;
    side.SetTexture(n ? Side.bottom : Side.top,film);
    side.Light=255;
   }
  }
  if(n<2) level.ExecuteSpecial(21,self,null,false,71+n,24);
 }
 override int DamageMobj(Actor inflictor, Actor source, int damage, Name mod, int flags, double angle) {
  // Targets are usable at arm's reach as a fallback for empty guns.
  if((level.levelnum==17 || level.levelnum==19) && source && source.player) LightUp();
  return 0;
 }
 States {
 Spawn: HCBO AB 9 Bright; Loop;
 Made: HCBO C -1 Bright; Stop;
 Reels: HCPR AB 8 Bright; Loop;
 Playing: HCPR CD 4 Bright; Loop;
 Amp: HCSP AB 8 Bright; Loop;
 Broken: HCSP C -1; Stop;
 Remote: HCRM AB 8 Bright; Loop;
 Grabbed: TNT1 A -1; Stop;
 }
}

class HomePin : Actor {
 bool down;
 Default { Radius 9; Height 37; +DONTTHRUST +NOBLOOD }
 void Scatter() {
  if(down) return;
  down=true;
  vel=((pos.x-1408)*.19+frandom(-2,2),frandom(1,6),frandom(4,9));
  SetStateLabel("Fall");
  A_StartSound("c2/mace",CHAN_BODY,0,.26,ATTN_NORM,frandom(.8,1.3));
 }
 States {
 Spawn: HCPN A -1; Stop;
 Fall: HCPN BCD 3; HCPN E -1; Stop;
 }
}

// The side rail guides a ball onto the head pin. Bounce direction follows
// the side of the approach the player released from. It can bowl over foes.
class HomeBall : Actor {
 double originX;
 Default { Radius 13; Height 26; +NOINTERACTION +NOBLOCKMAP +NOGRAVITY }
 override void Tick() {
  Super.Tick();
  if(IsFrozen()) return;
  double y=pos.y+25;
  double t=clamp((y+1459.)/940.,0.,1.);
  double x=1408+(originX-1408)*(1-t)+(originX<1408 ? -1 : 1)*103*sin(t*180);
  SetOrigin((x,y,0),true);
  let around=BlockThingsIterator.Create(self,66);
  while(around.Next()) {
   Actor m=around.thing;
   if(m && m.bISMONSTER && m.health>0 && Distance2D(m)<m.radius+21)
    m.DamageMobj(self,players[0].mo,180,'Crush',DMG_THRUSTLESS);
  }
  if(y>=-537) {
   let it=ThinkerIterator.Create("HomePin");
   HomePin pin;
   while((pin=HomePin(it.Next()))) pin.Scatter();
   let show=HomeShow(EventHandler.Find("HomeShow"));
   if(show) show.Score(0);
   Destroy();
  }
 }
 States { Spawn: HCBL ABCD 2 Bright; Loop; }
}

// Relief Larry answers a beat late. When the player stands in a lit circle
// the echo locks onto that stack. The player can dodge after the lock.
class HomePulse : Actor {
 Vector2 aim;
 HomeTarget speaker;
 Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY Scale 1.3; }
 override void Tick() {
  Super.Tick();
  if(IsFrozen()) return;
  Vector2 offset=aim-pos.xy;
  double dist=offset.Length();
  if(dist<=24) {
   let hero=players[0].mo;
   if(speaker) speaker.LightUp();
   if(hero && hero.health>0 && Distance2D(hero)<68) hero.DamageMobj(self,target,8,'Fire');
   Spawn("TeleportFog",pos);
   Destroy();
  } else {
   SetOrigin((pos.xy+offset/dist*24,40),true);
  }
 }
 States { Spawn: BAL1 AB 3 Bright; Loop; }
}

class HomeEcho : Actor {
 int waitShot,windup;
 bool speaking;
 HomeTarget lockOn;
 Vector2 aim;
 Default {
  +NOGRAVITY +SHOOTABLE +DONTTHRUST +NOBLOOD +SOLID
  Height 75; Radius 28; Mass 100000; Health 1500; Scale 1.32;
  RenderStyle "Translucent"; Alpha .8; Tag "Relief Larry";
 }
 override int DamageMobj(Actor inflictor, Actor source, int damage, Name mod, int flags, double angle) {
  if(source && source.player) waitShot=min(waitShot,6);
  return 0;
 }
 override void Tick() {
  Super.Tick();
  if(IsFrozen()) return;
  let hero=players[0].mo;
  let show=HomeShow(EventHandler.Find("HomeShow"));
  if(!hero || !show || hero.health<=0) return;
  if(show.complete) {
   if(bSOLID) {
    bSOLID=false; bSHOOTABLE=false;
    SetStateLabel("Quiet");
    Spawn("TeleportFog",pos);
   }
   return;
  }
  if(hero.pos.y < -1536 || !CheckSight(hero)) { windup=0; return; }
  angle=AngleTo(hero);
  if(!speaking) {
   speaking=true;
   waitShot=54;
   hero.A_StartSound("future/echo",CHAN_VOICE,0,1.,ATTN_NONE);
  }
  if(windup) {
   if(--windup==0) {
    let p=HomePulse(Spawn("HomePulse",pos+(0,0,38)));
    if(p) {
     p.target=self; p.aim=aim; p.speaker=lockOn;
     A_StartSound("weapons/plasmaf",CHAN_WEAPON);
    }
    SetStateLabel("Fire");
    waitShot=58;
   }
   return;
  }
  if(players[0].original_cmd.buttons & BT_ATTACK) waitShot=min(5,waitShot);
  if(--waitShot>0) return;
  aim=hero.pos.xy;
  lockOn=null;
  let all=ThinkerIterator.Create("HomeTarget");
  HomeTarget amp;
  while((amp=HomeTarget(all.Next()))) {
   if(!amp.lit && amp.Distance2D(hero)<=165) {
    lockOn=amp;
    aim=amp.pos.xy;
    amp.A_StartSound("lm/arc",CHAN_BODY);
    break;
   }
  }
  windup=23;
  SetStateLabel("Ready");
 }
 States {
 Spawn: PLAY A -1 Bright; Stop;
 Ready: PLAY E -1 Bright; Stop;
 Fire: PLAY F 8 Bright; Goto Spawn;
 Quiet: PLAY G -1; Stop;
 }
}

class HomeShow : EventHandler {
 int scoreMask,points,justScored;
 bool complete,bowling,power,keyTaken;
 int lineOut;
 void Score(int index) {
  int bit=1<<index;
  if(complete || (scoreMask & bit)) return;
  scoreMask|=bit; points++;
  justScored=level.time;
  let hero=players[0].mo;
  int n=level.levelnum;
  int goals=n==17 ? 2 : ((n==19 || n==21) ? 3 : 1);
  complete=points>=goals;
  if(hero) hero.A_StartSound(complete ? "lm/bell" : "lm/coin",CHAN_AUTO,0,1.,ATTN_NONE);
  if(!complete) return;
  level.ExecuteSpecial(11,hero,null,false,70,32,0);
  LMRouteLamp.SetGroup(9,1);
  if(n==18) level.ExecuteSpecial(11,hero,null,false,71,32,0);
 }
 // The breaker on the pin deck raises the rack in front of lane 13.
 bool LanePower() {
  int sec=level.CreateSectorTagIterator(72).Next();
  if(sec<0) return true;
  let gate=level.sectors[sec];
  return gate.ceilingplane.ZAtPoint(gate.centerspot)>gate.floorplane.ZAtPoint(gate.centerspot)+64;
 }
 override void WorldTick() {
  int n=level.levelnum;
  if(n<17 || n==20 || n>22) return;
  let hero=players[0].mo;
  // Guests behind a gate or shutter hear about it once it has opened.
  if(hero && lineOut && level.time==lineOut) hero.SoundAlert(hero);
  if(complete) return;
  let radio=ShiftRadio(EventHandler.Find("ShiftRadio"));
  if(!hero || hero.health<=0 || (radio && !radio.arrived)) return;
  bool use=!!(players[0].original_cmd.buttons & BT_USE);
  if(n==18) {
   power=LanePower();
   if(!bowling && power && abs(hero.pos.x-1408)<180 && hero.pos.y>=-1720 && hero.pos.y<=-1420
      && (use || (players[0].original_cmd.buttons & BT_ATTACK))) {
    let ball=HomeBall(Actor.Spawn("HomeBall",(hero.pos.x,-1459,0)));
    if(ball) {
     bowling=true;
     ball.originX=hero.pos.x;
     ball.A_StartSound("c2/cart",CHAN_BODY);
    }
   }
   return;
  }
  // Everyone in line for the restrooms comes out once the blue key is gone.
  if(n==19 && !keyTaken && hero.FindInventory("BlueCard")) {
   keyTaken=true;
   lineOut=level.time+35;
   level.ExecuteSpecial(11,hero,null,false,73,32,0);
   level.ExecuteSpecial(11,hero,null,false,74,32,0);
  }
  if(n==21) {
   // The fence behind the shed drops when somebody takes the basement key.
   if(!keyTaken && hero.FindInventory("BlueCard")) {
    keyTaken=true;
    lineOut=level.time+35;
    level.ExecuteSpecial(21,hero,null,false,75,64);
   }
   return;
  }
  if(n==22) {
   // Taking the saloon key opens the lockup across the street.
   if(!keyTaken && hero.FindInventory("BlueCard")) {
    keyTaken=true;
    lineOut=level.time+35;
    level.ExecuteSpecial(11,hero,null,false,72,48,0);
   }
   // Two runs of tape: the store aisles (140 to 161), then the crypt to the
   // remote (162 to 175).
   if(level.time%3==0) for(int i=0;i<36;i++) {
    int run=i<22 ? 22 : 14;
    int tick=(level.time/3)%run;
    int sec=level.CreateSectorTagIterator(140+i).Next();
    if(sec>=0) level.sectors[sec].SetLightLevel((tick-(i<22 ? i : i-22)+run)%run<4 ? 255 : 141);
   }
  }
  if(!use && n!=22) return;
  let all=ThinkerIterator.Create("HomeTarget");
  HomeTarget lamp;
  while((lamp=HomeTarget(all.Next()))) {
   if(!lamp.lit && lamp.Distance2D(hero)<105 && lamp.CheckSight(hero)) lamp.LightUp();
  }
 }
}

class HomeHints {
 static String Get(Actor mo,int age,bool bossDown) {
  let show=HomeShow(EventHandler.Find("HomeShow"));
  if(!show) return "";
  int n=level.levelnum;
  double x=mo.pos.x/128., y=-mo.pos.y/128.;
  int hits=show.points;
  bool fresh=hits>0 && level.time-show.justScored<72;
  switch(n) {
   case 17:
    if(show.complete) return "FINAL BUZZER   /   EXIT ON NORTH WALL OF GYM";
    if(y>13) return "REUNION   /   TAKE EITHER AISLE INTO THE GYM";
    if(hits) return show.scoreMask==1 ? "ONE LEFT   /   SHOOT THE EAST HOOP" : "ONE LEFT   /   SHOOT THE WEST HOOP";
    return "SHOOT BOTH GLOWING HOOPS   /   EAST + WEST";
   case 18:
    if(show.complete) {
     if(fresh) return "STRIKE!   /   YOU WON AN ARCADE TOKEN";
     if(x>35 && y<22) return "SECRET   /   USE THE CHANNEL 3 CABINET";
     return "EXIT BEHIND LANE 13   /   OR EAST TO THE ARCADE";
    }
    if(show.bowling) return "LANE 13   /   HERE COMES THE HOOK";
    if(show.power) {
     if(abs(x-11)<1.4 && y>11.1 && y<13.44) return "PRESS E OR FIRE TO ROLL THE BALL";
     if(y<0 || (x>31 && y<15)) return "LANE 13 IS LIVE   /   EAST HALL BACK TO THE LANES";
     return "LANE 13   /   STAND ON THE GOLD ARROWS";
    }
    if(mo.FindInventory("BlueCard")) {
     if(y<0) return "THROW THE BREAKER   /   UP ON THE CATWALK";
     if(x<-9 && y<15) return "PIN DECK   /   FOLLOW THE HALL BEHIND THE LANES";
     return "STAFF KEY   /   BLUE DOOR, WEST END OF THE CONCOURSE";
    }
    if(y>32) return "POPLAR CREEK BOWL   /   GO IN THE FRONT DOORS";
    if(x>-12 && x<4 && y>22) return "STAFF KEY   /   ON THE LOUNGE STAGE";
    if(y<15) return "LANE 13 HAS NO POWER   /   FIND THE STAFF KEY";
    return "FIND THE STAFF KEY   /   COCKTAIL LOUNGE, WEST SIDE";
   case 19:
    if(show.complete) return "THE BIG SCREEN IS OPEN   /   USE THE BASEMENT IMAGE";
    if(show.scoreMask&2) {
     if(x>30) return "LAST PROJECTOR   /   CLIMB THE DECK, SHOOT OR USE";
     return fresh ? "INTERMISSION   /   THE EAST LOT IS OPEN" : "SCREEN THREE   /   EAST GATE, NEAR THE FRONT ROW";
    }
    if(show.scoreMask&1) {
     if(x<-6) return "SCREEN TWO   /   CLIMB THE PROJECTOR DECK";
     return fresh ? "ROLL FILM   /   THE WEST LOT IS OPEN" : "SCREEN TWO   /   WEST GATE, BY THE BACK ROW";
    }
    if(mo.FindInventory("BlueCard")) {
     if(x>26.4 && y>34) return "LIGHT THE PROJECTOR   /   SHOOT OR USE";
     return "PROJECTION BOOTH   /   BLUE DOOR IN THE SNACK BAR";
    }
    if(y>42) return "53 DRIVE-IN   /   WALK IN PAST THE TICKET BOOTH";
    if(x>20 && y>34) return "PROJECTION IS LOCKED   /   FIND THE BLUE KEY";
    return "BLUE KEY   /   PLAYGROUND, UNDER THE BIG SCREEN";
   case 21:
    if(show.complete) return "LAST CALL   /   PRESS E AT THE RADIO TO THE NORTH";
    if(y>=20) {
     if(mo.FindInventory("BlueCard")) return "BASEMENT   /   BLUE DOOR OFF THE KITCHEN";
     if(y>43) return "HOUSE PARTY   /   FRONT DOOR OR THE OPEN GARAGE";
     if(x<3 && y<34) return "BASEMENT KEY   /   RED SHED, PAST THE POOL";
     return "BASEMENT IS LOCKED   /   KEY IS IN THE BACKYARD SHED";
    }
    if(y>=12) return "BASEMENT   /   MEET YOUR REPLACEMENT UP AHEAD";
    if(fresh) return String.Format("AMP DOWN   /   %d OF 3",hits);
    if(!(show.scoreMask&2)) return "STAND BY THE SOUTH AMP   /   FIRE FOR AN ECHO";
    if(!(show.scoreMask&1)) return "STAND BY THE WEST AMP   /   FIRE FOR AN ECHO";
    return "STAND BY THE EAST AMP   /   FIRE FOR AN ECHO";
   case 22:
    if(show.complete) return "GOLD REMOTE   /   USE THE NORTH TV TO REWIND";
    if(mo.FindInventory("BlueCard")) {
     if(x>11 && y<1) return "CHANNEL 3   /   TAPE LEADS TO THE PARTY";
     if(y<1) return "GRAB THE GOLD REMOTE";
     if(x>16.9 && y<13) return "MIDNIGHT MOVIE   /   THROUGH THE HAUNTED HOUSE";
     return "STOCKROOM   /   BLUE DOOR, BACK OF THE STORE";
    }
    if(y>34) return "VIDEO UPDATE   /   BE KIND, GO INSIDE";
    if(y>20) return "FOLLOW THE TAPE   /   INTO THE BIG TV";
    return "WESTERNS   /   STAFF KEY IS IN THE SALOON";
  }
  return "";
 }
}
