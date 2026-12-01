// =====================================================================
//  Carnival Cue: Smart Target Pocket Billiards - Web System
//
//  All of the real program lives in Game.cpp, right next to this file
//  in the same sketch folder - open that one to read/edit the code.
//
//  Why this .ino file is almost empty:
//  The Arduino IDE automatically scans every .ino file in a sketch and
//  tries to auto-generate C++ function prototypes for it (it does this
//  using a tool called "ctags"). That scanner does not understand that
//  our web page's JavaScript - and some of our own C++ functions - are
//  just text sitting inside a big quoted string; it mis-reads things
//  like "function show(id){" inside that string as if they were real
//  C++ functions needing a prototype, and that corrupts the compile
//  with errors such as "'function' does not name a type".
//
//  Arduino does NOT run that same scanner on plain .cpp files - it just
//  compiles them normally and links everything into one program. So the
//  fix is simply to keep this .ino file almost empty and put all of the
//  actual code in Game.cpp. setup() and loop() are defined over there;
//  Arduino finds and runs them exactly the same as if they were here.
// =====================================================================
