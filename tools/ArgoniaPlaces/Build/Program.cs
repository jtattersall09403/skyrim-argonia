// ArgoniaPlacesBuild: the place layer plugin (docs/design/place-studio.md, Build). Driven by tools/places/build.py.
//   write <out.esp> <world.esm> <plan.json...>    the plugin from the places' resolved plans (Write.cs)
//   dump <esp> <world.esm> <out.json>             the read-back the checks read (Dump.cs)
//   ownfurn <rows.json> <out.json>                our furniture compared with its source field by field (Own.cs)
//   world <world.esm> <request.json> <out.json>   facts of the world ESM the plan needs (Read.cs)
//   source <plugin> <cell> <out.json> | doors <plugin> <worldspace> <out.json> | list <plugin> <kind> <out.json> |
//   links <key...>                                what a source plugin holds (Read.cs)
//   barks <manifest.json> [world.esm] | barkstest   KotM's generic barks: the manifest and counts only; the selftest (Barks.cs)
//   voices <out.json> <plugin...>                 voice types defined and spoken by race and sex (Voices.cs)
//   faces <places.esp> <out.esp>                  the face bake's copy of the plugin: its people's faces only (Faces.cs)
//   racelooks <out.json> <race edid...>         what each race allows a face to be (Looks.cs)
//   evenings <Data dir> <out.json> <plugin...>    where a settlement's named adults are in the late evening (Evenings.cs)
//   study <Data dir> <plugin...> | carriage <Skyrim.esm> | jail <Data dir> <faction...> | crime <Data dir>   override, travel-line and jail evidence (Study.cs)
var need = args.FirstOrDefault() switch { "ownfurn" or "faces" => 3, "write" or "dump" or "world" or "source" or "doors" or "list" => 4, "study" or "carriage" or "links" or "jail" or "crime" => 2, "evenings" => 4, "racelooks" => 3, "lightpairs" => 3, "voices" => 3, "voicelines" => 3, "barks" => 2, _ => 0 };
if (args.Length < need) return Usage();
return (args.FirstOrDefault()) switch
{
    "carriage" => Study.Carriage(args[1]),
    "jail" => Study.Jail(args[1], args[2..]),
    "crime" => Study.Crime(args[1]),
    "study" => Study.Run(args[1..]),
    "evenings" => Evenings.Run(args[1], args[2], args[3..]),
    "lightpairs" => LightPairs.Run(args[1], args[2..]),
    "source" => Read.Source(args[1], args[2], args[3]),
    "doors" => Read.Doors(args[1], args[2], args[3]),
    "list" => Read.List(args[1], args[2], args[3]),
    "links" => Read.Links(args[1..]),
    "voices" => Voices.Run(args[1], args[2..]),
    "voicelines" => Voices.Lines(args[1], args[2]),
    "barks" => Barks.Run(args[1], args.Length > 2 ? args[2] : null),
    "barkstest" => Barks.SelfTest(),
    "racelooks" => Looks.Run(args[1], args[2..]),
    "dump" => Dump.Run(args[1], args[2], args[3]),
    "ownfurn" => Own.Check(args[1], args[2]),
    "faces" => Faces.Run(args[1], args[2]),
    "write" => Write.Run(args[1], args[2], args[3..]),
    "world" => Read.World(args[1], args[2], args[3]),
    "linktest" => Write.LinkTest(),
    "navtest" => Write.NavTest(),
    _ => Usage(),
};

static int Usage()
{
    Console.Error.WriteLine("ArgoniaPlacesBuild write <out.esp> <world.esm> <plan.json...> | dump <esp> <world.esm> <out.json> | world <world.esm> <request.json> <out.json> | "
        + "source <plugin> <cell> <out.json> | doors <plugin> <worldspace> <out.json> | list <plugin> <kind> <out.json> | links <key...> | study <Data dir> <plugin...> | carriage <Skyrim.esm> | jail <Data dir> <faction...> | crime <Data dir>");
    return 2;
}
