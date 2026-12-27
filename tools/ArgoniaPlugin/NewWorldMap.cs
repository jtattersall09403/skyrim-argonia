// The new world's native map (nw-02 step 11): the WRLD's map fields and one map marker per settlement, applied to
// ArgoniaNewWorld.esm in place after `newworld write` (rerunnable: our markers are replaced, never added twice, and
// the file comes out the same bytes from the first apply as from any later one).
// Inputs from `python -m tools.newworld.world.mapdata build` (<plugin>/map/map.json, markers.json). The vanilla way:
// a marker is a persistent ref of MapMarker (Skyrim.esm 000010) in the world's persistent cell with XMRK/FNAM/FULL/TNAM;
// flags Visible|CanTravelTo only on the start place (discovered), 0 on the rest (found by walking near them). The
// map itself is the world's terrain LOD seen by the map camera inside the NW/SE pan box (MNAM).
//   nwmap apply <esm> <mapdir> <data>    set MNAM, add the markers, write the ESM back
//   nwmap check <esm> <mapdir> [<markers.esp>]   the WRLD's map fields and every marker against markers.json: its
//                                        place, name, base, type and whether found; with the marker plugin
//                                        (NewWorldMarkers.cs), the world file and it together, a marker held by either
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Strings;
using Noggog;

static class NewWorldMap
{
    const SkyrimRelease Rel = SkyrimRelease.SkyrimSE;
    const string World = "ArgoniaBlackMarsh";
    const uint IdMarkers = 0xFF0000;  // marker k: IdMarkers + k (NewWorld.cs: cells 0x100000.., refs 0x200000..)
    const uint IdCoc = 0xFE0000;  // teleport marker k: IdCoc + k
    const uint IdProbeFirst = 0x000803, IdProbeLast = 0x00082F;  // the small world's LOD probes (idspace.py `lod-probe`)
    static readonly FormKey MapMarkerBase = FormKey.Factory("000010:Skyrim.esm");
    static readonly FormKey CocMarkerBase = FormKey.Factory("000032:Skyrim.esm");  // COCMarkerHeading

    public static int Run(string[] a) => a[0] switch
    {
        "apply" => Apply(a[1], a[2], a[3]),
        "check" => Check(a[1], a[2], a.Length > 3 ? a[3] : null),
        "selftest" => SelfTest(a[1]),
        _ => throw new ArgumentException("nwmap apply <esm> <mapdir> <data> | check <esm> <mapdir> | selftest <scratch dir>"),
    };

    // `nwmap selftest <scratch dir>`: apply is the same from its first run (no game data). A small world file with
    // statics of its own and three of a master's planned as trees is applied three times: each apply writes the same
    // bytes, and the STAT group holds ours as written, then the overrides, highest form id first.
    static int SelfTest(string dir)
    {
        var data = Path.Combine(dir, "Data"); var map = Path.Combine(dir, "map");
        Directory.CreateDirectory(data); Directory.CreateDirectory(map);
        var mk = new ModKey("Skyrim", ModType.Master);
        var master = new SkyrimMod(mk, Rel);
        uint[] ids = [0x900, 0x905, 0x902, 0x9A0];  // the plan's order, which is not the file's
        foreach (var id in ids) master.Statics.Add(new Static(new FormKey(mk, id), Rel) { EditorID = $"MasterTree{id:X}" });
        master.BeginWrite.ToPath(Path.Combine(data, mk.FileName)).WithNoLoadOrder().Write();
        var ours = new SkyrimMod(new ModKey("NwMapSelfTest", ModType.Master), Rel);
        string[] own = ["OurRock", "OurTree", "OurReed"];
        foreach (var e in own) ours.Statics.AddNew(e);
        var ws = ours.Worldspaces.AddNew(World);
        ws.TopCell = new Cell(ours.GetNextFormKey(), Rel) { Grid = new CellGrid() };
        ws.TopCell.Persistent.Add(new PlacedObject(ours.GetNextFormKey(), Rel) { Base = new FormLinkNullable<IPlaceableObjectGetter>(new FormKey(mk, ids[0])) });
        // a region's location on two exterior cells; the place's location takes the one its locations.json row names
        var regionLoc = new Location(ours.GetNextFormKey(), Rel) { EditorID = "ANW_Loc_marsh", Name = "The Marsh" };
        ours.Locations.Add(regionLoc);
        var sub = new WorldspaceSubBlock { BlockNumberX = 0, BlockNumberY = 0 };
        foreach (var x in new[] { 0, 1 })
            sub.Items.Add(new Cell(ours.GetNextFormKey(), Rel) { Grid = new CellGrid { Point = new P2Int(x, 0) }, Location = new FormLinkNullable<ILocationGetter>(regionLoc.FormKey) });
        ws.SubCells.Add(new WorldspaceBlock { BlockNumberX = 0, BlockNumberY = 0, Items = { sub } });
        File.WriteAllText(Path.Combine(map, "locations.json"), """{"locations": [{"place": "a-place", "name": "A Place", "region": "marsh", "fid": "091234", "keywords": ["LocTypeTown", "LocTypeHabitation"], "marker": "ANW_MapMarker_a_place", "cells": [[0, 0]]}]}""");
        var esm = Path.Combine(dir, ours.ModKey.FileName);
        ours.BeginWrite.ToPath(esm).WithLoadOrder([mk, ours.ModKey]).WithDataFolder(data).Write();
        File.WriteAllText(Path.Combine(map, "map.json"), """{"usable": [0, 0], "nw": [-1, 1], "se": [1, -1], "bounds": [-1, -1, 1, 1]}""");
        File.WriteAllText(Path.Combine(map, "markers.json"), """{"markers": [{"place": "a-place", "discovered": true, "x": 1, "y": 2, "z": 3, "name": "A Place", "type": "City"}]}""");
        var bases = ids.Select(id => $$"""{"mech": "tree", "sig": "STAT", "edid": "MasterTree{{id:X}}", "key": "{{id:X6}}:{{mk.FileName}}", "model": "t\\m{{id:X}}.nif"}""")
            .Append("""{"mech": "tree", "sig": "STAT", "edid": "OurTree", "key": null, "model": "t\\ours.nif"}""");
        File.WriteAllText(Path.Combine(map, "lodplan.json"), $$"""{"bases": [{{string.Join(", ", bases)}}]}""");
        var fails = new List<string>();
        var runs = new List<byte[]>();
        var quiet = new StringWriter(); var shown = Console.Out;
        for (var i = 0; i < 3; i++)
        {
            Console.SetOut(quiet);
            try { Apply(esm, map, data); } finally { Console.SetOut(shown); }
            runs.Add(File.ReadAllBytes(esm));
            if (i > 0 && !runs[i].AsSpan().SequenceEqual(runs[0])) fails.Add($"apply {i + 1} wrote other bytes than the first apply");
        }
        using (var back = SkyrimMod.CreateFromBinaryOverlay(esm, Rel))
        {
            var got = back.Statics.Select(s => s.FormKey.ModKey == mk ? $"{s.FormKey.ID:X}" : s.EditorID!).ToList();
            var want = own.Concat(ids.OrderByDescending(i => i).Select(i => $"{i:X}")).ToList();
            if (!got.SequenceEqual(want)) fails.Add($"STAT group order {string.Join(" ", got)}, wanted {string.Join(" ", want)}");
            if (back.Statics.Count(s => s.MajorFlags.HasFlag(Static.MajorFlag.HasTreeLOD)) != ids.Length + 1) fails.Add("Has Tree LOD is not on the four overrides and our tree alone");
            // the place's location: named, its parent the region's, its kind's keywords, on its cell alone, tied to its marker
            var pl = back.Locations.FirstOrDefault(l => l.EditorID == "ANW_Loc_Place_a_place");
            var bws = back.Worldspaces.Single();
            var marker = bws.TopCell!.Persistent.OfType<IPlacedObjectGetter>().Single(r => r.EditorID == "ANW_MapMarker_a_place");
            var cellLoc = bws.SubCells.SelectMany(b => b.Items).SelectMany(s => s.Items).ToDictionary(c => c.Grid!.Point.X, c => c.Location.FormKey);
            if (pl is null) fails.Add("no place location ANW_Loc_Place_a_place");
            else
            {
                if (pl.FormKey.ID != 0x091234 || pl.Name?.String != "A Place" || pl.ParentLocation.FormKey != regionLoc.FormKey)
                    fails.Add($"place location {pl.FormKey} '{pl.Name?.String}' parent {pl.ParentLocation.FormKey}, wanted 091234 'A Place' parent the region's");
                if (!(pl.Keywords ?? []).Select(k => k.FormKey).SequenceEqual([LocKeyword["LocTypeTown"], LocKeyword["LocTypeHabitation"]])) fails.Add("place location keywords are not LocTypeTown, LocTypeHabitation");
                if (cellLoc[0] != pl.FormKey || cellLoc[1] != regionLoc.FormKey) fails.Add("cell 0,0 does not carry the place's location, or cell 1,0 lost the region's");
                if (pl.WorldLocationMarkerRef.FormKey != marker.FormKey || pl.LocationRefTypeReferencesStatic?.SingleOrDefault() is not { } row
                    || row.Ref.FormKey != marker.FormKey || row.LocationRefType.FormKey != MapMarkerRefType || row.Location.FormKey != bws.FormKey)
                    fails.Add("the place location does not name its map marker (MNAM and a MapMarkerRefType row)");
                if (!(marker.LocationRefTypes ?? []).Select(k => k.FormKey).SequenceEqual([MapMarkerRefType])) fails.Add("the map marker does not carry MapMarkerRefType");
            }
            if (back.Locations.Count != 2) fails.Add($"{back.Locations.Count} locations after three applies, wanted 2");
        }
        foreach (var f in fails) Console.WriteLine("  FAIL " + f);
        Console.WriteLine(fails.Count == 0 ? "nwmap selftest: PASS" : $"nwmap selftest: {fails.Count} FAIL");
        return fails.Count == 0 ? 0 : 1;
    }

