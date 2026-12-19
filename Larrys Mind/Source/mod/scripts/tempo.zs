// Jeff's white Ford Tempo, drivable. Elk Grove (MAP02) opens behind the wheel on
// Arlington Heights Road: run the crowd down, park at the road-closed barricade
// and walk into town. Any TempoCar can be used to get in; Use again gets out.
//
// TempoCar is the parked car. TempoSeat sits in the player's inventory while
// driving: MesaRanger.MovePlayer hands movement to TempoSeat.Drive, and the
// car soaks up the damage meant for the driver. TempoWheel is the empty hand
// on the wheel (fire honks). TempoDrive draws the view from the driver's seat.

class TempoCar : Actor {
 const FullHealth=300;
 int carHealth, noEntryUntil, wreckTic;
 bool wrecked;
 Default {
  Radius 30; Height 46; Scale 0.5; Mass 5000; Tag "Tempo";
  +SOLID +DONTTHRUST +NOTAUTOAIMED +NOBLOOD +DONTSPLASH +MOVEWITHSECTOR
 }
 override void PostBeginPlay() {
  Super.PostBeginPlay();
  carHealth=FullHealth;
 }
 override bool Used(Actor user) {
  if(wrecked || level.time<noEntryUntil || !user || !user.player || user.player.mo!=user || user.health<=0) return false;
  if(user.FindInventory("TempoSeat")) return false;
  let seat=TempoSeat(user.GiveInventoryType("TempoSeat"));
  if(!seat) return false;
  seat.Enter(self);
  return true;
 }
 void Wreck() {
  wrecked=true;
  wreckTic=level.time;
  let drive=TempoDrive(EventHandler.Find("TempoDrive"));
  if(drive) drive.wreckTic=level.time;
  SetStateLabel("Wreck");
 }
 void Burn(int count) {
  for(int i=0;i<count;i++) {
   let f=Spawn("TempoFire",Vec3Offset(frandom(-26,26),frandom(-26,26),frandom(16,40)));
   if(f) f.tracer=self;
  }
 }
 States {
 Spawn:
  LMTV A -1;
  Stop;
 Wreck:
  LMTV B 0 { A_StartSound("tempo/crash",CHAN_AUTO); Burn(4); }
  LMTV B 35 A_StartSound("tempo/fire",CHAN_6,CHANF_LOOPING,0.8);
  LMTV B 35 Burn(3);
  LMTV B 35 Burn(2);
  LMTV B 0 {
   A_StopSound(CHAN_6);
   Spawn("TempoBoom",pos+(0,0,24));
   A_Explode(72,192,XF_HURTSOURCE,true,0);
   Burn(6);
   A_StartSound("tempo/fire",CHAN_6,CHANF_LOOPING,0.6);
  }
  LMTV B 350;
  LMTV B -1 A_StopSound(CHAN_6);
  Stop;
 }
}

class TempoFire : Actor {
 Default { +NOINTERACTION +NOGRAVITY +FORCEXYBILLBOARD RenderStyle "Add"; Alpha 0.9; Scale 0.6; }
 int life;
 override void PostBeginPlay() { Super.PostBeginPlay(); life=random(280,420); }
 override void Tick() {
  Super.Tick();
  if(--life<=0) Destroy();
  else if(life%9==0) {
   let s=Spawn("TempoSmoke",pos+(frandom(-6,6),frandom(-6,6),20));
  }
 }
 States { Spawn: FIRE ABCDEFGH 3 Bright; Loop; }
}

class TempoSmoke : Actor {
 Default { +NOINTERACTION +NOGRAVITY RenderStyle "Translucent"; Alpha 0.5; Scale 0.9; }
 States { Spawn: PUFF ABCD 6 { vel.z=1.2; A_FadeOut(0.05); } Loop; }
}

class TempoBoom : Actor {
 Default { +NOINTERACTION +NOGRAVITY RenderStyle "Add"; Scale 1.6; }
 States { Spawn: MISL B 0 Bright A_StartSound("weapons/rocklx",CHAN_AUTO,0,1.0,0.5); MISL BCD 6 Bright; Stop; }
}

