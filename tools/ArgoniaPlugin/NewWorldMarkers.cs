// The world map's markers the built world file lacks, in a small plugin of their own laid after it
// (ArgoniaMapMarkers.esp, Spriggit YAML in plugin/ArgoniaMapMarkers), so a marker reaches the game without a world
// rebuild. Bethesda's way, measured on Dawnguard.esm and Dragonborn.esm: a later plugin overrides the worldspace record
// and its persistent cell (copies of the winner's, no references) and adds its own map marker references there; a
// marker it changes is an override of the master's reference by its form id.
//   nwmarkers write <esm> <mapdir> <out.esp> <formids.json>   the markers of <mapdir>/markers.json the world file lacks
//                      (new references) or holds with another type or without the persistent flag (overrides of its
//                      references), nothing else; with none the plugin holds no record. Its description carries the world file's sha256, the key the
//                      check and the update hold it to. New references keep their form id by place (<formids.json>,
//                      an entry never edited or removed).
//   nwmarkers selftest <scratch dir>   a small world file: the plugin carries the one new and the one retyped marker,
//                      the check reads both files green, and after a "rebuild" that gives the world file both, the
//                      plugin comes out empty (no worldspace override) and the old plugin over the new file is refused.
using System.Security.Cryptography;
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Strings;
using Noggog;

static class NewWorldMarkers
{
    const SkyrimRelease Rel = SkyrimRelease.SkyrimSE;
    const string World = "ArgoniaBlackMarsh";
    const string KeyWord = "world file sha256 ";
    const uint FirstId = 0x800;
    static readonly FormKey MapMarkerBase = FormKey.Factory("000010:Skyrim.esm");
    // Every one of Skyrim.esm's 397 map markers carries this record flag. Standing in the persistent cell's persistent
    // group is not enough: with the flag missing, FormList.GetAt on a list naming a marker crashed every new game (2026-12-26).
    public const int Persistent = 0x400;
    public static bool IsPersistent(IMajorRecordGetter r) => (r.MajorRecordFlagsRaw & Persistent) != 0;

    public static int Run(string[] a) => a[0] switch
    {
        "write" => Write(a[1], a[2], a[3], a[4]),
        "selftest" => SelfTest(a[1]),
        _ => throw new ArgumentException("nwmarkers write <esm> <mapdir> <out.esp> <formids.json> | selftest <scratch dir>"),
    };

    public static string Sha(string path)
    {
        using var f = File.OpenRead(path);
        return Convert.ToHexString(SHA256.HashData(f)).ToLowerInvariant();
    }

    // The world file's sha256 the plugin was written over, from its description, or null.
    public static string? KeyOf(ISkyrimModGetter esp)
    {
        var d = esp.ModHeader.Description ?? "";
        var i = d.IndexOf(KeyWord, StringComparison.Ordinal);
        return i < 0 ? null : d.Substring(i + KeyWord.Length, 64);
    }

    public static string Id(string place) => "ANW_MapMarker_" + place.Replace("-", "_");

    static MapMarker.Flag Flags(bool disc) => disc ? MapMarker.Flag.Visible | MapMarker.Flag.CanTravelTo : 0;

