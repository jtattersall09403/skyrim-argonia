// ArgoniaPlacesBuild: the place layer plugin (docs/design/place-studio.md, Build). Driven by tools/places/build.py.
//   write <out.esp> <world.esm> <plan.json...>    the plugin from the places' resolved plans (Write.cs)
//   dump <esp> <world.esm> <out.json>             the read-back the checks read (Dump.cs)
//   linksinto <places.esp> <was.json|-> <out.json> <plugin...>   whether later plugins name in it what they were built to (LinksInto.cs)
//   ownfurn <rows.json> <out.json>                our furniture compared with its source field by field (Own.cs)
//   world <world.esm> <request.json> <out.json>   facts of the world ESM the plan needs (Read.cs)
//   source <plugin> <cell> <out.json> | doors <plugin> <worldspace> <out.json> | list <plugin> <kind> <out.json> |
//   links <key...>                                what a source plugin holds (Read.cs)
//   faces <places.esp> <out.esp|-> <world.esm>    the face bake's copy of the plugin: its people's faces only (Faces.cs)
//   facestest                                     the selection leaves creatures out (Faces.cs)
//   racelooks <out.json> <race edid...>         what each race allows a face to be (Looks.cs)
//   bodyfacts <out.json> <plugin...>            weight, height, worn-skin and body-tint facts of a load order (BodyFacts.cs)
//   evenings <Data dir> <out.json> <plugin...>    where a settlement's named adults are in the late evening (Evenings.cs)
//   dialogue <out dir> <plugin path...> | dialtest <dir>   every topic and INFO as JSONL, game text never in the repo (Dialogue.cs)
//   shopday <Data dir> <plugin...>   every vendor faction's day: hours, where it trades, its room, door and packages (ShopDay.cs)
//   study <Data dir> <plugin...> | carriage <Skyrim.esm> | jail <Data dir> <faction...> | crime <Data dir>   override, travel-line and jail evidence (Study.cs)
var need = args.FirstOrDefault() switch { "ownfurn" => 3, "linksinto" => 5, "faces" => 4, "facestest" => 1, "foeread" => 2, "write" or "dump" or "world" or "source" or "doors" or "list" => 4, "study" or "carriage" or "links" or "jail" or "crime" or "flagtest" => 2, "evenings" => 4, "racelooks" => 3, "bodyfacts" => 3, "lightpairs" => 3, "unlockread" => 3, "shopday" => 3, "dialogue" => 3, "dialtest" => 2, "crimetalktest" => 3, "servicetalktest" => 3, "classtest" => 1, _ => 0 };
if (args.Length < need) return Usage();
return (args.FirstOrDefault()) switch
{
    "carriage" => Study.Carriage(args[1]),
    "jail" => Study.Jail(args[1], args[2..]),
    "crime" => args.Length > 3 ? Study.Crime(args[1], args[2], args[3]) : Study.Crime(args[1]),
    "study" => Study.Run(args[1..]),
    "evenings" => Evenings.Run(args[1], args[2], args[3..]),
    "lightpairs" => LightPairs.Run(args[1], args[2..]),
    "source" => Read.Source(args[1], args[2], args[3]),
    "doors" => Read.Doors(args[1], args[2], args[3]),
    "list" => Read.List(args[1], args[2], args[3]),
    "links" => Read.Links(args[1..]),
    "racelooks" => Looks.Run(args[1], args[2..]),
    "bodyfacts" => BodyFacts.Run(args[1], args[2..]),
    "dump" => Dump.Run(args[1], args[2], args[3]),
    "ownfurn" => Own.Check(args[1], args[2]),
    "faces" => Faces.Run(args[1], args[2], args[3]),
    "facestest" => Faces.Test(),
    "write" => Write.Run(args[1], args[2], args[3..]),
    "linksinto" => LinksInto.Run(args[1], args[2], args[3], args[4..]),
    "world" => Read.World(args[1], args[2], args[3]),
    "dialogue" => Dialogue.Run(args[1], args[2..]),
    "dialtest" => Dialogue.Test(args[1]),
    "servicetalktest" => ServiceTalk.Test(args[1], args[2]),
    "classtest" => ServiceTalk.ClassTest(),
    "crimetalktest" => CrimeTalk.Test(args[1], args[2]),
    "linktest" => Write.LinkTest(),
    "flagtest" => Write.FlagTest(args[1]),
    "navtest" => Write.NavTest(),
    "skytest" => Write.SkyTest(),
    "lighttest" => Write.LightTest(),
    "roomwatertest" => Write.RoomWaterTest(),
    "deathtest" => People.DeathTest(),
    "foeread" => Foes.Read(args[1..]),
    "unlockread" => People.UnlockRead(args[1], args[2..]),
    "shopday" => ShopDay.Run(args[1], args[2..]),
    _ => Usage(),
};

static int Usage()
{
    Console.Error.WriteLine("ArgoniaPlacesBuild write <out.esp> <world.esm> <plan.json...> | dump <esp> <world.esm> <out.json> | world <world.esm> <request.json> <out.json> | "
        + "source <plugin> <cell> <out.json> | doors <plugin> <worldspace> <out.json> | list <plugin> <kind> <out.json> | links <key...> | study <Data dir> <plugin...> | carriage <Skyrim.esm> | jail <Data dir> <faction...> | crime <Data dir>");
    return 2;
}