class TempoWheel : Weapon {
 Default {
  Weapon.SelectionOrder 9999; Weapon.AmmoUse 0; Weapon.UpSound ""; Tag "Tempo";
  +WEAPON.CHEATNOTWEAPON +WEAPON.NOALERT +WEAPON.NOAUTOFIRE +WEAPON.DONTBOB +WEAPON.NO_AUTO_SWITCH +INVENTORY.UNDROPPABLE +INVENTORY.UNTOSSABLE
 }
 action void A_Wheel() {
  // Hands stay on the wheel until you get out.
  A_WeaponReady(FindInventory("TempoSeat") ? WRF_NOSWITCH : 0);
 }
 action void A_Honk() {
  A_StartSound("tempo/horn",CHAN_WEAPON);
  A_AlertMonsters();
 }
 States {
 Ready: TNT1 A 1 A_Wheel; Loop;
 Select: TNT1 A 1 A_Raise(36); Loop;
 Deselect: TNT1 A 1 A_Lower(36); Loop;
 Fire: TNT1 A 5 A_Honk; TNT1 A 12; Goto Ready;
 }
}

class TempoSeat : Inventory {
 const TopSpeed=27.0;
 const ReverseSpeed=9.0;
 const MaxTurn=4.2;
 TempoCar car;
 Weapon prevWeapon;
 double speed, lastSpeed, steer, sway, swayVel;
 Vector2 lastPos;
 bool tracking, wreckNow;
 int enterTic, hitTics, crashCool, scrapeCool, splatCount, slowWarn;
 int splatTime[3];
 Vector2 splatPos[3];
 Default { +INVENTORY.UNDROPPABLE +INVENTORY.UNTOSSABLE Inventory.MaxAmount 1; }

 void Enter(TempoCar c) {
  let mo=PlayerPawn(Owner);
  if(!mo) {Destroy(); return;}
  car=c;
  c.bSOLID=false; c.bINVISIBLE=true;
  mo.SetOrigin(c.pos,false);
  mo.angle=c.angle; mo.pitch=0;
  mo.vel=(0,0,0); mo.player.vel=(0,0);
  mo.A_SetSize(30,52);
  mo.ViewHeight=44; mo.player.viewheight=44; mo.ViewBob=0;
  prevWeapon=mo.player.ReadyWeapon;
  mo.GiveInventory("TempoWheel",1);
  mo.player.PendingWeapon=Weapon(mo.FindInventory("TempoWheel"));
  speed=lastSpeed=steer=sway=swayVel=0; tracking=false; enterTic=level.time;
  mo.A_StartSound("tempo/door",CHAN_AUTO);
  mo.A_StartSound("tempo/engine",CHAN_6,CHANF_LOOPING,0.5);
 }

 // Car damage: whatever hits the driver hits the Tempo instead.
 override void ModifyDamage(int damage, Name damageType, out int newdamage, bool passive, Actor inflictor, Actor source, int flags) {
  if(!passive || !car || damage<=0 || (flags & DMG_FORCED)) return;
  newdamage=0;
  Hurt(max(1,int(damage*0.6+0.5)));
 }
 void Hurt(int n) {
  if(!car || wreckNow) return;
  car.carHealth-=n;
  hitTics=8;
  if(Owner && n>=4) Owner.A_StartSound("tempo/hit",CHAN_AUTO,CHANF_NOSTOP,0.8);
  if(car.carHealth<=0) {car.carHealth=0; wreckNow=true;}
 }
 double Health01() const { return car ? car.carHealth/double(TempoCar.FullHealth) : 0; }
 void AddSplat() {
  int i=splatCount%3;
  splatTime[i]=level.time;
  splatPos[i]=(frandom(140,370),frandom(40,120));
  splatCount++;
 }

