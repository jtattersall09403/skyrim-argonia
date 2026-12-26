// The new world's three worldspaces (docs/design/worldspaces.md): a relabel step on the finished world file, after
// `nwmap apply`. The plan is <plugin>/worldspaces.json (python -m tools.newworld.worldspaces plan).
//   newworld worldspaces apply <esm> <plan> <mapdir> <data> <form ids registry>
//       each isle's owned cells move to a WRLD of its own, keeping their ids, their LAND's, and every reference's and
//       navmesh's; each one's cell grid, positions, navmesh vertices and bounds, and NAVI entries move by exactly the
//       isle's offset. Persistent references in the isle (map markers) go to the isle's persistent cell. The mainland
//       keeps a scenery copy of each moved cell, and the isle gets one of each mainland cell in its scenery box: a copy
//       is LAND, water and the references whose base makes LOD (lodplan.json's tree, object, lodmodel and own bases),
//       under new ids. Regions the moved cells use are copied for the isle. One border region (flag 0x40, one
//       polygon) is made per worldspace. Nothing is done to a file that already holds the isles.
//   newworld worldspaces applied <esm> <plan>            exit 0 when the file holds the plan's isles
//   newworld worldspaces check <esm> <plan> [<before esm>]   the split read back; with the file before the step, the
//       proof: every record of an isle is the record before it moved by exactly the offset, every other record is unchanged
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Strings;
using Noggog;

static class NewWorldWorldspaces
{
    const SkyrimRelease Rel = SkyrimRelease.SkyrimSE;
    const int CELL = 4096;
    // tools/newworld/idspace.py row `worldspaces`
    public const uint IdBase = 0xE00000, IdEnd = 0xEFFFFF, IdMainBorder = 0xE00000, IdIsleWorld = 0xE00010, IdIsleBlock = 0xE40000,
        IsleBlock = 0x60000, IsleRefs = 0x30000;
    static readonly string[] LodMechs = { "tree", "object", "lodmodel", "own" };

    internal record Isle(int Index, string Id, string Edid, string Name, int X0, int Y0, int X1, int Y1, int Dx, int Dy,
                int[] Scenery, int[] MapBox, List<P2Float> Border);
    internal record Plan(string Main, int[] Limit, List<P2Float> MainBorder, List<Isle> Isles)
    {
        public int Of(int cx, int cy)
        {
            if (cx >= Limit[0] && cx <= Limit[2] && cy >= Limit[1] && cy <= Limit[3]) return -1;
            foreach (var s in Isles) if (cx >= s.X0 && cx <= s.X1 && cy >= s.Y0 && cy <= s.Y1) return s.Index;
            return -1;
        }
    }

    static int[] Ints(JsonElement e) => e.EnumerateArray().Select(v => v.GetInt32()).ToArray();
    static List<P2Float> Poly(JsonElement e) => e.EnumerateArray().Select(p => new P2Float(p[0].GetSingle(), p[1].GetSingle())).ToList();

    internal static Plan Load(string path)
    {
        var r = JsonDocument.Parse(File.ReadAllText(path)).RootElement;
        if (r.GetProperty("schema").GetInt32() != 1) throw new InvalidDataException("worldspaces.json schema must be 1");
        var m = r.GetProperty("mainland");
        var isles = new List<Isle>();
        foreach (var s in r.GetProperty("isles").EnumerateArray())
        {
            var b = Ints(s.GetProperty("box")); var o = Ints(s.GetProperty("offset"));
            isles.Add(new Isle(s.GetProperty("index").GetInt32(), s.GetProperty("id").GetString()!, s.GetProperty("edid").GetString()!,
                s.GetProperty("name").GetString()!, b[0], b[1], b[2], b[3], o[0], o[1], Ints(s.GetProperty("scenery_box")),
                Ints(s.GetProperty("map_box")), Poly(s.GetProperty("border"))));
        }
        if (isles.Count > 2) throw new InvalidDataException("the id space holds two isles");
        return new Plan(m.GetProperty("edid").GetString()!, Ints(m.GetProperty("limit_box")), Poly(m.GetProperty("border")), isles);
    }

    public static int Run(string[] a) => a[0] switch
    {
        "apply" => Apply(a[1], a[2], a[3], a[4], a[5], a.Skip(6).Where(x => x.StartsWith("--boxes=")).Select(x => x["--boxes=".Length..]).FirstOrDefault()),
        "applied" => Applied(a[1], a[2]),
        "check" => Check(a[1], a[2], a.Length > 3 ? a[3] : null),
        "selftest" => SelfTest(),
        _ => throw new ArgumentException("newworld worldspaces apply <esm> <plan> <mapdir> <data> <formids> | applied <esm> <plan> | check <esm> <plan> [<before esm>] | selftest"),
    };