    static JsonElement Json(string p) => JsonDocument.Parse(File.ReadAllText(p)).RootElement;
    static P2Int16 P(JsonElement e) => new((short)e[0].GetInt32(), (short)e[1].GetInt32());

    static int Apply(string esm, string mapDir, string data)
    {
        var mod = SkyrimMod.CreateFromBinary(esm, Rel);
        ApplyTo(mod, mapDir, data);
        WriteBack(mod, esm, data);
        return 0;
    }

    // the map step on a mod in memory (the world writer folds it into its one write: NewWorld.Write --map)
    internal static void ApplyTo(SkyrimMod mod, string mapDir, string data)
    {
        var mp = Json(Path.Combine(mapDir, "map.json"));
        var mk = Json(Path.Combine(mapDir, "markers.json")).GetProperty("markers");
        var ws = mod.Worldspaces.Single(w => w.EditorID == World);
        // a file the worldspaces step has split (NewWorldWorldspaces.cs) holds its markers and teleport cells in their
        // own worldspaces already, moved there with their cells: only the LOD plan is applied again (lod.sh map, after
        // the far-off models change it)
        if (mod.Worldspaces.Count > 1)
        {
            var (f1, b1, r1) = LodPlan(mod, mapDir, data);
            Console.WriteLine($"nwmap apply: the file is split into {mod.Worldspaces.Count} worldspaces: the LOD plan alone: Has Tree LOD set on {f1} statics, {b1} billboards forced, {r1} object LOD rules");
            return;
        }
        ws.MapData ??= new WorldspaceMap();
        ws.MapData.UsableDimensions = new P2Int(mp.GetProperty("usable")[0].GetInt32(), mp.GetProperty("usable")[1].GetInt32());
        ws.MapData.NorthwestCellCoords = P(mp.GetProperty("nw"));
        ws.MapData.SoutheastCellCoords = P(mp.GetProperty("se"));
        if (mp.TryGetProperty("camera", out var cam))
        {
            ws.MapData.CameraMinHeight = (float)cam.GetProperty("min_height").GetDouble();
            ws.MapData.CameraMaxHeight = (float)cam.GetProperty("max_height").GetDouble();
            ws.MapData.CameraInitialPitch = (float)cam.GetProperty("pitch").GetDouble();
        }
        var bd = mp.GetProperty("bounds");  // NAM0/NAM9: DynDOLOD's Worldspace-Bounds check reads them
        ws.ObjectBoundsMin = new P2Float(bd[0].GetInt32(), bd[1].GetInt32());
        ws.ObjectBoundsMax = new P2Float(bd[2].GetInt32(), bd[3].GetInt32());
        ws.WorldMapOffsetScale = 1f;  // ONAM as Tamriel's (Skyrim.esm: scale 1, offset 0,0,0); 0 is no map
        ws.WorldMapCellOffset = new P3Float(0, 0, 0);
        var top = ws.TopCell ?? throw new InvalidDataException("WRLD has no persistent cell");
        top.Persistent.RemoveAll(r => r.FormKey.ModKey == mod.ModKey && r.FormKey.ID >= IdMarkers);
        uint k = 0;
        foreach (var m in mk.EnumerateArray())
        {
            var disc = m.GetProperty("discovered").GetBoolean();
            top.Persistent.Add(new PlacedObject(new FormKey(mod.ModKey, IdMarkers + k++), Rel)
            {
                MajorRecordFlagsRaw = NewWorldMarkers.Persistent,
                EditorID = "ANW_MapMarker_" + m.GetProperty("place").GetString()!.Replace("-", "_"),
                Base = new FormLinkNullable<IPlaceableObjectGetter>(MapMarkerBase),
                // a built place's marker stands at its way in, facing into it: fast travel lands on the marker
                Placement = new Placement { Position = new P3Float((float)m.GetProperty("x").GetDouble(), (float)m.GetProperty("y").GetDouble(), (float)m.GetProperty("z").GetDouble()),
                                            Rotation = new P3Float(0, 0, m.TryGetProperty("rot_z", out var rz) ? (float)rz.GetDouble() : 0f) },
                MapMarker = new MapMarker
                {
                    Flags = disc ? MapMarker.Flag.Visible | MapMarker.Flag.CanTravelTo : 0,
                    Name = new TranslatedString(Language.English, m.GetProperty("name").GetString()),
                    Type = Enum.Parse<MapMarker.MarkerType>(m.GetProperty("type").GetString()!),
                },
            });
        }
        var nLoc = PlaceLocations(mod, ws, mapDir);
        Console.WriteLine($"  {nLoc} place locations on their cells, each tied to its map marker");
        var nCoc = Teleports(mod, ws, mapDir);
        var (nFlag, nBill, nRule) = LodPlan(mod, mapDir, data);
        Console.WriteLine($"nwmap apply: {k} map markers, MNAM NW{ws.MapData.NorthwestCellCoords} SE{ws.MapData.SoutheastCellCoords} usable {ws.MapData.UsableDimensions} cam {ws.MapData.CameraMinHeight}/{ws.MapData.CameraMaxHeight}/{ws.MapData.CameraInitialPitch}");
        Console.WriteLine($"  {nCoc} named teleport cells with a COCMarkerHeading; LOD plan: Has Tree LOD set on {nFlag} statics, {nBill} billboards forced, {nRule} object LOD rules");
    }