 // Hit anything soft in front of the bumper before the car moves into it.
 void RunOver(PlayerPawn mo) {
  double spd=abs(speed);
  if(spd<4) return;
  Vector2 dir=Actor.AngleToVector(mo.angle,speed>=0 ? 1 : -1);
  let it=BlockThingsIterator.Create(mo,80+spd*2);
  while(it.Next()) {
   Actor t=it.thing;
   if(!t || t==mo || t==car || t.health<=0 || t.player) continue;
   if(!t.bSHOOTABLE && !(t is "ParkedCar" && t.args[1])) continue;
   if(!t.bSOLID && !t.bISMONSTER) continue;
   Vector2 d=mo.Vec2To(t);
   double along=d dot dir;
   // Check the swept bumper against Doom's square collision boxes. A near
   // corner used to stop the car even though the bumper missed the target.
   Vector2 gap=d-dir*clamp(along,0.,spd+1.);
   if(along< -2 || max(abs(gap.x),abs(gap.y))>mo.radius+t.radius+1) continue;
   if(t.pos.z>mo.pos.z+mo.height || t.pos.z+t.height<mo.pos.z) continue;
   if(t is "ParkedCar") {
    if(ParkedCar(t).BreakAway(mo,dir,spd)) {
     speed*=.81;
     mo.A_QuakeEx(2,2,1,7,0,128,"",QF_SCALEDOWN);
     let drive=TempoDrive(EventHandler.Find("TempoDrive"));
     if(drive && !drive.blockTic) {
      drive.blockTic=drive.scoreTic=level.time;
      drive.points+=500;
      mo.A_StartSound("lm/bell",CHAN_AUTO,0,.65,ATTN_NONE,1.35);
     }
    }
    continue;
   }
   Smack(mo,t,dir,spd);
  }
 }
 void Smack(PlayerPawn mo, Actor t, Vector2 dir, double spd) {
  int dmg=int(spd*spd*0.6+spd*5);
  if(t.bBOSS) dmg/=3;
  bool soft=t.bISMONSTER;
  t.DamageMobj(mo,mo,dmg,'Tempo',DMG_THRUSTLESS);
  if(soft) {
   for(int i=0;i<7;i++) {
    let b=Spawn("Blood",t.pos+(0,0,t.height*0.6));
    if(b) b.vel=(dir*spd*frandom(0.3,0.8)+(frandom(-3,3),frandom(-3,3)),frandom(2,8));
   }
   mo.A_StartSound("tempo/splat",CHAN_AUTO,CHANF_OVERLAP);
   if(spd>9) AddSplat();
  } else mo.A_StartSound("tempo/thump",CHAN_AUTO,CHANF_OVERLAP);
  if(t.health<=0) {
   // Death animations can wait several tics before A_NoBlocking. Don't
   // treat a defeated enemy as a wall while the bumper passes through.
   if(soft) t.bSOLID=false;
   if(soft) {
    Vector2 edge=(-dir.y,dir.x);
    double kick=(mo.Vec2To(t) dot edge)<0 ? -1. : 1.;
    t.vel=(dir*spd*.58+edge*kick*spd*.64,5+spd*.48);
    mo.A_StartSound("tempo/thump",CHAN_AUTO,0,.68,ATTN_NONE,.81);
    if(spd>12) mo.A_QuakeEx(1,1,1,4,0,128,"",QF_SCALEDOWN);
   } else t.vel=(dir*spd*.8,4+spd*.3);
   speed*=.9;
  } else {
   t.vel+=(dir*spd*0.9,3);
   speed*=0.4;
   Hurt(6);
   if(soft) mo.A_StartSound("tempo/thump",CHAN_AUTO,CHANF_OVERLAP);
  }
 }