    static int Applied(string esm, string planPath)
    {
        var plan = Load(planPath);
        using var mod = SkyrimMod.CreateFromBinaryOverlay(esm, Rel);
        var have = mod.Worldspaces.Select(w => w.EditorID).ToHashSet();
        return plan.Isles.Count > 0 && plan.Isles.All(s => have.Contains(s.Edid)) ? 0 : 1;
    }

    // A WRLD's bounds (NAM0/NAM9) as Skyrim.esm's worldspaces carry them: the south-west corner of its lowest cell to the
    // north-east corner of its highest (Tamriel: cells x -57..61 -> -57..62), the persistent cell not counted. Mutagen
    // reads and writes them in cells (x4096 on disk); DynDOLOD's Worldspace-Bounds check refuses a span over 512 cells.
    public static (P2Float Min, P2Float Max) CellBounds(IEnumerable<ICellGetter> cells)
    {
        var g = cells.Where(c => c.Grid != null && !c.MajorFlags.HasFlag(Cell.MajorFlag.Persistent)).Select(c => c.Grid!.Point).ToList();
        if (g.Count == 0) throw new InvalidDataException("a worldspace without a grid cell has no bounds");
        return (new P2Float(g.Min(p => p.X), g.Min(p => p.Y)), new P2Float(g.Max(p => p.X) + 1, g.Max(p => p.Y) + 1));
    }

    // The bounds' faults of one worldspace: they must enclose every grid cell it holds; an isle's must be exactly its
    // cells' (the mainland's are its map grid's, NewWorldMap); neither may span more than 256 cells (DynDOLOD's warning).
    public static List<string> BoundsFaults(IWorldspaceGetter w, IEnumerable<ICellGetter> cells, bool exact)
    {
        var (lo, hi) = CellBounds(cells);
        var (a, b) = (w.ObjectBoundsMin, w.ObjectBoundsMax);
        var f = new List<string>();
        if (a.X > lo.X || a.Y > lo.Y || b.X < hi.X || b.Y < hi.Y) f.Add($"{w.EditorID}: bounds {a}..{b} do not enclose its cells {lo}..{hi}");
        else if (exact && (a != lo || b != hi)) f.Add($"{w.EditorID}: bounds {a}..{b} are not its cells' {lo}..{hi}");
        if (b.X - a.X > 256 || b.Y - a.Y > 256) f.Add($"{w.EditorID}: bounds {a}..{b} span more than 256 cells");
        return f;
    }

    // The bounds rule on made-up worldspaces: Tamriel's own numbers, an isle's exact cells, and the faults DynDOLOD refused
    // (the bounds written in units where Mutagen means cells: 4096 times too wide) and a box that misses a cell.
    static int SelfTest()
    {
        var mk = ModKey.FromNameAndExtension("BoundsTest.esm");
        uint id = 0x800;
        Cell C(int x, int y, bool persistent = false) => new(new FormKey(mk, id++), Rel) { Grid = new CellGrid { Point = new P2Int(x, y) }, MajorFlags = persistent ? Cell.MajorFlag.Persistent : 0 };
        Worldspace W(float x0, float y0, float x1, float y1) => new(new FormKey(mk, id++), Rel) { EditorID = "W", ObjectBoundsMin = new P2Float(x0, y0), ObjectBoundsMax = new P2Float(x1, y1) };
        var tam = new[] { C(-57, -43), C(61, 50), C(0, 0, true) };
        var isle = new[] { C(-12, -8), C(3, 7), C(0, 0, true), C(-30, 40, true) };
        var cases = new (string, bool, Worldspace, Cell[], bool)[]
        {
            ("Tamriel's own bounds", true, W(-57, -43, 62, 51), tam, true),
            ("an isle's exact cells", true, W(-12, -8, 4, 8), isle, true),
            ("an isle's bounds in units (the fault)", false, W(-155648, -163840, 147456, 163840), isle, false),
            ("an isle's bounds one cell short", false, W(-12, -8, 3, 8), isle, true),
            ("an isle's bounds wider than its cells", false, W(-13, -8, 4, 8), isle, true),
            ("a mainland's grid wider than its cells", true, W(-14, -8, 4, 8), isle, false),
        };
        var bad = 0;
        foreach (var (name, pass, w, cs, exact) in cases)
        {
            var f = BoundsFaults(w, cs, exact);
            var ok = (f.Count == 0) == pass;
            Console.WriteLine($"  {(ok ? "PASS" : "FAIL")} {name}: {(f.Count == 0 ? "no fault" : string.Join("; ", f))}");
            if (!ok) bad++;
        }
        var (lo, hi) = CellBounds(tam);
        if (lo != new P2Float(-57, -43) || hi != new P2Float(62, 51)) { Console.WriteLine($"  FAIL Tamriel's cells give {lo}..{hi}"); bad++; }
        Console.WriteLine(bad == 0 ? "worldspaces selftest: PASS" : $"worldspaces selftest: {bad} FAIL");
        return bad == 0 ? 0 : 1;
    }

    static IEnumerable<Cell> Cells(Worldspace ws) => ws.SubCells.SelectMany(b => b.Items).SelectMany(sb => sb.Items);