    // A place's location (docs/design/blocks.md, "A place's location"), as Skyrim.esm gives its own (RiverwoodLocation,
    // measured by `locationstudy`): one LCTN named as the place's record names it, its parent the region's location
    // (RiverwoodLocation -> WhiterunHoldLocation), the keywords its kind calls for, set (XLCN) on each exterior cell the
    // place covers; its map marker carries the location ref type MapMarkerRefType and the location lists it in its
    // static references (LCSR: MapMarkerRefType, the marker, the worldspace, the marker's cell) and as its world
    // location marker (MNAM, as BleakFallsBarrowLocation names its map marker). A room takes the location of the cell its
    // outside door stands in (ArgoniaPlaces Write.RoomLocations), so a place's rooms name it too. Inputs: locations.json
    // (mapdata.py place_locations). Rerunnable: our place locations are replaced, their cells first given back to the
    // region's location.
    static readonly FormKey MapMarkerRefType = FormKey.Factory("10F63C:Skyrim.esm");
    public static readonly Dictionary<string, FormKey> LocKeyword = new()
    {
        ["LocTypeCity"] = FormKey.Factory("013168:Skyrim.esm"), ["LocTypeTown"] = FormKey.Factory("013166:Skyrim.esm"),
        ["LocTypeSettlement"] = FormKey.Factory("013167:Skyrim.esm"), ["LocTypeHabitation"] = FormKey.Factory("039793:Skyrim.esm"),
        ["LocTypeFarm"] = FormKey.Factory("018EF0:Skyrim.esm"), ["LocTypeLumberMill"] = FormKey.Factory("018EF2:Skyrim.esm"),
        ["LocTypeMine"] = FormKey.Factory("018EF1:Skyrim.esm"), ["LocTypeDungeon"] = FormKey.Factory("0130DB:Skyrim.esm"),
        ["LocTypeClearable"] = FormKey.Factory("0F5E80:Skyrim.esm"), ["LocSetCave"] = FormKey.Factory("0130EF:Skyrim.esm"),
        ["LocTypeShipwreck"] = FormKey.Factory("01929F:Skyrim.esm"), ["LocTypeBanditCamp"] = FormKey.Factory("0130DF:Skyrim.esm"),
        ["LocTypeMilitaryFort"] = FormKey.Factory("0130E7:Skyrim.esm"), ["LocSetMilitaryFort"] = FormKey.Factory("0130F1:Skyrim.esm"),
        ["LocTypeJail"] = FormKey.Factory("01CD59:Skyrim.esm"),
    };
    const uint IdLocFirst = 0x091000, IdLocLast = 0x091FFF;   // idspace.py `place-locations`

    static int PlaceLocations(SkyrimMod mod, Worldspace ws, string mapDir)
    {
        bool Ours(FormKey k) => k.ModKey == mod.ModKey && k.ID >= IdLocFirst && k.ID <= IdLocLast;
        var parentOf = mod.Locations.Where(l => Ours(l.FormKey)).ToDictionary(l => l.FormKey, l => l.ParentLocation.FormKey);
        foreach (var c in Cells(ws))
            if (!c.Location.IsNull && parentOf.TryGetValue(c.Location.FormKey, out var back)) c.Location.SetTo(back);
        foreach (var k in parentOf.Keys) mod.Locations.Remove(k);
        var p = Path.Combine(mapDir, "locations.json");
        if (!File.Exists(p)) return 0;
        var regionLoc = mod.Locations.Where(l => l.EditorID?.StartsWith("ANW_Loc_") == true).ToDictionary(l => l.EditorID!, l => l.FormKey);
        var byGrid = Cells(ws).ToDictionary(c => (c.Grid!.Point.X, c.Grid.Point.Y));
        var markers = (ws.TopCell?.Persistent ?? []).OfType<PlacedObject>().Where(r => r.EditorID != null).ToDictionary(r => r.EditorID!);
        var n = 0;
        foreach (var l in Json(p).GetProperty("locations").EnumerateArray())
        {
            var pid = l.GetProperty("place").GetString()!;
            var region = "ANW_Loc_" + l.GetProperty("region").GetString()!.Replace("-", "_");
            if (!regionLoc.TryGetValue(region, out var parent)) throw new InvalidDataException($"{pid}: its region's location {region} is not in the file");
            var id = Convert.ToUInt32(l.GetProperty("fid").GetString(), 16);
            if (id < IdLocFirst || id > IdLocLast) throw new InvalidDataException($"{pid}: location form id {id:X6} outside {IdLocFirst:X6}..{IdLocLast:X6}");
            var loc = new Location(new FormKey(mod.ModKey, id), Rel)
            {
                EditorID = "ANW_Loc_Place_" + pid.Replace("-", "_"),
                Name = new TranslatedString(Language.English, l.GetProperty("name").GetString()),
                ParentLocation = new FormLinkNullable<ILocationGetter>(parent),
                Keywords = l.GetProperty("keywords").EnumerateArray().Select(k => (IFormLinkGetter<IKeywordGetter>)new FormLink<IKeywordGetter>(
                    LocKeyword.TryGetValue(k.GetString()!, out var kf) ? kf : throw new InvalidDataException($"{pid}: keyword {k} is not known"))).ToExtendedList(),
            };
            if (l.TryGetProperty("marker", out var me) && me.GetString() is { } medid)
            {
                var m = markers.TryGetValue(medid, out var mr) ? mr : throw new InvalidDataException($"{pid}: its map marker {medid} is not in the file");
                m.LocationRefTypes = new ExtendedList<IFormLinkGetter<ILocationReferenceTypeGetter>> { new FormLink<ILocationReferenceTypeGetter>(MapMarkerRefType) };
                loc.LocationRefTypeReferencesStatic = new ExtendedList<LocationRefTypeReference>
                {
                    new() { LocationRefType = new FormLink<ILocationReferenceTypeGetter>(MapMarkerRefType), Ref = new FormLink<IPlacedGetter>(m.FormKey),
                            Location = new FormLink<IComplexLocationGetter>(ws.FormKey),
                            Grid = new P2Int16((short)Math.Floor(m.Placement!.Position.X / CELL), (short)Math.Floor(m.Placement.Position.Y / CELL)) },
                };
                loc.WorldLocationMarkerRef = new FormLinkNullable<IPlacedSimpleGetter>(m.FormKey);
                loc.WorldLocationRadius = 0;
            }
            mod.Locations.Add(loc);
            foreach (var c in l.GetProperty("cells").EnumerateArray())
                if (byGrid.TryGetValue((c[0].GetInt32(), c[1].GetInt32()), out var cell)) cell.Location.SetTo(loc.FormKey);
            n++;
        }
        return n;
    }