 // Called from MesaRanger.MovePlayer. Returns true while the car is driving.
 bool Drive() {
  let mo=PlayerPawn(Owner);
  if(!mo || !mo.player || mo.player.mo!=mo) return false;
  if(!car || mo.health<=0) {GetOut(false); return false;}
  if(wreckNow) {GetOut(true); return true;}
  let p=mo.player;
  UserCmd cmd=p.cmd;
  // Hands stay on the wheel: no guns while driving.
  let wheel=Weapon(mo.FindInventory("TempoWheel"));
  if(p.ReadyWeapon!=wheel && p.PendingWeapon!=wheel) p.PendingWeapon=wheel;
  mo.A_TakeInventory("VibeHold");
  if(hitTics>0) hitTics--;
  if(crashCool>0) crashCool--;
  if(scrapeCool>0) scrapeCool--;
  if(slowWarn>0) slowWarn--;

  // Walls: if the car covered much less ground than it should have, it hit something.
  if(tracking) {
   double moved=(mo.pos.xy-lastPos).Length();
   double expect=abs(lastSpeed);
   if(expect>3 && moved<expect*0.55) {
    double impact=expect-moved;
    speed=(lastSpeed>=0 ? 1 : -1)*moved*0.5;
    if(impact>9 && crashCool<=0) {
     mo.A_StartSound("tempo/crash",CHAN_AUTO);
     mo.A_QuakeEx(2,2,1,8,0,256,"",QF_SCALEDOWN);
     Hurt(int(impact*1.2));
     crashCool=12;
    } else if(scrapeCool<=0) {
     mo.A_StartSound("tempo/thump",CHAN_AUTO,0,0.5);
     scrapeCool=14;
    }
   }
  }

  if((cmd.buttons & BT_USE) && !(p.oldbuttons & BT_USE) && level.time>enterTic+8) {
   if(abs(speed)<5) {
    if(GetOut(false)) return true;
   } else slowWarn=70;
  }

  // Gas, brake and reverse.
  double gas=clamp(cmd.forwardmove/6400.0,-1.0,1.0);
  if(gas>0.1) {
   if(speed< -0.5) speed=min(0,speed+1.8);
   else speed=min(TopSpeed,speed+1.05*gas*max(0.12,1-speed/TopSpeed));
  } else if(gas< -0.1) {
   if(speed>0.5) speed=max(0,speed-1.8);
   else speed=max(-ReverseSpeed,speed-0.6);
  } else {
   speed*=0.975;
   if(abs(speed)<0.2) speed=0;
  }

  // Steering: turn keys, mouse or strafe keys. Needs rolling wheels to bite.
  double yaw=cmd.yaw*(360.0/65536.0);
  double strafe=clamp(cmd.sidemove/6144.0,-1.0,1.0);
  double grip=clamp(abs(speed)/7.0,0.0,1.0);
  double limit=MaxTurn*(1-0.25*clamp((abs(speed)-18)/9.0,0.0,1.0));
  // Hold secondary fire for a tighter braking turn on the two doglegs.
  bool handbrake=(cmd.buttons & BT_ALTATTACK) && abs(speed)>8;
  if(handbrake) {speed*=.94;limit*=1.55;}
  double want=clamp((yaw*.8-strafe*MaxTurn)*(handbrake ? 1.55 : 1.),-limit,limit);
  double turn=want*grip*(speed>=0 ? 1 : -1);
  steer+=(clamp(want/MaxTurn,-1.0,1.0)-steer)*0.35;
  if(turn) mo.A_SetAngle(mo.angle+turn,SPF_INTERPOLATE);
  mo.A_SetPitch(mo.pitch*0.7,SPF_INTERPOLATE);
  // The air freshener swings with the corners.
  swayVel+=-turn*speed*0.0016-sway*0.06;
  swayVel*=0.92;
  sway=clamp(sway+swayVel,-0.9,0.9);

  RunOver(mo);
  mo.vel.xy=Actor.AngleToVector(mo.angle,speed);
  p.vel=(0,0);
  lastSpeed=speed; lastPos=mo.pos.xy; tracking=true;

  if(!mo.IsActorPlayingSound(CHAN_6)) mo.A_StartSound("tempo/engine",CHAN_6,CHANF_LOOPING,0.5);
  mo.A_SoundPitch(CHAN_6,0.7+abs(speed)/TopSpeed*0.95);
  return true;
 }