    static void Blocks(Worldspace ws, IEnumerable<Cell> cells)
    {
        ws.SubCells.Clear();
        foreach (var bg in cells.GroupBy(c => (c.Grid!.Point.X >> 5, c.Grid.Point.Y >> 5)).OrderBy(g => g.Key))
        {
            var b = new WorldspaceBlock { BlockNumberX = (short)bg.Key.Item1, BlockNumberY = (short)bg.Key.Item2, GroupType = GroupTypeEnum.ExteriorCellBlock };
            foreach (var sg in bg.GroupBy(c => (c.Grid!.Point.X >> 3, c.Grid.Point.Y >> 3)).OrderBy(g => g.Key))
            {
                var sb = new WorldspaceSubBlock { BlockNumberX = (short)sg.Key.Item1, BlockNumberY = (short)sg.Key.Item2, GroupType = GroupTypeEnum.ExteriorCellSubBlock };
                sb.Items.AddRange(sg.OrderBy(c => c.Grid!.Point.Y).ThenBy(c => c.Grid!.Point.X));
                b.Items.Add(sb);
            }
            ws.SubCells.Add(b);
        }
    }

    static P3Float Add(P3Float p, float dx, float dy) => new(p.X + dx, p.Y + dy, p.Z);

    static void MovePlaced(IPlaced r, float dx, float dy)
    {
        switch (r)
        {
            case PlacedObject o when o.Placement is { } pl: pl.Position = Add(pl.Position, dx, dy); break;
            case PlacedNpc n when n.Placement is { } pl: pl.Position = Add(pl.Position, dx, dy); break;
            case APlacedTrap t when t.Placement is { } pl: pl.Position = Add(pl.Position, dx, dy); break;
            default: throw new InvalidDataException($"a placed record {r.FormKey} of a kind the step cannot move");
        }
    }

    static P3Float? PosOf(IPlacedGetter r) => r switch
    {
        IPlacedObjectGetter o => o.Placement?.Position,
        IPlacedNpcGetter n => n.Placement?.Position,
        IAPlacedTrapGetter t => t.Placement?.Position,
        _ => null,
    };

    static void MoveNavmesh(NavigationMesh n, FormKey ws, int dx, int dy, int cx, int cy)
    {
        var d = n.Data ?? throw new InvalidDataException($"navmesh {n.FormKey} has no data");
        float ux = dx * CELL, uy = dy * CELL;
        if (d.Parent is WorldspaceNavmeshParent wp) { wp.Parent.SetTo(ws); wp.Coordinates = new P2Int16((short)(cx + dx), (short)(cy + dy)); }
        else throw new InvalidDataException($"navmesh {n.FormKey} has no worldspace parent");
        for (var i = 0; i < d.Vertices.Count; i++) d.Vertices[i] = Add(d.Vertices[i], ux, uy);
        d.Min = Add(d.Min, ux, uy); d.Max = Add(d.Max, ux, uy);
    }

    static HashSet<FormKey> LodBases(SkyrimMod mod, string mapDir)
    {
        var res = new HashSet<FormKey>();
        var p = Path.Combine(mapDir, "lodplan.json");
        if (!File.Exists(p)) { Console.WriteLine("  no lodplan.json: scenery is land and water only"); return res; }
        var ours = mod.EnumerateMajorRecords().Where(r => r.EditorID != null && r.FormKey.ModKey == mod.ModKey)
            .GroupBy(r => r.EditorID!).ToDictionary(g => g.Key, g => g.First().FormKey);
        foreach (var b in JsonDocument.Parse(File.ReadAllText(p)).RootElement.GetProperty("bases").EnumerateArray())
        {
            if (!LodMechs.Contains(b.GetProperty("mech").GetString())) continue;
            if (b.GetProperty("key").ValueKind == JsonValueKind.String) res.Add(FormKey.Factory(b.GetProperty("key").GetString()!));
            else if (ours.TryGetValue(b.GetProperty("edid").GetString()!, out var fk)) res.Add(fk);
        }
        return res;
    }

    // a scenery copy of a cell into a worldspace, `dx, dy` cells away: LAND, water and its LOD-making references
    static Cell Scenery(Cell c, int dx, int dy, Func<uint> nextCell, Func<FormKey, uint> nextRef, HashSet<FormKey> lod, ModKey mk)
    {
        var g = c.Grid!.Point;
        var copy = new Cell(new FormKey(mk, nextCell()), Rel)
        {
            Flags = c.Flags, Grid = new CellGrid { Point = new P2Int(g.X + dx, g.Y + dy) },
            WaterHeight = c.WaterHeight, Water = new FormLinkNullable<IWaterGetter>(c.Water.FormKeyNullable),
        };
        if (c.Landscape is { } land) copy.Landscape = (Landscape)land.Duplicate(new FormKey(mk, nextCell()));
        foreach (var r in c.Temporary.OfType<PlacedObject>().Where(r => lod.Contains(r.Base.FormKey)).OrderBy(r => r.FormKey.ID))
        {
            var o = (PlacedObject)r.Duplicate(new FormKey(mk, nextRef(r.FormKey)));
            o.EditorID = null;
            MovePlaced(o, dx * CELL, dy * CELL);
            copy.Temporary.Add(o);
        }
        return copy;
    }

