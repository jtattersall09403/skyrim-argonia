using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;
using Noggog;

// placecheck <Argonia.esp> <plugins in load order...>: every actor and object Argonia.esp places (all worlds and
// interiors), read from the built ESP against the load order's winners. Exit 1 on any failure.
//   Actors: the winning navmesh under the feet (fail over 40 above it, below it by more than the 1-unit rounding, or no
//   triangle within 150 horizontally); the body (fail if a static's or furniture's mesh within 200 units,
//   whose bounding box holds any of the actor's column, crosses a 40-wide column 30 to 110 above the feet: inside a wall,
//   a table or a low crate), and another person (fail within BodyWidth of another placed, enabled actor).
//   An actor under the water with no navmesh swims; an actor with no navmesh within 150 who is not aggressive stands
//   where the host has none (the quest builder's rule: they will not walk) and is checked on its floor instead.
//   WARN (not a failure): no floor (land, a model's mesh, water) within 40 under the feet: a navmesh over nothing. Settle
//   moves such an actor to the nearest triangle of the space's navmeshes (within 1200) whose floor is BM&V's own and proven.
//   A navmesh more than 1000 above or below the feet is another storey and not this actor's.
//   Models: every ref of ours, and every ref whose bounds hold one of ours (the host a quest uses as a place), fails
//   when its base's model resolves in no archive or loose file of the load order (Models).
//   Objects: the bottom of the bounds against the surface nearest it (the land, a static, furniture, a container; fail
//   floating by more than 10 or sunk by more than 24, the bottom being the mesh's lowest point in its pose, the bounds' only
//   for a base with no mesh); a structure (256 or more across) may stand sunk in the ground or the water as
//   Bethesda sinks foundations, and fails only floating. Markers, zones, effects, lights and merchant chests are skipped.
//   Inside: an object our plugin places (a new reference, not an override of another plugin's) fails when its bounds (the base's, under the ref's
//   rotation and scale, shrunk by 4 units on every side so the floor it rests on and a wall it leans on never count) are
//   crossed by a triangle of the mesh of another winning static, moveable static, furniture or activator of the load order
//   (separating-axis triangle-box test on the meshes, never the other's bounding box), deeper than it lies bedded: a
//   thing in by no more than the seat's sink (24) and a third of its own thinnest extent rests on or leans into what it
//   touches (moss on a log, a scar on bark) and passes; one swallowed by most of its thickness fails.
//   Nordic: every object our plugin places (a new reference, not an override of another plugin's) fails when its base's model path holds a Nordic
//   fragment (NordicFragments, decision 0006). Actors, doors and hatches are not checked (a door or hatch may be Nordic).
// Settle (seed, after every builder): each object that fails is moved up or down onto the surface the check measured.
// Game files are read only (decision 0003).
static class PlaceCheck
{
    sealed record Nav(FormKey Parent, List<(P3Float a, P3Float b, P3Float c)> Tris);
    public sealed record Result(FormKey Ref, string Where, string? EditorId, P3Float At, string? Fail, string Detail, float? FixZ, bool Warn, P3Float? MoveTo = null);

    public static int Run(string esp, string[] paths)
    {
        var mods = Survey.Load(paths); var ours = Survey.One(esp);
        var results = Check(mods.Append(ours).ToList(), ours.ModKey, new Surface.Assets(paths));
        foreach (var r in results)
            Console.WriteLine($"  {(r.Fail != null ? "FAIL" : r.Warn ? "WARN" : "PASS")} {r.Where} {r.EditorId} ({r.Ref.IDString()}) at {r.At.X:F0},{r.At.Y:F0},{r.At.Z:F0}: {r.Fail ?? r.Detail}");
        var failed = results.Count(r => r.Fail != null);
        Survey.Lap("placecheck: refs");
        Console.WriteLine($"placecheck: {results.Count} checked, {failed} failed, {results.Count(r => r.Warn)} warned (for the walk)");
        var models = Models(mods.Append(ours).ToList(), ours.ModKey, new Surface.Assets(paths));
        foreach (var r in models.Where(r => r.Fail != null)) Console.WriteLine($"  FAIL model {r.Where} {r.EditorId} ({r.Ref.IDString()}:{r.Ref.ModKey}): {r.Fail}");
        Survey.Lap("placecheck: models");
        var mfailed = models.Count(r => r.Fail != null);
        Console.WriteLine($"placecheck models: {models.Count} checked ({models.Count(r => r.Ref.ModKey == ours.ModKey)} ours, {models.Count(r => r.Ref.ModKey != ours.ModKey)} hosts), {mfailed} failed");
        var inside = Inside(mods.Append(ours).ToList(), ours.ModKey, new Surface.Assets(paths));
        foreach (var r in inside.Where(r => r.Fail != null)) Console.WriteLine($"  FAIL inside {r.Where} {r.EditorId} ({r.Ref.IDString()}): {r.Fail}");
        Survey.Lap("placecheck: inside");
        var ifailed = inside.Count(r => r.Fail != null);
        Console.WriteLine($"placecheck inside: {inside.Count} checked, {ifailed} failed");
        var nordic = NordicCheck(mods.Append(ours).ToList(), ours.ModKey);
        foreach (var r in nordic.Where(r => r.Fail != null)) Console.WriteLine($"  FAIL nordic {r.EditorId} ({r.Ref.IDString()}): {r.Fail}");
        Survey.Lap("placecheck: nordic");
        var nfailed = nordic.Count(r => r.Fail != null);
        Console.WriteLine($"placecheck nordic: {nordic.Count} checked, {nfailed} failed");
        return failed + mfailed + ifailed + nfailed == 0 ? 0 : 1;
    }

    // Fragments of Skyrim's Nordic culture in a model path (decision 0006: nothing we add carries a Nordic element); the
    // folders of the hold cities, the Nordic farm and ruin kits and Talos, as tools/places/check.py's NORDIC_MODEL lists them.
    public static readonly string[] NordicFragments = ["WhiteRun", "Windhelm", "Solitude", "Markarth", "Riften", "Winterhold", "Dawnstar",
        "Falkreath", "Morthal", "Riverwood", "Nordic", "Farmhouse", "Talos"];

    // Every object our plugin places (new references only: another plugin's door or object we override is its own) whose
    // base's model path holds a Nordic fragment.
    public static List<Result> NordicCheck(List<ISkyrimModGetter> all, ModKey ours)
    {
        // each base looked up as the load order's winner (the one table of winners, Survey.Records, shared by every check
        // of the process), never a map of every record's model made for the few things we place
        var recs = Survey.Records(all);
        var results = new List<Result>();
        var mod = all.First(m => m.ModKey == ours);
        foreach (var o in mod.EnumerateMajorRecords<IPlacedObjectGetter>().Where(o => o.FormKey.ModKey == ours))
        {
            if (recs.Get(o.Base.FormKey) is not { } r || r is not IModeledGetter md || IsDoorOrHatch(r, md)) continue;
            var b = (r.EditorID, Model: md.Model?.File.DataRelativePath.Path);
            if (string.IsNullOrEmpty(b.Model)) continue;
            var hit = NordicFragments.Any(f => b.Model.Contains(f, StringComparison.OrdinalIgnoreCase));
            results.Add(new Result(o.FormKey, "", b.EditorID ?? o.EditorID, o.Placement?.Position ?? new P3Float(), hit ? b.Model : null, b.Model, null, false));
        }
        return results;
    }

    // A door or a hatch may be Nordic (owner, 2026-12-08: "doors and hatches I am always fine with being Nordic if it's
    // easiest, or when it's what the building was designed to go with"): never judged by the Nordic check.
    public static bool IsDoorOrHatch(Mutagen.Bethesda.Plugins.Records.IMajorRecordGetter r, IModeledGetter md) =>
        r is IDoorGetter
        || (r.EditorID ?? "").Contains("hatch", StringComparison.OrdinalIgnoreCase)
        || (md.Model?.File.DataRelativePath.Path ?? "").Contains("hatch", StringComparison.OrdinalIgnoreCase);