 // Out the driver's door if there's room, else the passenger side, back or front.
 bool GetOut(bool wrecked) {
  let mo=PlayerPawn(Owner);
  if(!mo) {Destroy(); return true;}
  let defs=GetDefaultByType(mo.GetClass());
  Vector3 carPos=mo.pos;
  double a=mo.angle;
  mo.A_SetSize(defs.radius,defs.height);
  bool placed=false;
  static const double sides[]={90,-90,180,0};
  static const double dists[]={56,56,90,90};
  for(int i=0;i<4 && !placed;i++) {
   FLineTraceData tr;
   mo.LineTrace(a+sides[i],dists[i]+defs.radius,0,TRF_THRUACTORS|TRF_NOSKY,24,0,0,tr);
   if(tr.HitType!=TRACE_HitNone) continue;
   Vector2 spot=carPos.xy+Actor.AngleToVector(a+sides[i],dists[i]);
   mo.SetOrigin((spot,carPos.z),false);
   if(mo.CheckPosition(spot) && abs(mo.floorz-carPos.z)<=24) placed=true;
   else mo.SetOrigin(carPos,false);
  }
  if(!placed && !wrecked) {
   mo.A_SetSize(30,52);
   slowWarn=-70;   // no room
   return false;
  }
  if(!placed) mo.SetOrigin(carPos,false);
  mo.A_StopSound(CHAN_6);
  mo.ViewHeight=defs.ViewHeight; mo.player.viewheight=mo.ViewHeight; mo.ViewBob=defs.ViewBob;
  mo.vel=(0,0,mo.vel.z);
  if(prevWeapon && prevWeapon.Owner==mo) mo.player.PendingWeapon=prevWeapon;
  else mo.PickNewWeapon(null);
  if(car) {
   car.SetOrigin(carPos,false);
   car.angle=a;
   car.bINVISIBLE=false;
   car.bSOLID=placed;
   car.noEntryUntil=level.time+12;
   if(wrecked) car.Wreck();
   else car.A_StartSound("tempo/door",CHAN_AUTO);
  }
  car=null;
  Destroy();
  return true;
 }
}