    static Region Border(FormKey key, string edid, FormKey ws, List<P2Float> poly) => new(key, Rel)
    {
        EditorID = edid,
        Worldspace = new FormLinkNullable<IWorldspaceGetter>(ws),
        MajorFlags = Region.MajorFlag.BorderRegion,
        MapColor = System.Drawing.Color.FromArgb(255, 0, 0),
        RegionAreas = new ExtendedList<RegionArea> { new RegionArea { EdgeFallOff = 0, RegionPointListData = new ExtendedList<P2Float>(poly) } },
    };

    static int Apply(string esm, string planPath, string mapDir, string data, string idsPath, string? boxes = null)
    {
        var mod = SkyrimMod.CreateFromBinary(esm, Rel);
        if (!ApplyTo(mod, planPath, mapDir, data, idsPath, boxes)) return 0;
        Save(mod, esm, data, mod.ModHeader.MasterReferences.Select(r => r.Master).Append(mod.ModKey).ToList());
        return 0;
    }

    internal static void Save(SkyrimMod mod, string esm, string data, List<ModKey> lo)
    {
        var dir = Path.GetDirectoryName(Path.GetFullPath(esm))!;
        var tmpDir = Path.Combine(dir, ".writing-worldspaces"); Directory.CreateDirectory(tmpDir);
        var tmp = Path.Combine(tmpDir, Path.GetFileName(esm));
        mod.BeginWrite.ToPath(tmp).WithLoadOrder(lo).WithDataFolder(data).SingleThread().Write();
        File.Move(tmp, esm, true);
        Directory.Delete(tmpDir);
    }