    static int Write(string esm, string mapDir, string outEsp, string idsPath)
    {
        var want = JsonDocument.Parse(File.ReadAllText(Path.Combine(mapDir, "markers.json"))).RootElement.GetProperty("markers").EnumerateArray().ToList();
        var ids = File.Exists(idsPath) ? JsonSerializer.Deserialize<SortedDictionary<string, uint>>(File.ReadAllText(idsPath))! : new SortedDictionary<string, uint>();
        using var world = SkyrimMod.CreateFromBinaryOverlay(esm, Rel);
        var off = NewWorldMap.Offsets(esm);
        var planPath = Path.Combine(Path.GetDirectoryName(Path.GetFullPath(esm))!, "worldspaces.json");
        var plan = File.Exists(planPath) && world.Worldspaces.Count > 1 ? NewWorldWorldspaces.Load(planPath) : null;
        var byEdid = world.Worldspaces.Where(w => off.ContainsKey(w.EditorID ?? "")).ToDictionary(w => w.EditorID!);
        var held = new Dictionary<string, (IWorldspaceGetter ws, IPlacedObjectGetter r)>();
        foreach (var w in byEdid.Values)
            foreach (var r in (w.TopCell?.Persistent ?? []).OfType<IPlacedObjectGetter>().Where(r => r.MapMarker != null && r.EditorID != null))
                held[r.EditorID!] = (w, r);

        var mod = new SkyrimMod(ModKey.FromFileName(Path.GetFileName(outEsp)), Rel);
        mod.ModHeader.Author = "The Elder Scrolls Argonia";
        mod.ModHeader.Description = $"The world map's markers ArgoniaNewWorld.esm lacks (tools/ArgoniaPlugin/NewWorldMarkers.cs); {KeyWord}{Sha(esm)}";
        var over = new Dictionary<string, Worldspace>();
        Worldspace Over(IWorldspaceGetter w)
        {
            if (over.TryGetValue(w.EditorID!, out var o)) return o;
            o = w.DeepCopy(new Worldspace.TranslationMask(true) { SubCells = false, TopCell = false });
            o.TopCell = w.TopCell!.DeepCopy(Overrides.NoRefs);
            mod.Worldspaces.Add(o);
            return over[w.EditorID!] = o;
        }
        int added = 0, retyped = 0, flagged = 0;
        foreach (var m in want)
        {
            var place = m.GetProperty("place").GetString()!;
            var id = Id(place);
            var type = Enum.Parse<MapMarker.MarkerType>(m.GetProperty("type").GetString()!);
            if (held.TryGetValue(id, out var h))
            {
                if (h.r.MapMarker!.Type == type && IsPersistent(h.r)) continue;
                var c = h.r.DeepCopy();   // the world file's own reference, by its form id: its type and its flag alone changed
                if (c.MapMarker!.Type != type) retyped++; else flagged++;
                c.MapMarker.Type = type;
                c.MajorRecordFlagsRaw |= Persistent;
                Over(h.ws).TopCell!.Persistent.Add(c);
                continue;
            }
            double x = m.GetProperty("x").GetDouble(), y = m.GetProperty("y").GetDouble();
            var i = plan?.Of((int)Math.Floor(x / NewWorldMap.CELL), (int)Math.Floor(y / NewWorldMap.CELL)) ?? -1;
            var ws = i < 0 ? byEdid[World] : byEdid[plan!.Isles[i].Edid];
            var (dx, dy) = off[ws.EditorID!];
            if (!ids.TryGetValue(place, out var fid)) ids[place] = fid = ids.Count == 0 ? FirstId : ids.Values.Max() + 1;
            var disc = m.GetProperty("discovered").GetBoolean();
            Over(ws).TopCell!.Persistent.Add(new PlacedObject(new FormKey(mod.ModKey, fid), Rel)
            {
                MajorRecordFlagsRaw = Persistent,
                EditorID = id,
                Base = new FormLinkNullable<IPlaceableObjectGetter>(MapMarkerBase),
                Placement = new Placement
                {
                    Position = new P3Float((float)(x + dx * NewWorldMap.CELL), (float)(y + dy * NewWorldMap.CELL), (float)m.GetProperty("z").GetDouble()),
                    Rotation = new P3Float(0, 0, m.TryGetProperty("rot_z", out var rz) ? (float)rz.GetDouble() : 0f),
                },
                MapMarker = new MapMarker { Flags = Flags(disc), Name = new TranslatedString(Language.English, m.GetProperty("name").GetString()), Type = type },
            });
            added++;
        }
        foreach (var o in over.Values) o.TopCell!.Persistent.Sort((a, b) => a.FormKey.ID.CompareTo(b.FormKey.ID));
        var order = world.ModHeader.MasterReferences.Select(r => r.Master).Append(world.ModKey).Append(mod.ModKey).ToList();
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(outEsp))!);
        mod.BeginWrite.ToPath(outEsp).WithLoadOrder(order).WithNoDataFolder().WithExtraIncludedMasters([world.ModKey]).Write();
        File.WriteAllText(idsPath, JsonSerializer.Serialize(ids, new JsonSerializerOptions { WriteIndented = true }) + "\n");
        Console.WriteLine($"nwmarkers write: {added} new markers, {retyped} retyped, {flagged} given the persistent flag, in {over.Count} worldspace overrides; " +
                          $"{want.Count - added - retyped - flagged} the world file holds as they are");
        return 0;
    }

    // What the check reads of the plugin: a marker it adds or overrides, keyed by editor id, with its worldspace; every
    // fault of its form: a key that is not this world file's, a record other than a worldspace, a cell or a reference,
    // an override of a record the world file does not hold, a worldspace or cell override that is not the world file's,
    // and a new marker the world file holds already (a double).
    public static List<string> Read(ISkyrimModGetter esp, ISkyrimModGetter world, string esmPath,
                                    Dictionary<string, (string ws, IPlacedObjectGetter r)> refs)
    {
        var fails = new List<string>();
        var key = KeyOf(esp);
        if (key != Sha(esmPath)) fails.Add($"{esp.ModKey}: written over another world file (its key {key ?? "none"}): write it again (plugin.sh markers)");
        foreach (var rec in esp.EnumerateMajorRecords())
            if (rec is not (IWorldspaceGetter or ICellGetter or IPlacedObjectGetter))
                fails.Add($"{esp.ModKey}: {rec.GetType().Name.Replace("BinaryOverlay", "")} {rec.FormKey} is not a worldspace, a cell or a map marker");
        var wsOf = world.Worldspaces.ToDictionary(w => w.FormKey);
        var mask = new Worldspace.TranslationMask(true) { SubCells = false, TopCell = false };
        foreach (var w in esp.Worldspaces)
        {
            if (!wsOf.TryGetValue(w.FormKey, out var ww)) { fails.Add($"{esp.ModKey}: worldspace {w.FormKey} is not the world file's"); continue; }
            if (!ww.DeepCopy(mask).Equals(w.DeepCopy(mask))) fails.Add($"{esp.ModKey}: worldspace {w.EditorID} is not the world file's record as it stands");
            if (w.TopCell is not { } top) continue;
            if (ww.TopCell is not { } wtop || top.FormKey != wtop.FormKey || !wtop.DeepCopy(Overrides.NoRefs).Equals(top.DeepCopy(Overrides.NoRefs)))
                fails.Add($"{esp.ModKey}: {w.EditorID}'s persistent cell is not the world file's as it stands");
            if (w.SubCells.Count > 0) fails.Add($"{esp.ModKey}: {w.EditorID} carries exterior cells");
            foreach (var r in top.Temporary.Concat(top.Persistent))
            {
                if (r is not IPlacedObjectGetter p || p.MapMarker == null || p.Base.FormKey != MapMarkerBase)
                { fails.Add($"{esp.ModKey}: {r.FormKey} in {w.EditorID} is not a map marker"); continue; }
                var id = p.EditorID ?? "";
                if (p.FormKey.ModKey == esp.ModKey)
                {
                    if (refs.ContainsKey(id)) fails.Add($"{id} double: the world file holds it and {esp.ModKey} adds it again");
                }
                else if (!refs.TryGetValue(id, out var was) || was.r.FormKey != p.FormKey)
                    fails.Add($"{esp.ModKey}: {p.FormKey} overrides no marker of the world file by its form id");
                refs[id] = (w.EditorID!, p);
            }
        }
        return fails;
    }

    // ---- selftest -----------------------------------------------------------------------------------------------

    static int SelfTest(string dir)
    {
        var data = Path.Combine(dir, "Data"); var map = Path.Combine(dir, "map"); var plug = Path.Combine(dir, "plugin");
        foreach (var d in new[] { data, map, plug }) Directory.CreateDirectory(d);
        var sk = new ModKey("Skyrim", ModType.Master);
        new SkyrimMod(sk, Rel).BeginWrite.ToPath(Path.Combine(data, sk.FileName)).WithNoLoadOrder().Write();
        var esm = Path.Combine(plug, "ArgoniaNewWorld.esm");
        var nwKey = ModKey.FromFileName("ArgoniaNewWorld.esm");
        void Make(params (string place, uint id, MapMarker.MarkerType type)[] ms) => MakeAs(Persistent, ms);
        void MakeAs(int flags, params (string place, uint id, MapMarker.MarkerType type)[] ms)
        {
            var ours = new SkyrimMod(nwKey, Rel);
            var ws = new Worldspace(new FormKey(nwKey, 0x800), Rel) { EditorID = World };
            ws.TopCell = new Cell(new FormKey(nwKey, 0x801), Rel) { Grid = new CellGrid(), MajorFlags = Cell.MajorFlag.Persistent };
            foreach (var (place, id, type) in ms)
                ws.TopCell.Persistent.Add(new PlacedObject(new FormKey(nwKey, id), Rel)
                {
                    MajorRecordFlagsRaw = flags, EditorID = Id(place), Base = new FormLinkNullable<IPlaceableObjectGetter>(MapMarkerBase),
                    Placement = new Placement { Position = new P3Float(id, 2, 3) },
                    MapMarker = new MapMarker { Name = new TranslatedString(Language.English, place), Type = type },
                });
            ours.Worldspaces.Add(ws);
            ours.BeginWrite.ToPath(esm).WithLoadOrder([sk, nwKey]).WithDataFolder(data).Write();
        }
        File.WriteAllText(Path.Combine(map, "markers.json"), """
            {"markers": [{"place": "held", "discovered": true, "x": 4096, "y": 2, "z": 3, "name": "held", "type": "City"},
                         {"place": "retyped", "discovered": false, "x": 4097, "y": 2, "z": 3, "name": "retyped", "type": "Docks"},
                         {"place": "new-one", "discovered": false, "x": 4098, "y": 2, "z": 3, "name": "new-one", "type": "Shack"}]}
            """);
        var esp = Path.Combine(dir, "ArgoniaMapMarkers.esp"); var ids = Path.Combine(dir, "formids.json");
        var fails = new List<string>();
        var quiet = new StringWriter(); var shown = Console.Out;
        void Quiet(Action a) { Console.SetOut(quiet); try { a(); } finally { Console.SetOut(shown); } }
        List<string> Check(string? withEsp)
        {
            using var w = SkyrimMod.CreateFromBinaryOverlay(esm, Rel);
            var refs = w.Worldspaces.Single().TopCell!.Persistent.OfType<IPlacedObjectGetter>().ToDictionary(r => r.EditorID!, r => (ws: World, r: r));
            var f = new List<string>();
            if (withEsp != null) { using var e = SkyrimMod.CreateFromBinaryOverlay(withEsp, Rel); f.AddRange(Read(e, w, esm, refs)); }
            foreach (var (place, type) in new[] { ("held", MapMarker.MarkerType.City), ("retyped", MapMarker.MarkerType.Docks), ("new-one", MapMarker.MarkerType.Shack) })
                if (!refs.TryGetValue(Id(place), out var r)) f.Add($"{Id(place)} missing");
                else if (r.r.MapMarker!.Type != type) f.Add($"{Id(place)} type {r.r.MapMarker.Type}");
                else if (!IsPersistent(r.r)) f.Add($"{Id(place)} not persistent");
            return f;
        }
        // the world file as built: "held" as wanted, "retyped" a camp, no "new-one"
        Make(("held", 0xFF0000, MapMarker.MarkerType.City), ("retyped", 0xFF0001, MapMarker.MarkerType.Camp));
        if (Check(null).Count != 2) fails.Add("the world file alone should miss new-one and have retyped wrong");
        Quiet(() => Write(esm, map, esp, ids));
        using (var e = SkyrimMod.CreateFromBinaryOverlay(esp, Rel))
        {
            var refs = e.Worldspaces.SelectMany(w => w.TopCell!.Persistent).ToList();
            if (e.Worldspaces.Count != 1 || refs.Count != 2) fails.Add($"plugin: {e.Worldspaces.Count} worldspaces, {refs.Count} references; wanted 1 and 2");
            if (refs.FirstOrDefault(r => r.EditorID == Id("retyped")) is not { } rt || rt.FormKey != new FormKey(nwKey, 0xFF0001))
                fails.Add("the retyped marker is not an override of the world file's reference by its form id");
            if (refs.FirstOrDefault(r => r.EditorID == Id("new-one")) is not IPlacedObjectGetter nw || nw.FormKey.ModKey != e.ModKey
                || nw.MapMarker!.Flags != 0 || nw.Placement!.Position.X != 4098)
                fails.Add("the new marker is not the plugin's own, hidden until found, at its place");
            if (refs.Any(r => r.EditorID == Id("held"))) fails.Add("the plugin carries a marker the world file holds as it is");
        }
        foreach (var f in Check(esp)) fails.Add("world file and plugin: " + f);
        var firstId = JsonSerializer.Deserialize<Dictionary<string, uint>>(File.ReadAllText(ids))!["new-one"];
        // a plugin with a record of another kind is refused
        var bad = Path.Combine(dir, "bad.esp");
        var bm = new SkyrimMod(ModKey.FromFileName("bad.esp"), Rel) { ModHeader = { Description = $"{KeyWord}{Sha(esm)}" } };
        bm.Statics.AddNew("NotAMarker");
        bm.BeginWrite.ToPath(bad).WithNoLoadOrder().Write();
        if (!Check(bad).Any(f => f.Contains("is not a worldspace, a cell or a map marker"))) fails.Add("a plugin with a static is not refused");
        // the old plugin kept over a rebuilt world file: refused by its key, and its new marker is a double
        var old = Path.Combine(dir, "old.esp"); File.Copy(esp, old, true);
        Make(("held", 0xFF0000, MapMarker.MarkerType.City), ("retyped", 0xFF0001, MapMarker.MarkerType.Docks), ("new-one", 0xFF0002, MapMarker.MarkerType.Shack));
        var stale = Check(old);
        if (!stale.Any(f => f.Contains("written over another world file"))) fails.Add("the old plugin over a rebuilt world file is not refused by its key");
        if (!stale.Any(f => f.Contains("double"))) fails.Add("a marker in both files is not a double");
        // written again over the rebuilt file: no record at all, so no stale worldspace override
        Quiet(() => Write(esm, map, esp, ids));
        using (var e = SkyrimMod.CreateFromBinaryOverlay(esp, Rel))
            if (e.EnumerateMajorRecords().Any()) fails.Add($"the plugin over a world file that holds every marker is not empty: {e.EnumerateMajorRecords().Count()} records");
        foreach (var f in Check(esp)) fails.Add("after the rebuild: " + f);
        if (JsonSerializer.Deserialize<Dictionary<string, uint>>(File.ReadAllText(ids))!["new-one"] != firstId) fails.Add("a form id entry was changed");
        // a world file whose markers lack the persistent flag: each is overridden with it, nothing else of it changed
        MakeAs(0, ("held", 0xFF0000, MapMarker.MarkerType.City), ("retyped", 0xFF0001, MapMarker.MarkerType.Docks), ("new-one", 0xFF0002, MapMarker.MarkerType.Shack));
        if (Check(null).Count != 3) fails.Add("markers without the persistent flag pass the check");
        Quiet(() => Write(esm, map, esp, ids));
        foreach (var f in Check(esp)) fails.Add("over markers without the flag: " + f);
        foreach (var f in fails) Console.WriteLine("  FAIL " + f);
        Console.WriteLine(fails.Count == 0 ? "nwmarkers selftest: PASS" : $"nwmarkers selftest: {fails.Count} FAIL");
        return fails.Count == 0 ? 0 : 1;
    }
}