    static void WriteBack(SkyrimMod mod, string esm, string data)
    {
        var lo = mod.ModHeader.MasterReferences.Select(r => r.Master).Append(mod.ModKey).ToList();
        var dir = Path.GetDirectoryName(Path.GetFullPath(esm))!;
        var tmpDir = Path.Combine(dir, ".writing-map"); Directory.CreateDirectory(tmpDir);
        var tmp = Path.Combine(tmpDir, Path.GetFileName(esm));
        mod.BeginWrite.ToPath(tmp).WithLoadOrder(lo).WithDataFolder(data).SingleThread().Write();
        File.Move(tmp, esm, true);
        Directory.Delete(tmpDir);
    }

    internal const int CELL = 4096;

    // Each worldspace's offset from the mainland's numbering (the plan worldspaces.json beside a split file): the
    // check reads every marker and teleport cell in the mainland's frame, where markers.json and teleports.json are
    internal static Dictionary<string, (int, int)> Offsets(string esm)
    {
        var res = new Dictionary<string, (int, int)> { [World] = (0, 0) };
        var plan = Path.Combine(Path.GetDirectoryName(Path.GetFullPath(esm))!, "worldspaces.json");
        if (File.Exists(plan))
            foreach (var s in Json(plan).GetProperty("isles").EnumerateArray())
                res[s.GetProperty("edid").GetString()!] = (s.GetProperty("offset")[0].GetInt32(), s.GetProperty("offset")[1].GetInt32());
        return res;
    }

    static IEnumerable<Cell> Cells(IWorldspaceGetter ws) =>
        ws.SubCells.SelectMany(b => b.Items).SelectMany(sb => sb.Items).Cast<Cell>();

    static JsonElement? JsonIf(string p) => File.Exists(p) ? Json(p) : null;

    // The teleports (tools/newworld/teleports.py -> teleports.json): each named cell gets its editor id, as Skyrim names
    // its own exterior cells for `coc` (Riverwood), and one COCMarkerHeading (Skyrim.esm 000032) where the player lands,
    // the first teleport naming the cell. Ours are replaced on a rerun: our markers in IdCoc.., our ANW cell names.
    static int Teleports(SkyrimMod mod, Worldspace ws, string mapDir)
    {
        var doc = JsonIf(Path.Combine(mapDir, "teleports.json"));
        if (doc is not { } d) { Console.WriteLine("  no teleports.json: no teleport cells"); return 0; }
        var byGrid = Cells(ws).ToDictionary(c => (c.Grid!.Point.X, c.Grid.Point.Y));
        foreach (var c in byGrid.Values)
        {
            c.Temporary.RemoveAll(r => r.FormKey.ModKey == mod.ModKey && r.FormKey.ID >= IdCoc && r.FormKey.ID < IdMarkers);
            if (c.EditorID is { } e && e.StartsWith("ANW")) c.EditorID = null;
        }
        var clash = mod.EnumerateMajorRecords().FirstOrDefault(r => r.FormKey.ModKey == mod.ModKey && r.FormKey.ID >= IdCoc && r.FormKey.ID < IdMarkers);
        if (clash != null) throw new InvalidDataException($"form id {clash.FormKey} is in the teleport markers' range");
        uint k = 0;
        var done = new HashSet<string>();
        foreach (var t in d.GetProperty("teleports").EnumerateArray())
        {
            var name = t.GetProperty("coc").GetString()!;
            if (!done.Add(name) || name == "ArgoniaNWStart") continue;  // the start cell keeps NewWorld.cs's marker
            var g = t.GetProperty("cell");
            var cell = byGrid[(g[0].GetInt32(), g[1].GetInt32())];
            cell.EditorID = name;
            cell.Temporary.Add(new PlacedObject(new FormKey(mod.ModKey, IdCoc + k++), Rel)
            {
                EditorID = name + "Marker",
                Base = new FormLinkNullable<IPlaceableObjectGetter>(CocMarkerBase),
                Placement = new Placement
                {
                    Position = new P3Float((float)t.GetProperty("x").GetDouble(), (float)t.GetProperty("y").GetDouble(), (float)t.GetProperty("z").GetDouble()),
                    Rotation = new P3Float(0, 0, (float)t.GetProperty("rot_z").GetDouble()),
                },
            });
        }
        return (int)k;
    }

