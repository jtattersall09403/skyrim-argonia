// write <out.esp> <world.esm> <plan.json...>: the place layer plugin from the shards tools/places/build.py plans.
// Every decision is in the plan; this only turns rows into records:
//   - the world's WRLD, its persistent cell and each touched CELL as overrides that carry only their header (the
//     world's own refs, LAND and NAVM stay the world's) plus what the plan adds: our refs, the cleared refs (the
//     world's ref with Initially Disabled set), LAND (the world's record with our VHGT/VNML and the quadrants our paths repaint),
//     NAVM (the plan's bytes);
//   - interiors: new cells whose header is the source cell's (links out of our masters copied by ForeignCopy, its
//     location and encounter zone dropped), holding our refs and navmesh;
//   - a ref of a copied interior keeps what its source ref itself says of its base (a light's radius and light data,
//     an item count, a charge, open by default, ignored by sandbox, its lock's key, its primitive), read from the source
//     cell by `src`; a row's own `primitive` (a collision marker's box outside) is written as given;
//   - nothing levelled (decision 0035): a placed container that holds a levelled list is a copy of ours with fixed
//     items, a placed levelled item list is the item it gives at level 1;
//   - people (People.cs); stock (Stock.cs); the NAVI override with every NVMI of ours; beside the plugin,
//     <esp>.copies.json: each record of ours copied from a foreign plugin -> its source key.
// A base or any link in a plugin that is not one of our masters is copied in as ours (ForeignCopy.cs).
using System.Diagnostics;
using System.Text;
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Binary.Streams;
using Mutagen.Bethesda.Plugins.Masters;
using Mutagen.Bethesda.Plugins.Meta;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Strings;
using Noggog;

static class Write
{
    public static readonly string[] BaseMasters = { "Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm", "Black Marsh.esm" };
    /// Our own plugin that loads before this one on the play machine (infra/gpu-box/stack.ps1 $OursPlugins: Argonia.esp
    /// first, ArgoniaNWPlaces.esp after the world file): a record of it a plan names (a spell tome on a court mage's
    /// list) is linked by mastering it, never copied.
    public const string OwnPlugin = "Argonia.esp";
    /// The masters this write reads: BaseMasters, and OwnPlugin when a plan names one of its records (Run sets it).
    public static string[] Masters = BaseMasters;

    public static ParsingMeta Meta(IEnumerable<string> masters, string self)
    {
        var key = ModKey.FromFileName(self);
        var refs = new MasterReferenceCollection(key, masters.Select(m => new MasterReference { Master = ModKey.FromFileName(m) }));
        var pkg = SeparatedMasterPackage.Factory(GameRelease.SkyrimSE, key, MasterStyle.Full, refs, null);
        return new ParsingMeta(GameConstants.Get(GameRelease.SkyrimSE), key, pkg);
    }

    public static MutagenFrame Frame(byte[] b, ParsingMeta meta) => new(new MutagenMemoryReadStream(b, meta, 0));

    static P3Float P(JsonElement e) => new((float)e[0].GetDouble(), (float)e[1].GetDouble(), (float)e[2].GetDouble());
    static string? S(JsonElement e, string k) => e.TryGetProperty(k, out var v) && v.ValueKind == JsonValueKind.String ? v.GetString() : null;
    static bool B(JsonElement e, string k) => e.TryGetProperty(k, out var v) && v.ValueKind == JsonValueKind.True;
    static bool Has(JsonElement e, string k) => e.TryGetProperty(k, out var v) && v.ValueKind != JsonValueKind.Null;

    public sealed class Ctx
    {
        public required SkyrimMod Mod;
        public required ForeignCopy Fc;
        public required ISkyrimModGetter World;
        public HashSet<ModKey> Allowed = new();
        public Dictionary<FormKey, FormKey> Remap = new();
        /// The refs of the source cells the interiors copy, by their own key (a plan row's `src`).
        public Dictionary<FormKey, IPlacedObjectGetter> Source = new();
        readonly Dictionary<FormKey, FormKey> fixedBase = new();
        readonly HashSet<string> made = new(StringComparer.Ordinal);
        /// The id for life of a record made to hold nothing levelled, by its editor id (FormIds, kind "made").
        public FormKey TakeFixed(string edid)
        {
            if (!made.Add(edid)) throw new InvalidDataException($"two records made to hold nothing levelled share the editor id {edid}");
            return new FormKey(Mod.ModKey, Fc.Take("made", $"made:{edid}"));
        }
        /// A ref's base with nothing levelled in it (decision 0035): a container that holds a levelled list as a copy of
        /// ours with the fixed items (as a merchant chest is made), a levelled item list as the item it gives at level 1.
        public FormKey Base(string key)
        {
            var fk = Link(key);
            if (fixedBase.TryGetValue(fk, out var done)) return done;
            var res = fk;
            if (fk.ModKey == Mod.ModKey)
            {
                if (Fc.Copies.TryGetValue(fk, out var rec) && rec is Container own && People.HoldsLevelled(own.Items)) People.Flatten(own.Items);
            }
            else if (People.Cache.TryResolve<IContainerGetter>(fk, out var co) && People.HoldsLevelled(co.Items))
            {
                var edid = $"ANP_Fixed_{co.EditorID ?? fk.IDString()}";
                var o = (Container)co.Duplicate(TakeFixed(edid));
                o.EditorID = edid;
                People.Flatten(o.Items);
                Mod.Containers.Add(o);
                res = o.FormKey;
            }
            else if (People.Cache.TryResolve<ILeveledItemGetter>(fk, out var li) && People.Levelled(li, People.Cache) && People.Fixed(li) is { Count: > 0 } items)
                res = items[0].Item;
            return fixedBase[fk] = res;
        }
        /// A key of a base or link: ours or a master's as it is; any other plugin's copied in as ours.
        public FormKey Link(string key)
        {
            var fk = C.Fk(key);
            if (fk.ModKey == Mod.ModKey || Allowed.Contains(fk.ModKey)) return fk;
            if (!Remap.TryGetValue(fk, out var ours)) Remap[fk] = ours = Fc.Get(fk, fk.ModKey.FileName);
            return ours;
        }
        /// What the write could not carry as asked, printed with the write's summary.
        public List<string> Notes = new();
        /// A ref's emittance (XEMI: a region's or a light's colour it glows with) where its target is in our load order:
        /// a master's region or light as it is, another plugin's light copied in as ours; anything else is reported.
        public void Emit(PlacedObject o, string key)
        {
            var fk = C.Fk(key);
            if (fk.ModKey == Mod.ModKey || Allowed.Contains(fk.ModKey))
            {
                if (fk.ModKey == Mod.ModKey || People.Cache.TryResolve<IEmittanceGetter>(fk, out _)) o.Emittance.SetTo(fk);
                else Notes.Add($"ref {C.Key(o.FormKey)}: emittance {key} is no region or light of our masters; left without it");
                return;
            }
            ISkyrimModGetter? m = null;
            try { m = Fc.Plugin(fk.ModKey.FileName); } catch (Exception e) when (e is FileNotFoundException or InvalidDataException) { }
            if (m != null && m.Lights.RecordCache.TryGetValue(fk, out _)) o.Emittance.SetTo(Link(key));
            else Notes.Add($"ref {C.Key(o.FormKey)}: emittance {key} is a region of {fk.ModKey.FileName}, not in our load order; left without it");
        }
        /// Every link of a record into a plugin that is not a master: copied in and remapped.
        public void Localize(IMajorRecord r)
        {
            var map = new Dictionary<FormKey, FormKey>();
            foreach (var l in r.EnumerateFormLinks())
            {
                var k = l.FormKey;
                if (k.IsNull || k.ModKey == Mod.ModKey || Allowed.Contains(k.ModKey)) continue;
                map[k] = Link(C.Key(k));
            }
            if (map.Count > 0) r.RemapLinks(map);
        }
    }

