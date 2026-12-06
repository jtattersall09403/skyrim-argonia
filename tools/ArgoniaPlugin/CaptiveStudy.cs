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
        // captivestudy flags <Skyrim.esm>: the stay packages carrying Ignore Combat, with the NPCs that run them; and the
        // Hello lines spoken by captives and prisoners (subtype, conditions) - how Bethesda's prisoner keeps still and calls
        if (a[0] == "name")
        {
            using var nm = SkyrimMod.CreateFromBinaryOverlay(a[1], SkyrimRelease.SkyrimSE, Survey.NoStrings);
            foreach (var d in nm.Doors.Where(d => a[2..].Contains(d.FormKey.ToString())))
                Console.WriteLine($"{d.EditorID} name null={d.Name == null} str={d.Name?.String ?? "(null)"} type={d.Name?.GetType().Name}");
            return 0;
        }
        // captivestudy freed <Skyrim.esm> <word>...: packages whose editor id holds a word (Prisoner, Freed, Flee): template,
        // flags, location targets and conditions - how Bethesda walks a freed captive out and away
        if (a[0] == "freed")
        {
            using var fm = SkyrimMod.CreateFromBinaryOverlay(a[1], SkyrimRelease.SkyrimSE, Survey.NoStrings);
            foreach (var p in fm.Packages.Where(p => a.Skip(2).Any(w => (p.EditorID ?? "").Contains(w, StringComparison.OrdinalIgnoreCase))))
            {
                var data = string.Join(" ", p.Data.Select(kv => kv.Value switch
                {
                    IPackageDataLocationGetter l => $"{kv.Key}:loc={l.Location.Target.GetType().Name.Replace("Getter", "")}" + (l.Location.Target is ILocationTargetGetter t ? $"({t.Link.FormKey})" : "") + $"r{l.Location.Radius}",
                    IPackageDataTargetGetter tg => $"{kv.Key}:target={tg.Target.GetType().Name}",
                    _ => $"{kv.Key}:{kv.Value.GetType().Name.Replace("PackageData", "").Replace("Getter", "")}",
                }));
                var conds = string.Join("; ", p.Conditions.Select(c => $"{c.Data.GetType().Name.Replace("ConditionData", "")} {c.CompareOperator} {(c is IConditionFloatGetter f ? f.ComparisonValue : 0)}"));
                Console.WriteLine($"{p.FormKey} {p.EditorID} tmpl={p.PackageTemplate.FormKey} flags={p.Flags} | {data} | {conds}");
            }
            return 0;
        }
        if (a[0] == "ref")
        {
            using var rm = SkyrimMod.CreateFromBinaryOverlay(a[1], SkyrimRelease.SkyrimSE, Survey.NoStrings);
            foreach (var r in rm.EnumerateMajorRecords<IPlacedObjectGetter>().Where(r => a.Skip(2).Contains(r.FormKey.ToString()) || a.Skip(2).Contains(r.Base.FormKey.ToString()) || (a[2] == "locked" && r.Lock != null)))
                Console.WriteLine($"{r.FormKey} base={r.Base.FormKey} flags={r.MajorRecordFlagsRaw:X} lock={(r.Lock is { } l ? $"{(int)l.Level:X}/{(int)l.Flags:X}/{l.Key.FormKey}/{Convert.ToHexString(l.Unused.ToArray())}/{Convert.ToHexString(l.Unused2.ToArray())}" : "none")} parent={r.EnableParent?.Reference.FormKey}");
            foreach (var p in rm.Packages.Where(p => a.Skip(2).Contains(p.EditorID)))
                Console.WriteLine($"{p.EditorID}: {string.Join("; ", p.Conditions.Select(c => c.Data.GetType().Name.Replace("ConditionData", "").Replace("BinaryOverlay", "") + (c is IConditionFloatGetter f ? $" {f.CompareOperator} {f.ComparisonValue}" : "")))}");
            return 0;
        }
        if (a[0] == "fgconds")
        {
            using var fm = SkyrimMod.CreateFromBinaryOverlay(a[1], SkyrimRelease.SkyrimSE, Survey.NoStrings);
            var fg = FormKey.Factory("03C1C4:Skyrim.esm");
            var ct = new Dictionary<string, int>(); var total = 0;
            foreach (var p in fm.Packages.Where(p => p.PackageTemplate.FormKey == fg))
            {
                total++;
                foreach (var c in p.Conditions.Select(c => c.Data.GetType().Name.Replace("ConditionData", "").Replace("BinaryOverlay", "")).Distinct())
                    ct[c] = ct.GetValueOrDefault(c) + 1;
            }
            Console.WriteLine($"force-greet packages {total}");
            foreach (var (k, v) in ct.OrderByDescending(x => x.Value)) Console.WriteLine($"  {k}: {v}");
            return 0;
        }
        if (a[0] == "flags")
        {
            using var sm = SkyrimMod.CreateFromBinaryOverlay(a[1], SkyrimRelease.SkyrimSE, Survey.NoStrings);
            var ig = sm.Packages.Where(p => p.Flags.HasFlag(Package.Flag.IgnoreCombat)).ToDictionary(p => p.FormKey);
            foreach (var p in ig.Values.Where(p => (p.EditorID ?? "").Contains("Stay") || (p.EditorID ?? "").Contains("Captive") || (p.EditorID ?? "").Contains("Prisoner")))
            {
                var who = sm.Npcs.Where(n => n.Packages.Any(l => l.FormKey == p.FormKey)).Select(n => n.EditorID).Take(4);
                Console.WriteLine($"pkg {p.EditorID} {p.FormKey} tmpl={p.PackageTemplate.FormKey} flags={p.Flags} npcs={string.Join(",", who)}");
            }
            var quests = sm.Quests.ToDictionary(q => q.FormKey, q => q.EditorID);
            var pris = sm.Npcs.Where(n => (n.EditorID ?? "").Contains("Prisoner") || (n.EditorID ?? "").Contains("Captive")).Select(n => n.FormKey).ToHashSet();
            Console.WriteLine($"hello topics {sm.DialogTopics.Count(d => d.Subtype == DialogTopic.SubtypeEnum.Hello)} infos {sm.DialogTopics.Where(d => d.Subtype == DialogTopic.SubtypeEnum.Hello).Sum(d => d.Responses.Count)}");
            foreach (var d in sm.DialogTopics.Where(d => d.Subtype == DialogTopic.SubtypeEnum.Hello))
                foreach (var i in d.Responses)
                {
                    var cs = i.Conditions.OfType<IConditionFloatGetter>().ToList();
                    var qn = quests.TryGetValue(d.Quest.FormKey, out var qe) ? qe ?? "" : "";
                    var hit = cs.Any(c => c.Data is IGetIsIDConditionDataGetter g && pris.Contains(g.Object.Link.FormKey)) || qn.StartsWith("dunFellglow") || qn.StartsWith("MQ201");
                    if (!hit && a.Length < 3) continue;
                    Console.WriteLine($"hello {qn} {d.EditorID} info {i.FormKey} quest={d.Quest.FormKey} flags={i.Flags?.Flags} cond: " + string.Join(" ; ", cs.Select(c => $"{c.Data.GetType().Name.Replace("ConditionData", "").Replace("BinaryOverlay", "")}({(c.Data is IGetIsIDConditionDataGetter g ? g.Object.Link.FormKey.ToString() : c.Data is IGetDistanceConditionDataGetter gd ? "dist " + gd.RunOnType : "")}) {c.CompareOperator} {c.ComparisonValue}")));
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