    // The LOD plan (tools/newworld/world/lodplan.py -> lodplan.json): "Has Tree LOD" on our STAT trees (DynDOLOD draws
    // a STAT in tree LOD only with it), and the files DynDOLOD reads from Data\DynDOLOD\ (dyndolod.info Mod-Authors,
    // TexGen-Configuration; lod.ps1 lays them), with this ESM's form ids:
    //   DynDOLOD_SSE_TexGen_Billboards_<plugin>.txt  "<plugin>;<form id>;<editor id>,True" per base whose billboard
    //       TexGen must make (its own filter wants "tree" in the model path), as its TexGen_SSE_Tree_Billboards.txt
    //   DynDOLOD_SSE_argonianewworldesm.ini  a plugin's rule file ([Skyrim LODGen], LODGen1..n), whose rules DynDOLOD
    //       lists ahead of the preset's catch-all: one mesh-mask rule per large static model without LOD models, its
    //       full model at LOD4 (and LOD8), "\<model>,Full,Full|None,None,None,FarLOD,Unchanged,0" (a plugin;form id
    //       mask is a reference's, never a base's); and one per heavy model with a derived LOD model
    //       (lodmodels.py), that model at LOD4: "<model>,Level0,None,None,None,FarLOD,Unchanged,0"
    // A row's rule mask: a landmark's own reference ("<plugin>;<form id>", the plan's "mask"), else its model.
    static string RuleMask(JsonElement b) => b.TryGetProperty("mask", out var m) && m.ValueKind == JsonValueKind.String
        ? m.GetString()! : b.GetProperty("model").GetString()!.Replace('/', '\\').ToLowerInvariant();
    // Its LOD4, LOD8 and LOD16 models: the full model ("Full") or its derived LOD model ("Level0" at LOD4, "Level1" at LOD8,
    // "Level2" at LOD16: "Level0" at LOD8 or LOD16 draws nothing), at LOD4, and at LOD8 and LOD16 as the plan's lod8 and lod16 say (a landmark: all three, as Skyrim's own landmarks' LOD models are).
    static string RuleLevels(JsonElement b)
    {
        bool made = b.GetProperty("mech").GetString() == "lodmodel";
        string M(int level) => made ? $"Level{level}" : "Full";
        bool On(string k) => b.TryGetProperty(k, out var v) && v.ValueKind == JsonValueKind.True;
        bool lod4 = !(b.TryGetProperty("lod4", out var l4) && l4.ValueKind == JsonValueKind.False);  // a place's building under the large-static floor: LOD16 alone
        return $"{(lod4 ? M(0) : "None")},{(On("lod8") ? M(1) : "None")},{(On("lod16") ? M(2) : "None")}";
    }
    // A planned tree's rule (DynDOLOD's own tree rules are Billboard at LOD4, LOD8 and LOD16: dyndolod.info
    // Ultra-Tree-LOD): its model's billboard at all three levels when leafy, none at LOD16 (the level the world map
    // draws) when bare, "<model>,Billboard1,Billboard1,Billboard1|None,None,FarLOD,Unchanged,0". Bare rules are written
    // ahead of the leafy ones and both ahead of the generic object rules (the first matching rule wins).
    static bool BareTree(JsonElement b) => b.TryGetProperty("lod16", out var v) && v.ValueKind == JsonValueKind.String && v.GetString() == "None";
    static string TreeLevels(JsonElement b) => BareTree(b) ? "Billboard1,Billboard1,None" : "Billboard1,Billboard1,Billboard1";
    static string ModelMask(JsonElement b) => b.GetProperty("model").GetString()!.Replace('/', '\\').ToLowerInvariant();
    // A landmark whose reference rule draws it (an object or a LOD model) and whose base has no LOD models of its own
    // (DynDOLOD's catch-all draws one that has): its model needs a model rule too
    static bool Carried(JsonElement b) => b.TryGetProperty("mask", out var m) && m.ValueKind == JsonValueKind.String
        && b.GetProperty("mech").GetString() is "object" or "lodmodel"
        && !(b.TryGetProperty("distant_lod", out var dl) && dl.ValueKind == JsonValueKind.True);
    // A model that is a tree's of the forest and a place's static's too (lodplan.py shared_tree_models): its trees take the
    // one rule for every tree, written above the model's rule, which then draws the statics alone
    const string AllTrees = "tree";
    static HashSet<string> Shared(IEnumerable<JsonElement> bases) => bases.Where(b => b.GetProperty("mech").GetString() == "object"
        && b.TryGetProperty("tree_shared", out var ts) && ts.ValueKind == JsonValueKind.True).Select(ModelMask).ToHashSet();
    // The model rule a landmark's model gets: its full model, or its derived LOD model, at LOD4 alone
    static string CarrierLevels(JsonElement b) => $"{(b.GetProperty("mech").GetString() == "lodmodel" ? "Level0" : "Full")},None,None";
    static string Squash(string file) => new string(file.ToLowerInvariant().Where(char.IsLetterOrDigit).ToArray());

    // The small world's LOD probes (lodplan.py probe_row, more_probes): each a base of its own (a static, by the plan's form
    // id) or a master's, with references at the plan's form ids, flagged as the plan says (a landmark: Visible When
    // Distant), ahead of their cell's other references and behind the file's other statics, so an apply writes the same
    // bytes whatever the last one left. Made again on every apply; a province's plan holds none, and then nothing of its file is touched.
    static bool IsProbe(SkyrimMod mod, FormKey k) => k.ModKey == mod.ModKey && k.ID is >= IdProbeFirst and <= IdProbeLast;
    static void Probe(SkyrimMod mod, JsonElement d)
    {
        bool Ours(FormKey k) => IsProbe(mod, k);
        foreach (var k in mod.Statics.Where(s => Ours(s.FormKey)).Select(s => s.FormKey).ToList()) mod.Statics.Remove(k);
        foreach (var w in mod.Worldspaces)
            foreach (var c in Cells(w).Append(w.TopCell).OfType<Cell>())
                c.Temporary.RemoveAll(r => Ours(r.FormKey));
        foreach (var b in d.GetProperty("bases").EnumerateArray().Where(x => x.TryGetProperty("probe", out _)))
        {
            var p = b.GetProperty("probe");
            FormKey bk;
            if (p.GetProperty("base").ValueKind == JsonValueKind.Number)
            {
                var st = new Static(bk = new FormKey(mod.ModKey, p.GetProperty("base").GetUInt32()), Rel)
                {
                    EditorID = b.GetProperty("edid").GetString(),
                    Model = new Model { File = b.GetProperty("model").GetString()! },
                };
                var o = p.GetProperty("obnd");
                st.ObjectBounds = new ObjectBounds { First = new P3Int16(o[0].GetInt16(), o[1].GetInt16(), o[2].GetInt16()),
                                                     Second = new P3Int16(o[3].GetInt16(), o[4].GetInt16(), o[5].GetInt16()) };
                mod.Statics.Set(st);
            }
            else bk = FormKey.Factory(b.GetProperty("key").GetString()!);
            foreach (var r in p.GetProperty("refs").EnumerateArray())
            {
                var pos = r.GetProperty("pos");
                var (x, y) = ((float)pos[0].GetDouble(), (float)pos[1].GetDouble());
                var g = ((int)Math.Floor(x / 4096), (int)Math.Floor(y / 4096));
                var cell = mod.Worldspaces.SelectMany(Cells).FirstOrDefault(c => c.Grid != null && (c.Grid.Point.X, c.Grid.Point.Y) == g)
                           ?? throw new InvalidDataException($"lodplan: the probe's cell {g} is in no worldspace");
                cell.Temporary.Insert(0, new PlacedObject(new FormKey(mod.ModKey, r.GetProperty("fid").GetUInt32()), Rel)
                {
                    MajorRecordFlagsRaw = p.GetProperty("flags").GetInt32(),
                    Base = new FormLinkNullable<IPlaceableObjectGetter>(bk),
                    Scale = r.GetProperty("scale").GetSingle(),
                    Placement = new Placement { Position = new P3Float(x, y, (float)pos[2].GetDouble()), Rotation = new P3Float(0, 0, 0) },
                });
            }
        }
    }