class TempoDrive : EventHandler {
 int wreckTic, blockTic;
 Actor limo;
 bool started, radioOn, bonusRam;
 int radioOffset, nextSong;
 // One award per player takedown. No points for repeated bumps, props or
 // ambient hazards. The map handler survives parking and save/load.
 const ChainTics=88;
 int points, scoreTic, lastRam, chain, bestChain, roadKills, repairTic, repaired;
 void TakeDown(Actor driver, Name cause) {
  let seat=TempoSeat(driver.FindInventory("TempoSeat"));
  scoreTic=level.time;
  if(cause!='Tempo' || !seat || !seat.car) {points+=100; return;}
  // The long branch around the volcano pays twice the usual car bounty.
  bonusRam=NightHints.Detour(driver);
  points+=bonusRam ? 400 : 200;
  roadKills++;
  chain=lastRam && level.time-lastRam<ChainTics ? chain+1 : 1;
  bestChain=max(chain,bestChain);
  lastRam=level.time;
  driver.A_StartSound("lm/coin",CHAN_AUTO,0,.62,ATTN_NONE,min(1.8,1.+.12*chain));
  if(chain%3==0 && !seat.wreckNow) {
   repaired=min(45,TempoCar.FullHealth-seat.car.carHealth);
   seat.car.carHealth+=repaired;
   repairTic=level.time;
   driver.A_StartSound("lm/bell",CHAN_AUTO,0,.48,ATTN_NONE,1.6);
  }
 }
 ui void Scoreboard(bool driving) {
  if(!driving && !automapactive && (!points || level.time-scoreTic>85)) return;
  int vx,vy,vw,vh;
  [vx,vy,vw,vh]=Screen.GetViewWindow();
  double s=min(vw/480.,vh/218.);
  bool rush=NightRide.GoldRush();
  if(rush) s*=.8;
  double left=vx+7*s, top=vy+(rush ? 6 : 51)*s;
  Art("LMPTS",0,0,107,23,left,top,s);
  int value=points;
  for(int i=5;i>=0;i--) {
   Art(String.Format("LMPT%d",value%10),38.4+i*9.45,2,10,16,left,top,s,value ? 1. : (i==5 ? 1. : .42));
   value/=10;
  }
  if(automapactive || !driving || !lastRam) return;
  int age=level.time-lastRam;
  if(age>=ChainTics) return;
  double punch=1.+.12*max(0.,1.-age/8.);
  double alpha=clamp((ChainTics-age)/12.,0.,1.);
  Art(bonusRam ? "NR4X" : "LM2X",0,23,117*punch,47*punch,left,top,s,alpha);
  Art("LMCHAIN",0,72,101,18,left,top,s,alpha);
  bool repair=repairTic>0 && level.time-repairTic<45 && repaired>0;
  String msg=repair ? String.Format("REPAIR +%d",repaired) : String.Format("%d HIT STREAK",chain);
  Screen.DrawText(SmallFont,repair ? Font.CR_GREEN : Font.CR_GOLD,
    left+(49-SmallFont.StringWidth(msg)/2.)*s,top+76*s,msg,DTA_ScaleX,s,DTA_ScaleY,s,DTA_Alpha,alpha);
  Screen.DrawThickLine(left+s,top+89*s,left+(1.+94.*(ChainTics-age)/ChainTics)*s,top+89*s,
   max(1.,1.5*s),Color(255,255,122,27));
 }
 // Distance along Higgins, the Golf Road dogleg and the office driveway.
 ui double ChaseFraction(Actor car) {
  double x=car.pos.x, y=car.pos.y;
  double d=x;
  if(y>3500 && x>11900) d=13146+y-3500;
  else if(x>11600) d=12014+(x-11600+y-2700)*.7071;
  else if(x>6200) d=x+414;
  else if(x>5200) d=5200+(x-5200+y-1700)*.7071;
  return clamp(d/16986.,0.,1.);
 }
 ui void ChaseHUD(Actor hero) {
  if(!limo || automapactive || hero.pos.y<1300) return;
  int vx,vy,vw,vh;
  [vx,vy,vw,vh]=Screen.GetViewWindow();
  double s=min(vw/480.,vh/218.);
  double x=vx+vw-122*s,y=vy+51*s;
  double pct=ChaseFraction(hero);
  bool bonus=blockTic && level.time-blockTic<82;
  Screen.Dim(Color(255,8,11,19),.88,int(x),int(y),int(115*s),int(27*s));
  String msg=bonus ? "ROADBLOCK +500" : String.Format("CHASE   %d%%",int(pct*100));
  Screen.DrawText(SmallFont,bonus ? Font.CR_GOLD : Font.CR_WHITE,x+(115-SmallFont.StringWidth(msg))*.5*s,y+4*s,msg,DTA_ScaleX,s,DTA_ScaleY,s);
  x+=7*s; y+=18*s;
  Screen.DrawThickLine(x,y,x+100*s,y,3*s,Color(255,76,89,113));
  Screen.DrawThickLine(x,y,x+max(1.,100*pct)*s,y,3*s,Color(255,60,213,249));
  for(int i=0;i<2;i++) {
   double tick=x+(i ? 71 : 31)*s;
   Screen.DrawThickLine(tick,y-2*s,tick,y+2*s,s,Color(255,230,210,137));
  }
  double goal=x+100*ChaseFraction(limo)*s;
  Screen.DrawThickLine(goal,y-4*s,goal,y+2*s,3*s,Color(255,255,105,44));
  double you=x+100*pct*s;
  Screen.DrawThickLine(you,y-1*s,you,y+4*s,3*s,Color(255,240,255,255));
 }
 void TuneIn(Actor mo) {
  int pick=random[TempoDial](52,238);
  if(abs(pick-radioOffset)<18) pick=52+(pick-52+89)%187;
  radioOffset=pick;
  // The supplied version has a long lead-in and a fade-out. Pick a fresh
  // section every time the driver gets in, including after parking.
  nextSong=level.time+(274-pick)*35;
  if(!radioOn) S_ChangeMusic("",0,false,true);
  radioOn=true;
  mo.A_StartSound("tempo/crossroads",CHAN_5,0,.72,ATTN_NONE,1.,pick);
 }
 override void WorldTick() {
  let mo=players[consoleplayer].mo;
  if(!mo) return;
  // Maps can open with the hero at the wheel: a TempoCar with first arg 1.
  if(!started) {
   let radio=ShiftRadio(EventHandler.Find("ShiftRadio"));
   if(radio==null || radio.arrived) {
    started=true;
    ThinkerIterator it=ThinkerIterator.Create("TempoCar");
    TempoCar car;
    while((car=TempoCar(it.Next())))
     if(car.args[0]==1 && car.Distance2D(mo)<200) {car.Used(mo); break;}
   }
  }
  bool driving=mo.health>0 && mo.FindInventory("TempoSeat")!=null;
  if(driving && (!radioOn || level.time>=nextSong) && Wads.FindLumpFullName("sounds/crossroads.mp3")>=0)
   TuneIn(mo);
  else if(!driving && radioOn) {
   mo.A_StopSound(CHAN_5);
   radioOn=false;
   S_ChangeMusic(String.Format("LMRUN%d",level.levelnum));
  }
  // Put the wheel away once the hands are back on a gun.
  if(!mo.FindInventory("TempoSeat")) {
   let w=mo.FindInventory("TempoWheel");
   if(w && mo.player.ReadyWeapon!=w && mo.player.PendingWeapon!=w) w.Destroy();
  }
 }