    /// `write <esp> <world> [--ids <file> [--ids-kept]] <plan>...`: `file` holds the id for life of every record that is no
    /// place's own (FormIds); names it lacks are added to it, or with --ids-kept (a lane's plugin) given for this write alone.
    public static int Run(string esp, string worldEsm, string[] shards)
    {
        string? idsFile = null; var idsKept = false;
        if (shards is ["--ids", var idf, ..]) { idsFile = idf; shards = shards[2..]; }
        if (shards is ["--ids-kept", ..]) { idsKept = true; shards = shards[1..]; }
        var ids = FormIds.Load(idsFile, FormIds.PlacesBlocks);
        if (shards.Any(f => File.Exists(f) && File.ReadAllText(f).Contains($"\"{OwnPlugin}:", StringComparison.OrdinalIgnoreCase)))
            Masters = [.. BaseMasters, OwnPlugin];
        var sw = Stopwatch.StartNew();
        var lap = 0.0;
        void Phase(string what) { var t = sw.Elapsed.TotalSeconds; Console.WriteLine($"write: phase {what} {t - lap:F1} s, working set {Process.GetCurrentProcess().WorkingSet64 / 1048576} MB, peak {Process.GetCurrentProcess().PeakWorkingSet64 / 1048576} MB"); lap = t; }
        var world = C.Open(worldEsm);
        var ws = C.World(world, worldEsm);
        People.WorldEdid = ws.EditorID ?? "";
        Phase("open the world file");
        var mod = new SkyrimMod(ModKey.FromFileName(Path.GetFileName(esp)), C.Rel);
        mod.ModHeader.Author = "Argonia";
        mod.ModHeader.Description = "The new world's places: built by tools/places/build.py";
        var fc = new ForeignCopy(mod, Masters.Select(m => ModKey.FromFileName(m)).Append(world.ModKey), C.Data, ids) { Kind = "copy" };
        // the items ladder (docs/design/items.md): when the world file carries it (smithing/copies.json beside it, its
        // copies in it), a stock row naming a mod's item gets the world's copy; until then this plugin writes the ladder
        // itself (items.json beside it, from tools/places/build.py): the ladder items, their stat overrides, the new
        // ingredient items and every recipe, so a place's stock is the ladder's whichever file holds it
        var smith = Path.Combine(Path.GetDirectoryName(Path.GetFullPath(worldEsm))!, "smithing", "copies.json");
        var ladder = Path.Combine(Path.GetDirectoryName(Path.GetFullPath(esp))!, "items.json");
        var worldItems = File.Exists(smith)
            ? world.Weapons.Select(r => r.FormKey).Concat(world.Armors.Select(r => r.FormKey)).Concat(world.MiscItems.Select(r => r.FormKey))
                .Concat(world.Ammunitions.Select(r => r.FormKey)).Concat(world.Ingredients.Select(r => r.FormKey)).ToHashSet() : new HashSet<FormKey>();
        var worldHas = File.Exists(smith) && JsonDocument.Parse(File.ReadAllText(smith)).RootElement.EnumerateObject()
            .All(kv => worldItems.Contains(ItemLadder.Src(kv.Value.GetString()!)));
        if (worldHas)
        {
            foreach (var kv in JsonDocument.Parse(File.ReadAllText(smith)).RootElement.EnumerateObject())
                if (!kv.Name.StartsWith("new:")) fc.Linked[ItemLadder.Src(kv.Name)] = ItemLadder.Src(kv.Value.GetString()!);
            Console.WriteLine($"items ladder: linked to the world file's copies ({fc.Linked.Count})");
        }
        else if (File.Exists(ladder))
            Console.WriteLine("items ladder: the world file does not carry it yet; written into this plugin: "
                              + ItemLadder.Write(mod, fc, n => fc.Take("copy", n), ladder).line);
        Phase("items ladder");
        var ctx = new Ctx { Mod = mod, Fc = fc, World = world };
        var navOf = new Dictionary<string, (string pid, string raw)>();   // each navmesh written -> the place and bytes
        var madeBy = new Dictionary<FormKey, string>();   // each record of ours -> the place whose plan first made it
        foreach (var r in mod.EnumerateMajorRecords()) madeBy[r.FormKey] = "none (the items ladder)";
        People.Fc = fc;
        ctx.Allowed.UnionWith(Masters.Select(m => ModKey.FromFileName(m)));
        ctx.Allowed.Add(world.ModKey);

        // the WRLD override: its header only; its persistent cell's header; the touched cells' headers
        var noChildren = new Cell.TranslationMask(true) { Persistent = false, Temporary = false, NavigationMeshes = false, Landscape = false };
        var wso = ws.DeepCopy(new Worldspace.TranslationMask(true) { SubCells = false, TopCell = false });
        mod.Worldspaces.Add(wso);
        wso.TopCell = ws.TopCell!.DeepCopy(noChildren);
        var worldCells = new Dictionary<(int, int), ICellGetter>();
        var want = new HashSet<(int, int)>();
        var plans = shards.Select(p => JsonDocument.Parse(File.ReadAllText(p))).ToList();
        foreach (var d in plans) foreach (var c in d.RootElement.GetProperty("cells").EnumerateArray()) want.Add((c.GetProperty("x").GetInt32(), c.GetProperty("y").GetInt32()));
        foreach (var c in C.Cells(ws)) if (c.Grid is { } g && want.Contains((g.Point.X, g.Point.Y))) worldCells[(g.Point.X, g.Point.Y)] = c;
        Phase("read the plans and the world's cells");
        var cells = new Dictionary<(int, int), Cell>();
        Cell Ext(int x, int y)
        {
            if (cells.TryGetValue((x, y), out var c)) return c;
            if (!worldCells.TryGetValue((x, y), out var wc)) throw new InvalidDataException($"cell {x},{y} is not in the world (or not in the plan's cells)");
            return cells[(x, y)] = wc.DeepCopy(noChildren);
        }
        var interiors = new Dictionary<string, Cell>();
        var srcMusic = new Dictionary<string, FormKey>();   // each copied room's source music type, before it is set to ours
        var nvmi = new List<byte[]>();
        int nRefs = 0, nClear = 0, nLand = 0, nNavm = 0;
        var refByKey = new Dictionary<string, PlacedObject>();
        var cleared = new HashSet<FormKey>();
        var sourceCells = new HashSet<(ModKey, FormKey)>();
        var worldRefs = new Dictionary<(int, int), Dictionary<FormKey, (IPlacedGetter rec, bool persistent)>>();
        Dictionary<FormKey, IPlacedGetter>? topRefs = null;

        // which place writes each world navmesh is settled over every plan before any is written: a place's ring takes in
        // cells it leaves as the world has them, and such a copy gives way to a neighbour that did change the cell
        var worldMesh = worldCells.Values.SelectMany(c => c.NavigationMeshes).ToDictionary(m => C.Key(m.FormKey), m => m.Data);
        var navKeys = new Dictionary<string, string>();   // a navmesh record's bytes -> its form key
        foreach (var d in plans)
        {
            var nav = d.RootElement.GetProperty("navmesh");
            var meta = Meta(nav.GetProperty("masters").EnumerateArray().Select(e => e.GetString()!), nav.GetProperty("self").GetString()!);
            NavigationMesh Read(string raw) => NavigationMesh.CreateFromBinary(Frame(Convert.FromBase64String(raw), meta));
            foreach (var n in nav.GetProperty("navm").EnumerateArray())
            {
                var raw = n.GetProperty("record").GetString()!;
                var key = navKeys[raw] = C.Key(Read(raw).FormKey);
                ClaimNav(navOf, key, d.RootElement.GetProperty("place_id").GetString()!, raw,
                         r => worldMesh.TryGetValue(key, out var was) && was is not null && was.Equals(Read(r).Data));
            }
        }
        foreach (var doc in plans)
        {
            var plan = doc.RootElement;
            var pid = plan.GetProperty("place_id").GetString()!;
            // interiors
            foreach (var I in plan.GetProperty("interiors").EnumerateArray())
            {
                var fk = C.Fk(I.GetProperty("fk").GetString()!);
                Cell cell;
                if (I.TryGetProperty("copy", out var cp) && cp.ValueKind == JsonValueKind.Object)
                {
                    var from = C.Fk(cp.GetProperty("cell").GetString()!);
                    var src = C.Interiors(C.Open(cp.GetProperty("plugin").GetString()!)).FirstOrDefault(x => x.FormKey == from)
                        ?? throw new InvalidDataException($"interior {I.GetProperty("space")}: no cell {C.Key(from)} in {cp.GetProperty("plugin")}");
                    // the source refs of this cell as the game shows them: any other plugin whose refs the copy brings, then
                    // each plugin that holds the cell in the source's load order (the plan's `src_plugins`, else the copy's
                    // plugin), a later holder's version of a ref replacing an earlier one's (the load order's winner)
                    var space = I.GetProperty("space").GetString();
                    var holders = plan.GetProperty("refs").EnumerateArray().Where(r => S(r, "space") == space && S(r, "src") is { } k && TryKey(k, out _))
                        .Select(r => { TryKey(S(r, "src")!, out var k); return k.ModKey; });
                    var order = I.TryGetProperty("src_plugins", out var sps) && sps.ValueKind == JsonValueKind.Array && sps.GetArrayLength() > 0
                        ? sps.EnumerateArray().Select(e => ModKey.FromFileName(Path.GetFileName(e.GetString()!))).ToList()
                        : new List<ModKey> { ModKey.FromFileName(Path.GetFileName(cp.GetProperty("plugin").GetString()!)) };
                    foreach (var holder in holders.Where(h => !order.Contains(h)).Distinct().Concat(order).ToList())
                    {
                        if (!sourceCells.Add((holder, from))) continue;
                        ISkyrimModGetter hm;
                        try { hm = C.Open(holder.FileName); } catch (FileNotFoundException) { continue; }
                        foreach (var q in C.Interiors(hm).Where(x => x.FormKey == from).SelectMany(x => x.Persistent.Concat(x.Temporary)).OfType<IPlacedObjectGetter>())
                            ctx.Source[q.FormKey] = q;
                    }
                    cell = (Cell)src.Duplicate(fk, noChildren);
                    srcMusic[I.GetProperty("space").GetString()!] = cell.Music.FormKey;
                    cell.Location.Clear(); cell.EncounterZone.Clear(); cell.Owner.Clear(); cell.Regions = null;
                    ctx.Localize(cell);
                }
                else cell = new Cell(fk, C.Rel) { Flags = Cell.Flag.IsInteriorCell };
                cell.EditorID = I.GetProperty("edid").GetString();
                cell.Name = new TranslatedString(Language.English, I.GetProperty("name").GetString() ?? cell.EditorID);
                if (S(I, "owner") is { } ow) cell.Owner.SetTo(ctx.Link(ow));
                // a room's public flag as the plan sets it (a home or shop private, an inn or barracks public), as Skyrim's towns
                if (I.TryGetProperty("public", out var pub) && pub.ValueKind is JsonValueKind.True or JsonValueKind.False)
                    cell.Flags = pub.GetBoolean() ? cell.Flags | Cell.Flag.PublicArea : cell.Flags & ~Cell.Flag.PublicArea;
                // the room's sky as the plan sets it: false (every room unless its space says true) clears the source's
                // ShowSky and UseSkyLighting and its sky region, so no sun, leaf shadow or sky hole comes into a room
                Sky(cell, I.TryGetProperty("sky", out var sky) && sky.ValueKind == JsonValueKind.True);
                // the room's lighting as its space sets it ("light"); a room whose space names none keeps the source's
                if (I.TryGetProperty("light", out var lt) && lt.ValueKind is JsonValueKind.String or JsonValueKind.Object)
                    Light(cell, lt, ctx.Link);
                // its water as its space sets it ("water"): a height and a water type; a room whose space says none keeps the source's
                if (I.TryGetProperty("water", out var wt) && wt.ValueKind == JsonValueKind.Object) RoomWater(cell, wt, ctx.Link);
                // its Lock List (XILL) as the plan sets it: a form list of the actor bases whose leaving or sleeping relocks
                // the room's owned doors (Skyrim.esm's WhiterunBelethorsGoodsFormList, RiverwoodAlvorsHouseLockList);
                // a copied room keeps no source list
                cell.LockList.Clear();
                if (I.TryGetProperty("lock_list", out var ll) && ll.ValueKind == JsonValueKind.Object)
                {
                    var fl = new FormList(C.Fk(ll.GetProperty("fk").GetString()!), C.Rel) { EditorID = ll.GetProperty("edid").GetString() };
                    foreach (var m in ll.GetProperty("members").EnumerateArray())
                        fl.Items.Add(new FormLink<ISkyrimMajorRecordGetter>(ctx.Link(m.GetString()!)));
                    mod.FormLists.Add(fl);
                    cell.LockList.SetTo(fl.FormKey);
                }
                interiors[I.GetProperty("space").GetString()!] = cell;
                AddInterior(mod, cell);
            }
            // refs
            foreach (var r in plan.GetProperty("refs").EnumerateArray())
            {
                var o = MakeRef(ctx, r);
                refByKey[C.Key(o.FormKey)] = o;
                var space = r.GetProperty("space").GetString()!;
                var persistent = B(r, "persistent");
                if (space == "exterior")
                {
                    var c = r.GetProperty("cell");
                    var cell = Ext(c[0].GetInt32(), c[1].GetInt32());
                    // a persistent ref lives in the world's persistent cell, which has no location: it carries its
                    // cell's location itself (XLRL, as the Creation Kit writes it), so the engine knows where it is
                    // while its cell is not loaded (a load door's destination names its city: ArgoniaDoorNames)
                    if (persistent && !cell.Location.IsNull) o.PersistentLocation.SetTo(cell.Location.FormKey);
                    if (persistent) wso.TopCell.Persistent.Add(o); else cell.Temporary.Add(o);
                }
                else
                {
                    var cell = interiors[space];
                    if (persistent) cell.Persistent.Add(o); else cell.Temporary.Add(o);
                }
                nRefs++;
            }
            RoomsAndPortals(ctx, plan, refByKey);
            RoomLocations(plan, interiors, worldCells);
            RoomMusic(plan, interiors, worldCells, world, srcMusic, ctx, Path.Combine(Path.GetDirectoryName(Path.GetFullPath(esp))!, "music.json"));
            // cleared world refs: the world's ref, Initially Disabled (each once, whatever the plans repeat)
            foreach (var r in plan.GetProperty("clear").EnumerateArray())
            {
                var fk = C.Fk(r.GetProperty("fk").GetString()!);
                var c = r.GetProperty("cell");
                var (x, y) = (c[0].GetInt32(), c[1].GetInt32());
                if (!cleared.Add(fk)) continue;
                if (!worldCells.TryGetValue((x, y), out var wc)) throw new InvalidDataException($"cleared ref {C.Key(fk)}: cell {x},{y} is not in the world (or not in the plan's cells)");
                if (!worldRefs.TryGetValue((x, y), out var inCell))
                {
                    worldRefs[(x, y)] = inCell = new();
                    foreach (var q in wc.Temporary) inCell[q.FormKey] = (q, false);
                    foreach (var q in wc.Persistent) inCell[q.FormKey] = (q, true);
                }
                if (inCell.TryGetValue(fk, out var hit))
                {
                    var copy = (IPlaced)hit.rec.DeepCopy();
                    copy.MajorRecordFlagsRaw |= 0x800;
                    if (hit.persistent) Ext(x, y).Persistent.Add(copy); else Ext(x, y).Temporary.Add(copy);
                }
                else
                {
                    topRefs ??= ws.TopCell!.Persistent.ToDictionary(q => q.FormKey);
                    if (!topRefs.TryGetValue(fk, out var p)) throw new InvalidDataException($"cleared ref {C.Key(fk)} not in cell {x},{y}");
                    var copy = (IPlaced)p.DeepCopy();
                    copy.MajorRecordFlagsRaw |= 0x800;
                    wso.TopCell.Persistent.Add(copy);
                }
                nClear++;
            }
            // land
            foreach (var L in plan.GetProperty("land").EnumerateArray())
            {
                int x = L.GetProperty("x").GetInt32(), y = L.GetProperty("y").GetInt32();
                var cell = Ext(x, y);
                var land = (worldCells[(x, y)].Landscape ?? throw new InvalidDataException($"cell {x},{y}: the world has no LAND to patch")).DeepCopy();
                if (L.TryGetProperty("heights", out var h) && h.ValueKind == JsonValueKind.Object)
                {
                    var d = Convert.FromBase64String(h.GetProperty("deltas").GetString()!);
                    var n = Convert.FromBase64String(h.GetProperty("normals").GetString()!);
                    var hm = new Array2d<sbyte>(33, 33, 0);
                    var nm = new Array2d<P3UInt8>(33, 33, new P3UInt8(0, 0, 0));
                    for (var j = 0; j < 33; j++)
                        for (var i = 0; i < 33; i++)
                        {
                            var p = j * 33 + i;
                            hm[i, j] = unchecked((sbyte)d[p]);
                            nm[i, j] = new P3UInt8(n[3 * p], n[3 * p + 1], n[3 * p + 2]);
                        }
                    land.VertexHeightMap = new LandscapeVertexHeightMap { Offset = (float)h.GetProperty("offset").GetDouble(), HeightMap = hm };
                    land.VertexNormals = nm;
                }
                if (L.TryGetProperty("quads", out var qs) && qs.ValueKind == JsonValueKind.Array)
                {
                    // a quadrant the place's paths repaint: its base and alpha layers replace the world's (build.py plan_paths)
                    if (land.Layers is null) throw new InvalidDataException($"cell {x},{y}: the world LAND has no layers");
                    foreach (var a in qs.EnumerateArray())
                    {
                        var q = (Quadrant)a.GetProperty("quadrant").GetInt32();
                        var alphas = a.GetProperty("layers").EnumerateArray().ToList();
                        if (alphas.Count > 5) throw new InvalidDataException($"cell {x},{y} quadrant {q}: {alphas.Count + 1} land textures (the game shows six)");
                        land.Layers.RemoveAll(z => z.Header!.Quadrant == q);
                        land.Layers.Add(new BaseLayer { Header = new LayerHeader { Texture = new FormLink<ILandscapeTextureGetter>(ctx.Link(a.GetProperty("base").GetString()!)), Quadrant = q, LayerNumber = 0xFFFF } });
                        ushort k = 0;
                        foreach (var l in alphas)
                        {
                            var ad = new ExtendedList<AlphaLayerData>();
                            foreach (var pv in l.GetProperty("alpha").EnumerateArray())
                            {
                                int pos = pv[0].GetInt32();
                                float op = (float)pv[1].GetDouble();
                                if (pos < 0 || pos > 288 || !(op > 0) || op > 1.0001f) throw new InvalidDataException($"cell {x},{y} quadrant {q}: alpha point {pos} = {op}");
                                ad.Add(new AlphaLayerData { Position = (ushort)pos, Opacity = Math.Min(op, 1f) });
                            }
                            land.Layers.Add(new AlphaLayer
                            {
                                Header = new LayerHeader { Texture = new FormLink<ILandscapeTextureGetter>(ctx.Link(l.GetProperty("texture").GetString()!)), Quadrant = q, LayerNumber = k++ },
                                AlphaLayerData = ad,
                            });
                        }
                    }
                }
                // the world's own quadrants carried here keep the same rule as the world file's writer (LandLayers)
                if (land.Layers != null) LandLayers.DropEmpty(land.Layers);
                cell.Landscape = land;
                nLand++;
            }
            // navmesh: the plan's records, written against its masters
            var nav = plan.GetProperty("navmesh");
            var meta = Meta(nav.GetProperty("masters").EnumerateArray().Select(e => e.GetString()!), nav.GetProperty("self").GetString()!);
            foreach (var n in nav.GetProperty("navm").EnumerateArray())
            {
                var raw = n.GetProperty("record").GetString()!;
                if (navOf[navKeys[raw]] != (pid, raw)) continue;   // another place writes this cell's mesh
                var rec = NavigationMesh.CreateFromBinary(Frame(Convert.FromBase64String(raw), meta));
                rec.IsCompressed = true;
                var space = n.GetProperty("space").GetString()!;
                if (space == "exterior") { var c = n.GetProperty("cell"); Ext(c[0].GetInt32(), c[1].GetInt32()).NavigationMeshes.Add(rec); }
                else interiors[space].NavigationMeshes.Add(rec);
                nvmi.Add(Convert.FromBase64String(n.GetProperty("nvmi").GetString()!));
                nNavm++;
                DoorLinks(rec, refByKey);
            }
            // people
            // a place with no people of its own (a proving ground, whose only people are quest refs) plans none
            if (plan.TryGetProperty("people", out var people) && people.ValueKind == JsonValueKind.Object
                && people.TryGetProperty("crime_faction", out _))
                People.Build(ctx, pid, people, refByKey, interiors);
            if (plan.TryGetProperty("foes", out var foes) && foes.ValueKind == JsonValueKind.Object && foes.TryGetProperty("npcs", out _))
                Foes.Build(ctx, foes, interiors);
            if (plan.TryGetProperty("boats", out var boats) && boats.ValueKind == JsonValueKind.Array)
                Boat.Build(ctx, boats);
            if (plan.TryGetProperty("homes", out var homes) && homes.ValueKind == JsonValueKind.Object)
                Homes.Build(ctx, homes);
            if (plan.TryGetProperty("shrines", out var shrines) && shrines.ValueKind == JsonValueKind.Array)
                Shrine.Build(ctx, shrines);
            if (plan.TryGetProperty("own", out var own) && own.ValueKind == JsonValueKind.Array)
                Own.Build(ctx, own);
            if (plan.TryGetProperty("stock", out var stock) && stock.ValueKind == JsonValueKind.Object)
                Stock.Build(ctx, stock);
            foreach (var r in mod.EnumerateMajorRecords()) madeBy.TryAdd(r.FormKey, pid);
            Console.WriteLine($"write: {pid}");
            Phase($"place {pid}");
        }

        // a base copied in from a plugin that is no master (a template of one of ours) carries no levelled list either:
        // its inventory is flattened to the items it gives at level 1, as our own bases' are (decision 0035)
        foreach (var n in mod.Npcs) People.Flatten(n.Items);
        // the names the player reads on a creature and its loot where the author's do not fit (ShownNames.cs)
        ShownNames.Build(mod, world, Path.Combine("newworld", "sources", "ecology", "bindings.json"));
        // the menus' and the ground's model of an armour whose maker's record has only its worn mesh (GroundModels.cs)
        GroundModels.Build(mod, world, Path.Combine("newworld", "sources", "own", "ground_models.json"),
                           Path.Combine("newworld", "sources", "world_formids.json"));
        // the cells into the WRLD override's blocks
        foreach (var g in cells.GroupBy(kv => (kv.Key.Item1 >> 5, kv.Key.Item2 >> 5)))
        {
            var b = new WorldspaceBlock { BlockNumberX = (short)g.Key.Item1, BlockNumberY = (short)g.Key.Item2, GroupType = GroupTypeEnum.ExteriorCellBlock };
            foreach (var sg in g.GroupBy(kv => (kv.Key.Item1 >> 3, kv.Key.Item2 >> 3)))
            {
                var sb = new WorldspaceSubBlock { BlockNumberX = (short)sg.Key.Item1, BlockNumberY = (short)sg.Key.Item2, GroupType = GroupTypeEnum.ExteriorCellSubBlock };
                sb.Items.AddRange(sg.OrderBy(kv => kv.Key).Select(kv => kv.Value));
                b.Items.Add(sb);
            }
            wso.SubCells.Add(b);
        }
        // the NAVI override: our NVMI only (Bethesda's plugins carry only their own and overridden navmeshes' NVMI)
        if (nvmi.Count > 0)
        {
            var meta = Meta(new[] { "Skyrim.esm", world.ModKey.FileName.String }, mod.ModKey.FileName);
            mod.NavigationMeshInfoMaps.Add(NavigationMeshInfoMap.CreateFromBinary(Frame(Navi(nvmi), meta)));
        }
        Phase("blocks and NAVI");
        // every actor base in the plugin, a creature copied in with a base or a hostile place's spawn included: its
        // death item fixed loot (decision 0035), as our own people's are
        foreach (var n in mod.Npcs.ToList()) People.FixDeathItem(mod, ctx.TakeFixed, n);
        LinkWorldCopies(mod, fc.Linked, ctx.Allowed, madeBy);
        if (!idsKept) ids.Save();
        else if (ids.Added.Count > 0) Console.WriteLine($"write: {ids.Added.Count} copied record(s) not in {idsFile} yet: their ids are this write's alone, given for life by main's next write");
        WriteMod(mod, esp, world);
        Phase("write the plugin");
        // which of our records is a copy of which foreign one: the check reads a copied item as its source record
        C.WriteJson(esp + ".copies.json", ctx.Fc.Map.Concat(ctx.Remap).GroupBy(kv => kv.Value).ToDictionary(g => C.Key(g.Key), g => C.Key(g.First().Key)));
        Console.WriteLine($"write: {esp}: {nRefs} refs, {interiors.Count} interiors, {nClear} cleared, {nLand} LAND, {nNavm} NAVM, {cells.Count} cell overrides, {sw.Elapsed.TotalSeconds:F1} s");
        foreach (var n in ctx.Notes) Console.WriteLine($"write: note: {n}");
        return 0;
    }

