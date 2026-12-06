using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

// captivestudy <Skyrim.esm>: how Skyrim.esm holds a caged or bound captive (docs/design/blocks.md, a held person):
// the members of CaptiveFaction and dunPrisonerFaction, their AI data and their packages (procedure, location and radius).
static class CaptiveStudy
{
    public static int Run(string[] a)
    {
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