    // the split on a mod in memory (the world writer folds it into its one write: NewWorld.Write --isles); false: the
    // file holds the isles already
    internal static bool ApplyTo(SkyrimMod mod, string planPath, string mapDir, string data, string idsPath, string? boxes = null)
    {
        var plan = Load(planPath);
        var mk = mod.ModKey;
        if (plan.Isles.Any(s => mod.Worldspaces.Any(w => w.EditorID == s.Edid))) { Console.WriteLine("worldspaces: the file holds the isles already"); return false; }
        var main = mod.Worldspaces.Single(w => w.EditorID == plan.Main);
        var clash = mod.EnumerateMajorRecords().FirstOrDefault(r => r.FormKey.ModKey == mk && r.FormKey.ID >= IdBase && r.FormKey.ID <= IdEnd);
        if (clash != null) throw new InvalidDataException($"form id {clash.FormKey} is in the worldspaces' range before the step");
        var ids = FormIds.Load(idsPath);
        var lod = LodBases(mod, mapDir);
        var cells = Cells(main).ToList();
        var byGrid = cells.ToDictionary(c => (c.Grid!.Point.X, c.Grid.Point.Y));
        var mainCells = new List<Cell>();
        var isleWs = new List<Worldspace>();
        var navi = mod.NavigationMeshInfoMaps.SingleOrDefault();
        var moved = new Dictionary<FormKey, Isle>();   // navmesh -> isle
        // the WRLD of an isle: the mainland's own fields, its cells and persistent cell its own
        var subs = main.SubCells.ToList(); var top = main.TopCell;
        main.SubCells.Clear(); main.TopCell = null;
        foreach (var s in plan.Isles)
        {
            var w = (Worldspace)main.Duplicate(new FormKey(mk, IdIsleWorld + 4 * (uint)s.Index));
            w.EditorID = s.Edid;
            w.Name = new TranslatedString(Language.English, s.Name);
            w.TopCell = new Cell(new FormKey(mk, IdIsleWorld + 4 * (uint)s.Index + 1), Rel) { Flags = Cell.Flag.HasWater, Grid = new CellGrid { Point = new P2Int(0, 0) }, MajorFlags = Cell.MajorFlag.Persistent };
            var md = main.MapData!;
            w.MapData = new WorldspaceMap
            {
                UsableDimensions = new P2Int(md.UsableDimensions.X, md.UsableDimensions.X * (s.MapBox[3] - s.MapBox[1] + 1) / Math.Max(1, s.MapBox[2] - s.MapBox[0] + 1)),
                NorthwestCellCoords = new P2Int16((short)s.MapBox[0], (short)s.MapBox[3]),
                SoutheastCellCoords = new P2Int16((short)s.MapBox[2], (short)s.MapBox[1]),
                CameraMinHeight = md.CameraMinHeight, CameraMaxHeight = md.CameraMaxHeight, CameraInitialPitch = md.CameraInitialPitch,
            };
            isleWs.Add(w);
        }
        main.SubCells.AddRange(subs); main.TopCell = top;
        var isleCells = plan.Isles.Select(_ => new List<Cell>()).ToList();
        var cellNext = plan.Isles.Select(s => IdIsleBlock + IsleBlock * (uint)s.Index).ToArray();
        var own = StableIds.Load(Path.GetDirectoryName(Path.GetFullPath(mapDir.TrimEnd('/')))!);     // each far copy has the number it was first given
        uint NextCell(int i) { var v = cellNext[i]++; if (v >= IdIsleBlock + IsleBlock * (uint)i + IsleRefs) throw new InvalidDataException($"isle {i}: cell copies overran"); return v; }
        uint NextRef(int i, FormKey of) => own.Take($"isle{i}", of.ID.ToString("X6"), IdIsleBlock + IsleBlock * (uint)i + IsleRefs, IdIsleBlock + IsleBlock * (uint)(i + 1) - 1);
        var regionCopy = new Dictionary<(int, FormKey), FormKey>();
        // a cell in an isle's worldspace lists the isle's copy of each region its mainland cell lists (its sound, music,
        // weather), whether the cell moved there or is a scenery copy of a mainland cell: a cell inside the isle's border
        // with no region is silent and has no weather of its own
        ExtendedList<IFormLinkGetter<IRegionGetter>> IsleRegions(int i, IEnumerable<IFormLinkGetter<IRegionGetter>> regs)
        {
            var res = new ExtendedList<IFormLinkGetter<IRegionGetter>>();
            foreach (var l in regs)
            {
                var rk = l.FormKey;
                if (!regionCopy.TryGetValue((i, rk), out var ck))
                {
                    var src = mod.Regions[rk];
                    var name = "region:" + (src.EditorID ?? rk.ToString()) + "@" + plan.Isles[i].Id;
                    var copy = (Region)src.Duplicate(new FormKey(mk, ids.Take("region", name)));
                    copy.EditorID = src.EditorID + "_" + plan.Isles[i].Id;
                    copy.Worldspace = new FormLinkNullable<IWorldspaceGetter>(isleWs[i].FormKey);
                    mod.Regions.Add(copy);
                    regionCopy[(i, rk)] = ck = copy.FormKey;
                }
                res.Add(new FormLink<IRegionGetter>(ck));
            }
            return res;
        }
        int nMoved = 0, nMainCopy = 0, nIsleCopy = 0, nRefCopy = 0, nPersist = 0, nNav = 0;
        foreach (var c in cells.OrderBy(c => c.FormKey.ID))
        {
            var (cx, cy) = (c.Grid!.Point.X, c.Grid.Point.Y);
            var i = plan.Of(cx, cy);
            // the isles' scenery: every mainland cell in an isle's scenery box (computed before any cell moves)
            if (i < 0)
                foreach (var s in plan.Isles)
                    if (cx >= s.Scenery[0] && cx <= s.Scenery[2] && cy >= s.Scenery[1] && cy <= s.Scenery[3])
                    {
                        var sc = Scenery(c, s.Dx, s.Dy, () => NextCell(s.Index), of => NextRef(s.Index, of), lod, mk);
                        if (c.Regions is { Count: > 0 } mr) sc.Regions = IsleRegions(s.Index, mr);
                        nIsleCopy++; nRefCopy += sc.Temporary.Count;
                        isleCells[s.Index].Add(sc);
                    }
            if (i < 0) { mainCells.Add(c); continue; }
            var isle = plan.Isles[i];
            // the mainland keeps the isle as scenery
            var keep = Scenery(c, 0, 0, () => NextCell(i), of => NextRef(i, of), lod, mk);
            nMainCopy++; nRefCopy += keep.Temporary.Count;
            mainCells.Add(keep);
            // the cell itself moves, every id kept
            foreach (var r in c.Temporary) MovePlaced(r, isle.Dx * CELL, isle.Dy * CELL);
            foreach (var r in c.Persistent) MovePlaced(r, isle.Dx * CELL, isle.Dy * CELL);
            foreach (var n in c.NavigationMeshes) { MoveNavmesh(n, isleWs[i].FormKey, isle.Dx, isle.Dy, cx, cy); moved[n.FormKey] = isle; nNav++; }
            c.Grid.Point = new P2Int(cx + isle.Dx, cy + isle.Dy);
            if (c.Regions is { } regs) c.Regions = IsleRegions(i, regs);
            isleCells[i].Add(c);
            nMoved++;
        }
        own.Save();
        // persistent references (map markers) by the cell their position lies in
        foreach (var r in main.TopCell!.Persistent.ToList())
        {
            if (PosOf(r) is not { } p) continue;
            var i = plan.Of((int)Math.Floor(p.X / CELL), (int)Math.Floor(p.Y / CELL));
            if (i < 0) continue;
            main.TopCell.Persistent.Remove(r);
            MovePlaced(r, plan.Isles[i].Dx * CELL, plan.Isles[i].Dy * CELL);
            isleWs[i].TopCell!.Persistent.Add(r);
            nPersist++;
        }
        // the navmesh: no edge link across a worldspace's edge; the NAVI's entries go with their navmeshes
        // A link across is cut (the triangle's edge left open, as at a world's edge) and counted: the province's straits
        // are water, so it cuts none there; the small world's test isle is joined land, so it cuts its seam.
        int nCut = 0;
        bool Across(FormKey a, FormKey b) { moved.TryGetValue(a, out var x); moved.TryGetValue(b, out var y); return b.ModKey == mk && x != y; }
        foreach (var c in cells) foreach (var n in c.NavigationMeshes)
        {
            var d = n.Data!;
            if (!d.EdgeLinks.Any(e => Across(n.FormKey, e.Mesh.FormKey))) continue;
            var keep = new List<int>(); var map = new Dictionary<int, int>();
            for (var k = 0; k < d.EdgeLinks.Count; k++)
                if (!Across(n.FormKey, d.EdgeLinks[k].Mesh.FormKey)) { map[k] = keep.Count; keep.Add(k); } else nCut++;
            foreach (var t in d.Triangles)
            {
                var f = Convert.ToInt32(t.Flags);
                short Fix(short v, int bit)
                {
                    if ((f & bit) == 0) return v;
                    if (map.TryGetValue(v, out var nv)) return (short)nv;
                    f &= ~bit; return -1;
                }
                t.EdgeLink_0_1 = Fix(t.EdgeLink_0_1, 1); t.EdgeLink_1_2 = Fix(t.EdgeLink_1_2, 2); t.EdgeLink_2_0 = Fix(t.EdgeLink_2_0, 4);
                t.Flags = (dynamic)Enum.ToObject(t.Flags.GetType(), f);
            }
            var kept = keep.Select(k => d.EdgeLinks[k]).ToList();
            d.EdgeLinks.Clear(); d.EdgeLinks.AddRange(kept);
        }
        if (navi != null)
            foreach (var mi in navi.MapInfos)
            {
                mi.MergedTo.RemoveWhere(l => Across(mi.NavigationMesh.FormKey, l.FormKey));
                mi.PreferredMerges.RemoveWhere(l => Across(mi.NavigationMesh.FormKey, l.FormKey));
            }
        if (navi != null)
            foreach (var mi in navi.MapInfos)
                if (moved.TryGetValue(mi.NavigationMesh.FormKey, out var s))
                {
                    if (mi.Parent is not NavigationMapInfoWorldParent wp) throw new InvalidDataException($"NAVI entry of {mi.NavigationMesh.FormKey} has no worldspace parent");
                    wp.ParentWorldspace.SetTo(isleWs[s.Index].FormKey);
                    wp.ParentWorldspaceCoord = new P2Int16((short)(wp.ParentWorldspaceCoord.X + s.Dx), (short)(wp.ParentWorldspaceCoord.Y + s.Dy));
                    mi.Point = Add(mi.Point, s.Dx * CELL, s.Dy * CELL);
                }
        // borders, as Skyrim.esm's BorderRegionSkyrim and Dragonborn's DLC2SolstheimBorderRegion
        mod.Regions.Add(Border(new FormKey(mk, IdMainBorder), plan.Main + "BorderRegion", main.FormKey, plan.MainBorder));
        foreach (var s in plan.Isles) mod.Regions.Add(Border(new FormKey(mk, IdIsleWorld + 4 * (uint)s.Index + 2), s.Edid + "BorderRegion", isleWs[s.Index].FormKey, s.Border));
        Blocks(main, mainCells);
        foreach (var s in plan.Isles)
        {
            var w = isleWs[s.Index];
            Blocks(w, isleCells[s.Index]);
            (w.ObjectBoundsMin, w.ObjectBoundsMax) = CellBounds(isleCells[s.Index]);
            mod.Worldspaces.Add(w);
        }
        Console.WriteLine($"  region areas: {RegionAreas.Lay(mod)} row runs of cells, the isles' copies drawn on their own cells");
        if (boxes != null)   // the borders listed in their cells by this writer, which holds the world (no second load)
        {
            var (bAdd, bRem, bList, bCloud, bPan) = NewWorldBorders.ApplyTo(mod, NewWorldBorders.LoadBoxes(boxes));
            Console.WriteLine($"  borders: {bAdd} cells given their border, {bRem} cleared; {bList} cells list a border; {bCloud} blank map clouds; {bPan} map pan boxes");
        }
        ids.Save();
        Console.WriteLine($"worldspaces apply: {plan.Isles.Count} isles; {nMoved} cells moved with {nNav} navmeshes and {nPersist} persistent references; scenery: {nMainCopy} cells kept on the mainland, {nIsleCopy} copied to the isles, {nRefCopy} LOD references copied; {regionCopy.Count} regions copied; {nCut} navmesh links across an edge cut; 1 + {plan.Isles.Count} borders");
        return true;
    }

