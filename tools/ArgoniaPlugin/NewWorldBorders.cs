// The worldspaces' borders as the engine reads them (docs/design/worldspaces.md, "Borders"), and the world map's cloud.
// A border region (REGN flag 0x40) is listed in the region list (XCLR) of every exterior cell of its worldspace whose
// square meets the inside of the border's polygon (an overlap of more than nothing: a cell whose square only touches
// the line from outside is not listed). That is Bethesda's rule, measured: Skyrim.esm's Tamriel lists
// BorderRegionSkyrim in exactly the 5610 of its 11186 cells that meet the inside of the border, Dragonborn.esm's
// Solstheim lists DLC2SolstheimBorderRegion in exactly 599 of 34557, and no other cell lists either. A cell that does
// not list the border is outside it to the game: the player cannot walk in it ("You cannot go that way").
// The world map's cloud is the worldspace's cloud model (WRLD MODL), drawn by the map at the world's origin; a
// worldspace without one gets the game's Meshes\Sky\SkyrimWorldMapCloudBank.nif, a disc of cloud 111 cells in radius
// cut clear only over Skyrim's own outline. Each of our worldspaces names King of the Murkmire's blank cloud bank (an
// empty model, as that mod's own Black Marsh worldspace does), so the map draws no cloud over our land.
//   nwborders apply <esm> <data>        list each border in the cells the rule names and in no other, and give each
//                                       worldspace the blank cloud model; a file already so is left as it is (not
//                                       written): the step is a patch, run again it changes nothing
//   nwborders check <esm> [<plugin>...] the rule read back from the file; every worldspace's cloud model the blank
//                                       one; every marker the game moves the player to (the start, the travel
//                                       power's targets, the map markers, those of the plugins named, read over the
//                                       file) inside its worldspace's border and bounds
//   Both take `--boxes=<map-boxes.json>` (tools/newworld/border.py writes it from worldspaces.json): each worldspace's map pan
//   box (WRLD MNAM NW and SE cells); apply writes it, check fails where the file's differs.
//   nwborders bethesda <data>           the rule measured on Skyrim.esm and Dragonborn.esm: PASS when it names
//                                       exactly the cells Bethesda listed (5610 and 599)
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Noggog;