    static (int, int, int) LodPlan(SkyrimMod mod, string mapDir, string data)
    {
        var doc = JsonIf(Path.Combine(mapDir, "lodplan.json"));
        if (doc is not { } d) { Console.WriteLine("  no lodplan.json: no LOD plan"); return (0, 0, 0); }
        Probe(mod, d);
        var ours = mod.EnumerateMajorRecords().Where(r => r.EditorID != null && (r is IStatic || r is ITree))
            .GroupBy(r => r.EditorID!).ToDictionary(g => g.Key, g => g.First());
        foreach (var s in mod.Statics) s.MajorFlags &= ~Static.MajorFlag.HasTreeLOD;
        // our overrides of masters' statics exist only for the flag: dropped, then made again from the plan
        foreach (var fk in mod.Statics.Where(s => s.FormKey.ModKey != mod.ModKey).Select(s => s.FormKey).ToList()) mod.Statics.Remove(fk);
        var masters = new Dictionary<ModKey, ISkyrimModDisposableGetter>();
        var bill = new Dictionary<string, List<string>>();
        var rules = new List<string>();
        var bare = new List<string>();
        var leafy = new List<string>();
        var shared = Shared(d.GetProperty("bases").EnumerateArray());
        int flags = 0;
        foreach (var b in d.GetProperty("bases").EnumerateArray())
        {
            var mech = b.GetProperty("mech").GetString();
            if (mech != "tree" && mech != "object" && mech != "lodmodel") continue;
            var edid = b.GetProperty("edid").GetString()!;
            string plugin; uint id;
            if (b.GetProperty("key").ValueKind == JsonValueKind.String)
            {
                var fk = FormKey.Factory(b.GetProperty("key").GetString()!);
                plugin = fk.ModKey.FileName; id = fk.ID;
                if (mech == "tree" && b.GetProperty("sig").GetString() == "STAT")
                {
                    // a master's static tree: an override of ours carries the flag (the master's record, flag added)
                    if (!mod.ModHeader.MasterReferences.Any(m => m.Master == fk.ModKey)) throw new InvalidDataException($"lodplan: {fk} is not of a master");
                    if (!masters.TryGetValue(fk.ModKey, out var m)) masters[fk.ModKey] = m = SkyrimMod.CreateFromBinaryOverlay(Path.Combine(data, fk.ModKey.FileName), Rel, Survey.Localized(Path.Combine(data, fk.ModKey.FileName)));
                    var src = m.Statics.FirstOrDefault(s => s.FormKey == fk) ?? throw new InvalidDataException($"lodplan: {fk} is no STAT in {fk.ModKey}");
                    var ov = (Static)src.DeepCopy();
                    ov.MajorFlags |= Static.MajorFlag.HasTreeLOD;
                    mod.Statics.Set(ov);
                    flags++;
                }
            }
            else
            {
                if (!ours.TryGetValue(edid, out var r)) throw new InvalidDataException($"lodplan: {edid} not in {mod.ModKey}");
                plugin = mod.ModKey.FileName; id = r.FormKey.ID;
                if (mech == "tree" && r is Static st) { st.MajorFlags |= Static.MajorFlag.HasTreeLOD; flags++; }
            }
            var key = $"{plugin.ToLowerInvariant()};{id:X8}";
            if (mech == "tree")
            {
                if (!bill.TryGetValue(plugin, out var l)) bill[plugin] = l = new();
                l.Add($"{key};{edid},True");
                var tm = ModelMask(b);
                var trule = $"{tm},{TreeLevels(b)},None,FarLOD,Unchanged,0";
                var into = BareTree(b) ? bare : leafy;
                if (!shared.Contains(tm) && !into.Any(r => r.StartsWith(tm + ","))) into.Add(trule);
            }
            else
            {
                var mask = RuleMask(b);
                var rule = $"{mask},{RuleLevels(b)},None,FarLOD,Unchanged,0";
                // a landmark's reference rule goes ahead of every model rule: DynDOLOD takes a reference's first match
                if (!rules.Any(r => r.StartsWith(mask + ","))) { if (mask.Contains(';')) rules.Insert(rules.Count(r => r.Split(',')[0].Contains(';')), rule); else rules.Add(rule); }
            }
        }
        // a reference rule only overrides the rule DynDOLOD gave the reference's base: a base no model rule draws (no LOD
        // models of its own, no rule naming its model) is passed over whole, reference rules and all. Each landmark's
        // model gets its model rule (LOD4 alone), unless a rule names that model already
        foreach (var b in d.GetProperty("bases").EnumerateArray().Where(Carried))
        {
            var model = ModelMask(b);
            if (!rules.Any(r => r.StartsWith(model + ","))) rules.Add($"{model},{CarrierLevels(b)},None,FarLOD,Unchanged,0");
        }
        // reference rules first, then the trees' (bare ahead of leafy), then the object rules
        var nref = rules.Count(r => r.Split(',')[0].Contains(';'));
        if (shared.Count > 0) leafy.Add($"{AllTrees},Billboard1,Billboard1,Billboard1,None,FarLOD,Unchanged,0");
        rules.InsertRange(nref, bare.Concat(leafy.Where(t => !bare.Any(x => x.Split(',')[0] == t.Split(',')[0]))));
        // One order of the STAT group, whatever the file held before: our statics as written, then our overrides of
        // masters' statics by load order and form id, highest first. The group is emptied and filled again, because a
        // record set after one was removed takes the removed one's place: left to that, a first apply and a later one
        // would write the same records in different orders, and the file's hash and every key read from it would move.
        var lo = mod.ModHeader.MasterReferences.Select(m => m.Master).ToList();
        var all = mod.Statics.ToList();
        mod.Statics.Clear();
        foreach (var s in all.Where(s => s.FormKey.ModKey == mod.ModKey).OrderBy(s => IsProbe(mod, s.FormKey) ? s.FormKey.ID : 0)) mod.Statics.Set(s);
        foreach (var s in all.Where(s => s.FormKey.ModKey != mod.ModKey)
                     .OrderByDescending(s => lo.IndexOf(s.FormKey.ModKey)).ThenByDescending(s => s.FormKey.ID)) mod.Statics.Set(s);
        foreach (var f in Directory.GetFiles(mapDir, "DynDOLOD_SSE_*")) File.Delete(f);
        foreach (var (plugin, lines) in bill)
            File.WriteAllLines(Path.Combine(mapDir, $"DynDOLOD_SSE_TexGen_Billboards_{Squash(plugin)}.txt"), lines);
        File.WriteAllLines(Path.Combine(mapDir, $"DynDOLOD_SSE_{Squash(mod.ModKey.FileName)}.ini"),
            rules.Select((r, i) => $"LODGen{i + 1}={r}").Prepend("[Skyrim LODGen]"));
        return (flags, bill.Values.Sum(l => l.Count), rules.Count);
    }