    /// A room is in the location of the ground it is entered from, as Skyrim's interiors are (a house in Whiterun carries
    /// WhiterunLocation's child or WhiterunLocation itself): the location of the world cell its outside door stands in,
    /// and a room entered only from another room takes that room's. What the map, the save list and a location-change
    /// trigger read as "here". Returns the rooms left with none (no door from the ground leads to them).
    // Skyrim's dungeon music types (Skyrim.esm MUSDungeon, MUSDungeonCave, MUSDungeonFort, MUSDungeonIce, MUSDread): a room
    // copied from a cell playing one of them is a dungeon, and plays the region's exploring music, not the town's
    static readonly HashSet<uint> DungeonMusic = new() { 0x02D4C2, 0x094BDD, 0x05615B, 0x05228A, 0x04DA92 };

    /// Each room of a place plays the new world's own music, never its source cell's (the source's types carry Skyrim's or
    /// King of the Murkmire's tracks, vanilla music the new world keeps out). A room takes the music of the region its
    /// place stands in, as the world's cells list it: the place's own music region (a city or town piece, the region of
    /// highest sound priority) for a home, shop, hall or any room, the world's dungeon type ANW_MUSDungeon (our own dark
    /// pieces) for a room copied from a dungeon. A room whose space names its use (`music`: "place" for a hall, temple or
    /// home made from a dungeon cell, "dungeon" for a dark room made from a house, "hall" for a seat of rule, "tavern"
    /// for an inn or lodge) takes that one instead. A hall plays its place's hall type (ANW_MUSHall_<place>), a tavern its
    /// tavern type (ANW_MUSTavern_<place>; NewWorldMusic.RoomMusic), as Skyrim's jarls' halls play MUSCastle and its inns
    /// MUSTavern while their city's houses play the town's type; while their pieces are still to be made they play the
    /// place's own. A place no music region covers leaves its rooms on the land's type.
    public static void RoomMusic(JsonElement plan, Dictionary<string, Cell> interiors, Dictionary<(int, int), ICellGetter> worldCells,
        ISkyrimModGetter world, Dictionary<string, FormKey> srcMusic, Ctx? ctx = null, string? pieces = null)
    {
        var regions = world.Regions.ToDictionary(r => r.FormKey);
        var spaces = plan.GetProperty("interiors").EnumerateArray().Select(i => i.GetProperty("space").GetString()!).ToHashSet();
        var use = plan.GetProperty("interiors").EnumerateArray()
            .Where(i => i.TryGetProperty("music", out var m) && m.ValueKind == JsonValueKind.String)
            .ToDictionary(i => i.GetProperty("space").GetString()!, i => i.GetProperty("music").GetString()!);
        var found = new List<(int pri, FormKey music)>();
        foreach (var r in plan.GetProperty("refs").EnumerateArray())
        {
            if (S(r, "space") != "exterior" || !r.TryGetProperty("cell", out var c)) continue;
            if (!worldCells.TryGetValue((c[0].GetInt32(), c[1].GetInt32()), out var wc) || wc.Regions is null) continue;
            foreach (var l in wc.Regions)
                if (regions.TryGetValue(l.FormKey, out var rg) && rg.Sounds is { } snd && !snd.Music.IsNull)
                    found.Add((snd.Priority, snd.Music.FormKey));
        }
        if (found.Count == 0) return;
        var place = found.MaxBy(f => f.pri).music;
        var land = world.MusicTypes.FirstOrDefault(m => m.EditorID == "ANW_MUSDungeon")?.FormKey ?? found.MinBy(f => f.pri).music;
        var pidU = plan.GetProperty("place_id").GetString()!.Replace("-", "_");
        FormKey Own(string prefix, string kind) => world.MusicTypes.FirstOrDefault(m => m.EditorID == prefix + pidU)?.FormKey
            ?? (use.ContainsValue(kind) && ctx != null && pieces != null ? OwnMusic(ctx, world, prefix, kind, pidU, pieces) : null) ?? place;
        var hall = Own("ANW_MUSHall_", "hall");
        var tavern = Own("ANW_MUSTavern_", "tavern");
        foreach (var space in spaces)
        {
            if (!interiors.TryGetValue(space, out var cell)) continue;
            var dungeon = use.TryGetValue(space, out var u) ? u == "dungeon"
                : srcMusic.TryGetValue(space, out var sm) && sm.ModKey.FileName == "Skyrim.esm" && DungeonMusic.Contains(sm.ID);
            var kind = use.TryGetValue(space, out var hu) ? hu : null;
            cell.Music.SetTo(dungeon ? land : kind == "hall" ? hall : kind == "tavern" ? tavern : place);
        }
    }

