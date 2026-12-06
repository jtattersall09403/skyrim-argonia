using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

// captivestudy <Skyrim.esm>: how Skyrim.esm holds a caged or bound captive (docs/design/blocks.md, a held person):
// the members of CaptiveFaction and dunPrisonerFaction, their AI data and their packages (procedure, location and radius).
static class CaptiveStudy
{
    public static int Run(string[] a)
    {
        // captivestudy pos <plugin> <form key>...: where those placed refs stand (a cage and its door read back)
        if (a[0] == "pos")
        {
            using var m = SkyrimMod.CreateFromBinaryOverlay(a[1], SkyrimRelease.SkyrimSE, Survey.NoStrings);
            if (a.Length == 2) { foreach (var o in m.EnumerateMajorRecords<IPlacedObjectGetter>()) Console.WriteLine($"{o.FormKey} {o.EditorID} {o.Base.FormKey} {o.Placement?.Position.Z:F1}"); return 0; }
            var want = a[2..].Select(x => FormKey.Factory(x)).ToHashSet();
            foreach (var r in m.EnumerateMajorRecords<IPlacedObjectGetter>().Where(r => want.Contains(r.FormKey)))
                Console.WriteLine($"{r.FormKey} base {r.Base.FormKey} at {r.Placement?.Position} rot {r.Placement?.Rotation}");
            return 0;
        }
        // captivestudy cage <base> <plugin>...: every placed ref of a base (a cage door, a cage) with the three nearest placed
        // refs in its cell: door against cage, scale, flags, lock, owner, enable parent, linked refs (Skyrim's against ours)
        if (a[0] == "cage")
        {
            var door = FormKey.Factory(a[1]);
            foreach (var path in a[2..])
            {
                using var m = SkyrimMod.CreateFromBinaryOverlay(path, SkyrimRelease.SkyrimSE, Survey.NoStrings);
                using var sk = SkyrimMod.CreateFromBinaryOverlay(Path.Combine(Path.GetDirectoryName(Path.GetFullPath(a[2]))!, "Skyrim.esm"), SkyrimRelease.SkyrimSE, Survey.NoStrings);
                var names = sk.EnumerateMajorRecords<Mutagen.Bethesda.Plugins.Records.IMajorRecordGetter>().Where(x => x is IDoorGetter || x is IStaticGetter || x is IActivatorGetter || x is IContainerGetter || x is IMoveableStaticGetter).ToDictionary(x => x.FormKey, x => $"{x.GetType().Name.Replace("BinaryOverlay", "")}:{x.EditorID}");
                var all = new List<(string cell, IPlacedObjectGetter r)>();
                foreach (var cg in m.EnumerateMajorRecords<ICellGetter>())
                    foreach (var r in cg.Temporary.Concat(cg.Persistent).OfType<IPlacedObjectGetter>()) all.Add((cg.FormKey.ToString(), r));
                foreach (var (cell, d) in all.Where(x => x.r.Base.FormKey == door))
                {
                    var p = d.Placement!;
                    var near = all.Where(x => x.cell == cell && x.r.FormKey != d.FormKey && x.r.Placement != null)
                        .Select(x => (x.r, dist: (x.r.Placement!.Position - p.Position).Magnitude)).OrderBy(x => x.dist).Take(3).ToList();
                    Console.WriteLine($"{Path.GetFileName(path)} {(names.TryGetValue(door, out var dn) ? dn : "")} ref {d.FormKey} cell {cell} at {p.Position} rot {p.Rotation} scale {d.Scale} flags {d.MajorRecordFlagsRaw:X} lock lvl={d.Lock?.Level} key={d.Lock?.Key.FormKey} lflags={d.Lock?.Flags} owner={d.Owner.FormKey} enpar={d.EnableParent?.Reference.FormKey} linked={d.LinkedReferences.Count}");
                    foreach (var (r, dist) in near)
                        Console.WriteLine($"   near {r.FormKey} base {r.Base.FormKey} {(names.TryGetValue(r.Base.FormKey, out var nm) ? nm : "")} d={dist:F0} rel={r.Placement!.Position - p.Position} rot {r.Placement.Rotation} scale {r.Scale} flags {r.MajorRecordFlagsRaw:X}");
                }
            }
            return 0;
        }
        var mod = SkyrimMod.CreateFromBinaryOverlay(a[0], SkyrimRelease.SkyrimSE, Survey.NoStrings);
        var facs = mod.Factions.Where(f => (f.EditorID ?? "").Contains("Captive") || f.EditorID == "dunPrisonerFaction").ToDictionary(f => f.FormKey, f => f.EditorID);
        var packs = mod.Packages.ToDictionary(p => p.FormKey);
        var tally = new Dictionary<string, int>();
        foreach (var n in mod.Npcs.Where(n => n.Factions.Any(f => facs.ContainsKey(f.Faction.FormKey)) || (n.EditorID ?? "").Contains("Captive") || (n.EditorID ?? "").Contains("Prisoner")))
        {
            var ps = n.Packages.Select(l => packs.TryGetValue(l.FormKey, out var p) ? p : null).Where(p => p != null).ToList();
            var desc = string.Join("; ", ps.Select(p => $"{p!.EditorID}[{p.PackageTemplate.FormKey}] loc={p.Data.Values.OfType<IPackageDataLocationGetter>().Select(l => l.Location.Target?.GetType().Name + " r" + l.Location.Radius).FirstOrDefault()}"));
            foreach (var p in ps) tally[p!.EditorID ?? "?"] = tally.GetValueOrDefault(p!.EditorID ?? "?") + 1;
            Console.WriteLine($"{n.EditorID} {n.FormKey} fac={string.Join(",", n.Factions.Where(f => facs.ContainsKey(f.Faction.FormKey)).Select(f => facs[f.Faction.FormKey]))} aggr={n.AIData.Aggression} conf={n.AIData.Confidence} assist={n.AIData.Assistance} | {desc}");
        }
        foreach (var (k, v) in tally.OrderByDescending(x => x.Value)) Console.WriteLine($"package {k}: {v}");
        return 0;
    }
}