 ui void Art(String name, double x, double y, double w, double h, double ox, double oy, double s, double alpha=1.0) {
  Screen.DrawTexture(TexMan.CheckForTexture(name,TexMan.Type_Any),false,ox+x*s,oy+y*s,
   DTA_DestWidthF,w*s,DTA_DestHeightF,h*s,DTA_Alpha,alpha);
 }
 ui void Needle(double cx, double cy, double len, double ang, double ox, double oy, double s, double sy, Color c) {
  Screen.DrawThickLine(ox+cx*s,oy+cy*sy,ox+(cx+cos(ang)*len)*s,oy+(cy-sin(ang)*len)*sy,max(1.0,1.6*s),c);
 }

 // The view from the driver's seat, under the status bar and messages.
 override void RenderUnderlay(RenderEvent e) {
  if(automapactive) return;
  let mo=players[consoleplayer].mo;
  if(!mo) return;
  let seat=TempoSeat(mo.FindInventory("TempoSeat"));
  if(!seat) return;
  int vx,vy,vw,vh;
  [vx,vy,vw,vh]=Screen.GetViewWindow();
  double s=vw/480.0;
  // Scale to the usable view *above* the status bar. At widescreen ratios
  // the hood stays below 72% of the view instead of climbing toward center.
  double sy=min(s,vh/240.);
  double ox=vx, oy=vy+vh-240*sy;
  double glassY=vy+vh-270*s;
  double hp=seat.Health01();
  int t=level.time;
  // Radiator steam rising off the hood once the car is hurting.
  if(hp<0.5) {
   int puffs=hp<0.25 ? 5 : 3;
   for(int i=0;i<puffs;i++) {
    double age=((t*1.0+i*23)%60)/60.0;
    Art("LMSTM",340+i*9+sin(t*3+i*70)*10,0,44*(0.6+age),30*(0.6+age),ox,oy+(169-age*62)*sy,s,0.60*(1-age));
   }
  }
  Screen.DrawTexture(TexMan.CheckForTexture("LMCOCK",TexMan.Type_Any),false,ox,oy,
    DTA_DestWidthF,480*s,DTA_DestHeightF,240*sy);
  Screen.DrawTexture(TexMan.CheckForTexture(radioOn ? "LMSONG" : "LMDRIVE",TexMan.Type_Any),false,ox+255*s,oy+200.5*sy,
    DTA_DestWidthF,76*s,DTA_DestHeightF,22*sy);
  Screen.DrawTexture(TexMan.CheckForTexture(String.Format("LMEQ%d",(t/3)%8),TexMan.Type_Any),false,ox+333*s,oy+202*sy,
    DTA_DestWidthF,17*s,DTA_DestHeightF,19*sy);
  // Splats on the glass fade over three seconds.
  for(int i=0;i<3;i++) {
   int age=t-seat.splatTime[i];
   if(seat.splatCount>i && age<105) Art(String.Format("LMSPL%d",i),seat.splatPos[i].x,seat.splatPos[i].y,48,40,ox,glassY,s,age<50 ? 0.63 : 0.63*(105-age)/55.0);
  }
  if(hp<0.66) Art("LMCRK1",0,0,480,270,ox,glassY,s,0.66);
  if(hp<0.33) Art("LMCRK2",0,0,480,270,ox,glassY,s,0.66);
  // Gauges: speed, engine temperature (rises as the car takes damage), fuel.
  double mph=abs(seat.speed)*2.6;
  Needle(115,205,20,210-mph/85*240,ox,oy,s,sy,Color(255,255,96,40));
  Needle(157,211,10,150-(1-hp)*120,ox,oy,s,sy,Color(255,255,96,40));
  Needle(73,211,10,60,ox,oy,s,sy,Color(255,255,96,40));
  if(hp<0.33 && (t/8)%2) Screen.DrawText(SmallFont,Font.CR_RED,ox+152*s,oy+194*sy,"HOT",DTA_ScaleX,s*0.5,DTA_ScaleY,sy*0.5);
  // Keep the swaying freshener out of the lane ahead.
  double sw=seat.sway;
  double fx=421+sin(sw*57.3)*10, fy=6+cos(sw*57.3)*9;
  Screen.DrawThickLine(ox+421*s,vy,ox+fx*s,vy+fy*sy,max(1.0,s),Color(255,230,230,220));
  Art("LMFRSH",fx-7,0,14,23,ox,vy+fy*sy,s);
  int frame=clamp(3-int(round(seat.steer*3)),0,6);
  Screen.DrawTexture(TexMan.CheckForTexture(String.Format("LMWHL%d",frame),TexMan.Type_Any),false,ox+22*s,oy+171*sy,
    DTA_DestWidthF,186*s,DTA_DestHeightF,186*sy);
  if(seat.hitTics>0) Screen.Dim(Color(255,200,40,20),0.018*seat.hitTics,vx,vy,vw,vh);
  // Controls for the first few seconds, then warnings.
  Font f=SmallFont;
  String tip="";
  if(seat.slowWarn>0) tip="SLOW DOWN TO GET OUT";
  else if(seat.slowWarn<0) tip="NO ROOM TO OPEN THE DOOR";
  else if(t-seat.enterTic<95) tip="W GAS   S BRAKE / REV   A D STEER";
  else if(t-seat.enterTic<175) tip="ALT FIRE HANDBRAKE   FIRE HORN   E OUT";
  if(tip!="") Screen.DrawText(f,Font.CR_WHITE,240-f.StringWidth(tip)/2,26,tip,DTA_VirtualWidth,480,DTA_VirtualHeight,270);
 }
 // The top line on MAP02 while south of town (ShiftRadio draws it).
 static ui String RoadHint(Actor mo) {
  if(mo.FindInventory("TempoSeat")) {
   if(mo.pos.y> -1270) return "ROAD CLOSED AHEAD   /   BRAKE THEN E TO PARK";
   return "FOLLOW THE ROAD TO ELK GROVE. PARK AT THE BARRICADE";
  }
  if(mo.pos.y> -616) return "WALK TO THE HIGGINS ROAD CROSSING";
  if(mo.pos.y> -900) return "WALK BETWEEN THE STRIPED POSTS INTO TOWN";
  let drive=TempoDrive(EventHandler.Find("TempoDrive"));
  if(drive && drive.wreckTic) return "FOLLOW THE ROAD TO ELK GROVE ON FOOT";
  return "FOLLOW THE ROAD TO TOWN OR USE THE TEMPO TO DRIVE";
 }
 override void RenderOverlay(RenderEvent e) {
  let mo=players[consoleplayer].mo;
  if(mo && mo.health>0) Scoreboard(mo.FindInventory("TempoSeat")!=null);
  if(mo && mo.health>0) ChaseHUD(mo);
  if(automapactive || !wreckTic || level.time-wreckTic>105) return;
  Font f=SmallFont;
  String tip="THE TEMPO IS TOTALED   /   GET CLEAR BEFORE IT BLOWS";
  Screen.DrawText(f,Font.CR_ORANGE,240-f.StringWidth(tip)/2,26,tip,DTA_VirtualWidth,480,DTA_VirtualHeight,270);
 }
}