    /// A place's hall or tavern type that the world file was written too early to hold, made in this plugin with its tracks:
    /// a copy of the kind's type of another place of the world file (the priority, the flags and each track's conditions are
    /// one for the kind: NewWorldMusic.RoomMusic), playing this place's made pieces (`pieces`: kind -> place -> slots). A
    /// world file that holds the type is taken first, so nothing is made twice. Null: no pieces, or no type to copy.
    static FormKey? OwnMusic(Ctx ctx, ISkyrimModGetter world, string prefix, string kind, string pidU, string pieces)
    {
        if (!File.Exists(pieces)) return null;
        var slots = JsonDocument.Parse(File.ReadAllText(pieces)).RootElement.TryGetProperty(kind, out var k) && k.TryGetProperty(pidU, out var p)
            ? p.EnumerateArray().Select(x => x.GetString()!).ToList() : [];
        var like = world.MusicTypes.FirstOrDefault(m => m.EditorID?.StartsWith(prefix) == true);
        var first = like?.Tracks?.FirstOrDefault()?.FormKey;
        var track = first is { } f ? world.MusicTracks.FirstOrDefault(t => t.FormKey == f) : null;
        if (slots.Count == 0 || like == null || track?.EditorID is not { } was || !was.StartsWith("ANW_MUS_")) return null;
        var from = was["ANW_MUS_".Length..].Replace("_", "-");
        FormKey Id(string edid) => new(ctx.Mod.ModKey, ctx.Fc.Take("made", $"made:{edid}"));
        var mt = (MusicType)like.Duplicate(Id(prefix + pidU));
        mt.EditorID = prefix + pidU;
        mt.Tracks = new();
        foreach (var slot in slots)
        {
            var edid = "ANW_MUS_" + slot.Replace("-", "_");
            var t = (MusicTrack)track.Duplicate(Id(edid));
            t.EditorID = edid;
            var file = track.TrackFilename?.ToString() ?? "";
            if (!file.Contains(from)) throw new InvalidDataException($"music: {was} plays {file}, not its own slot's file");
            t.TrackFilename = file.Replace(from, slot);
            ctx.Mod.MusicTracks.Add(t);
            mt.Tracks.Add(t.FormKey);
        }
        ctx.Mod.MusicTypes.Add(mt);
        return mt.FormKey;
    }