    // ---- the read-back and the proof --------------------------------------------------------------------------------

    static bool Same(float a, float b) => a == b || Math.Abs(a - b) <= Math.Max(Math.Abs(a), Math.Abs(b)) * 6e-8f;

    static int Check(string esm, string planPath, string? before)
    {
        var plan = Load(planPath);
        using var mod = SkyrimMod.CreateFromBinaryOverlay(esm, Rel);
        var fails = new List<string>();
        var mk = mod.ModKey;
        var wsBy = mod.Worldspaces.ToDictionary(w => w.EditorID ?? "", w => w);
        if (!wsBy.ContainsKey(plan.Main)) fails.Add($"no {plan.Main}");
        foreach (var s in plan.Isles) if (!wsBy.ContainsKey(s.Edid)) fails.Add($"no {s.Edid}");
        if (fails.Count > 0) { foreach (var f in fails) Console.WriteLine("  FAIL " + f); return 1; }
        var borders = mod.Regions.Where(r => r.MajorFlags.HasFlag(Region.MajorFlag.BorderRegion)).ToDictionary(r => r.Worldspace.FormKey, r => r);
        foreach (var (name, w) in wsBy)
        {
            var ok = borders.TryGetValue(w.FormKey, out var b) && b.RegionAreas.Count == 1 && b.RegionAreas[0].RegionPointListData.Count >= 4;
            Console.WriteLine($"  {(ok ? "PASS" : "FAIL")} {name} has one border region: {(ok ? b!.RegionAreas[0].RegionPointListData.Count : 0)} points");
            if (!ok) fails.Add($"{name} border");
        }
        // a scenery cell lists its border (NewWorldBorders) and its worldspace's copies of its mainland cell's regions
        // (their sound, music and weather); the regions row below holds each to the cell's own worldspace
        int life = 0, regionsBad = 0;
        var cellsOf = wsBy.ToDictionary(kv => kv.Key, kv => kv.Value.SubCells.SelectMany(x => x.Items).SelectMany(x => x.Items).ToList());
        foreach (var (name, cs) in cellsOf)
            foreach (var c in cs)
            {
                var scenery = c.FormKey.ID >= IdBase && c.FormKey.ID <= IdEnd;
                if (scenery && (c.Temporary.Any(r => r is IPlacedNpcGetter) || c.NavigationMeshes.Count > 0)) life++;
                foreach (var rl in c.Regions ?? [])
                    if (mod.Regions.TryGetValue(rl.FormKey, out var rg) && rg.Worldspace.FormKey != wsBy[name].FormKey) regionsBad++;
            }
        Console.WriteLine($"  {(life == 0 ? "PASS" : "FAIL")} scenery cells hold no actor or navmesh: {life} do");
        Console.WriteLine($"  {(regionsBad == 0 ? "PASS" : "FAIL")} every cell's regions name its own worldspace: {regionsBad} do not");
        if (life > 0) fails.Add("scenery life"); if (regionsBad > 0) fails.Add("regions");
        foreach (var (name, w) in wsBy)
        {
            var bf = BoundsFaults(w, cellsOf[name], name != plan.Main);
            Console.WriteLine($"  {(bf.Count == 0 ? "PASS" : "FAIL")} {name}: bounds (NAM0/NAM9, cells) {w.ObjectBoundsMin}..{w.ObjectBoundsMax} {(bf.Count == 0 ? "enclose its cells" : string.Join("; ", bf))}");
            fails.AddRange(bf);
        }
        foreach (var s in plan.Isles)
        {
            var cs = cellsOf[s.Edid];
            var bad = cs.Where(c => c.FormKey.ID < IdBase || c.FormKey.ID > IdEnd).Count(c => plan.Of(c.Grid!.Point.X - s.Dx, c.Grid.Point.Y - s.Dy) != s.Index);
            var mine = cs.Count(c => c.FormKey.ID < IdBase || c.FormKey.ID > IdEnd);
            Console.WriteLine($"  {(bad == 0 && mine > 0 ? "PASS" : "FAIL")} {s.Edid}: {mine} cells of its own, {cs.Count - mine} scenery, {bad} own cells outside its box; {wsBy[s.Edid].TopCell?.Persistent.Count ?? 0} persistent references");
            if (bad > 0 || mine == 0) fails.Add(s.Edid + " cells");
        }
        if (mod.NavigationMeshInfoMaps.FirstOrDefault() is { } navi)
        {
            var navWs = new Dictionary<FormKey, FormKey>();
            foreach (var (name, cs) in cellsOf) foreach (var c in cs) foreach (var n in c.NavigationMeshes) navWs[n.FormKey] = wsBy[name].FormKey;
            var wrong = navi.MapInfos.Count(m => !navWs.TryGetValue(m.NavigationMesh.FormKey, out var w) || m.Parent is not INavigationMapInfoWorldParentGetter wp || wp.ParentWorldspace.FormKey != w);
            Console.WriteLine($"  {(wrong == 0 ? "PASS" : "FAIL")} every NAVI entry names its navmesh's worldspace: {wrong} do not");
            if (wrong > 0) fails.Add("navi");
        }
        if (before != null) fails.AddRange(Prove(mod, before, plan));
        Console.WriteLine(fails.Count == 0 ? "worldspaces check: PASS" : $"worldspaces check: FAIL ({string.Join("; ", fails.Take(5))})");
        return fails.Count == 0 ? 0 : 1;
    }

