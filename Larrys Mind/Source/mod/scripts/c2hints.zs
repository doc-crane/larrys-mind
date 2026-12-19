// Chapter 2 top-line hints, one class per map. ShiftRadio.RenderOverlay calls
// C2Hints.Get for levelnum 5-10. Each map's builder owns its own class here:
// return "" for no hint. age is tics since the Tempo intro ended; bossDown is set
// when that map's boss dies (District Manager, Red Knight, Regional or Joe D).
class C2Hints {
 static String Get(Actor mo, int age, bool bossDown) {
  switch(level.levelnum) {
   case 5: return C2Hint5.Get(mo,age,bossDown);
   case 6: return C2Hint6.Get(mo,age,bossDown);
   case 7: return C2Hint7.Get(mo,age,bossDown);
   case 8: return C2Hint8.Get(mo,age,bossDown);
   case 9: return C2Hint9.Get(mo,age,bossDown);
   case 10: return C2Hint10.Get(mo,age,bossDown);
  }
  return "";
 }
 static String RedKey(Actor mo, bool bossDown, String door) {
  if(!bossDown) return "";
  return mo.FindInventory("RedCard") ? door : "PICK UP THE RED KEY";
 }
}
class C2Hint5 {
 static String Get(Actor mo, int age, bool bossDown) {
  if(age<100) return "CHAPTER 2   /   05   O'HARE, TERMINAL 1";
  if(bossDown) return C2Hints.RedKey(mo,bossDown,"RED DOOR   /   SERVICE LANE");
  if(!mo.FindInventory("BlueCard")) return "BOARDING PASS   /   TICKETING, UP THE ESCALATORS";
  if(!mo.FindInventory("YellowCard")) return "SECURITY   /   CONCOURSE C   /   GATE C17";
  return "JET BRIDGE STAIRS   /   RAMP   /   BAGGAGE MAKEUP";
 }
}
class C2Hint6 {
 static String Get(Actor mo, int age, bool bossDown) {
  if(age<100) return "06   /   ROSEMONT   /   REGIONAL KICKOFF 2002";
  if(mo.pos.z>1450) return "SUITE 1420   /   USE THE GIANT BONG FOR A SECRET EXIT";
  if(bossDown) return C2Hints.RedKey(mo,bossDown,"RED DOOR   /   KITCHEN   /   VALET GARAGE");
  if(!mo.FindInventory("BlueCard")) return "SKYBRIDGE   /   REGISTRATION OFFICE";
  if(!mo.FindInventory("YellowCard")) return "EXPO HALL A   /   LOADING DOCK   /   SECURITY";
  return "YELLOW DOOR   /   GRAND BALLROOM   /   KEYNOTE";
 }
}
class C2Hint7 {
 static String Get(Actor mo, int age, bool bossDown) {
  if(age<100) return "07   /   MEDIEVAL TIMES   /   SCHAUMBURG";
  if(bossDown) return C2Hints.RedKey(mo,bossDown,"RED DOOR   /   THE KING'S BOX");
  double x=mo.pos.x/128., y=-mo.pos.y/128.;
  if(mo.FindInventory("BlueCard")) {
   if(level.PointInSector((2560,-1088)).ceilingplane.zatpoint((2560,-1088))> -80)
    return x>20 && x<40 ? "ARENA   /   TAKE DOWN THE RED KNIGHT" : "HEAD EAST THROUGH THE KNIGHTS' TUNNEL";
   if(x<11 && y<12) return "USE THE LEVER BESIDE THE EAST TUNNEL DOOR";
   if(x>46 && y>14 && y<20) return "OUT THE SOUTH DOOR   /   WEST TO THE DUNGEON";
   return "DUNGEON   /   BLUE DOOR NORTH TO THE ARMORY";
  }
  if(mo.FindInventory("YellowCard")) {
   if(x>=40 && y<20) return "STABLES   /   BLUE KEY IN THE SOUTHEAST TACK ROOM";
   if(y<20 && x>10) return "FOLLOW THE SEATS EAST TO THE STABLES";
   return "HALL OF ARMS   /   YELLOW DOOR TO THE SEATS";
  }
  if(y>29) return "WALK THROUGH THE CASTLE GATE TO THE HALL";
  return x<10 ? "DUNGEON   /   FIND THE YELLOW CROWN TO THE NORTH" : "WEST THROUGH THE GIFT SHOP TO THE DUNGEON";
 }
}
class C2Hint8 {
 static String Get(Actor mo, int age, bool bossDown) {
  double x=mo.pos.x/128., y=-mo.pos.y/128.;
  if(mo.pos.y>1300) {
   if(!mo.FindInventory("TempoSeat")) return "FOLLOW THE ROAD TO THE OFFICE GARAGE";
   if(mo.pos.y>5800) return "GARAGE AHEAD   /   CROSS THE DRIVEWAY";
   if(mo.pos.y>3400) return "OFFICE PARK   /   STRAIGHT TO THE GARAGE";
   if(mo.pos.x>10200) return "BRAKE   /   TURN LEFT INTO THE OFFICE PARK";
   if(mo.pos.x>6300) return "GOLF ROAD   /   STAY ON THE LIMO";
   if(mo.pos.x>4050) return "BEAR LEFT   /   RAM THE POLICE ROADBLOCK";
   return "HIGGINS ROAD   /   CHASE REGIONAL'S LIMO";
  }
  if(y<4 && x<20 && x>=18.6) return "WALK TOWARD THE LIMO TO START THE CHASE";
  if(age<100) return "08   /   BUSSE WOODS   /   COMPANY PICNIC";
  if(bossDown) return C2Hints.RedKey(mo,bossDown,"FOREST ROAD   /   WEST THROUGH THE RED GATE");
  if(mo.pos.z<= -28 && x>=22 && x<44) return "SWIM TO THE BOAT OR THE RAMP ON THE WEST BANK";
  if(mo.FindInventory("YellowCard")) {
   if(x<43) return "RIDE THE PONTOON EAST TO THE DAM";
   if(level.PointInSector((6528,-1408)).ceilingplane.zatpoint((6528,-1408))>50)
    return y>11 ? "NORTH UP THE SPILLWAY TO THE VIP TENT" : "VIP TENT   /   DEFEAT THE DISTRICT MANAGER";
   if(x>=46) return "USE THE SWITCH ON THE SOUTH SIDE OF THE WINCH";
   return "EAST   /   YELLOW DOOR TO THE DAM GATEHOUSE";
  }
  if(mo.FindInventory("BlueCard")) {
   if(x>=28 && x<39 && y<=24) return "ISLAND   /   YELLOW BADGE AT THE WRECKED BOAT";
   if(x>=24) return "RIDE TO THE ISLAND   /   STEP OFF AT THE FIRST STOP";
   return "SOUTH TO THE BLUE GATE   /   BOARD THE PONTOON";
  }
  if(y>33) return "WALK NORTH PAST THE PICNIC TABLES TO BOAT RENTAL";
  return "BOAT RENTAL   /   BLUE KEY INSIDE THE WOOD SHACK";
 }
}
class C2Hint9 {
 static String Get(Actor mo, int age, bool bossDown) {
  if(age<100) return "09   /   REGIONAL OFFICE   /   MONDAY 6 AM";
  if(bossDown) return "ROOF ACCESS OPEN   /   USE THE EXIT BY THE HELIPAD";
  double x=mo.pos.x/128., y=-mo.pos.y/128.;
  if(y<8 && x<10) return mo.FindInventory("BlueCard") ? "TAKE THE GUNS   /   RETURN TO THE LOBBY" : "BLUE BADGE ON THE DESK   /   WEAPONS TO YOUR LEFT";
  if(!mo.FindInventory("BlueCard")) return "NORTH TO SECURITY   /   BLUE BADGE ON THE DESK";
  if(x<23) return "LOBBY   /   BLUE DOOR THEN PRESS FLOOR 12";
  if(!mo.FindInventory("YellowCard")) return "EAST THROUGH CUBICLES   /   YELLOW PASS IN SERVERS";
  if(y<22) return "WEST TO FREIGHT ELEVATOR   /   PRESS FLOOR 30";
  if(!mo.FindInventory("RedCard")) return "BOARDROOM TO THE EAST   /   TAKE THE RED PASS";
  if(y<35) return "RED DOOR SOUTH OF THE BOARDROOM";
  return "DEFEAT REGIONAL   /   FOLLOW HIM TO THE ROOF";
 }
}
class C2Hint10 {
 static String Get(Actor mo, int age, bool bossDown) {
  if(age<100) return "??   /   INSIDE LARRY'S MIND";
  if(bossDown) return "WAKE UP   /   BOOTH RIGHT OF JOE ON THE NORTH WALL";
  if(mo.pos.y> -1024) {
   let joe=JoeDHead(ThinkerIterator.Create("JoeDHead").Next());
   if(joe && joe.MouthOpen()) return String.Format("FIRE NOW   /   ROCKET TO THE MOUTH   %d OF 3",joe.hits);
   return "AIM AT JOE   /   WAIT FOR THE ORANGE GLOW";
  }
  if(!mo.FindInventory("BlueCard")) return "WEST   /   BLUE KEY IN THE ARIZONA MINE";
  if(!mo.FindInventory("YellowCard")) return "EAST   /   YELLOW KEY IN THE UPSIDE DOWN CAFE";
  if(!mo.FindInventory("RedCard")) return "SOUTH   /   RED KEY BEHIND THE MALL FOUNTAIN";
  return "NORTH   /   OPEN ALL THREE DOORS AND TAKE ROCKETS";
 }
}