static class NewWorldBorders
{
    const SkyrimRelease Rel = SkyrimRelease.SkyrimSE;
    const double CELL = 4096;
    // the markers the game moves a player to: XMarkerHeading (the start, a door's arrival), COCMarkerHeading (the
    // travel power's targets), MapMarker
    static readonly uint[] MarkerBases = { 0x34, 0x32, 0x10 };
    // the blank world map cloud bank (a lone BSFadeNode, no shape), loose in King of the Murkmire in the NewWorld profile
    public const string CloudModel = @"sky\blankworldmapcloudbank.nif";
    static bool Blank(IWorldspaceGetter w) => string.Equals(w.CloudModel?.File.DataRelativePath.Path, @"meshes\" + CloudModel, StringComparison.OrdinalIgnoreCase)
                                              || string.Equals(w.CloudModel?.File.GivenPath, CloudModel, StringComparison.OrdinalIgnoreCase);

    public static int Run(string[] all)
    {
        var a = all.Where(x => !x.StartsWith("--boxes=")).ToArray();
        var boxes = all.Where(x => x.StartsWith("--boxes=")).Select(x => x["--boxes=".Length..]).FirstOrDefault();
        return Dispatch(a, boxes);
    }

    // worldspace editor id -> (NW x, NW y, SE x, SE y), from the boxes json
    public static Dictionary<string, int[]> LoadBoxes(string? path)
    {
        var d = new Dictionary<string, int[]>();
        if (path is null) return d;
        foreach (var p in JsonDocument.Parse(File.ReadAllText(path)).RootElement.EnumerateObject())
            d[p.Name] = new[] { p.Value.GetProperty("nw")[0].GetInt32(), p.Value.GetProperty("nw")[1].GetInt32(),
                                p.Value.GetProperty("se")[0].GetInt32(), p.Value.GetProperty("se")[1].GetInt32() };
        return d;
    }

    static bool BoxIs(IWorldspaceGetter w, int[] b) =>
        w.MapData is { } m && m.NorthwestCellCoords.X == b[0] && m.NorthwestCellCoords.Y == b[1] && m.SoutheastCellCoords.X == b[2] && m.SoutheastCellCoords.Y == b[3];

    static int Dispatch(string[] a, string? boxes) => a[0] switch
    {
        "apply" => Apply(a[1], a[2], LoadBoxes(boxes)),
        "check" => Check(a[1], a[2..], LoadBoxes(boxes)),
        "bethesda" => Bethesda(a[1]),
        "selftest" => SelfTest(),
        _ => throw new ArgumentException("nwborders apply <esm> <data> | check <esm> [<plugin>...] | bethesda <data> | selftest"),
    };

    // ---- the geometry ------------------------------------------------------------------------------------------------

    // The area the polygon and the cell's square share (Sutherland-Hodgman: the polygon clipped by the square's four sides).
    public static double Overlap(IReadOnlyList<P2Float> poly, int gx, int gy)
    {
        double x0 = gx * CELL, y0 = gy * CELL, x1 = x0 + CELL, y1 = y0 + CELL;
        var p = poly.Select(v => (X: (double)v.X, Y: (double)v.Y)).ToList();
        foreach (var (inside, cut) in new (Func<(double X, double Y), bool>, Func<(double X, double Y), (double X, double Y), (double X, double Y)>)[]
        {
            (v => v.X >= x0, (a, b) => (x0, a.Y + (b.Y - a.Y) * (x0 - a.X) / (b.X - a.X))),
            (v => v.X <= x1, (a, b) => (x1, a.Y + (b.Y - a.Y) * (x1 - a.X) / (b.X - a.X))),
            (v => v.Y >= y0, (a, b) => (a.X + (b.X - a.X) * (y0 - a.Y) / (b.Y - a.Y), y0)),
            (v => v.Y <= y1, (a, b) => (a.X + (b.X - a.X) * (y1 - a.Y) / (b.Y - a.Y), y1)),
        })
        {
            if (p.Count == 0) break;
            var q = new List<(double X, double Y)>();
            for (var i = 0; i < p.Count; i++)
            {
                var cur = p[i]; var prev = p[(i + p.Count - 1) % p.Count];
                bool ci = inside(cur), pi = inside(prev);
                if (ci) { if (!pi) q.Add(cut(prev, cur)); q.Add(cur); }
                else if (pi) q.Add(cut(prev, cur));
            }
            p = q;
        }
        double s = 0;
        for (var i = 0; i < p.Count; i++) { var u = p[i]; var v = p[(i + 1) % p.Count]; s += u.X * v.Y - v.X * u.Y; }
        return Math.Abs(s) / 2;
    }

    // Whether the polygon's line meets the closed square (a touch from outside counts).
    static bool Touches(IReadOnlyList<P2Float> poly, int gx, int gy)
    {
        double x0 = gx * CELL, y0 = gy * CELL, x1 = x0 + CELL, y1 = y0 + CELL;
        for (var i = 0; i < poly.Count; i++)
        {
            var a = poly[i]; var b = poly[(i + 1) % poly.Count];
            double t0 = 0, t1 = 1, dx = b.X - a.X, dy = b.Y - a.Y;
            bool Clip(double p, double q)
            {
                if (p == 0) return q >= 0;
                var r = q / p;
                if (p < 0) { if (r > t1) return false; if (r > t0) t0 = r; }
                else { if (r < t0) return false; if (r < t1) t1 = r; }
                return true;
            }
            if (Clip(-dx, a.X - x0) && Clip(dx, x1 - a.X) && Clip(-dy, a.Y - y0) && Clip(dy, y1 - a.Y)) return true;
        }
        return false;
    }

    public static bool Inside(IReadOnlyList<P2Float> poly, double x, double y)
    {
        var c = false;
        for (int i = 0, j = poly.Count - 1; i < poly.Count; j = i++)
            if ((poly[i].Y > y) != (poly[j].Y > y) && x < (poly[j].X - poly[i].X) * (y - poly[i].Y) / (poly[j].Y - poly[i].Y) + poly[i].X) c = !c;
        return c;
    }

    // The rule: the cell lists the border when its square shares more than nothing with the polygon's inside.
    public static bool Listed(IReadOnlyList<P2Float> poly, int gx, int gy) => Overlap(poly, gx, gy) > 1e-3;

    // ---- the file ----------------------------------------------------------------------------------------------------

    static IEnumerable<T> CellsOf<T>(IWorldspaceGetter w) where T : class, ICellGetter =>
        w.SubCells.SelectMany(b => b.Items).SelectMany(sb => sb.Items).OfType<T>().Where(c => c.Grid != null && !c.MajorFlags.HasFlag(Cell.MajorFlag.Persistent));

    static List<(IRegionGetter Region, IReadOnlyList<P2Float> Poly)> Borders(ISkyrimModGetter mod, FormKey ws) =>
        mod.Regions.Where(r => r.MajorFlags.HasFlag(Region.MajorFlag.BorderRegion) && r.Worldspace.FormKey == ws)
            .Select(r => (r, (IReadOnlyList<P2Float>)r.RegionAreas.SelectMany(x => x.RegionPointListData).ToList())).ToList();

    // What Apply would change, read through the overlay (no mutable copy of the world): the border stage's run over a
    // file its writer already gave the lists loads nothing whole (2026-12-18: the mutable read held 6.3 GB to write nothing).
    static int Due(ISkyrimModGetter mod, Dictionary<string, int[]> boxes)
    {
        int due = 0;
        foreach (var w in mod.Worldspaces)
        {
            if (!Blank(w)) due++;
            if (w.EditorID is { } id && boxes.TryGetValue(id, out var bx) && !BoxIs(w, bx)) due++;
            foreach (var (r, poly) in Borders(mod, w.FormKey))
                foreach (var c in CellsOf<ICellGetter>(w))
                    if (Listed(poly, c.Grid!.Point.X, c.Grid.Point.Y) != (c.Regions?.Any(l => l.FormKey == r.FormKey) ?? false)) due++;
        }
        return due;
    }

    static int Apply(string esm, string data, Dictionary<string, int[]> boxes)
    {
        int listedNow;
        using (var ro = SkyrimMod.CreateFromBinaryOverlay(esm, Rel))
        {
            if (Due(ro, boxes) == 0)
            {
                listedNow = ro.Worldspaces.Sum(w => Borders(ro, w.FormKey).Sum(b => CellsOf<ICellGetter>(w).Count(c => Listed(b.Poly, c.Grid!.Point.X, c.Grid.Point.Y))));
                Console.WriteLine($"nwborders apply: every border is listed in its {listedNow} cells already and every map cloud is blank and every map pan box is as planned; the file is left as it is");
                return 0;
            }
        }
        var mod = SkyrimMod.CreateFromBinary(esm, Rel);
        var (added, removed, listed, clouds, panned) = ApplyTo(mod, boxes);
        if (added + removed + clouds + panned == 0)
        {
            Console.WriteLine($"nwborders apply: every border is listed in its {listed} cells already and every map cloud is blank and every map pan box is as planned; the file is left as it is");
            return 0;
        }
        var lo = mod.ModHeader.MasterReferences.Select(m => m.Master).Append(mod.ModKey).ToList();
        var dir = Path.GetDirectoryName(Path.GetFullPath(esm))!;
        var tmpDir = Path.Combine(dir, ".writing-borders"); Directory.CreateDirectory(tmpDir);
        var tmp = Path.Combine(tmpDir, Path.GetFileName(esm));
        mod.BeginWrite.ToPath(tmp).WithLoadOrder(lo).WithDataFolder(data).SingleThread().Write();
        File.Move(tmp, esm, true);
        Directory.Delete(tmpDir);
        Console.WriteLine($"nwborders apply: {added} cells given their border, {removed} that lay outside it cleared; {listed} cells list a border; {clouds} worldspaces given the blank map cloud; {panned} map pan boxes written");
        return 0;
    }

    // The border lists, the blank map cloud and the pan boxes set on a world held in memory: the border stage's patch,
    // and the worldspaces step's writer, which holds the world already, so a rebuild never loads it a second time.
    public static (int Added, int Removed, int Listed, int Clouds, int Panned) ApplyTo(SkyrimMod mod, Dictionary<string, int[]> boxes)
    {
        int added = 0, removed = 0, listed = 0, clouds = 0, panned = 0;
        foreach (var w in mod.Worldspaces)
        {
            if (!Blank(w)) { w.CloudModel = new Model { File = CloudModel }; clouds++; }
            if (w.EditorID is { } id && boxes.TryGetValue(id, out var bx) && !BoxIs(w, bx))
            {
                w.MapData ??= new WorldspaceMap();
                w.MapData.NorthwestCellCoords = new P2Int16((short)bx[0], (short)bx[1]);
                w.MapData.SoutheastCellCoords = new P2Int16((short)bx[2], (short)bx[3]);
                panned++;
            }
        }
        foreach (var w in mod.Worldspaces)
            foreach (var (r, poly) in Borders(mod, w.FormKey))
                foreach (var c in CellsOf<Cell>(w))
                {
                    var want = Listed(poly, c.Grid!.Point.X, c.Grid.Point.Y);
                    var has = c.Regions?.Any(l => l.FormKey == r.FormKey) ?? false;
                    if (want) listed++;
                    if (want && !has) { (c.Regions ??= new ExtendedList<IFormLinkGetter<IRegionGetter>>()).Add(new FormLink<IRegionGetter>(r.FormKey)); added++; }
                    else if (!want && has) { c.Regions!.RemoveWhere(l => l.FormKey == r.FormKey); if (c.Regions.Count == 0) c.Regions = null; removed++; }
                }
        return (added, removed, listed, clouds, panned);
    }

    // Each worldspace's border against the rule, cell by cell: (listed and meets, listed and outside, unlisted and meets).
    static (int Ok, int Extra, int Missing, int Cells) Measure(IWorldspaceGetter w, FormKey region, IReadOnlyList<P2Float> poly, Func<int, int, bool> rule)
    {
        int ok = 0, extra = 0, missing = 0, n = 0;
        foreach (var c in CellsOf<ICellGetter>(w))
        {
            n++;
            var has = c.Regions?.Any(l => l.FormKey == region) ?? false;
            var want = rule(c.Grid!.Point.X, c.Grid.Point.Y);
            if (has && want) ok++; else if (has) extra++; else if (want) missing++;
        }
        return (ok, extra, missing, n);
    }

    static int Check(string esm, string[] more, Dictionary<string, int[]> boxes)
    {
        using var mod = SkyrimMod.CreateFromBinaryOverlay(esm, Rel);
        var fails = new List<string>();
        var wss = mod.Worldspaces.ToList();
        foreach (var w in wss)
        {
            var blank = Blank(w);
            Console.WriteLine($"  {(blank ? "PASS" : "FAIL")} {w.EditorID}: map cloud model {(w.CloudModel is null ? "none (the game's Skyrim cloud bank)" : w.CloudModel.File.GivenPath)}, {(blank ? "the blank one" : "not " + CloudModel)}");
            if (!blank) fails.Add($"{w.EditorID} map cloud");
            if (w.EditorID is { } wid && boxes.TryGetValue(wid, out var bx))
            {
                var ok = BoxIs(w, bx);
                Console.WriteLine($"  {(ok ? "PASS" : "FAIL")} {wid}: map pan box NW({w.MapData?.NorthwestCellCoords.X},{w.MapData?.NorthwestCellCoords.Y}) SE({w.MapData?.SoutheastCellCoords.X},{w.MapData?.SoutheastCellCoords.Y}), the plan gives NW({bx[0]},{bx[1]}) SE({bx[2]},{bx[3]})");
                if (!ok) fails.Add($"{wid} map pan box");
            }
            var bs = Borders(mod, w.FormKey);
            if (bs.Count == 0) { Console.WriteLine($"  -    {w.EditorID}: no border region"); continue; }
            foreach (var (r, poly) in bs)
            {
                var (ok, extra, missing, n) = Measure(w, r.FormKey, poly, (x, y) => Listed(poly, x, y));
                var pass = extra == 0 && missing == 0 && ok > 0;
                Console.WriteLine($"  {(pass ? "PASS" : "FAIL")} {w.EditorID}: {r.EditorID} listed in the {ok} cells that meet its inside; {missing} such cells do not list it, {extra} outside it do (of {n} cells)");
                if (!pass) fails.Add($"{w.EditorID} border cells: {missing} missing, {extra} outside");
            }
        }
        // every marker the game moves a player to, in the file and the plugins named, inside its worldspace's border and bounds
        var files = new List<ISkyrimModDisposableGetter> { mod };
        foreach (var m in more) files.Add(SkyrimMod.CreateFromBinaryOverlay(m, Rel));
        var borderOf = wss.ToDictionary(w => w.FormKey, w => Borders(mod, w.FormKey).Select(b => b.Poly).ToList());
        var wsOf = wss.ToDictionary(w => w.FormKey);
        int nMark = 0; var bad = new List<string>();
        foreach (var f in files)
            foreach (var w in f.Worldspaces)
            {
                if (!wsOf.TryGetValue(w.FormKey, out var home)) continue;
                var refs = (w.TopCell?.Persistent ?? []).Concat(w.SubCells.SelectMany(b => b.Items).SelectMany(sb => sb.Items).SelectMany(c => c.Persistent.Concat(c.Temporary)));
                foreach (var r in refs.OfType<IPlacedObjectGetter>())
                {
                    var b = r.Base.FormKey;
                    if (b.ModKey.FileName != "Skyrim.esm" || !MarkerBases.Contains(b.ID) || r.Placement is null || r.IsDeleted) continue;
                    nMark++;
                    var (x, y) = (r.Placement.Position.X, r.Placement.Position.Y);
                    var why = new List<string>();
                    var polys = borderOf[home.FormKey];
                    if (polys.Count > 0 && !polys.Any(p => Inside(p, x, y))) why.Add("outside the border");
                    if (polys.Count > 0 && !polys.Any(p => Listed(p, (int)Math.Floor(x / CELL), (int)Math.Floor(y / CELL)))) why.Add("its cell does not meet the border");
                    var (lo, hi) = (home.ObjectBoundsMin, home.ObjectBoundsMax);   // in cells, as Mutagen reads NAM0/NAM9
                    if (x < lo.X * CELL || y < lo.Y * CELL || x > hi.X * CELL || y > hi.Y * CELL) why.Add($"outside the bounds (cells) {lo}..{hi}");
                    if (why.Count > 0) bad.Add($"{f.ModKey.FileName} {r.FormKey.ID:X6} {r.EditorID} in {home.EditorID} at ({x:0}, {y:0}): {string.Join(", ", why)}");
                }
            }
        // a plugin over the file that overrides a cell carries the cell's border as the file has it (the override wins)
        foreach (var f in files.Skip(1))
        {
            int n = 0, wrong = 0;
            foreach (var w in f.Worldspaces)
            {
                if (!wsOf.ContainsKey(w.FormKey)) continue;
                foreach (var (r, poly) in Borders(mod, w.FormKey))
                {
                    var m = Measure(w, r.FormKey, poly, (x, y) => Listed(poly, x, y));
                    n += m.Cells; wrong += m.Extra + m.Missing;
                }
            }
            Console.WriteLine($"  {(wrong == 0 ? "PASS" : "FAIL")} {f.ModKey.FileName}: its {n} exterior cell overrides list their border as the rule says{(wrong == 0 ? "" : $"; {wrong} do not")}");
            if (wrong > 0) fails.Add($"{f.ModKey.FileName}: {wrong} cell overrides");
        }
        Console.WriteLine($"  {(bad.Count == 0 ? "PASS" : "FAIL")} {nMark} markers a player is moved to lie inside their worldspace's border and bounds{(bad.Count == 0 ? "" : $"; {bad.Count} do not")}");
        foreach (var s in bad.Take(12)) Console.WriteLine("       " + s);
        if (bad.Count > 0) fails.Add($"{bad.Count} markers outside");
        foreach (var f in files.Skip(1)) f.Dispose();
        Console.WriteLine(fails.Count == 0 ? "nwborders check: PASS" : $"nwborders check: FAIL ({string.Join("; ", fails)})");
        return fails.Count == 0 ? 0 : 1;
    }

    // Bethesda's own borders against the rule, and against the wider rule (the line touched from outside counts too)
    static int Bethesda(string data)
    {
        var bad = 0;
        foreach (var (file, wsId, regionId, want) in new[] { ("Skyrim.esm", 0x3Cu, 0xC5859u, 5610), ("Dragonborn.esm", 0x800u, 0x28649u, 599) })
        {
            using var mod = SkyrimMod.CreateFromBinaryOverlay(Path.Combine(data, file), Rel);
            var mk = mod.ModKey;
            var w = mod.Worldspaces[new FormKey(mk, wsId)];
            var region = mod.Regions[new FormKey(mk, regionId)];
            var poly = region.RegionAreas.SelectMany(x => x.RegionPointListData).ToList();
            var inside = Measure(w, region.FormKey, poly, (x, y) => Listed(poly, x, y));
            var touch = Measure(w, region.FormKey, poly, (x, y) => Listed(poly, x, y) || Touches(poly, x, y));
            var pass = inside.Ok == want && inside.Extra == 0 && inside.Missing == 0;
            Console.WriteLine($"  {(pass ? "PASS" : "FAIL")} {file} {w.EditorID}: {region.EditorID} listed in {inside.Ok + inside.Extra} of {inside.Cells} cells; " +
                              $"the rule (meets the inside) names {inside.Ok + inside.Missing}: {inside.Missing} missing, {inside.Extra} extra; " +
                              $"the wider rule (or touches the line) names {touch.Ok + touch.Missing}: {touch.Missing} missing, {touch.Extra} extra");
            if (!pass) bad++;
        }
        Console.WriteLine(bad == 0 ? "nwborders bethesda: PASS" : "nwborders bethesda: FAIL");
        return bad == 0 ? 0 : 1;
    }

    // the rule on made-up squares: inside, outside, across the line, and a square whose side lies on the line
    static int SelfTest()
    {
        var box = new List<P2Float> { new(0, 0), new(2 * 4096, 0), new(2 * 4096, 2 * 4096), new(0, 2 * 4096) };   // cells 0..1 x 0..1
        var tri = new List<P2Float> { new(0, 0), new(4096, 0), new(0, 4096) };
        var cases = new (string, bool, bool)[]
        {
            ("a cell inside", Listed(box, 1, 1), true),
            ("a cell whose side lies on the line, outside", Listed(box, 2, 0), false),
            ("a cell whose corner touches the line, outside", Listed(box, -1, -1), false),
            ("a cell far outside", Listed(box, 5, 5), false),
            ("a cell the line crosses", Listed(tri, 0, 0), true),
            ("the touch is seen by the wider rule", Touches(box, 2, 0), true),
            ("a point inside", Inside(box, 100, 100), true),
            ("a point outside", Inside(box, -100, 100), false),
        };
        var bad = 0;
        foreach (var (name, got, want) in cases)
        {
            Console.WriteLine($"  {(got == want ? "PASS" : "FAIL")} {name}");
            if (got != want) bad++;
        }
        Console.WriteLine(bad == 0 ? "nwborders selftest: PASS" : $"nwborders selftest: {bad} FAIL");
        return bad == 0 ? 0 : 1;
    }
}