    const float InsideMargin = 4;

    // A thing reaching into another by no more than the seat's sink (SettleDrop) and a third of its own thinnest extent
    // rests bedded in it; deeper, or most of its thickness, it is inside.
    public static bool Bedded(float depth, float thinnest) => depth <= MathF.Min(QuestForm.SettleDrop, thinnest / 3);

    // A creature more than 50 under the water swims at its own depth, over a navmesh that may lie far below it: of
    // Skyrim's 98 outdoor slaughterfish 92 have a navmesh within 300 across, up to 842 under them (Skyrim.esm, 2026-12-25).
    public static bool Swims(float z, float? water) => water is float w && z < w - 50;

    // placecheck --selftest: the swimming rule, and the bedded rule on the two things that found it (MN02's moss 3 into the weir's log, 14
    // thin; MN03's scar 7 into the Hist, 53 thin) and on swallowed ones (the moss 12 in, a crate 30 into a wall)
    public static int SelfTest()
    {
        (float d, float t, bool bedded)[] cases = [(3, 14, true), (7, 53, true), (12, 14, false), (30, 120, false), (14, 14, false)];
        (float z, float? water, bool swims)[] wet = [(-500, 0, true), (-30, 0, false), (4, 0, false), (-500, null, false)];
        foreach (var w in wet.Where(w => Swims(w.z, w.water) != w.swims)) { Console.WriteLine($"FAIL at {w.z} in water {w.water}: expected {(w.swims ? "swimming" : "standing")}"); return 1; }
        // a ref turned about all three axes, as xform.py (proven on the game's data) turns it: MN03's scar on the Hist's bark,
        // whose face looks along its own +z (2026-12-25: turned in the reverse order it read 19 into the trunk, 6.5 by its bark)
        var turned = Surface.Mul(Surface.RefRot(new P3Float(1.2489f, -1.3477f, -2.8271f)), new P3Float(0, 0, 1), 1);
        if (MathF.Abs(turned.X - 0.975f) > 0.001f || MathF.Abs(turned.Y - 0.210f) > 0.001f || MathF.Abs(turned.Z - 0.070f) > 0.001f)
        { Console.WriteLine($"FAIL a turn about three axes: {turned}"); return 1; }
        // a mod that lays both a "Meshes" and a "meshes" is read whole (Journey to Baan Malur's saltrice, 2026-12-25)
        var tmp = Directory.CreateTempSubdirectory("loose").FullName;
        Directory.CreateDirectory(Path.Combine(tmp, "Meshes", "clutter")); Directory.CreateDirectory(Path.Combine(tmp, "meshes", "Plants"));
        File.WriteAllText(Path.Combine(tmp, "meshes", "Plants", "Rice.nif"), "x");
        var rice = Surface.Assets.Loose(tmp, "Meshes\\plants\\rice.nif"); var none = Surface.Assets.Loose(tmp, "Meshes\\plants\\oats.nif");
        Directory.Delete(tmp, true);
        if (rice == null || none != null) { Console.WriteLine("FAIL a file under the second of two folders told apart by case is not found"); return 1; }
        var bad = cases.Where(c => Bedded(c.d, c.t) != c.bedded).ToList();
        foreach (var c in bad) Console.WriteLine($"FAIL depth {c.d} thinnest {c.t}: expected {(c.bedded ? "bedded" : "inside")}");
        Console.WriteLine($"placecheck selftest: {(bad.Count == 0 ? "PASS" : "FAIL")}");
        return bad.Count == 0 ? 0 : 1;
    }

    // The inside check: see the header.
    public static List<Result> Inside(List<ISkyrimModGetter> all, ModKey ours, Surface.Assets assets)
    {
        Surface.Bases(all);
        var (types, bounds, containerModels) = BaseTypes(all);
        Surface.AddBases(containerModels);
        var (refsIn, mine, ourRec) = Snapshots(all, ours);
        var merchant = all.SelectMany(m => m.Factions).Select(f => f.MerchantContainer.FormKey).Where(k => !k.IsNull).ToHashSet();
        static P3Float[] Corners(IObjectBoundsGetter ob, float[] rot, P3Float at, float s) =>
            [.. new[] { ob.First.X, ob.Second.X }.SelectMany(x => new[] { ob.First.Y, ob.Second.Y }.SelectMany(y => new[] { ob.First.Z, ob.Second.Z }.Select(z => Surface.Add(at, Surface.Mul(rot, new P3Float(x, y, z), s)))))];
        var results = new List<Result>();
        foreach (var (key, (space, where)) in mine.Where(e => e.Key.ModKey == ours).OrderBy(e => e.Value.where).ThenBy(e => ourRec[e.Key].EditorID))
        {
            if (ourRec[key] is not IPlacedObjectGetter o || o.Placement is not { } pl) continue;
            if (merchant.Contains(key) || o.Primitive != null || SkipBase(types, o.Base.FormKey) || bounds.GetValueOrDefault(o.Base.FormKey) is not { } ob) continue;
            var s = o.Scale ?? 1; var rot = Surface.RefRot(pl.Rotation);
            var inv = new[] { rot[0], rot[3], rot[6], rot[1], rot[4], rot[7], rot[2], rot[5], rot[8] };
            var cs = Corners(ob, rot, pl.Position, s);
            var (x0, x1, y0, y1, z0, z1) = (cs.Min(c => c.X) - InsideMargin, cs.Max(c => c.X) + InsideMargin, cs.Min(c => c.Y) - InsideMargin, cs.Max(c => c.Y) + InsideMargin, cs.Min(c => c.Z) - InsideMargin, cs.Max(c => c.Z) + InsideMargin);
            // the box in the ref's own frame, shrunk by the margin (world units) on every side, the floor under it included
            float m = InsideMargin / s;
            P3Float bc = new((ob.First.X + ob.Second.X) / 2, (ob.First.Y + ob.Second.Y) / 2, (ob.First.Z + ob.Second.Z) / 2);
            float[] half = [(ob.Second.X - ob.First.X) / 2 - m, (ob.Second.Y - ob.First.Y) / 2 - m, (ob.Second.Z - ob.First.Z) / 2 - m];
            if (half.Any(h => h <= 0)) continue;
            (float depth, string name, FormKey id)? worst = null;
            foreach (var other in refsIn[space].Values.Where(v => v.Obj))
            {
                if (other.Key == key || !other.HasPl || (other.Flags & 0x800) != 0) continue;
                var op = (Position: other.Pos, Rotation: other.Rot);
                if (types.GetValueOrDefault(other.Base) is not ("STAT" or "MSTT" or "FURN" or "ACTI") || SkipBase(types, other.Base)) continue;
                if (Surface.Base(other.Base) is not { } bs || bs.Model is not { } model || bs.ObjectBounds is not { } obo) continue;
                var os = other.Scale; var orot = Surface.RefRot(op.Rotation);
                var oc = Corners(obo, orot, op.Position, os);
                if (oc.Max(c => c.X) < x0 || oc.Min(c => c.X) > x1 || oc.Max(c => c.Y) < y0 || oc.Min(c => c.Y) > y1 || oc.Max(c => c.Z) < z0 || oc.Min(c => c.Z) > z1) continue;
                if (Surface.Mesh(assets, model) is not { } tris) continue;
                float best = 0;
                foreach (var (a0, b0, c0) in tris)
                {
                    P3Float L(P3Float v) { var w = Surface.Add(op.Position, Surface.Mul(orot, v, os)); var d = Surface.Mul(inv, new P3Float(w.X - pl.Position.X, w.Y - pl.Position.Y, w.Z - pl.Position.Z), 1 / s); return new P3Float(d.X - bc.X, d.Y - bc.Y, d.Z - bc.Z); }
                    var a = L(a0); var b = L(b0); var c = L(c0);
                    if (!TriBox(a, b, c, half)) continue;
                    // how far in: the smallest overlap of the triangle's extent with the unshrunk box over the three axes
                    float Ov(Func<P3Float, float> f, float h) => MathF.Min(MathF.Max(f(a), MathF.Max(f(b), f(c))), h) - MathF.Max(MathF.Min(f(a), MathF.Min(f(b), f(c))), -h);
                    var depth = MathF.Min(Ov(v => v.X, half[0] + m), MathF.Min(Ov(v => v.Y, half[1] + m), Ov(v => v.Z, half[2] + m))) * s;
                    best = MathF.Max(best, depth);
                }
                if (best > 0 && (worst == null || best > worst.Value.depth)) worst = (best, bs.EditorID ?? model, other.Key);
            }
            // bedded, not inside: a thing a little into the surface it rests or leans on (moss on a log, a scar on bark)
            // is as the seat keeps a hand-set spot (QuestForm.Seat, sunk up to SettleDrop); a thing swallowed reaches
            // in by most of its own thickness
            var thin = MathF.Min(ob.Second.X - ob.First.X, MathF.Min(ob.Second.Y - ob.First.Y, ob.Second.Z - ob.First.Z)) * s;
            if (worst is { } wb && Bedded(wb.depth, thin)) worst = null;
            var fail = worst is { } w ? $"inside {w.name} ({w.id.IDString()}:{w.id.ModKey}) by {w.depth:F0} units" : null;
            results.Add(new Result(key, where, o.EditorID, pl.Position, fail, fail ?? "clear", null, false));
        }
        return results;
    }

