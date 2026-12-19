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
  if(mo.FindInventory("YellowCard")) return "YELLOW DOOR   /   TOURNAMENT SEATING";
  if(mo.FindInventory("BlueCard")) return "BLUE DOOR   /   ARMORY, DOWN IN THE DUNGEON";
  return "";
 }
}
class C2Hint8 {
 static String Get(Actor mo, int age, bool bossDown) {
  if(age<100) return "08   /   BUSSE WOODS   /   COMPANY PICNIC";
  if(bossDown) return C2Hints.RedKey(mo,bossDown,"RED GATE   /   FOREST ROAD");
  if(mo.FindInventory("YellowCard")) return "YELLOW DOOR   /   DAM GATEHOUSE";
  if(mo.FindInventory("BlueCard")) return "BLUE GATE   /   PONTOON DOCK";
  return "";
 }
}
class C2Hint9 {
 static String Get(Actor mo, int age, bool bossDown) {
  if(age<100) return "09   /   REGIONAL OFFICE   /   MONDAY 6 AM";
  if(bossDown) return "ROOF ACCESS IS OPEN   /   CLOCK OUT";
  return "";
 }
}
class C2Hint10 {
 static String Get(Actor mo, int age, bool bossDown) {
  if(age<100) return "??   /   INSIDE LARRY'S MIND";
  if(bossDown) return "THE BOOTH IS OPEN   /   WAKE UP";
  return "";
 }
}