    public static List<string> RoomLocations(JsonElement plan, Dictionary<string, Cell> interiors, Dictionary<(int, int), ICellGetter> worldCells)
    {
        var spaceOf = new Dictionary<string, string>();
        var refs = plan.GetProperty("refs").EnumerateArray().ToList();
        foreach (var r in refs) if (S(r, "fk") is { } k && S(r, "space") is { } s) spaceOf[k] = s;
        var loc = new Dictionary<string, FormKey>();
        for (var changed = true; changed;)
        {
            changed = false;
            foreach (var r in refs)
            {
                if (!r.TryGetProperty("teleport", out var t) || t.ValueKind != JsonValueKind.Object) continue;
                if (!spaceOf.TryGetValue(t.GetProperty("to").GetString()!, out var room) || room == "exterior" || loc.ContainsKey(room) || !interiors.ContainsKey(room)) continue;
                FormKey here = FormKey.Null;
                if (S(r, "space") == "exterior")
                {
                    var c = r.GetProperty("cell");
                    if (worldCells.TryGetValue((c[0].GetInt32(), c[1].GetInt32()), out var wc) && !wc.Location.IsNull) here = wc.Location.FormKey;
                }
                else if (loc.TryGetValue(S(r, "space")!, out var from)) here = from;
                if (here.IsNull) continue;
                loc[room] = here; interiors[room].Location.SetTo(here); changed = true;
            }
        }
        return [.. interiors.Keys.Where(k => !loc.ContainsKey(k))];
    }

