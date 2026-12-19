"""Build an isolated controls-only O'Hare playtest. See OHARE.md for use.

The player still moves and fires through Doom's normal input handling.
No position jumps, noclip, god mode, items, unlocked doors or monster
changes are applied. A run is gameplay evidence, not a deterministic unit
test. Enemies can kill the player and the controls can get stuck.
"""
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED
import argparse
import re

ROOT = Path(__file__).resolve().parent.parent
GAME = ROOT / 'LarrysMind.pk3'
ENGINE = ROOT / 'Engine'

# Each route point is a target, not a teleport. Door approach points lie
# beyond each gate so that steering continues after pressing Use.
PILOT = r'''
 int airportStep;
 void AirportPilot() {
  if(level.levelnum==6 && level.time==35) Console.printf("AIR ENTERED MAP06");
  if(level.levelnum!=5 || health<=0 || level.time<30 || !player) return;
  // 0-5 Baggage Claim, up escalator and ticket counter. 6-10 boarding
  // pass and security. 11-16 tunnel and yellow card. 17-22 jet bridge
  // and ramp belt. 23-30 manager, red card, service lane and exit.
  static const double px[]={1344,1520,1520,1520,1520,384,384,384,2910,3200,4288,4288,6464,6464,6029,6029,5872,5872,5888,5888,4727,4727,4727,4490,4390,4690,4690,4032,4032,4288,4288};
  static const double py[]={-4120,-3940,-3160,-2540,-2220,-2220,-1798,-2240,-2240,-2240,-2240,-1392,-1392,-3200,-3200,-3338,-3340,-3670,-3860,-4025,-4025,-3800,-3525,-3525,-3525,-3525,-3850,-3850,-4170,-4320,-4780};
  int k=airportStep;
  if(k>=px.Size()) return;
  UserCmd cmd=player.cmd;
  Vector2 dest=(px[k],py[k]);
  Actor enemy=null; double near=375.;
  {
   let it=ThinkerIterator.Create("ShiftLead"); Actor m;
   while(m=Actor(it.Next())) {
    if(!m || m.health<=0 || !m.bSHOOTABLE) continue;
    double d=Distance2D(m);
    if(d>near || abs(m.pos.z-pos.z)>70 || !CheckSight(m)) continue;
    enemy=m; near=d;
   }
  }
  int blue=!!FindInventory("BlueCard"), yellow=!!FindInventory("YellowCard"), red=!!FindInventory("RedCard");
  if(k==24 && !red) {
   let key=Actor(ThinkerIterator.Create("RedCard").Next());
   if(key) dest=key.pos.xy;
   else {let boss=Actor(ThinkerIterator.Create("DistrictManager").Next()); if(boss && boss.health>0) {
    dest=boss.pos.xy+(245,205*sin(level.time*4));
    if(Distance2D(boss)>365) dest=boss.pos.xy;
    dest=(clamp(dest.x,3670.,4750.),clamp(dest.y,-3810.,-3040.));
   }}
  }
  Vector2 v=dest-pos.xy;
  double dist=v.length();
  double desired=VectorAngle(v.x,v.y);
  if(k==30 && dist<55) desired=270;
  if(enemy && k!=30) {desired=AngleTo(enemy); cmd.buttons|=BT_ATTACK;}
  if(k==0 || k==9 || k==10 || k==17 || k==19 || k==28 || k==30) {
    if(!(level.time%9)) cmd.buttons|=BT_USE;
  }
  double change=deltaangle(angle,desired);
  cmd.yaw=int(65536./360.*clamp(change,-179.,179.));
  // Brake early for turns and avoid skidding off the moving walkways.
  Vector2 input=v*min(.17,16./max(.01,dist))-vel.xy;
  double strength=min(1.,input.length()*.58);
  double ang=deltaangle(desired,VectorAngle(input.x,input.y));
  cmd.forwardmove=int(12800*strength*cos(ang));
  cmd.sidemove=int(-10240*strength*sin(ang));
  bool arrived=dist<32;
  if(k==15) arrived=yellow;
  if(k==6) arrived=blue;
  if(k==24) arrived=red;
  if(k==30) arrived=false;
  if(arrived || !(level.time%90)) Console.printf("AIR t%d step%d actual %.0f %.0f %.0f HP%d ammo%d,%d key%d%d%d kills%d target %.0f %.0f",level.time,k,pos.x,pos.y,pos.z,health,CountInv("Shell"),CountInv("Clip"),blue,yellow,red,level.killed_monsters,dest.x,dest.y);
  if(arrived) airportStep++;
 }
'''


def build():
    ENGINE.mkdir(exist_ok=True)
    package = ENGINE / 'airport-route.pk3'
    with ZipFile(GAME) as release, ZipFile(package, 'w', ZIP_STORED) as test:
        for name in release.namelist():
            data = release.read(name)
            if name == 'ZSCRIPT':
                text = data.decode()
                ranger = 'class MesaRanger : DoomPlayer {'
                hook = ' override bool CheckFrozen() {'
                if text.count(ranger) != 1 or text.count(hook) != 1:
                    raise ValueError('MesaRanger input hook changed. Review the route test.')
                text = text.replace(ranger, ranger + PILOT)
                data = text.replace(hook, hook + '\n  AirportPilot();').encode()
            if name == 'scripts/intermission.zs':
                # UZDoom consumes raw key-down events on the report screen.
                # Console +use is ignored there. Use the engine's own key
                # advance helper once the player has reached the intermission.
                start = 'override void updateStats() {'
                text = data.decode()
                if text.count(start) != 1:
                    raise ValueError('Review intermission test hook.')
                data = text.replace(start, start + '\n  if(bcnt>40 && !(bcnt%35)) nextStage();').encode()
            test.writestr(name, data)
    commands = 'wait 14;+use;wait 4;-use;wait 3600;quit'
    (ENGINE / 'airport-route.cfg').write_text(commands, encoding='ascii')
    print('Built', package)


def verify(log):
    text = log.read_text(encoding='utf-8', errors='replace')
    route = text.partition('MAP05 -')[2].split('MAP05 -')[0]
    pos = 0
    for marker in ('step0 ', 'key100', 'step10 ', 'key110', 'step21 ', 'key111', 'step28 ', 'AIR ENTERED MAP06'):
        next_pos = route.find(marker, pos)
        if next_pos < 0:
            last = [line for line in route.splitlines() if line.startswith('AIR ')]
            raise SystemExit(f'Incomplete run at {marker!r}. Last checkpoint {last[-1:]!r}')
        pos = next_pos + len(marker)
    if re.search('VM execution aborted|Script error', text):
        raise SystemExit('Engine reported errors.')
    print('O’Hare reached Rosemont after collecting blue, yellow and red in a single life.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', type=Path, help='verify the first run in this UZDoom log')
    args = parser.parse_args()
    if args.check:
        verify(args.check)
    else:
        build()