    static int Check(string esm, string mapDir, string? markersEsp)
    {
        var mp = Json(Path.Combine(mapDir, "map.json"));
        var mk = Json(Path.Combine(mapDir, "markers.json")).GetProperty("markers").EnumerateArray().ToList();
        using var mod = SkyrimMod.CreateFromBinaryOverlay(esm, Rel);
        var ws = mod.Worldspaces.Single(w => w.EditorID == World);
        var md = ws.MapData!;
        var fails = new List<string>();
        if (!md.NorthwestCellCoords.Equals(P(mp.GetProperty("nw"))) || !md.SoutheastCellCoords.Equals(P(mp.GetProperty("se")))) fails.Add("MNAM box differs from map.json");
        var bd = mp.GetProperty("bounds");
        if (ws.ObjectBoundsMin.X != bd[0].GetInt32() || ws.ObjectBoundsMin.Y != bd[1].GetInt32() || ws.ObjectBoundsMax.X != bd[2].GetInt32() || ws.ObjectBoundsMax.Y != bd[3].GetInt32()) fails.Add($"bounds {ws.ObjectBoundsMin}..{ws.ObjectBoundsMax}");
        if (ws.WorldMapOffsetScale != 1f) fails.Add($"bounds {ws.ObjectBoundsMin}..{ws.ObjectBoundsMax}; ONAM scale {ws.WorldMapOffsetScale}, not 1");
        var off = Offsets(esm);
        var refs = new Dictionary<string, IPlacedObjectGetter>(); var shiftOf = new Dictionary<string, (int, int)>();
        foreach (var w in mod.Worldspaces.Where(w => off.ContainsKey(w.EditorID ?? "")))
            foreach (var r in (w.TopCell?.Persistent ?? []).OfType<IPlacedObjectGetter>().Where(r => r.MapMarker != null))
            { refs[r.EditorID ?? ""] = r; shiftOf[r.EditorID ?? ""] = off[w.EditorID!]; }
        if (markersEsp != null)
        {
            using var esp = SkyrimMod.CreateFromBinaryOverlay(markersEsp, Rel);
            var both = refs.ToDictionary(kv => kv.Key, kv => (ws: "", r: kv.Value));
            fails.AddRange(NewWorldMarkers.Read(esp, mod, esm, both));
            foreach (var (id, (wsName, r)) in both.Where(kv => kv.Value.ws != ""))
            { refs[id] = r; shiftOf[id] = off.TryGetValue(wsName, out var o) ? o : (0, 0); }
        }
        int disc = 0;
        foreach (var m in mk)
        {
            var id = "ANW_MapMarker_" + m.GetProperty("place").GetString()!.Replace("-", "_");
            if (!refs.TryGetValue(id, out var r)) { fails.Add($"{id} missing"); continue; }
            var (sx, sy) = shiftOf[id];
            var p = new P3Float(r.Placement!.Position.X - sx * CELL, r.Placement.Position.Y - sy * CELL, r.Placement.Position.Z);
            if (Math.Abs(p.X - m.GetProperty("x").GetDouble()) > 1 || Math.Abs(p.Y - m.GetProperty("y").GetDouble()) > 1 || Math.Abs(p.Z - m.GetProperty("z").GetDouble()) > 1) fails.Add($"{id} at {p}");
            if (r.MapMarker!.Name?.String != m.GetProperty("name").GetString()) fails.Add($"{id} name {r.MapMarker.Name?.String}");
            if (r.Base.FormKey != MapMarkerBase) fails.Add($"{id} base {r.Base.FormKey}");
            if (r.MapMarker.Type.ToString() != m.GetProperty("type").GetString()) fails.Add($"{id} type {r.MapMarker.Type}");
            var d = r.MapMarker.Flags.HasFlag(MapMarker.Flag.CanTravelTo);
            if (d != m.GetProperty("discovered").GetBoolean()) fails.Add($"{id} discovered={d}");
            if (!NewWorldMarkers.IsPersistent(r)) fails.Add($"{id} not flagged persistent: a list or script of ours that names it reads a freed record, and a new game crashes");
            if (d) disc++;
        }
        if (mp.TryGetProperty("camera", out var cam) && (md.CameraMaxHeight != (float)cam.GetProperty("max_height").GetDouble() || md.CameraMinHeight != (float)cam.GetProperty("min_height").GetDouble()))
            fails.Add($"camera {md.CameraMinHeight}/{md.CameraMaxHeight}, map.json {cam}");
        // teleports: every named cell has its name and one COCMarkerHeading at the landing
        int named = 0;
        if (JsonIf(Path.Combine(mapDir, "teleports.json")) is { } tp)
        {
            // every worldspace's own cells (a scenery copy, 0xE00000.., is none), by their number in the mainland's frame
            var byGrid = new Dictionary<(int, int), ICellGetter>(); var cellShift = new Dictionary<(int, int), (int, int)>();
            bool unsplit = mod.Worldspaces.Count == 1;   // counted once: on the overlay a count walks the whole group
            foreach (var w in mod.Worldspaces.Where(w => off.ContainsKey(w.EditorID ?? "")))
                foreach (var c in w.SubCells.SelectMany(b => b.Items).SelectMany(sb => sb.Items).Where(c => unsplit || c.FormKey.ID is < 0xE00000 or > 0xEFFFFF))
                {
                    var (ox, oy) = off[w.EditorID!];
                    byGrid[(c.Grid!.Point.X - ox, c.Grid.Point.Y - oy)] = c; cellShift[(c.Grid.Point.X - ox, c.Grid.Point.Y - oy)] = (ox, oy);
                }
            var seen = new HashSet<string>();
            foreach (var t in tp.GetProperty("teleports").EnumerateArray())
            {
                var name = t.GetProperty("coc").GetString()!;
                if (!seen.Add(name) || name == "ArgoniaNWStart") continue;
                var g = t.GetProperty("cell");
                var c = byGrid[(g[0].GetInt32(), g[1].GetInt32())];
                if (c.EditorID != name) { fails.Add($"cell {g} named {c.EditorID}, not {name}"); continue; }
                var m = c.Temporary.OfType<IPlacedObjectGetter>().Where(r => r.Base.FormKey == CocMarkerBase).ToList();
                if (m.Count != 1) { fails.Add($"{name}: {m.Count} COC markers"); continue; }
                var (tx, ty) = cellShift[(g[0].GetInt32(), g[1].GetInt32())];
                var p = new P3Float(m[0].Placement!.Position.X - tx * CELL, m[0].Placement!.Position.Y - ty * CELL, 0);
                if (Math.Abs(p.X - t.GetProperty("x").GetDouble()) > 1 || Math.Abs(p.Y - t.GetProperty("y").GetDouble()) > 1) fails.Add($"{name} marker at {p}");
                named++;
            }
        }
        // the LOD plan: Has Tree LOD on exactly the statics planned as trees
        int flagged = 0;
        if (JsonIf(Path.Combine(mapDir, "lodplan.json")) is { } lp)
        {
            var plan = lp.GetProperty("bases").EnumerateArray().ToList();
            string Mech(JsonElement b) => b.GetProperty("mech").GetString()!;
            bool Keyed(JsonElement b) => b.GetProperty("key").ValueKind == JsonValueKind.String;
            // Has Tree LOD on exactly the statics planned as trees: ours by editor id, a master's on our override
            var want = plan.Where(b => Mech(b) == "tree" && !Keyed(b)).Select(b => b.GetProperty("edid").GetString()!).ToHashSet();
            var wantOv = plan.Where(b => Mech(b) == "tree" && Keyed(b) && b.GetProperty("sig").GetString() == "STAT")
                .Select(b => FormKey.Factory(b.GetProperty("key").GetString()!)).ToHashSet();
            foreach (var s in mod.Statics)
            {
                var has = s.MajorFlags.HasFlag(Static.MajorFlag.HasTreeLOD);
                if (has) flagged++;
                var should = s.FormKey.ModKey == mod.ModKey ? want.Contains(s.EditorID ?? "") : wantOv.Contains(s.FormKey);
                if (has != should) fails.Add($"{s.EditorID} {s.FormKey} Has Tree LOD {has}");
            }
            foreach (var fk in wantOv.Where(k => !mod.Statics.ContainsKey(k))) fails.Add($"no override of {fk} with Has Tree LOD");
            // each billboard line: <plugin>;<form id>;<edid>,True resolving to a planned tree that is a TREE or a flagged STAT here
            var trees = mod.Trees.ToDictionary(t => t.FormKey);
            var statics = mod.Statics.ToDictionary(s => s.FormKey);
            var planTrees = plan.Where(b => Mech(b) == "tree").ToDictionary(b => b.GetProperty("edid").GetString()!);
            int nb = 0;
            foreach (var f in Directory.GetFiles(mapDir, "DynDOLOD_SSE_TexGen_Billboards_*.txt"))
                foreach (var ln in File.ReadAllLines(f))
                {
                    nb++;
                    var m = System.Text.RegularExpressions.Regex.Match(ln, @"^([^;]+);([0-9A-F]{8});([^,]+),True$");
                    if (!m.Success) { fails.Add($"billboard line '{ln}'"); continue; }
                    if (!planTrees.TryGetValue(m.Groups[3].Value, out var pb)) { fails.Add($"billboard {m.Groups[3].Value} not planned as a tree"); continue; }
                    var plugin = mod.ModHeader.MasterReferences.Select(x => x.Master).Append(mod.ModKey).FirstOrDefault(k => k.FileName.String.Equals(m.Groups[1].Value, StringComparison.OrdinalIgnoreCase));
                    if (plugin.IsNull) { fails.Add($"billboard {ln}: {m.Groups[1].Value} is neither ours nor a master"); continue; }
                    var fk = new FormKey(plugin, Convert.ToUInt32(m.Groups[2].Value, 16) & 0xFFFFFF);
                    var ok = trees.ContainsKey(fk) || (statics.TryGetValue(fk, out var st) && st.MajorFlags.HasFlag(Static.MajorFlag.HasTreeLOD))
                             || (plugin != mod.ModKey && pb.GetProperty("sig").GetString() == "TREE" && Keyed(pb) && FormKey.Factory(pb.GetProperty("key").GetString()!) == fk);
                    if (!ok) fails.Add($"billboard {ln}: no TREE or Has-Tree-LOD STAT {fk} here");
                }
            var nt = planTrees.Count;
            if (nb != nt) fails.Add($"TexGen billboard files list {nb} bases, lodplan.json {nt}: nwmap apply owed");
            if (nt > 256) fails.Add($"{nt} tree billboards: past DynDOLOD's 256 a world");
            // the rule file: [Skyrim LODGen], LODGen1..n, 8 fields, the mask a planned object model, LOD8 as planned
            var rf = Path.Combine(mapDir, $"DynDOLOD_SSE_{Squash(mod.ModKey.FileName)}.ini");
            var objs = plan.Where(b => Mech(b) == "object" || Mech(b) == "lodmodel").GroupBy(RuleMask)
                .ToDictionary(g => g.Key, g => RuleLevels(g.First()));
            foreach (var b in plan.Where(Carried)) objs.TryAdd(ModelMask(b), CarrierLevels(b));
            var bareMasks = new HashSet<string>();
            var shared = Shared(plan);
            if (shared.Count > 0) objs[AllTrees] = "Billboard1,Billboard1,Billboard1";
            foreach (var b in plan.Where(b => Mech(b) == "tree"))
            {
                var tm = ModelMask(b);
                if (shared.Contains(tm)) continue;
                if (BareTree(b)) { bareMasks.Add(tm); objs[tm] = TreeLevels(b); }
                else objs.TryAdd(tm, TreeLevels(b));
            }
            if (!File.Exists(rf)) fails.Add("no DynDOLOD rule file: nwmap apply owed");
            else
            {
                var lines = File.ReadAllLines(rf).Where(l => l.Trim() != "").ToList();
                if (lines.FirstOrDefault() != "[Skyrim LODGen]") fails.Add("rule file does not open with [Skyrim LODGen]");
                var seenMasks = new HashSet<string>();
                for (var i = 1; i < lines.Count; i++)
                {
                    var m = System.Text.RegularExpressions.Regex.Match(lines[i], @"^LODGen(\d+)=(.*)$");
                    var f = m.Success ? m.Groups[2].Value.Split(',') : [];
                    if (!m.Success || int.Parse(m.Groups[1].Value) != i) { fails.Add($"rule line {i} '{lines[i]}' not LODGen{i}"); continue; }
                    if (f.Length != 8) { fails.Add($"rule {i}: {f.Length} fields, not 8"); continue; }
                    if (f[0].StartsWith('\\') || !objs.TryGetValue(f[0], out var l8)) { fails.Add($"rule {i}: mask {f[0]} is no planned object model"); continue; }
                    seenMasks.Add(f[0]);
                    if (f[1] == "Billboard1" && f[3] != "None" && bareMasks.Count > 0 && lines.Skip(i + 1).Any(x => bareMasks.Contains(x.Split('=', 2)[1].Split(',')[0])))
                        fails.Add($"rule {i}: a leafy tree rule stands above a bare one");
                    if ($"{f[1]},{f[2]},{f[3]}" != l8 || f[4] != "None") fails.Add($"rule {i}: levels {string.Join(",", f[1..5])}, plan {l8}");
                }
                foreach (var miss in objs.Keys.Where(k => !seenMasks.Contains(k))) fails.Add($"planned object model {miss} has no rule");
            }
        }
        Console.WriteLine($"  teleport cells named with their marker {named}; statics with Has Tree LOD {flagged}");
        Console.WriteLine($"nwmap check: WRLD {World} MNAM usable {md.UsableDimensions} NW{md.NorthwestCellCoords} SE{md.SoutheastCellCoords} cam {md.CameraMinHeight}/{md.CameraMaxHeight}/{md.CameraInitialPitch}; ONAM scale {ws.WorldMapOffsetScale} offset {ws.WorldMapCellOffset}");
        Console.WriteLine($"  map markers {refs.Count} in the persistent cell (expected {mk.Count}), discovered {disc}");
        foreach (var f in fails) Console.WriteLine("  FAIL " + f);
        Console.WriteLine(fails.Count == 0 && refs.Count == mk.Count ? "  PASS" : $"  FAIL ({fails.Count})");
        return fails.Count == 0 && refs.Count == mk.Count ? 0 : 1;
    }
}
