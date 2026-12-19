from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
import os, sys
os.chdir(Path(__file__).parent)
qa="""
 override void NetworkProcess(ConsoleEvent e) {
  Actor p=players[0].mo;
  if(e.Name=="testshot") {
   Vector2 from=(e.Args[0],e.Args[1]);
   Actor ball=Actor.Spawn("DoomImpBall",(from,level.PointInSector(from).floorplane.zatpoint(from)+32),NO_REPLACE);
   if(ball) ball.vel=(Actor.AngleToVector(ball.AngleTo(p),14),0);
  }
  if(e.Name=="hp") Console.printf("SHOT HP %d",p.health);
  if(e.Name=="sight") {
   Vector2 at=(e.Args[0],e.Args[1]);
   Actor shooter=Actor.Spawn("ShiftLead",(at,level.PointInSector(at).floorplane.zatpoint(at)),NO_REPLACE);
   if(shooter) {
    FLineTraceData ray;
    shooter.LineTrace(shooter.AngleTo(p),shooter.Distance2D(p),0,TRF_THRUACTORS|TRF_NOSKY,32,0,0,ray);
    Console.printf("SIGHT %.0f,%.0f to %.0f,%.0f enemy %d player %d clear shot %d",at.x,at.y,p.pos.x,p.pos.y,shooter.CheckSight(p),p.CheckSight(shooter),ray.HitType==TRACE_HitNone);
    shooter.Destroy();
   }
  }
  if(e.Name=="pier") {
   let game=PierArcade(EventHandler.Find("PierArcade"));
   Console.printf("ARCADE active %d lives %d boss %d points %d result %d x %.0f hp %d shells %d frozen %d",game.active,game.lives,game.boss,game.points,game.result,game.px,p.health,p.CountInv("Shell"),!!(players[0].cheats & CF_TOTALLYFROZEN));
  }
  if(e.Name=="arrive") {arrived=true;players[0].cheats &= ~CF_TOTALLYFROZEN; startTic=-350;}
  if(e.Name=="voiceproof") {
   int i=e.Args[0];
   static const String role[]={"ShiftLead","SmokeDude","VibeGirl","FootRacer","WineLady","Superintendent","RentACop","CartGuy","LanyardBro","Wench","CastleKnight"};
   if(i>=0 && i<11){
    Actor other=Actor.Spawn(role[i],p.pos+(100,0,0),NO_REPLACE);
    if(other) {other.target=p;other.bDormant=true; nextTime=0; subtitleEnd=0; rotation=0; }
   }
  }
  if(e.Name=="air") {
   let b=AirShift(EventHandler.Find("AirShift")); let it=ThinkerIterator.Create("AirWave");int n=0;while(it.Next()) n++; Console.printf("ARENA map %d mask %d waves %d",level.levelnum,b.mask,n);
  }
  if(e.Name=="session") {
   ThinkerIterator team=ThinkerIterator.Create("ShiftLead"); Actor mob;
   while((mob=Actor(team.Next())))if(!(mob is "DriveTimeDJ"))mob.Destroy();
   p.GiveInventory("SuperShotgun",1);p.GiveInventory("Shell",50);
  }
  if(e.Name=="payroll") {
   let b=C2Boss(ThinkerIterator.Create("C2Boss").Next());
   if(b) {
    if(e.Args[0]>0 && b.health>0) b.DamageMobj(p,p,e.Args[0],"Normal");
    Console.printf("BOSS hp %d down %d xyz %.0f %.0f %.0f",b.health,bossDown,b.pos.x,b.pos.y,b.pos.z);
   }
  }
  if(e.Name=="memory") {
   let b=MineMemory(ThinkerIterator.Create("MineMemory").Next());
   if(b && b.health>0) b.DamageMobj(p,p,3000,"Normal");
   Console.printf("BOSS ghost down flag %d",bossDown);
  }
  if(e.Name=="jd") {
   let j=JoeDHead(ThinkerIterator.Create("JoeDHead").Next());
   if(j) Console.printf("BOSS Joe D hp %d hits %d open %d frame %d booth %d rockets %d",j.health,j.hits,j.MouthOpen(),j.frame,bossDown,p.CountInv("RocketAmmo"));
  }
  if(e.Name=="boat") {
   let b=BussePontoon(ThinkerIterator.Create("BussePontoon").Next());
   if(b) Console.printf("TEMPO pontoon xyz %.0f %.0f %.0f rider %d step %d wait %d",b.pos.x,b.pos.y,b.pos.z,b.HeroAboard(),b.spot,b.waitTics);
  }
  if(e.Name=="chase") {
   let l=RegionalLimo(Level.CreateActorIterator(93).Next());
   if(l) Console.printf("TEMPO limo xy %.0f %.0f step %d going %d parked %d",l.pos.x,l.pos.y,l.spot,l.going,l.parked);
  }
  if(e.Name=="meal") {p.setorigin((36,780,0),false);p.angle=90;}
  if(e.Name=="path") {p.setorigin((-351,1692,0),false);p.angle=118;}
  if(e.Name=="ball") {p.setorigin((-198,1848,0),false);p.angle=33;}
  if(e.Name=="rides") {p.setorigin((-756,2400,0),false);p.angle=102;}
  if(e.Name=="mirrors") {p.setorigin((-960,2730,0),false);p.angle=92;}
  if(e.Name=="pass") {p.setorigin((-1158,3504,0),false);p.angle=90;}
  if(e.Name=="bump") {p.setorigin((-1644,2838,0),false);p.angle=180;}
  if(e.Name=="cars") {p.setorigin((-1860,2850,0),false);p.angle=122;}
  if(e.Name=="kiosk") {p.setorigin((-2040,3518,0),false);p.angle=90;}
  if(e.Name=="last") {p.setorigin((-2040,3654,0),false);p.angle=90;}
  if(e.Name=="cake") {p.setorigin((222,-155,0),false);p.angle=90;}
  if(e.Name=="status") Console.printf("STATUS HP %d RUSH %d GATE %.1f RED %.1f",p.health,p.FindInventory("SugarRush")!=null?1:0,level.PointInSector((-1698,2840)).ceilingplane.zatpoint((-1698,2840)),level.PointInSector((-2040,3576)).ceilingplane.zatpoint((-2040,3576)));
  if(e.Name=="quiet") {
   ThinkerIterator team=ThinkerIterator.Create("ShiftLead");
   Actor mob;
   while((mob=Actor(team.Next())))if(!(mob is "LMArenaBoss"))mob.Destroy();
  }
  if(e.Name=="arena") {
   let lead=Actor(ThinkerIterator.Create("LMArenaBoss").Next());
   let card=Actor(ThinkerIterator.Create("RedCard").Next());
   let logic=LMRouteLogic(EventHandler.Find("LMRouteLogic"));
   Console.printf("ARENA foreman %d pass %d reverse %d exit %d",lead!=null,card!=null,logic.reversed,bossDown);
  }
  if(e.Name=="points") {
   let rx=TempoDrive(EventHandler.Find("TempoDrive"));
   Console.printf("POINTS %d road kills %d best %d repair %d",rx.points,rx.roadKills,rx.bestChain,rx.repaired);
  }
  if(e.Name=="retune") TempoDrive(EventHandler.Find("TempoDrive")).nextSong=level.time;
  if(e.Name=="carstat") {
   let car=LMRunaway(ThinkerIterator.Create("LMRunaway").Next());
   if(car) Console.printf("CAR x %.1f rolling %d released %d impacts %d",car.pos.x,car.rolling,car.released,car.struck.Size());
  }
  if(e.Name=="stereo"){let rx=TempoDrive(EventHandler.Find("TempoDrive"));Console.printf("RADIO active %d at %d playing %d",rx.radioOn,rx.radioOffset,p.IsActorPlayingSound(CHAN_5));}
  if(e.Name=="getin"){let car=TempoCar(ThinkerIterator.Create("TempoCar").Next()); if(car)car.Used(p);}
  if(e.Name=="go") {p.vel=(0,0,0);p.setorigin((e.Args[0],e.Args[1],p.floorz),false);p.SetZ(p.CurSector.floorplane.zatpoint(p.pos.xy));}
  if(e.Name=="sec") {Sector sc=p.CurSector;Console.printf("SEC %d floor %.0f ceil %.0f %s light %d",sc.Index(),sc.floorplane.zatpoint(p.pos.xy),sc.ceilingplane.zatpoint(p.pos.xy),TexMan.GetName(sc.GetTexture(Sector.ceiling)),sc.lightlevel);}
  if(e.Name=="ceil") {Vector2 q=(e.Args[0],e.Args[1]);Sector sc=level.PointInSector(q);Console.printf("CEIL %d at %d %d = %.1f (floor %.1f)",sc.Index(),e.Args[0],e.Args[1],sc.ceilingplane.zatpoint(q),sc.floorplane.zatpoint(q));}
  if(e.Name=="turn") p.angle=e.Args[0];
  if(e.Name=="god") {players[0].cheats|=CF_GODMODE;}
  if(e.Name=="give") {p.GiveInventory("GoldCannon",1);p.GiveInventory("Cell",300);}
  if(e.Name=="secrets") Console.printf("SECRETS %d/%d ITEMS %d/%d KILLS %d/%d",level.found_secrets,level.total_secrets,level.found_items,level.total_items,level.killed_monsters,level.total_monsters);
  if(e.Name=="tempo") {let st=TempoSeat(p.FindInventory("TempoSeat")); Console.printf("TEMPO %s hp %d speed %.1f at %.0f %.0f yaw %.1f t %d",st ? "driving" : "parked",st && st.car ? st.car.carHealth : -1,st ? st.speed : 0,p.pos.x,p.pos.y,p.angle,level.time);}
  if(e.Name=="wreck") {let st=TempoSeat(p.FindInventory("TempoSeat")); if(st) st.Hurt(999);}
  if(e.Name=="where") Console.printf("XYZ %.1f %.1f %.1f",p.pos.x,p.pos.y,p.pos.z);
  if(e.Name=="keys") Console.printf("KEYS Y%d B%d R%d",(p.FindInventory("YellowCard")!=null ? 1 : 0),(p.FindInventory("BlueCard")!=null ? 1 : 0),(p.FindInventory("RedCard")!=null ? 1 : 0));
  if(e.Name=="t1") {p.setorigin((-1024,1005,64),false);p.angle=90;}
  if(e.Name=="t2") {p.setorigin((0,1497,18),false);p.angle=90;}
  if(e.Name=="t3") {p.setorigin((793,1088,0),false);p.angle=0;}
  if(e.Name=="t4") {p.setorigin((-703,-1176,0),false);p.angle=180;}
  if(e.Name=="check") {
   Vector2 pt=level.levelnum==1 ? (-854,588) : (level.levelnum==2 ? (630,530) : (-176,1020));
   Console.printf("TRAP ceiling %.1f",level.PointInSector(pt).ceilingplane.zatpoint(pt));
   if(level.levelnum==3) {
    Console.printf("TRAP EB %.1f",level.PointInSector((174,-1215)).ceilingplane.zatpoint((174,-1215)));
    Console.printf("GATES %.1f %.1f %.1f",level.PointInSector((2166,3)).ceilingplane.zatpoint((2166,3)),level.PointInSector((2560,393)).ceilingplane.zatpoint((2560,393)),level.PointInSector((3662,3+1024)).ceilingplane.zatpoint((3662,3+1024)));
   }
  }
  if(e.Name=="cafe") {p.setorigin((780,482,0),false);p.angle=270;}
  if(e.Name=="dining") {p.setorigin((780,78,4),false);p.angle=270;}
  if(e.Name=="court") {p.setorigin((-407,0,0),false);p.angle=0;}
  if(e.Name=="up") {p.setorigin((396,74,8),false);p.angle=0;}
  if(e.Name=="down") {p.setorigin((784,-74,128),false);p.angle=180;}
  if(e.Name=="loft") {p.setorigin((446,197,128),false);p.angle=200;}
  if(e.Name=="kb") {p.setorigin((-58,1056,0),false);p.angle=0;}
  if(e.Name=="toy") {p.setorigin((894,1088,12),false);p.angle=180;}
  if(e.Name=="eb") {p.setorigin((109,-1189,0),false);p.angle=180;}
  if(e.Name=="pc") {p.setorigin((-812,-1176,12),false);p.angle=0;}
  if(e.Name=="upper") {p.setorigin((1018,0,128),false);p.angle=0;}
  if(e.Name=="yellow") {p.setorigin((2129,0,128),false);p.angle=0;}
  if(e.Name=="ld") {p.setorigin((2576,344,128),false);p.angle=90;}
  if(e.Name=="perfume") {p.setorigin((2576,626,128),false);p.angle=46;}
  if(e.Name=="garage") {p.setorigin((3626,1024,128),false);p.angle=0;}
  if(e.Name=="end") {p.setorigin((3890,1024,128),false);p.angle=0;}
  if(e.Name=="smoke" || e.Name=="sword" || e.Name=="wine") {
   ThinkerIterator all=ThinkerIterator.Create("ShiftLead");
   Actor ent;
   while((ent=Actor(all.Next()))) {if(ent.Distance2D(p)<900)ent.Destroy();}
   p.health=players[0].health=100;
   Actor test;
   if(e.Name=="smoke") test=Actor.Spawn("SmokeDude",(0,233,0));
   else if(e.Name=="wine") test=Actor.Spawn("WineLady",(0,167,0));
   else test=Actor.Spawn("FootRacer",(0,60,0));
   test.angle=270; test.target=p;
   if(e.Name!="sword") test.SetState(test.FindState("Missile"));
   else test.SetState(test.FindState("Melee"));
   nextTime=0;subtitleEnd=0;
  }
  if(e.Name=="vibe" || e.Name=="grab") {
   ThinkerIterator all=ThinkerIterator.Create("ShiftLead");
   Actor ent;
   while((ent=Actor(all.Next()))) {if(ent.Distance2D(p)<900)ent.Destroy();}
   p.health=players[0].health=100;
   Actor test=Actor.Spawn(e.Name=="vibe" ? "SmokeDude" : "VibeGirl",p.Vec3Angle(e.Name=="vibe" ? 260 : 90,p.angle));
   test.angle=p.angle+180; test.target=p; test.SetState(test.FindState("See"));
   nextTime=0;subtitleEnd=0;
  }
  if(e.Name=="vibeup") {
   ThinkerIterator ups=ThinkerIterator.Create("VibeGirl");
   VibeGirl up;
   while((up=VibeGirl(ups.Next()))) {up.PowerUp();up.SetState(up.FindState("PSee"));}
  }
  if(e.Name=="vibestat") {
   ThinkerIterator girls=ThinkerIterator.Create("VibeGirl");
   VibeGirl g;
   while((g=VibeGirl(girls.Next()))) Console.printf("VIBE hp %d powered %d frame %s buddy %d dist %d player %d",g.health,g.powered,g.curstate.DistanceTo(g.FindState("Spawn"))>=0 ? String.Format("%c",65+g.frame) : "?",g.buddy!=null,int(g.Distance2D(p)),p.health);
   ThinkerIterator dudes=ThinkerIterator.Create("SmokeDude");
   SmokeDude d;
   while((d=SmokeDude(dudes.Next()))) if(d.Distance2D(p)<900) Console.printf("DUDE hp %d boosted %d",d.health,d.boosted);
  }
  if(e.Name=="pasture"){p.setorigin((37,691,0),false);p.angle=180;}
  if(e.Name=="pirate"){p.setorigin((0,1079,4),false);p.angle=90;}
  if(e.Name=="blue"){p.setorigin((0,1556,27),false);p.angle=90;}
  if(e.Name=="busse"){p.setorigin((923,407,0),false);p.angle=0;}
  if(e.Name=="park"){p.setorigin((1410,418,0),false);p.angle=0;}
  if(e.Name=="yard"){p.setorigin((2590,402,0),false);p.angle=0;}
  if(e.Name=="dock"){p.setorigin((3506,405,0),false);p.angle=0;}
  if(e.Name=="finish"){p.setorigin((3734,408,0),false);p.angle=0;}
  if(e.Name=="sound") {nextTime=0;subtitleEnd=0;}
  if(e.Name=="health") Console.printf("HEALTH %d",p.health);
  if(e.Name=="shoot") {
   ThinkerIterator victims=ThinkerIterator.Create("ShiftLead");
   Actor victim=Actor(victims.Next());
   while(victim && victim.health<=0) victim=Actor(victims.Next());
   if(victim) victim.DamageMobj(p,p,999,"Normal");
  }
  if(e.Name=="gate") {p.setorigin((508,318,0),false);p.angle=0;}
  if(e.Name=="mine") {p.setorigin((-974,580,40),false);p.angle=90;}
  if(e.Name=="west") {p.setorigin((-310,300,0),false);p.angle=180;}
  if(e.Name=="key") {p.setorigin((-1024,1078,76),false);p.angle=90;}
  if(e.Name=="boss") {p.setorigin((1580,317,0),false);p.angle=0;}
  if(e.Name=="red") {p.setorigin((2535,316,0),false);p.angle=0;}
  if(e.Name=="out") {p.setorigin((2752,320,0),false);p.angle=0;}
  if(e.Name=="closet") {p.setorigin((-1052,324,0),false);p.angle=180;}
  if(e.Name=="lot") {p.setorigin((-2040,4100,0),false);p.angle=90;}
  if(e.Name=="clockout") level.ExitLevel(0,false);
  if(e.Name=="hurt" || e.Name=="bossstat") {
   ThinkerIterator bosses=ThinkerIterator.Create("FinaleBoss");
   FinaleBoss b;
   while((b=FinaleBoss(bosses.Next()))) {
    if(e.Name=="hurt") b.DamageMobj(p,p,e.Args[0],"Normal");
    Console.printf("BOSS hp %d phase %d xyz %.0f %.0f %.0f",b.health,b.phase,b.pos.x,b.pos.y,b.pos.z);
   }
  }
  if(e.Name=="dump") {
   ThinkerIterator it=ThinkerIterator.Create("RedCard");
   Actor card=Actor(it.Next());
   if(card) {Console.printf("KEY SPAWNED");p.setorigin(card.pos,false);}
   else Console.printf("NO RED CARD");
  }
 }
"""
with ZipFile('../LarrysMind.pk3') as original, ZipFile('../Engine/qa.pk3','w',ZIP_DEFLATED) as qaZip:
 for name in original.namelist():
  data=original.read(name)
  if name=='ZSCRIPT':
   data=data.decode().replace(' override void WorldTick()',qa+' override void WorldTick()').replace('nextQuip=level.time','Console.printf(caption);nextQuip=level.time').replace('subtitleEnd=level.time+duration;', 'Console.printf(caption);subtitleEnd=level.time+duration;').replace('subtitleEnd=level.time+BossTics[n];','Console.printf(caption);subtitleEnd=level.time+BossTics[n];')
  if '--advance' in sys.argv and name=='scripts/intermission.zs':
   data=data.replace(b'override void updateStats() {',b'override void updateStats() { if(bcnt>40 && !(bcnt%35)) nextStage();')
  qaZip.writestr(name,data)
