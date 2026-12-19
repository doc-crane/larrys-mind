from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
import os
os.chdir(Path(__file__).parent)
qa="""
 override void NetworkProcess(ConsoleEvent e) {
  Actor p=players[0].mo;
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
   data=data.decode().replace(' override void WorldTick()',qa+' override void WorldTick()').replace('nextQuip=level.time','Console.printf(caption);nextQuip=level.time').replace('subtitleEnd=level.time+duration;', 'Console.printf(caption);subtitleEnd=level.time+duration;')
  qaZip.writestr(name,data)