    /// Each load door a navmesh's door triangle names takes that triangle as its navmesh door link (XNDP), as every load
    /// door of Skyrim's does: the door names the mesh and triangle on its own side where its partner's arrival lies.
    /// A door of another plugin (not among our refs) keeps its own.
    public static int DoorLinks(INavigationMeshGetter rec, Dictionary<string, PlacedObject> refByKey)
    {
        var n = 0;
        foreach (var dt in rec.Data?.DoorTriangles ?? [])
        {
            if (!refByKey.TryGetValue(C.Key(dt.Door.FormKey), out var door) || door.TeleportDestination == null) continue;
            door.NavigationDoorLink = new NavigationDoorLink { TeleportMarkerTriangle = dt.TriangleBeforeDoor };
            door.NavigationDoorLink.NavMesh.SetTo(rec.FormKey);
            n++;
        }
        return n;
    }

    public static void AddInterior(SkyrimMod mod, Cell cell)
    {
        var id = (int)cell.FormKey.ID;
        int blk = id % 10, sub = id / 10 % 10;
        var b = mod.Cells.Records.FirstOrDefault(x => x.BlockNumber == blk);
        if (b == null) { b = new CellBlock { BlockNumber = blk, GroupType = GroupTypeEnum.InteriorCellBlock }; mod.Cells.Records.Add(b); }
        var s = b.SubBlocks.FirstOrDefault(x => x.BlockNumber == sub);
        if (s == null) { s = new CellSubBlock { BlockNumber = sub, GroupType = GroupTypeEnum.InteriorCellSubBlock }; b.SubBlocks.Add(s); }
        s.Cells.Add(cell);
    }

    /// A plan row's reference flags: Persistent, Initially Disabled, Visible When Distant (a landmark, which the LOD plan
    /// gives its far levels) and Don't Havok Settle (carried from the source ref that set it).
    public static uint RefFlags(JsonElement r)
    {
        uint flags = 0;
        if (B(r, "persistent")) flags |= 0x400;
        if (B(r, "disabled")) flags |= 0x800;
        if (B(r, "visible_when_distant")) flags |= 0x8000;
        if (B(r, "dont_havok_settle")) flags |= 0x20000000;
        return flags;
    }

    /// flagtest: each row of a plan's refs read to its reference flags, for the build's test.
    public static int FlagTest(string rows)
    {
        using var d = JsonDocument.Parse(rows);
        Console.WriteLine(JsonSerializer.Serialize(d.RootElement.EnumerateArray().Select(RefFlags).ToList()));
        return 0;
    }

    /// A copied room's rooms and portals as its source cell joins them: each portal's two rooms (XPOD), each room
    /// marker's half extents (XMBO), the rooms it sees into (XLRM) and its room data (XRMR), each link turned to our
    /// copy of the source ref. Without them a portal joins nothing and the engine never draws a room the player is not inside.
    /// A link to a source ref the copy does not keep is left out.
    static void RoomsAndPortals(Ctx ctx, JsonElement plan, Dictionary<string, PlacedObject> refByKey)
    {
        var ours = new Dictionary<FormKey, PlacedObject>();
        foreach (var r in plan.GetProperty("refs").EnumerateArray())
            if (S(r, "src") is { } sk && TryKey(sk, out var sfk) && ctx.Source.ContainsKey(sfk)
                && refByKey.TryGetValue(r.GetProperty("fk").GetString()!, out var o))
                ours[sfk] = o;
        foreach (var (sfk, o) in ours)
        {
            var src = ctx.Source[sfk];
            if (src.BoundHalfExtents is { } be) o.BoundHalfExtents = be;
            if (src.Portals is { Count: > 0 } ps)
            {
                o.Portals = new();
                foreach (var p in ps)
                    if (ours.TryGetValue(p.Origin.FormKey, out var a) && ours.TryGetValue(p.Destination.FormKey, out var b))
                    {
                        var q = new Portal(); q.Origin.SetTo(a.FormKey); q.Destination.SetTo(b.FormKey); o.Portals.Add(q);
                    }
            }
            if (src.LinkedRooms is { Count: > 0 } lr)
                foreach (var l in lr)
                    if (ours.TryGetValue(l.FormKey, out var x)) o.LinkedRooms.Add(x.FormKey);
            if (src.RoomPortal is { } rp) o.RoomPortal = rp.DeepCopy();
        }
    }

    static PlacedObject MakeRef(Ctx ctx, JsonElement r)
    {
        var o = new PlacedObject(C.Fk(r.GetProperty("fk").GetString()!), C.Rel);
        var baseKey = r.GetProperty("base").GetString()!;
        o.Base.SetTo(ctx.Base(baseKey));
        o.Placement = new Placement { Position = P(r.GetProperty("pos")), Rotation = P(r.GetProperty("rot")) };
        var sc = r.TryGetProperty("scale", out var s) && s.ValueKind == JsonValueKind.Number ? s.GetSingle() : 1f;
        if (Math.Abs(sc - 1f) > 1e-6) o.Scale = sc;
        o.MajorRecordFlagsRaw = (int)RefFlags(r);
        if (S(r, "edid") is { } ed) o.EditorID = ed;
        if (r.TryGetProperty("teleport", out var t) && t.ValueKind == JsonValueKind.Object)
        {
            o.TeleportDestination = new TeleportDestination { Position = P(t.GetProperty("pos")), Rotation = P(t.GetProperty("rot")) };
            o.TeleportDestination.Door.SetTo(C.Fk(t.GetProperty("to").GetString()!));
        }
        if (S(r, "owner") is { } owner) o.Owner.SetTo(ctx.Link(owner));
        // a lock: its level as a number (the read-back's shape) or {level: number | name, key} (a bundle ref's shape)
        if (r.TryGetProperty("lock", out var lk))
        {
            var lv = lk.ValueKind == JsonValueKind.Object && lk.TryGetProperty("level", out var l2) ? l2 : lk;
            if (lv.ValueKind == JsonValueKind.Number) o.Lock = new LockData { Level = (LockLevel)lv.GetInt32() };
            else if (lv.ValueKind == JsonValueKind.String)
                o.Lock = new LockData { Level = Enum.TryParse<LockLevel>(lv.GetString(), true, out var named) ? named : throw new InvalidDataException($"ref {r.GetProperty("fk")}: lock level {lv} is not a level") };
            if (o.Lock != null && lk.ValueKind == JsonValueKind.Object && S(lk, "key") is { Length: > 0 } key) o.Lock.Key.SetTo(ctx.Link(key));
        }
        // what the source ref itself says of its base, when the base is still the source's
        if (S(r, "src") is { } sk && TryKey(sk, out var sfk) && ctx.Source.TryGetValue(sfk, out var src) && C.Key(src.Base.FormKey) == baseKey)
        {
            o.Radius = src.Radius;
            o.LightData = src.LightData?.DeepCopy();
            if (!src.Emittance.IsNull) ctx.Emit(o, C.Key(src.Emittance.FormKey));
            o.ItemCount = src.ItemCount;
            o.Charge = src.Charge;
            o.IsOpenByDefault = src.IsOpenByDefault;
            o.IsIgnoredBySandbox = src.IsIgnoredBySandbox;
            o.Primitive = src.Primitive?.DeepCopy();
            if (o.Lock is { } ol && src.Lock is { } sl && sl.Level == ol.Level && ol.Key.IsNull)
            {
                ol.Flags = sl.Flags;
                if (!sl.Key.IsNull) ol.Key.SetTo(ctx.Link(C.Key(sl.Key.FormKey)));
            }
        }
        // the same when the row itself says it (a bundle ref's `radius`, `light_data`, `emittance` and `count`): the row
        // over the source
        if (r.TryGetProperty("radius", out var rad) && rad.ValueKind == JsonValueKind.Number) o.Radius = rad.GetSingle();
        if (r.TryGetProperty("light_data", out var ldr) && ldr.ValueKind == JsonValueKind.Object)
        {
            float F(string k) => ldr.TryGetProperty(k, out var v) && v.ValueKind == JsonValueKind.Number ? v.GetSingle() : 0f;
            o.LightData = new LightData { FovOffset = F("fov"), FadeOffset = F("fade"), EndDistanceCap = F("end_cap"), ShadowDepthBias = F("shadow_bias") };
        }
        if (S(r, "emittance") is { Length: > 0 } emk) ctx.Emit(o, emk);
        if (r.TryGetProperty("count", out var cnt) && cnt.ValueKind == JsonValueKind.Number) o.ItemCount = cnt.GetInt32();
        // a row's own primitive (the ref shape's: a collision marker's box, a trigger's volume) over the source's
        if (r.TryGetProperty("primitive", out var prim) && prim.ValueKind == JsonValueKind.Object && prim.TryGetProperty("type", out _)) o.Primitive = C.Primitive(prim);
        if (r.TryGetProperty("linked", out var ln) && ln.ValueKind == JsonValueKind.Array)
            foreach (var l in ln.EnumerateArray())
            {
                var lr = new LinkedReferences();
                lr.Reference.SetTo(ctx.Link(l.GetProperty("ref").GetString()!));
                if (S(l, "keyword") is { Length: > 0 } kw) lr.KeywordOrReference.SetTo(ctx.Link(kw));
                o.LinkedReferences.Add(lr);
            }
        if (S(r, "enable_parent") is { } ep)
        {
            o.EnableParent = new EnableParent(); o.EnableParent.Reference.SetTo(ctx.Link(ep));
            if (S(r, "enable_parent_flags") is { Length: > 0 } epf) o.EnableParent.Flags = Enum.Parse<EnableParent.Flag>(epf);
        }
        return o;
    }