    // Triangle-box overlap (Akenine-Moller): the box is centred on the origin with the half extents; the triangle is in the same frame.
    static bool TriBox(P3Float a, P3Float b, P3Float c, float[] h)
    {
        static float[] V(P3Float p) => [p.X, p.Y, p.Z];
        float[][] v = [V(a), V(b), V(c)];
        float[][] e = [[b.X - a.X, b.Y - a.Y, b.Z - a.Z], [c.X - b.X, c.Y - b.Y, c.Z - b.Z], [a.X - c.X, a.Y - c.Y, a.Z - c.Z]];
        static float[] Cr(float[] u, float[] w) => [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]];
        bool Sep(float[] ax)
        {
            if (MathF.Abs(ax[0]) + MathF.Abs(ax[1]) + MathF.Abs(ax[2]) < 1e-9f) return false;
            float p0 = v[0][0] * ax[0] + v[0][1] * ax[1] + v[0][2] * ax[2], p1 = v[1][0] * ax[0] + v[1][1] * ax[1] + v[1][2] * ax[2], p2 = v[2][0] * ax[0] + v[2][1] * ax[1] + v[2][2] * ax[2];
            var r = h[0] * MathF.Abs(ax[0]) + h[1] * MathF.Abs(ax[1]) + h[2] * MathF.Abs(ax[2]);
            return MathF.Min(p0, MathF.Min(p1, p2)) > r || MathF.Max(p0, MathF.Max(p1, p2)) < -r;
        }
        for (var i = 0; i < 3; i++) if (v.Max(p => p[i]) < -h[i] || v.Min(p => p[i]) > h[i]) return false;
        for (var i = 0; i < 3; i++)
            for (var j = 0; j < 3; j++)
            {
                var u = new float[3]; u[j] = 1;
                if (Sep(Cr(e[i], u))) return false;
            }
        return !Sep(Cr(e[0], e[1]));
    }

    static bool SkipBase(Dictionary<FormKey, string> types, FormKey b) => !types.TryGetValue(b, out var ty) || ty is "LIGH" or "SOUN" or "IDLM" or "DOOR"
        || (Surface.Base(b)?.EditorID ?? "").Contains("Marker", StringComparison.OrdinalIgnoreCase) || (Surface.Base(b)?.Model ?? "").Contains("Effects", StringComparison.OrdinalIgnoreCase);

    // The record type, bounds and model of every base the checks read (the load order's winners).
    static (Dictionary<FormKey, string> types, Dictionary<FormKey, IObjectBoundsGetter> bounds, Dictionary<FormKey, (string? EditorID, string? Model, IObjectBoundsGetter? ObjectBounds)> containerModels) BaseTypes(List<ISkyrimModGetter> all)
    {
        var types = new Dictionary<FormKey, string>(); var bounds = new Dictionary<FormKey, IObjectBoundsGetter>();
        void T<R>(IEnumerable<R> rs, string ty) where R : ISkyrimMajorRecordGetter
        { foreach (var r in rs) { types[r.FormKey] = ty; if (r is IObjectBoundedGetter b && b.ObjectBounds != null) bounds[r.FormKey] = b.ObjectBounds; } }
        var containerModels = new Dictionary<FormKey, (string? EditorID, string? Model, IObjectBoundsGetter? ObjectBounds)>();
        foreach (var m in all)
        {
            T(m.Statics, "STAT"); T(m.MoveableStatics, "MSTT"); T(m.Furniture, "FURN"); T(m.Containers, "CONT");
            T(m.Books, "BOOK"); T(m.MiscItems, "MISC"); T(m.Ingredients, "INGR"); T(m.Activators, "ACTI");
            T(m.Lights, "LIGH"); T(m.Doors, "DOOR"); T(m.Florae, "FLOR"); T(m.Weapons, "WEAP");
            T(m.Armors, "ARMO"); T(m.Ingestibles, "ALCH"); T(m.SoundMarkers, "SOUN"); T(m.IdleMarkers, "IDLM");
            foreach (var c in m.Containers) containerModels[c.FormKey] = (c.EditorID, c.Model?.File.DataRelativePath.Path, c.ObjectBounds);
            T(m.Trees, "TREE");
            foreach (var t in m.Trees) containerModels[t.FormKey] = (t.EditorID, t.Model?.File.DataRelativePath.Path, t.ObjectBounds);
        }
        return (types, bounds, containerModels);
    }

    /// What the inside and model checks read of a placed ref, as plain values: its base, where it stands and how it is turned and
    /// scaled, its flags and editor id. A record of the load order is never held for them: its cell's bytes would be held with it.
    sealed record Snap(FormKey Key, FormKey Base, bool Obj, bool HasPl, P3Float Pos, P3Float Rot, float Scale, int Flags, string? EdId, string Where)
    {
        public static Snap Of(IPlacedGetter r, string where)
        {
            var o = r as IPlacedObjectGetter; var pl = r.Placement;
            return new Snap(r.FormKey, o?.Base.FormKey ?? FormKey.Null, o != null, pl != null, pl?.Position ?? new P3Float(), pl?.Rotation ?? new P3Float(), o?.Scale ?? 1, r.MajorRecordFlagsRaw, r.EditorID, where);
        }
    }

    /// The winning refs of every world and interior cell our plugin places refs in (the last plugin's copy wins), as Snaps in the
    /// order the winners were laid down, and ours to check (the records of ours, read from our own plugin). Another world or
    /// cell holds none of ours, and no check here reads it.
    static (Dictionary<FormKey, Dictionary<FormKey, Snap>> refsIn, Dictionary<FormKey, (FormKey space, string where)> mine, Dictionary<FormKey, IPlacedGetter> ourRec) Snapshots(List<ISkyrimModGetter> all, ModKey ours)
    {
        var spaces = new HashSet<FormKey>();
        var mod = all.First(m => m.ModKey == ours);
        foreach (var w in mod.Worldspaces)
            if ((w.TopCell?.Persistent.Concat(w.TopCell.Temporary).Any(r => r.Placement != null && r.FormKey.ModKey == ours) ?? false)
                || w.SubCells.SelectMany(b => b.Items).SelectMany(x => x.Items).Any(c => c.Persistent.Concat(c.Temporary).Any(r => r.Placement != null && r.FormKey.ModKey == ours)))
                spaces.Add(w.FormKey);
        foreach (var c in mod.Cells.Records.SelectMany(b => b.SubBlocks).SelectMany(x => x.Cells))
            if (c.Persistent.Concat(c.Temporary).Any(r => r.Placement != null && r.FormKey.ModKey == ours)) spaces.Add(c.FormKey);
        var refsIn = new Dictionary<FormKey, Dictionary<FormKey, Snap>>();
        var mine = new Dictionary<FormKey, (FormKey space, string where)>();
        var ourRec = new Dictionary<FormKey, IPlacedGetter>();
        foreach (var m in all)
        {
            void Add(FormKey space, string where, IEnumerable<IPlacedGetter> rs)
            {
                if (!refsIn.TryGetValue(space, out var d)) refsIn[space] = d = [];
                foreach (var r in rs)
                {
                    if ((r.MajorRecordFlagsRaw & 0x20) != 0) { d.Remove(r.FormKey); continue; } // deleted
                    d[r.FormKey] = Snap.Of(r, where);
                    if (m.ModKey == ours && r.FormKey.ModKey == ours) { mine[r.FormKey] = (space, where); ourRec[r.FormKey] = r; }
                }
            }
            foreach (var w in m.Worldspaces)
            {
                if (!spaces.Contains(w.FormKey)) continue;
                if (w.TopCell != null) Add(w.FormKey, w.EditorID ?? "", w.TopCell.Persistent.Concat(w.TopCell.Temporary));
                foreach (var c in w.SubCells.SelectMany(b => b.Items).SelectMany(s => s.Items)) Add(w.FormKey, w.EditorID ?? "", c.Persistent.Concat(c.Temporary));
            }
            foreach (var c in m.Cells.Records.SelectMany(b => b.SubBlocks).SelectMany(s => s.Cells))
                if (spaces.Contains(c.FormKey)) Add(c.FormKey, c.EditorID ?? c.FormKey.ToString(), c.Persistent.Concat(c.Temporary));
        }
        return (refsIn, mine, ourRec);
    }

    // Seed's last step: every object of ours that fails rests on the surface the check measured (same x, y; z only).
    public static void Settle(SkyrimMod mod, List<ISkyrimModGetter> mods, string[] paths)
    {
        var first = Check([.. mods, mod], mod.ModKey, new Surface.Assets(paths)).ToList();
        var fixes = first.Where(r => r.Fail != null && r.FixZ != null).ToDictionary(r => r.Ref, r => r.FixZ!.Value);
        foreach (var o in mod.EnumerateMajorRecords<PlacedObject>())
            if (fixes.TryGetValue(o.FormKey, out var z)) o.Placement!.Position = new P3Float(o.Placement.Position.X, o.Placement.Position.Y, MathF.Round(z));
        Console.WriteLine($"placecheck settle: {fixes.Count} objects rested on their surface");
        // an actor on a navmesh with no floor under it moves to the nearest triangle of that navmesh whose floor is proven
        // checked again only when an object was rested (a rested object can change a floor); else the first check stands
        var moves = (fixes.Count > 0 ? Check([.. mods, mod], mod.ModKey, new Surface.Assets(paths)).ToList() : first).Where(r => r.Warn && r.MoveTo != null).ToDictionary(r => r.Ref, r => r.MoveTo!.Value);
        foreach (var a in mod.EnumerateMajorRecords<PlacedNpc>())
            if (moves.TryGetValue(a.FormKey, out var to)) a.Placement!.Position = to;
        Console.WriteLine($"placecheck settle: {moves.Count} actors moved off a navmesh with no floor ({string.Join(", ", moves.Keys.Select(k => k.IDString()))})");
    }

    /// The winning refs of every world and interior cell as Check reads them (a deleted copy takes the ref out), each
    /// kept as plain values (its base, position, flags, its plugin and cell) and its record read from its cell on demand.
    sealed class LeanRefs
    {
        public sealed record Lean(FormKey Key, FormKey Base, float X, float Y, float Z, bool Obj, bool Placed, int Flags, int Cell);
        public readonly Dictionary<FormKey, Dictionary<FormKey, Lean>> In = [];
        public readonly Dictionary<FormKey, (FormKey space, string where)> Mine = [];
        readonly List<ISkyrimModGetter> all;
        readonly List<(int mod, int world, int block, int sub, int cell)> cells = [];
        readonly Dictionary<int, Dictionary<FormKey, IPlacedGetter>> read = [];
        readonly Dictionary<(int, int, int), object> groups = [];
        readonly Dictionary<FormKey, int> cellWin = [];                  // every cell -> its winner (Winners<ICellGetter>)
        readonly Dictionary<(FormKey, P2Int), int> gridWin = [];         // a world's grid -> the last exterior cell at it
        readonly Dictionary<int, ICellGetter> cellRead = [];
        ICellGetter CellAt(int i) { if (!cellRead.TryGetValue(i, out var c)) { var (mi, wi, bi, si, ci) = cells[i]; cellRead[i] = c = Groups.Cell(all, mi, wi, bi, si, ci, groups); } return c; }
        public ICellGetter? CellWinner(FormKey k) => cellWin.TryGetValue(k, out var i) ? CellAt(i) : null;
        public ICellGetter? Exterior(FormKey world, P2Int g) => gridWin.TryGetValue((world, g), out var i) ? CellAt(i) : null;
        public LeanRefs(List<ISkyrimModGetter> all, ModKey ours)
        {
            this.all = all;
            for (var mi = 0; mi < all.Count; mi++)
            {
                var m = all[mi];
                void Add(FormKey space, string where, ICellGetter c, (int, int, int, int, int) at)
                {
                    if (!In.TryGetValue(space, out var d)) In[space] = d = [];
                    var ci = cells.Count; cells.Add(at);
                    cellWin[c.FormKey] = ci;
                    if (at.Item3 >= 0 && at.Item2 >= 0 && c.Grid != null) gridWin[(space, c.Grid.Point)] = ci;
                    foreach (var r in c.Persistent.Concat(c.Temporary))
                    {
                        if ((r.MajorRecordFlagsRaw & 0x20) != 0) { d.Remove(r.FormKey); continue; } // deleted
                        var (b, pl) = r switch { IPlacedObjectGetter o => (o.Base.FormKey, o.Placement), IPlacedNpcGetter n => (n.Base.FormKey, n.Placement), _ => (FormKey.Null, null) };
                        var pos = pl?.Position ?? new P3Float();
                        d[r.FormKey] = new Lean(r.FormKey, b, pos.X, pos.Y, pos.Z, r is IPlacedObjectGetter, pl != null, r.MajorRecordFlagsRaw, ci);
                        if (m.ModKey == ours && r.FormKey.ModKey == ours) Mine[r.FormKey] = (space, where);
                    }
                }
                var wi = 0;
                foreach (var w in m.Worldspaces)
                {
                    if (w.TopCell != null) Add(w.FormKey, w.EditorID ?? "", w.TopCell, (mi, wi, -1, 0, 0));
                    var bi = 0;
                    foreach (var bl in w.SubCells)
                    {
                        var si = 0;
                        foreach (var s in bl.Items) { var ci = 0; foreach (var c in s.Items) Add(w.FormKey, w.EditorID ?? "", c, (mi, wi, bi, si, ci++)); si++; }
                        bi++;
                    }
                    wi++;
                }
                var ib = 0;
                foreach (var bl in m.Cells.Records)
                {
                    var si = 0;
                    foreach (var s in bl.SubBlocks) { var ci = 0; foreach (var c in s.Cells) Add(c.FormKey, c.EditorID ?? c.FormKey.ToString(), c, (mi, -1, ib, si, ci++)); si++; }
                    ib++;
                }
            }
        }
        public IPlacedGetter Rec(Lean l)
        {
            if (!read.TryGetValue(l.Cell, out var d))
            {
                var c = CellAt(l.Cell);
                read[l.Cell] = d = [];
                foreach (var r in c.Persistent.Concat(c.Temporary)) if ((r.MajorRecordFlagsRaw & 0x20) == 0) d[r.FormKey] = r;
            }
            return d[l.Key];
        }
    }

    public static List<Result> Check(List<ISkyrimModGetter> all, ModKey ours, Surface.Assets assets)
    {
        Surface.Bases(all);
        var types = new Dictionary<FormKey, string>(); var bounds = new Dictionary<FormKey, IObjectBoundsGetter>();
        void T<R>(IEnumerable<R> rs, string ty) where R : ISkyrimMajorRecordGetter
        { foreach (var r in rs) { types[r.FormKey] = ty; if (r is IObjectBoundedGetter b && b.ObjectBounds != null) bounds[r.FormKey] = b.ObjectBounds; } }
        var containerModels = new Dictionary<FormKey, (string? EditorID, string? Model, IObjectBoundsGetter? ObjectBounds)>();
        foreach (var m in all)
        {
            T(m.Statics, "STAT"); T(m.MoveableStatics, "MSTT"); T(m.Furniture, "FURN"); T(m.Containers, "CONT");
            T(m.Books, "BOOK"); T(m.MiscItems, "MISC"); T(m.Ingredients, "INGR"); T(m.Activators, "ACTI");
            T(m.Lights, "LIGH"); T(m.Doors, "DOOR"); T(m.Florae, "FLOR"); T(m.Weapons, "WEAP");
            T(m.Armors, "ARMO"); T(m.Ingestibles, "ALCH"); T(m.SoundMarkers, "SOUN"); T(m.IdleMarkers, "IDLM");
            foreach (var c in m.Containers) containerModels[c.FormKey] = (c.EditorID, c.Model?.File.DataRelativePath.Path, c.ObjectBounds);
            T(m.Trees, "TREE"); // a giant tree's roots and platforms carry navmesh
            foreach (var t in m.Trees) containerModels[t.FormKey] = (t.EditorID, t.Model?.File.DataRelativePath.Path, t.ObjectBounds);
        }
        Surface.AddBases(containerModels); // a barrel's lid is a surface too
        Survey.Lap("check: bases");

        // The winning navmeshes that carry data, by parent (world or interior cell), of the cells our refs stand in and
        // the cells round them only: every check reads navmesh within 1200 units of one of ours, and the whole world's
        // triangles held as lists were most of a seed's memory
        var nearGrid = new HashSet<(FormKey, int, int)>(); var nearCells = new HashSet<FormKey>();
        void Near(FormKey w, float x, float y)
        {
            int gx = (int)MathF.Floor(x / 4096), gy = (int)MathF.Floor(y / 4096);
            for (var dx = -1; dx <= 1; dx++) for (var dy = -1; dy <= 1; dy++) nearGrid.Add((w, gx + dx, gy + dy));
        }
        foreach (var om in all.Where(m => m.ModKey == ours))
        {
            foreach (var w in om.Worldspaces)
            {
                var wcells = (w.TopCell is { } tc ? new[] { tc } : []).Concat(w.SubCells.SelectMany(b => b.Items).SelectMany(s => s.Items));
                foreach (var c in wcells)
                {
                    if (c.Grid != null) Near(w.FormKey, c.Grid.Point.X * 4096 + 2048, c.Grid.Point.Y * 4096 + 2048);
                    foreach (var r in c.Persistent.Concat(c.Temporary))
                        if (r.FormKey.ModKey == ours && ((r as IPlacedObjectGetter)?.Placement ?? (r as IPlacedNpcGetter)?.Placement) is { } pl) Near(w.FormKey, pl.Position.X, pl.Position.Y);
                }
            }
            foreach (var c in om.Cells.Records.SelectMany(b => b.SubBlocks).SelectMany(s => s.Cells)) nearCells.Add(c.FormKey);
        }
        bool NearNav(INavigationMeshGetter n) => n.Data!.Parent switch
        {
            IWorldspaceNavmeshParentGetter w => nearGrid.Contains((w.Parent.FormKey, w.Coordinates.X, w.Coordinates.Y)) || nearGrid.Contains((w.Parent.FormKey, w.Coordinates.Y, w.Coordinates.X)),
            ICellNavmeshParentGetter c => nearCells.Contains(c.Parent.FormKey),
            _ => false,
        };
        var navs = all.SelectMany(m => m.EnumerateMajorRecords<INavigationMeshGetter>().Where(r => r.Data != null && NearNav(r))).GroupBy(r => r.FormKey).Select(g => g.Last())
            .Select(n =>
            {
                var d = n.Data!; var v = d.Vertices;
                var parent = d.Parent switch { IWorldspaceNavmeshParentGetter w => w.Parent.FormKey, ICellNavmeshParentGetter c => c.Parent.FormKey, _ => FormKey.Null };
                return new Nav(parent, d.Triangles.Select(t => (v[t.Vertices.X], v[t.Vertices.Y], v[t.Vertices.Z])).ToList());
            }).ToLookup(n => n.Parent);
        Survey.Lap("check: navmeshes");

        // The winning refs of every world and interior cell (the last plugin's copy wins), and ours to check: what the
        // checks read of each ref is kept as plain values, its record read from its cell only when a check needs it
        var refsIn = new LeanRefs(all, ours);
        var mine = refsIn.Mine;
        Survey.Lap("check: refs");

        // The water height under a point: the exterior cell's own, else the world's default; an interior's if it has water.
        // each world's default water height alone, never its record (a worldspace record keeps its whole world's bytes)
        var worlds = new Dictionary<FormKey, float?>();
        foreach (var m in all) foreach (var w in m.Worldspaces) worlds[w.FormKey] = w.LandDefaults?.DefaultWaterHeight;
        float? Water(FormKey space, float x, float y)
        {
            if (worlds.TryGetValue(space, out var w))
                return refsIn.Exterior(space, new P2Int((int)MathF.Floor(x / 4096), (int)MathF.Floor(y / 4096))) is { } ec && ec.WaterHeight is float eh && eh < 1e6f
                    ? eh : w;
            return refsIn.CellWinner(space) is { } c && c.Flags.HasFlag(Cell.Flag.HasWater) ? c.WaterHeight : null;
        }
        // Merchant chests are hidden under the world by design (Bethesda's vendors): not a placement to rest.
        var merchant = all.SelectMany(m => m.Factions).Select(f => f.MerchantContainer.FormKey).Where(k => !k.IsNull).ToHashSet();
        bool Skip(FormKey b) => !types.TryGetValue(b, out var ty) || ty is "LIGH" or "SOUN" or "IDLM" or "DOOR"
            || (Surface.Base(b)?.EditorID ?? "").Contains("Marker", StringComparison.OrdinalIgnoreCase) || (Surface.Base(b)?.Model ?? "").Contains("Effects", StringComparison.OrdinalIgnoreCase);

        // Every surface under x,y: each crossing of a static, furniture, activator or container mesh (not fires or items),
        // the land, the water.
        List<Surface.Hit> Under(FormKey space, FormKey self, float x, float y)
        {
            var near = refsIn.In[space].Values.Where(o => o.Obj && o.Placed && (o.Flags & 0x800) == 0 && o.Key != self
                && types.GetValueOrDefault(o.Base) is "STAT" or "FURN" or "ACTI" or "CONT" or "TREE" && !merchant.Contains(o.Key) && !(Surface.Base(o.Base)?.EditorID ?? "").Contains("Marker", StringComparison.OrdinalIgnoreCase)
                && MathF.Abs(o.X - x) < 3000 && MathF.Abs(o.Y - y) < 3000).Select(o => (IPlacedObjectGetter)refsIn.Rec(o));
            var hits = Surface.UnderRefs(near, assets, x, y, everyCrossing: true);
            float? landZ = worlds.ContainsKey(space) ? Surface.Land(all, space, x, y) : null;
            if (landZ is float lz) hits.Add(new Surface.Hit("land", FormKey.Null, FormKey.Null, null, "", lz, lz));
            if (Water(space, x, y) is float wz && (landZ == null || wz > landZ)) hits.Add(new Surface.Hit("water", FormKey.Null, FormKey.Null, null, "", wz, wz));
            return [.. hits.OrderByDescending(h => h.Top)];
        }
        static string List(List<Surface.Hit> hits) => " [" + string.Join(", ", hits.Take(6).Select(h => $"{h.EditorId ?? h.Kind} {h.Top:F0}")) + "]";

        // The nearest triangle centre of the space's navmeshes (within 1200) with a floor within 40 under it, not water.
        var taken = new List<P3Float>();
        P3Float? Proven(FormKey space, P3Float p)
        {
            foreach (var c in navs[space].SelectMany(n => n.Tris).Select(t => new P3Float((t.a.X + t.b.X + t.c.X) / 3, (t.a.Y + t.b.Y + t.c.Y) / 3, (t.a.Z + t.b.Z + t.c.Z) / 3))
                         .Where(c => Dist2(c, p) < 1200).OrderBy(c => Dist2(c, p) + MathF.Abs(c.Z - p.Z)))
            {
                var hs = Under(space, FormKey.Null, c.X, c.Y);
                var w = Water(space, c.X, c.Y);
                if (w is float wz && c.Z < wz - 1) continue;
                var onWater = w is float wz2 && c.Z - wz2 <= 40;
                // BM&V's own floor (never a prop we placed), and no two moved actors on one spot
                var sup = hs.Where(h => h.Kind != "water" && h.Ref.ModKey != ours).FirstOrDefault(h => h.Top <= c.Z + 10);
                if (!onWater && (sup == null || c.Z - sup.Top > 30) || taken.Any(t => Dist2(t, c) < 80)) continue;
                var to = new P3Float(MathF.Round(c.X), MathF.Round(c.Y), MathF.Round(c.Z)); taken.Add(to);
                return to;
            }
            return null;
        }

        // An actor's aggression: its base's AI data, or through a template with Use AI Data, the end of that chain's.
        // only what the aggression walk reads of each winning base, never its record (a record keeps its whole group)
        var npcs = new Dictionary<FormKey, (bool usesAi, FormKey template, bool aggressive)>();
        foreach (var m in all) foreach (var n in m.EnumerateMajorRecords<INpcGetter>())
            npcs[n.FormKey] = (n.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.AIData), n.Template.FormKey, n.AIData.Aggression != Aggression.Unaggressive);
        bool Aggressive(FormKey b)
        {
            for (var i = 0; i < 16 && npcs.TryGetValue(b, out var n); i++)
            {
                if (!n.usesAi || n.template.IsNull) return n.aggressive;
                b = n.template;
            }
            return true;   // a levelled list or a broken chain: not proven peaceful
        }
        Survey.Lap("check: cells, npcs");
        var results = new List<Result>();
        foreach (var (key, (space, where)) in mine.OrderBy(e => e.Value.where).ThenBy(e => refsIn.Rec(refsIn.In[e.Value.space][e.Key]).EditorID))
        {
            var r = refsIn.Rec(refsIn.In[space][key]);
            if (r.Placement is not { } pl) continue;
            var p = pl.Position;
            string? fail = null, warn = null; string detail; float? fixZ = null; P3Float? moveTo = null;
            if (r is IPlacedNpcGetter)
            {
                // the navmesh: the nearest triangle (0 when under the feet), of those the one nearest in height
                var best = (gap: float.NaN, dist: float.MaxValue); var far = (dist: float.MaxValue, at: new P3Float());
                foreach (var n in navs[space])
                    foreach (var (a, b, c) in n.Tris)
                    {
                        var (dist, z) = Nearest2D(a, b, c, p.X, p.Y);
                        if (dist < far.dist) far = (dist, new P3Float((a.X + b.X + c.X) / 3, (a.Y + b.Y + c.Y) / 3, (a.Z + b.Z + c.Z) / 3));
                        if (dist > 150) continue;
                        var gap = p.Z - z;
                        if (MathF.Abs(gap) > 1000) continue; // a navmesh a storey or more away (another room of a shared cell) is not under this actor
                        if (dist < best.dist - 0.5f || (dist <= best.dist + 0.5f && MathF.Abs(gap) < MathF.Abs(best.gap))) best = (gap, dist);
                    }
                var hits = Under(space, key, p.X, p.Y);
                var water = Water(space, p.X, p.Y);
                var support = hits.Where(h => h.Kind != "water").FirstOrDefault(h => h.Top <= p.Z + 10);
                var floor = support == null ? float.NaN : p.Z - support.Top;
                if ((float.IsNaN(best.gap) || best.gap > 40) && Swims(p.Z, water))
                    detail = float.IsNaN(best.gap) ? "swimming (under the water, no navmesh)" : $"swimming {best.gap:F0} over the navmesh";
                else if (float.IsNaN(best.gap) && r is IPlacedNpcGetter pn && !Aggressive(pn.Base.FormKey))
                {
                    detail = $"standing (no navmesh in the host), floor {floor:+0;-0;0} on {support?.EditorId ?? support?.Kind}";
                    if (support == null || floor > 40 || floor < -1) fail = detail + List(hits);
                }
                else
                {
                    detail = float.IsNaN(best.gap) ? $"no navmesh within 150 (nearest {far.dist:F0} off, centre {far.at.X:F0},{far.at.Y:F0},{far.at.Z:F0})"
                        : $"navmesh gap {best.gap:F0} at {best.dist:F0} off, ground {(support == null ? "none" : $"{floor:+0;-0;0} on {support.EditorId ?? support.Kind}")}";
                    var onWater = water is float w2 && p.Z >= w2 - 1 && p.Z - w2 <= 40;
                    if (float.IsNaN(best.gap) || best.gap > 40 || best.gap < -1) fail = detail;
                    else if (!onWater && (support == null || floor > 40))
                    {
                        warn = "no floor under the navmesh (land, a model's mesh or its collision, water)" + List(hits);
                        moveTo = Proven(space, p);
                        if (moveTo is { } m) warn += $"; settle moves it to the nearest proven floor {m.X:F0},{m.Y:F0},{m.Z:F0} ({Dist2(m, p):F0} off)";
                    }
                }
                // another person's body: an actor standing within a body's width (BodyWidth) of another placed, enabled
                // one is inside them when both stand (MN05's Keel-Raa and his two blades, packed into one another)
                foreach (var lo in refsIn.In[space].Values)
                    if (!lo.Obj && lo.Placed && (lo.Flags & 0x800) == 0 && lo.Key != key && (r.MajorRecordFlagsRaw & 0x800) == 0
                        && MathF.Abs(lo.Z - p.Z) < 100 && MathF.Sqrt((lo.X - p.X) * (lo.X - p.X) + (lo.Y - p.Y) * (lo.Y - p.Y)) < BodyWidth)
                        fail = (fail == null ? "" : fail + "; ") + $"within {BodyWidth} of person {lo.Key.IDString()}:{lo.Key.ModKey}, inside their body";
                // the body: a static's or furniture's mesh within 200 whose box holds any of the actor's column, crossing it
                foreach (var lo in refsIn.In[space].Values)
                {
                    if (!lo.Obj || !lo.Placed || (lo.Flags & 0x800) != 0 || Dist2(new P3Float(lo.X, lo.Y, lo.Z), p) > 200) continue;
                    if (types.GetValueOrDefault(lo.Base) is not ("STAT" or "FURN") || Skip(lo.Base)) continue;
                    var o = (IPlacedObjectGetter)refsIn.Rec(lo); var op = o.Placement!;
                    if (Surface.Base(o.Base.FormKey) is not { } bs || bs.Model is not { } model || bs.ObjectBounds is not { } ob) continue;
                    var s = o.Scale ?? 1; var rot = Surface.RefRot(op.Rotation);
                    var inv = new[] { rot[0], rot[3], rot[6], rot[1], rot[4], rot[7], rot[2], rot[5], rot[8] };
                    // the box holds the body anywhere up its column (30, 60 or 110 up): a low crate or table under the
                    // waist holds the foot of the column alone (Varus Atrius stood in MN05's long crate)
                    bool Holds(float up)
                    {
                        var d = Surface.Mul(inv, new P3Float(p.X - op.Position.X, p.Y - op.Position.Y, p.Z + up - op.Position.Z), 1 / s);
                        return d.X >= ob.First.X && d.X <= ob.Second.X && d.Y >= ob.First.Y && d.Y <= ob.Second.Y && d.Z >= ob.First.Z && d.Z <= ob.Second.Z;
                    }
                    if (!Holds(30) && !Holds(60) && !Holds(110)) continue;
                    if (Surface.Mesh(assets, model) is { } tris && Body(tris, rot, op.Position, s, p))
                        fail = (fail == null ? "" : fail + "; ") + $"body inside {bs.EditorID} ({o.FormKey.IDString()}:{o.FormKey.ModKey})";
                }
            }
            else if (r is IPlacedObjectGetter o)
            {
                if (merchant.Contains(key) || o.Primitive != null || Skip(o.Base.FormKey)) continue;
                // a thing turned by hand about x or y is fixed on a wall or a trunk (QuestForm.Tilt): it rests on no ground
                static bool Turned(float a) => MathF.Abs(MathF.IEEERemainder(a, 2 * MathF.PI)) > 0.1f;
                if (Turned(pl.Rotation.X) || Turned(pl.Rotation.Y)) { results.Add(new Result(key, where, r.EditorID, p, null, "fixed as its spot turns it", null, false)); continue; }
                var ty = types[o.Base.FormKey];
                var s = o.Scale ?? 1; var rot = Surface.RefRot(pl.Rotation); var bottom = p.Z;
                var ob = bounds.GetValueOrDefault(o.Base.FormKey);
                // the bottom is the mesh's own lowest point in the ref's pose (its real triangles, never its bounds);
                // the bounds only where the base has no mesh to read
                var feet = Surface.Base(o.Base.FormKey) is { Model: { } fm } ? Surface.Mesh(assets, fm) : null;
                if (feet is { Count: > 0 })
                    bottom = feet.SelectMany(t => new[] { t.a, t.b, t.c }).Min(v => Surface.Add(p, Surface.Mul(rot, v, s)).Z);
                else if (ob != null)
                {
                    bottom = float.MaxValue;
                    foreach (var cx in new[] { ob.First.X, ob.Second.X }) foreach (var cy in new[] { ob.First.Y, ob.Second.Y }) foreach (var cz in new[] { ob.First.Z, ob.Second.Z })
                        bottom = MathF.Min(bottom, Surface.Add(p, Surface.Mul(rot, new P3Float(cx, cy, cz), s)).Z);
                }
                var hits = Under(space, key, p.X, p.Y);
                var big = ob != null && MathF.Max(ob.Second.X - ob.First.X, ob.Second.Y - ob.First.Y) * s >= 256 && ty is "STAT" or "ACTI" or "FLOR" or "MSTT";
                Surface.Hit? near;
                if (big)
                {
                    // the support: the land or water when the bottom is in them, else the highest surface no more than 10 above it
                    near = hits.Where(h => h.Kind is "land" or "water").FirstOrDefault(h => h.Top >= bottom) ?? hits.FirstOrDefault(h => h.Top <= bottom + 10);
                }
                else near = hits.MinBy(h => MathF.Abs(bottom - h.Top));
                var gap = near == null ? float.NaN : big ? MathF.Max(0, bottom - near.Top) : bottom - near.Top;
                detail = near == null ? "no surface" : $"{ty}{(big ? " structure" : "")} bottom {gap:+0;-0;0} on {near.EditorId ?? near.Kind}";
                // a piece may sink into its surface by as much as a hand seat does (QuestForm.SettleDrop), never float
                if (near == null || gap > 10 || gap < -QuestForm.SettleDrop) { fail = detail + List(hits); if (near != null) fixZ = p.Z - gap; }
            }
            else continue;
            results.Add(new Result(key, where, r.EditorID, p, fail, warn == null ? detail : detail + "; WARN " + warn, fixZ, warn != null, moveTo));
        }
        return results;
    }

    // The model-exists check: every ref of ours, and every load-order ref that hosts one of ours (its rotated, scaled bounds
    // hold our ref's point, z within 200: the building or floor a quest uses as a place), fails when its base names a model
    // that resolves in no archive or loose folder of the load order (matched without case, Surface.Assets). Bases with no
    // model are not checked; a host disabled at start is not a place.
    public static List<Result> Models(List<ISkyrimModGetter> all, ModKey ours, Surface.Assets assets)
    {
        // a base by the load order's winner (Survey.Records, shared), and only the spaces our refs stand in, and of a
        // world only the cells within reach of them (a host is judged within 8,000 units of one of ours: two cells and
        // a margin), never every ref of every world
        var recs = Survey.Records(all);
        var baseOf = new Dictionary<FormKey, (string? EditorID, string? Model, IObjectBoundsGetter? Bounds)>();
        bool BaseOf(FormKey k, out (string? EditorID, string? Model, IObjectBoundsGetter? Bounds) b)
        {
            if (!baseOf.TryGetValue(k, out b))
                baseOf[k] = b = recs.Get(k) is { } r && r is IModeledGetter md
                    ? (r.EditorID, md.Model?.File.DataRelativePath.Path, (r as IObjectBoundedGetter)?.ObjectBounds) : (null, null, null);
            return b.Model != null || b.EditorID != null;
        }
        var oursMod = all.First(m => m.ModKey == ours);
        var ourCells = new HashSet<FormKey>(); var ourGrid = new Dictionary<FormKey, HashSet<(int, int)>>();
        foreach (var w in oursMod.Worldspaces)
        {
            var g = ourGrid[w.FormKey] = [];
            foreach (var r in (w.TopCell?.Persistent ?? []).Concat(w.TopCell?.Temporary ?? []).Concat(w.SubCells.SelectMany(b => b.Items).SelectMany(s => s.Items).SelectMany(c => c.Persistent.Concat(c.Temporary))))
                if (r.FormKey.ModKey == ours && r.Placement != null)
                {
                    var (gx, gy) = ((int)MathF.Floor(r.Placement.Position.X / 4096), (int)MathF.Floor(r.Placement.Position.Y / 4096));
                    for (var i = -3; i <= 3; i++) for (var j = -3; j <= 3; j++) g.Add((gx + i, gy + j));
                }
        }
        foreach (var c in oursMod.Cells.Records.SelectMany(b => b.SubBlocks).SelectMany(s => s.Cells)) ourCells.Add(c.FormKey);
        var spaces = new Dictionary<FormKey, (Dictionary<FormKey, (Snap r, string where)> objs, List<P3Float> ourAt)>();
        foreach (var m in all)
        {
            void Add(FormKey space, string where, IEnumerable<IPlacedGetter> rs)
            {
                if (!spaces.TryGetValue(space, out var d)) spaces[space] = d = ([], []);
                foreach (var r in rs)
                {
                    if (r.FormKey.ModKey == ours && m.ModKey == ours && r.Placement != null) d.ourAt.Add(r.Placement.Position);
                    if (r is not IPlacedObjectGetter) continue;
                    if ((r.MajorRecordFlagsRaw & 0x20) != 0) d.objs.Remove(r.FormKey); else d.objs[r.FormKey] = (Snap.Of(r, where), where);
                }
            }
            foreach (var w in m.Worldspaces)
            {
                if (!ourGrid.TryGetValue(w.FormKey, out var near)) continue;
                if (w.TopCell != null) Add(w.FormKey, w.EditorID ?? "", w.TopCell.Persistent.Concat(w.TopCell.Temporary));
                foreach (var c in w.SubCells.SelectMany(b => b.Items).SelectMany(s => s.Items))
                    if (c.Grid is { } cg && near.Contains((cg.Point.X, cg.Point.Y))) Add(w.FormKey, w.EditorID ?? "", c.Persistent.Concat(c.Temporary));
            }
            foreach (var c in m.Cells.Records.SelectMany(b => b.SubBlocks).SelectMany(s => s.Cells))
                if (ourCells.Contains(c.FormKey)) Add(c.FormKey, c.EditorID ?? c.FormKey.ToString(), c.Persistent.Concat(c.Temporary));
        }
        var exists = new Dictionary<string, bool>(StringComparer.OrdinalIgnoreCase);
        bool Resolves(string model)
        {
            if (exists.TryGetValue(model, out var e)) return e;
            var rel = model.Replace('/', '\\'); if (!rel.StartsWith("meshes\\", StringComparison.OrdinalIgnoreCase)) rel = "meshes\\" + rel;
            return exists[model] = assets.Read(rel) != null;
        }
        var results = new List<Result>();
        foreach (var (space, (objs, at)) in spaces)
        {
            if (at.Count == 0) continue;
            foreach (var (r, where) in objs.Values)
            {
                if (!r.HasPl || !BaseOf(r.Base, out var b) || string.IsNullOrEmpty(b.Model)) continue;
                var pl = (Position: r.Pos, Rotation: r.Rot);
                if (r.Key.ModKey != ours)
                {
                    if ((r.Flags & 0x800) != 0 || b.Bounds is not { } ob) continue;
                    var s = r.Scale; var rot = Surface.RefRot(pl.Rotation);
                    var inv = new[] { rot[0], rot[3], rot[6], rot[1], rot[4], rot[7], rot[2], rot[5], rot[8] };
                    bool Holds(P3Float p)
                    {
                        if (MathF.Abs(p.X - pl.Position.X) > 8000 || MathF.Abs(p.Y - pl.Position.Y) > 8000) return false;
                        var d = Surface.Mul(inv, new P3Float(p.X - pl.Position.X, p.Y - pl.Position.Y, p.Z - pl.Position.Z), 1 / s);
                        return d.X >= ob.First.X && d.X <= ob.Second.X && d.Y >= ob.First.Y && d.Y <= ob.Second.Y && d.Z >= ob.First.Z - 200 / s && d.Z <= ob.Second.Z + 200 / s;
                    }
                    if (!at.Any(Holds)) continue;
                }
                var ok = Resolves(b.Model!);
                results.Add(new Result(r.Key, where, b.EditorID ?? r.EdId, pl.Position, ok ? null : $"model {b.Model} is in no archive or loose folder of the load order", b.Model!, null, false));
            }
        }
        return results;
    }

    static float Dist2(P3Float a, P3Float b) => MathF.Sqrt((a.X - b.X) * (a.X - b.X) + (a.Y - b.Y) * (a.Y - b.Y));

    // The horizontal distance from x,y to a triangle (0 inside) and the triangle's height at the nearest point.
    public static (float dist, float z) Nearest2D(P3Float a, P3Float b, P3Float c, float x, float y)
    {
        if (x < MathF.Min(a.X, MathF.Min(b.X, c.X)) - 150 || x > MathF.Max(a.X, MathF.Max(b.X, c.X)) + 150
            || y < MathF.Min(a.Y, MathF.Min(b.Y, c.Y)) - 150 || y > MathF.Max(a.Y, MathF.Max(b.Y, c.Y)) + 150)
            return (MathF.Sqrt((x - a.X) * (x - a.X) + (y - a.Y) * (y - a.Y)), a.Z);
        var den = (b.Y - c.Y) * (a.X - c.X) + (c.X - b.X) * (a.Y - c.Y);
        if (MathF.Abs(den) < 1e-6f) return (float.MaxValue, 0);
        var l1 = ((b.Y - c.Y) * (x - c.X) + (c.X - b.X) * (y - c.Y)) / den; var l2 = ((c.Y - a.Y) * (x - c.X) + (a.X - c.X) * (y - c.Y)) / den; var l3 = 1 - l1 - l2;
        if (l1 >= 0 && l2 >= 0 && l3 >= 0) return (0, l1 * a.Z + l2 * b.Z + l3 * c.Z);
        var best = (dist: float.MaxValue, z: 0f);
        foreach (var (u, v) in new[] { (a, b), (b, c), (c, a) })
        {
            float ex = v.X - u.X, ey = v.Y - u.Y, len = ex * ex + ey * ey;
            var t = len < 1e-6f ? 0 : Math.Clamp(((x - u.X) * ex + (y - u.Y) * ey) / len, 0, 1);
            float px = u.X + t * ex, py = u.Y + t * ey, d = MathF.Sqrt((x - px) * (x - px) + (y - py) * (y - py));
            if (d < best.dist) best = (d, u.Z + t * (v.Z - u.Z));
        }
        return best;
    }

    // A standing person's width: two closer than this stand inside each other (a body's half-width is 20 to 25)
    public const float BodyWidth = 50;

    // Whether a model's triangles cross an actor's body at the feet p: a vertical segment 30..110 up and horizontal
    // segments 40 wide at 40, 80 and 110 up (below 30 is the floor, steps and the slope the actor stands on).
    static bool Body(List<(P3Float a, P3Float b, P3Float c)> tris, float[] rot, P3Float origin, float scale, P3Float p)
    {
        var segs = new List<(P3Float, P3Float)> { (new(p.X, p.Y, p.Z + 30), new(p.X, p.Y, p.Z + 110)) };
        foreach (var h in new[] { 40f, 80f, 110f })
        {
            segs.Add((new(p.X - 20, p.Y, p.Z + h), new(p.X + 20, p.Y, p.Z + h)));
            segs.Add((new(p.X, p.Y - 20, p.Z + h), new(p.X, p.Y + 20, p.Z + h)));
        }
        foreach (var (a0, b0, c0) in tris)
        {
            var a = Surface.Add(origin, Surface.Mul(rot, a0, scale)); var b = Surface.Add(origin, Surface.Mul(rot, b0, scale)); var c = Surface.Add(origin, Surface.Mul(rot, c0, scale));
            if (MathF.Max(a.X, MathF.Max(b.X, c.X)) < p.X - 21 || MathF.Min(a.X, MathF.Min(b.X, c.X)) > p.X + 21
                || MathF.Max(a.Y, MathF.Max(b.Y, c.Y)) < p.Y - 21 || MathF.Min(a.Y, MathF.Min(b.Y, c.Y)) > p.Y + 21
                || MathF.Max(a.Z, MathF.Max(b.Z, c.Z)) < p.Z + 30 || MathF.Min(a.Z, MathF.Min(b.Z, c.Z)) > p.Z + 110) continue;
            foreach (var (s0, s1) in segs) if (Crosses(s0, s1, a, b, c)) return true;
        }
        return false;
    }

    // Segment-triangle intersection (Moller-Trumbore).
    static bool Crosses(P3Float s0, P3Float s1, P3Float a, P3Float b, P3Float c)
    {
        static P3Float Sub(P3Float u, P3Float v) => new(u.X - v.X, u.Y - v.Y, u.Z - v.Z);
        static P3Float Cross(P3Float u, P3Float v) => new(u.Y * v.Z - u.Z * v.Y, u.Z * v.X - u.X * v.Z, u.X * v.Y - u.Y * v.X);
        static float Dot(P3Float u, P3Float v) => u.X * v.X + u.Y * v.Y + u.Z * v.Z;
        var dir = Sub(s1, s0); var e1 = Sub(b, a); var e2 = Sub(c, a); var h = Cross(dir, e2); var det = Dot(e1, h);
        if (MathF.Abs(det) < 1e-7f) return false;
        var f = 1 / det; var sv = Sub(s0, a); var u = f * Dot(sv, h); if (u < 0 || u > 1) return false;
        var q = Cross(sv, e1); var v = f * Dot(dir, q); if (v < 0 || u + v > 1) return false;
        var t = f * Dot(e2, q); return t >= 0 && t <= 1;
    }
}