    // every record of the file before the step: in an isle, the same record moved by exactly the isle's offset;
    // anywhere else, the same record
    static List<string> Prove(ISkyrimModGetter after, string beforePath, Plan plan)
    {
        var fails = new List<string>();
        using var before = SkyrimMod.CreateFromBinaryOverlay(beforePath, Rel);
        var main = before.Worldspaces.Single(w => w.EditorID == plan.Main);
        var afterCells = after.Worldspaces.SelectMany(w => w.SubCells.SelectMany(b => b.Items).SelectMany(sb => sb.Items).Select(c => (w, c)))
            .Where(t => t.c.FormKey.ID < IdBase || t.c.FormKey.ID > IdEnd).ToDictionary(t => t.c.FormKey, t => t);
        int cellsSame = 0, cellsMoved = 0, refsSame = 0, refsMoved = 0, navMoved = 0, exactMoves = 0, ulpMoves = 0;
        foreach (var c in main.SubCells.SelectMany(b => b.Items).SelectMany(sb => sb.Items))
        {
            if (!afterCells.TryGetValue(c.FormKey, out var t)) { fails.Add($"cell {c.FormKey} is gone"); continue; }
            var i = plan.Of(c.Grid!.Point.X, c.Grid.Point.Y);
            var (dx, dy) = i < 0 ? (0, 0) : (plan.Isles[i].Dx, plan.Isles[i].Dy);
            var want = i < 0 ? plan.Main : plan.Isles[i].Edid;
            if (t.w.EditorID != want) fails.Add($"cell {c.FormKey} in {t.w.EditorID}, not {want}");
            var g = t.c.Grid!.Point;
            if (g.X != c.Grid.Point.X + dx || g.Y != c.Grid.Point.Y + dy) fails.Add($"cell {c.FormKey} at {g}, not moved by ({dx}, {dy})");
            if (!(t.c.Landscape?.Equals(c.Landscape) ?? c.Landscape == null)) fails.Add($"cell {c.FormKey}'s LAND differs");
            if (i < 0) cellsSame++; else cellsMoved++;
            var afterRefs = t.c.Temporary.Concat(t.c.Persistent).ToDictionary(r => r.FormKey);
            foreach (var r in c.Temporary.Concat(c.Persistent))
            {
                if (!afterRefs.TryGetValue(r.FormKey, out var ar)) { fails.Add($"reference {r.FormKey} is gone from its cell"); continue; }
                var p0 = PosOf(r); var p1 = PosOf(ar);
                if (p0 is not { } a || p1 is not { } b) continue;
                var ex = a.X + dx * CELL; var ey = a.Y + dy * CELL;
                if (b.X == ex && b.Y == ey && b.Z == a.Z) exactMoves += i < 0 ? 0 : 1;
                else if (Same(b.X, ex) && Same(b.Y, ey) && b.Z == a.Z) ulpMoves++;
                else fails.Add($"reference {r.FormKey} at {b}, not {a} moved by ({dx}, {dy}) cells");
                if (i < 0) refsSame++; else refsMoved++;
            }
            var an = t.c.NavigationMeshes.ToDictionary(n => n.FormKey);
            foreach (var n in c.NavigationMeshes)
            {
                if (!an.TryGetValue(n.FormKey, out var m)) { fails.Add($"navmesh {n.FormKey} is gone"); continue; }
                var v0 = n.Data!.Vertices; var v1 = m.Data!.Vertices;
                if (v0.Count != v1.Count || v0.Zip(v1).Any(z => !Same(z.Second.X, z.First.X + dx * CELL) || !Same(z.Second.Y, z.First.Y + dy * CELL) || z.Second.Z != z.First.Z))
                    fails.Add($"navmesh {n.FormKey}'s vertices are not moved by ({dx}, {dy})");
                if (n.Data.Triangles.Count != m.Data.Triangles.Count) fails.Add($"navmesh {n.FormKey}'s triangles differ");
                if (i >= 0) navMoved++;
            }
        }
        // every record that is not a world's is held byte for byte by `python -m tools.newworld.worldspaces others`
        Console.WriteLine($"  {(fails.Count == 0 ? "PASS" : "FAIL")} the relabel's proof: {cellsMoved} cells, {refsMoved} references and {navMoved} navmeshes moved by exactly the isle's offset " +
                          $"({exactMoves} positions exact, {ulpMoves} within a float32 step); {cellsSame} cells and {refsSame} references unchanged; {fails.Count} faults");
        foreach (var f in fails.Take(10)) Console.WriteLine("    " + f);
        return fails;
    }
}