    static bool TryKey(string key, out FormKey fk)
    {
        fk = FormKey.Null;
        var i = key.LastIndexOf(':');
        if (i <= 0 || !ModKey.TryFromFileName(key[..i], out var mk)
            || !uint.TryParse(key[(i + 1)..], System.Globalization.NumberStyles.HexNumber, null, out var id)) return false;
        fk = new FormKey(mk, id);
        return true;
    }

    static byte[] Navi(List<byte[]> nvmi)
    {
        using var subs = new MemoryStream();
        void Sub(string sig, byte[] p)
        {
            if (p.Length > 0xFFFF) { subs.Write(Encoding.ASCII.GetBytes("XXXX")); subs.Write(BitConverter.GetBytes((ushort)4)); subs.Write(BitConverter.GetBytes((uint)p.Length)); subs.Write(Encoding.ASCII.GetBytes(sig)); subs.Write(BitConverter.GetBytes((ushort)0)); }
            else { subs.Write(Encoding.ASCII.GetBytes(sig)); subs.Write(BitConverter.GetBytes((ushort)p.Length)); }
            subs.Write(p);
        }
        Sub("NVER", BitConverter.GetBytes(12u));
        foreach (var m in nvmi) Sub("NVMI", m);
        Sub("NVPP", new byte[8]);
        var body = subs.ToArray();
        using var rec = new MemoryStream();
        rec.Write(Encoding.ASCII.GetBytes("NAVI"));
        rec.Write(BitConverter.GetBytes((uint)body.Length));
        rec.Write(BitConverter.GetBytes(0u));
        rec.Write(BitConverter.GetBytes(0x012FB4u));  // Skyrim.esm (index 0)'s NAVI
        rec.Write(BitConverter.GetBytes(0u));
        rec.Write(BitConverter.GetBytes((ushort)44));
        rec.Write(BitConverter.GetBytes((ushort)0));
        rec.Write(body);
        return rec.ToArray();
    }

    /// Every record of the plugin names the world file's copy of a ladder item (`linked`: source -> the world's copy),
    /// never the source: a record copied from an asset-only plugin (an outfit, a levelled list) may name a ladder item
    /// of that plugin, which the copy's own remap does not reach. Then no link may lead into a plugin that is not a
    /// master: one that does fails the write by name (record, place, key), not in the masters' sort.
    public static void LinkWorldCopies(SkyrimMod mod, IReadOnlyDictionary<FormKey, FormKey> linked, IReadOnlySet<ModKey> allowed,
                                       IReadOnlyDictionary<FormKey, string> madeBy)
    {
        var map = linked.ToDictionary(kv => kv.Key, kv => kv.Value);
        var bad = new List<string>();
        foreach (var r in mod.EnumerateMajorRecords())
        {
            if (map.Count > 0) r.RemapLinks(map);
            foreach (var k in r.EnumerateFormLinks().Select(l => l.FormKey).Where(k => !k.IsNull && k.ModKey != mod.ModKey && !allowed.Contains(k.ModKey)).Distinct())
                bad.Add($"{r.EditorID ?? C.Key(r.FormKey)} ({C.Key(r.FormKey)}, place {(madeBy.TryGetValue(r.FormKey, out var p) ? p : "none (made after the places)")}) links {C.Key(k)}");
        }
        if (bad.Count > 0)
            throw new InvalidDataException($"{bad.Count} link(s) into a plugin that is not a master of {mod.ModKey.FileName}: " + string.Join("; ", bad.Take(20)));
    }

    /// A world navmesh a place's plan carries: true when this place is to write it, false when another is: the one that
    /// already carries the same bytes, or the one that changed the cell where this place's copy is the world's own mesh
    /// (`worlds` of its bytes). Where the earlier copy is the world's own, this place takes the cell over. Throws naming
    /// both places when each changed it, differently.
    public static bool ClaimNav(Dictionary<string, (string pid, string raw)> navOf, string navKey, string pid, string raw,
                                Func<string, bool>? worlds = null)
    {
        if (navOf.TryGetValue(navKey, out var was))
        {
            if (was.raw == raw) { Console.WriteLine($"write: navmesh {navKey}: {pid} carries it as {was.pid} does; written once"); return false; }
            if (worlds?.Invoke(raw) == true) { Console.WriteLine($"write: navmesh {navKey}: {pid} leaves it as the world has it; {was.pid} writes it"); return false; }
            if (worlds?.Invoke(was.raw) != true)
                throw new InvalidDataException($"navmesh {navKey}: {was.pid} and {pid} both change it, differently: a world cell's mesh is changed by one place");
            Console.WriteLine($"write: navmesh {navKey}: {was.pid} leaves it as the world has it; {pid} writes it");
        }
        navOf[navKey] = (pid, raw);
        return true;
    }

    /// A room's sky: without it the cell shows no sky and takes no light from it (Skyrim.esm: UseSkyLighting on one
    /// interior of 590, the open-roofed Labyrinthian maze), and keeps no region's sky and weather.
    public static void Sky(Cell cell, bool sky)
    {
        if (sky) return;
        cell.Flags &= ~(Cell.Flag.ShowSky | Cell.Flag.UseSkyLighting);
        cell.SkyAndWeatherFromRegion.Clear();
    }

    /// A room's water as its space.json "water" sets it: {"height": units in the room's own frame, "type": a WATR form
    /// key}: the one smooth level of a flooded cellar, everything of the room under it wet.
    public static void RoomWater(Cell cell, JsonElement water, Func<string, FormKey> link)
    {
        cell.Flags |= Cell.Flag.HasWater;
        cell.WaterHeight = water.GetProperty("height").GetSingle();
        if (water.TryGetProperty("type", out var t) && t.ValueKind == JsonValueKind.String) cell.Water.SetTo(link(t.GetString()!));
    }

    /// `roomwatertest`: RoomWater on a dry cell made in memory.
    public static int RoomWaterTest()
    {
        var c = new Cell(new FormKey(ModKey.FromFileName("Places.esp"), 0x801), C.Rel) { Flags = Cell.Flag.IsInteriorCell };
        RoomWater(c, JsonDocument.Parse("{\"height\": -590, \"type\": \"Skyrim.esm:000018\"}").RootElement, C.Fk);
        Console.WriteLine(JsonSerializer.Serialize(new { flags = c.Flags.ToString(), height = c.WaterHeight, type = C.Key(c.Water.FormKey) }));
        return 0;
    }

