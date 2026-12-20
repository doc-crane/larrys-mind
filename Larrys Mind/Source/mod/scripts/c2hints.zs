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
 // Tile coordinates match ohare.py. Give the next turn relative to the
 // player's view, so the route also makes sense when backtracking.
 static String Toward(Actor mo, double tx, double ty, String what) {
  Vector2 d=(128*tx-mo.pos.x,-128*ty-mo.pos.y);
  if(d.length()<44) return what;
  double turn=Actor.DeltaAngle(mo.angle,atan2(d.y,d.x));
  String dir=abs(turn)<23 ? "AHEAD" : abs(turn)>144 ? "BEHIND YOU" : turn>0 ? "LEFT" : "RIGHT";
  return String.Format("%s   /   %s",dir,what);
 }
 static String Get(Actor mo, int age, bool bossDown) {
  if(!mo) return "";
  double x=mo.pos.x/128., y=-mo.pos.y/128.;
  bool blue=!!mo.FindInventory("BlueCard"), yellow=!!mo.FindInventory("YellowCard");
  if(x<28 && y>=33) return Toward(mo,x<15 ? 10.5 : 20.5,33,"BAGGAGE CLAIM   /   E AT GLASS DOORS");
  if(x<28 && y>=23) {
   if(y>29.8 && (x<11 || x>13)) return Toward(mo,11.9,30.6,"AISLE BETWEEN FIRST TWO CAROUSELS");
   return Toward(mo,11.7,23,"UP ESCALATOR TO TICKETING");
  }
  if(x<24) {
   if(!blue) {
    if(x>4 && y>=14.6) return Toward(mo,3,15.6,"FAR END OF TICKET COUNTER");
    return Toward(mo,3,14.05,"BLUE PASS ON THE LIT PAD");
   }
   if(x<4 && y<15) return Toward(mo,3,16,"PASS IN HAND   /   ROUND THE COUNTER");
   return Toward(mo,24,17.5,"E AT BLUE SECURITY DOOR");
  }
  if(x<32 && y>=13 && y<23) {
   if(x<26 && (y<16.8 || y>18.2)) return Toward(mo,25,17.5,"CENTER SCREENING LANE");
   return Toward(mo,32,17.5,"E AT GLASS DOOR TO B GATES");
  }
  if(x<38 && y<23) return Toward(mo,38,11.5,"NEON TUNNEL TO C GATES");
  if(x>=38 && x<49 && y<22) {
   if(y<10 || y>13) return "RETURN TO THE CONCOURSE   /   FIND C17";
   return Toward(mo,49,11.5,"THROUGH THE NEON TUNNEL");
  }
  if(x>=49 && y<28) {
   if(y<21) return Toward(mo,50.6,23.5,"FOLLOW THE C17 SIGNS PAST THE SEATS");
   return Toward(mo,49,25,"TURN INTO GATE C17");
  }
  if(x>=43 && y<31) {
   if(!yellow) return Toward(mo,47.1,26.2,"YELLOW PASS   /   WALK UP TO C17 DESK");
   if(y<28) return Toward(mo,46,28,"E AT JET BRIDGE DOOR");
   return Toward(mo,46,31,"DOWNSTAIRS   /   E AT YELLOW DOOR");
  }
  if(y>=31 && x>=36) {
   if(x>38) return Toward(mo,37,31.4,"YELLOW LINE TO BAGGAGE BELT ON NORTH WALL");
   return Toward(mo,37,30.3,"WALK UP THE BAGGAGE BELT");
  }
  if(y>=31) return Toward(mo,33.5,37.6,"E AT EXIT SWITCH BESIDE THE TEMPO");
  if(!bossDown) return "BAGGAGE SORTING   /   TAKE DOWN THE DISTRICT MANAGER";
  if(!mo.FindInventory("RedCard")) return "GRAB THE MANAGER'S RED KEY";
  return Toward(mo,31.5,31,"CROSS THE BELT   /   E AT RED DOOR");
 }
}
class C2Hint6 {
 static String Get(Actor mo, int age, bool bossDown) {
  if(age<100) return "ROSEMONT   /   REGIONAL KICKOFF 2002";
  if(mo.pos.z>1450) return "SUITE 1420   /   USE THE GIANT BONG FOR A SECRET EXIT";
  if(bossDown) return C2Hints.RedKey(mo,bossDown,"RED DOOR   /   KITCHEN   /   VALET GARAGE");
  if(!mo.FindInventory("BlueCard")) return "SKYBRIDGE   /   REGISTRATION OFFICE";
  if(!mo.FindInventory("YellowCard")) return "EXPO HALL A   /   LOADING DOCK   /   SECURITY";
  return "YELLOW DOOR   /   GRAND BALLROOM   /   KEYNOTE";
 }
}
class C2Hint7 {
 static String Get(Actor mo, int age, bool bossDown) {
  if(age<100) return "MEDIEVAL TIMES   /   SCHAUMBURG";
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
  if(age<100) return "BUSSE WOODS   /   COMPANY PICNIC";
  if(x>=33 && x<39 && y>=38.6 && y<=39.8)
   return "SECRET GROVE   /   USE THE GREEN GATE TO THE EAST";
  if(x>=39 && x<40 && y>38.2 && y<=39.8)
   return "NORTH TO THE TRAIL   /   THEN WEST TO THE PICNIC";
  if(bossDown) return C2Hints.RedKey(mo,bossDown,"FOREST ROAD   /   WEST THROUGH THE RED GATE");
  let boat=BussePontoon(ThinkerIterator.Create("BussePontoon").Next());
  if(boat && boat.OnDeck(mo)) {
   if(boat.waitTics && boat.spot==6) return "DAM   /   STEP EAST ONTO THE CONCRETE LANDING";
   if(boat.waitTics && boat.spot==3 && !mo.FindInventory("YellowCard"))
    return "ISLAND   /   STEP EAST FOR THE YELLOW BADGE";
   return "ABOARD   /   STAND STILL WHILE THE PONTOON MOVES";
  }
  if(boat && boat.InReach(mo)) return "PRESS E TO BOARD THE PONTOON";
  if(mo.pos.z<= -28 && x>=22 && x<44) return "SWIM TO THE PONTOON AND PRESS E OR USE THE WEST RAMP";
  if(mo.FindInventory("YellowCard")) {
   if(x<43) return "RIDE THE PONTOON EAST TO THE DAM";
   if(level.PointInSector((6528,-1408)).ceilingplane.zatpoint((6528,-1408))>50)
    return y>11 ? "NORTH UP THE SPILLWAY TO THE VIP TENT" : "VIP TENT   /   DEFEAT THE DISTRICT MANAGER";
   if(x>=46) return "USE THE SWITCH ON THE SOUTH SIDE OF THE WINCH";
   return "EAST   /   YELLOW DOOR TO THE DAM GATEHOUSE";
  }
  // Swimmers can reach the pontoon without opening the dock gate.
  if(x>=29 && x<39 && y>=16 && y<=24) return "ISLAND   /   YELLOW BADGE AT THE WRECKED BOAT";
  if(mo.FindInventory("BlueCard")) {
   if(x>=24) return "RIDE TO THE ISLAND   /   STEP OFF AT THE FIRST STOP";
   return "SOUTH TO THE BLUE GATE   /   BOARD THE PONTOON";
  }
  if(y>33) return "WALK NORTH PAST THE PICNIC TABLES TO BOAT RENTAL";
  return "BOAT RENTAL   /   BLUE KEY INSIDE THE WOOD SHACK";
 }
}
class C2Hint9 {
 static String Get(Actor mo, int age, bool bossDown) {
  if(age<100) return "REGIONAL OFFICE   /   MONDAY 6 AM";
  if(mo.pos.z>=132 && mo.pos.x>=5472 && mo.pos.x<=5664 && mo.pos.y>=-1383 && mo.pos.y<=-1317)
   return "SECRET   /   WALK WEST BACK OVER THE LIFT TO THE AISLE";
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
  if(age<100) return "INSIDE LARRY'S MIND";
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