    /// A room's lighting as its space.json "light" sets it, the way Skyrim's rooms take theirs: a lighting template
    /// (a form key string, or "template" in an object) that the cell inherits every field from, and in an object any
    /// of "ambient", "ambients" and "directional" ([r, g, b], 0-255) and "directional_fade" (0-1, how much of the directional light
    /// reaches what it falls on: low is a soft room with faint shadows), written on the cell and no longer inherited.
    public static void Light(Cell cell, JsonElement light, Func<string, FormKey> link)
    {
        var lt = cell.Lighting ??= new CellLighting();
        var tmpl = light.ValueKind == JsonValueKind.String ? light.GetString()
                 : light.TryGetProperty("template", out var t) ? t.GetString() : null;
        if (tmpl != null)
        {
            cell.LightingTemplate.SetTo(link(tmpl));
            lt.Inherits = (CellLighting.Inherit)0x7FF;   // every field from the template, as a room with no lighting of its own
        }
        if (light.ValueKind != JsonValueKind.Object) return;
        static System.Drawing.Color Rgb(JsonElement e) =>
            System.Drawing.Color.FromArgb(e[0].GetInt32(), e[1].GetInt32(), e[2].GetInt32());
        if (light.TryGetProperty("ambient", out var a)) { lt.AmbientColor = Rgb(a); lt.Inherits &= ~CellLighting.Inherit.AmbientColor; }
        // "ambients": {up, down, sides}: what lights a face that looks up, down and to a side (a kit cave's own dim blue)
        if (light.TryGetProperty("ambients", out var six))
        {
            var (up, down, side) = (Rgb(six.GetProperty("up")), Rgb(six.GetProperty("down")), Rgb(six.GetProperty("sides")));
            var c = lt.AmbientColors;
            (c.DirectionalZMinus, c.DirectionalZPlus) = (up, down);   // Z- is what comes down, Z+ what comes up (docs/research/world/nw-02-walk5-atmosphere.md)
            c.DirectionalXPlus = c.DirectionalXMinus = c.DirectionalYPlus = c.DirectionalYMinus = side;
            lt.AmbientColor = side;
            lt.Inherits &= ~CellLighting.Inherit.AmbientColor;
        }
        if (light.TryGetProperty("directional", out var d)) { lt.DirectionalColor = Rgb(d); lt.Inherits &= ~CellLighting.Inherit.DirectionalColor; }
        if (light.TryGetProperty("directional_fade", out var f)) { lt.DirectionalFade = f.GetSingle(); lt.Inherits &= ~CellLighting.Inherit.DirectionalFade; }
    }

    /// `lighttest`: Light on a cell made in memory: a template inherited whole, then a softened room's own fields.
    public static int LightTest()
    {
        var c = new Cell(new FormKey(ModKey.FromFileName("Places.esp"), 0x801), C.Rel) { Flags = Cell.Flag.IsInteriorCell };
        var j = JsonDocument.Parse("{\"template\": \"Skyrim.esm:0A1B2C\", \"ambients\": {\"up\": [26, 40, 44], \"down\": [10, 12, 13], \"sides\": [18, 26, 29]}, \"directional\": [40, 36, 30], \"directional_fade\": 0.2}").RootElement;
        Light(c, j, C.Fk);
        Console.WriteLine(JsonSerializer.Serialize(new { template = C.Key(c.LightingTemplate.FormKey), inherits = (int)c.Lighting!.Inherits,
            directional = new[] { (int)c.Lighting.DirectionalColor.R, c.Lighting.DirectionalColor.G, c.Lighting.DirectionalColor.B },
            fade = c.Lighting.DirectionalFade, above = (int)c.Lighting.AmbientColors.DirectionalZMinus.G }));
        return 0;
    }

    /// `skytest`: Sky on cells made in memory: false clears both flags and the sky region, true keeps them.
    public static int SkyTest()
    {
        Cell Make()
        {
            var c = new Cell(new FormKey(ModKey.FromFileName("Places.esp"), 0x801), C.Rel)
                { Flags = Cell.Flag.IsInteriorCell | Cell.Flag.PublicArea | Cell.Flag.ShowSky | Cell.Flag.UseSkyLighting };
            c.SkyAndWeatherFromRegion.SetTo(new FormKey(ModKey.FromFileName("Skyrim.esm"), 0x123));
            return c;
        }
        var off = Make(); Sky(off, false);
        var on = Make(); Sky(on, true);
        Console.WriteLine(JsonSerializer.Serialize(new { off = off.Flags.ToString(), off_region = off.SkyAndWeatherFromRegion.IsNull,
                                                          on = on.Flags.ToString(), on_region = on.SkyAndWeatherFromRegion.IsNull }));
        return 0;
    }

    /// `navtest`: ClaimNav on keys and bytes made up in memory.
    public static int NavTest()
    {
        var d = new Dictionary<string, (string pid, string raw)>();
        var first = ClaimNav(d, "W.esm:000A", "jal-veesa", "AAAA");
        var same = ClaimNav(d, "W.esm:000A", "reed-sill", "AAAA");
        var other = ClaimNav(d, "W.esm:000B", "reed-sill", "BBBB");
        string failed = "";
        try { ClaimNav(d, "W.esm:000A", "reed-sill", "CCCC"); } catch (InvalidDataException e) { failed = e.Message; }
        // DDDD is the world's own mesh: it gives way whichever place comes first
        bool World(string raw) => raw == "DDDD";
        var yields = ClaimNav(d, "W.esm:000A", "nenria", "DDDD", World);
        ClaimNav(d, "W.esm:000C", "nenria", "DDDD", World);
        var takes = ClaimNav(d, "W.esm:000C", "camp", "EEEE", World);
        string both = "";
        try { ClaimNav(d, "W.esm:000C", "nenria", "FFFF", World); } catch (InvalidDataException e) { both = e.Message; }
        Console.WriteLine(JsonSerializer.Serialize(new { first, same, other, failed, yields, takes, writes = new[] { d["W.esm:000A"].pid, d["W.esm:000C"].pid }, both }));
        return 0;
    }

    /// `linktest`: LinkWorldCopies on a plugin made in memory (no game data): a copied outfit naming a linked ladder
    /// item names the world's copy; one naming an unlinked item of a plugin that is no master fails by name.
    public static int LinkTest()
    {
        var asset = ModKey.FromFileName("Asset.esp"); var world = ModKey.FromFileName("World.esm");
        SkyrimMod Mod(out Outfit o)
        {
            var m = new SkyrimMod(ModKey.FromFileName("Places.esp"), C.Rel);
            o = new Outfit(new FormKey(m.ModKey, 0x801), C.Rel) { EditorID = "ANW_A_Outfit" };
            o.Items = [new FormLink<IOutfitTargetGetter>(new FormKey(asset, 0x900))];
            m.Outfits.Add(o);
            return m;
        }
        var allowed = new HashSet<ModKey> { world };
        var a = Mod(out var oa);
        LinkWorldCopies(a, new Dictionary<FormKey, FormKey> { [new FormKey(asset, 0x900)] = new FormKey(world, 0x123) }, allowed,
                        new Dictionary<FormKey, string> { [oa.FormKey] = "fx" });
        var linked = C.Key(oa.Items![0].FormKey);
        string failed = "";
        var b = Mod(out var ob);
        try { LinkWorldCopies(b, new Dictionary<FormKey, FormKey>(), allowed, new Dictionary<FormKey, string> { [ob.FormKey] = "fx" }); }
        catch (InvalidDataException e) { failed = e.Message; }
        Console.WriteLine(JsonSerializer.Serialize(new { linked, failed }));
        return 0;
    }

    static void WriteMod(SkyrimMod mod, string esp, ISkyrimModGetter world)
    {
        var lo = Masters.Select(m => ModKey.FromFileName(m)).Append(world.ModKey).Append(mod.ModKey).ToList();
        var known = Masters.Select(m => (IModMasterStyledGetter)C.Open(m)).Append(world).ToArray();
        var dir = Path.GetDirectoryName(Path.GetFullPath(esp))!;
        var tmpDir = Path.Combine(dir, ".writing"); Directory.CreateDirectory(tmpDir);
        var tmp = Path.Combine(tmpDir, Path.GetFileName(esp));  // same file name: Mutagen matches it to the mod key
        mod.BeginWrite.ToPath(tmp).WithLoadOrder(lo).WithKnownMasters(known).SingleThread().Write();
        File.Move(tmp, esp, true);
        Directory.Delete(tmpDir);
    }
}
