// `musicstudy <Data dir> <plugins...>`: how Skyrim makes a town's music play outdoors and in its rooms, as the load order's last winner.
// Prints every MUSC (priority, flags, fade), every worldspace's music, every LCTN with a music type, every
// exterior cell that sets its own music (XCMO) with its world, grid and regions, and every interior cell with its music,
// location and parent location (ICELL). Read only.
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Skyrim;

static class MusicStudy
{
    public static int Run(string[] a)
    {
        var mods = a[1..].Select(p => SkyrimMod.CreateFromBinaryOverlay(Path.Combine(a[0], p), SkyrimRelease.SkyrimSE, Survey.NoStrings)).ToList();
        var cache = mods.Cast<ISkyrimModGetter>().ToImmutableLinkCache<ISkyrimMod, ISkyrimModGetter>();
        string Id(FormKey k) => k.IsNull ? "-" : cache.TryResolveIdentifier(k, out var e) && e is not null ? e : k.ToString();
        foreach (var m in cache.PriorityOrder.WinningOverrides<IMusicTypeGetter>().OrderBy(m => m.Data?.Priority))
            Console.WriteLine($"MUSC {m.FormKey} {m.EditorID} prio={m.Data?.Priority} flags={m.Flags} fade={m.FadeDuration} tracks={m.Tracks?.Count}");
        foreach (var w in cache.PriorityOrder.WinningOverrides<IWorldspaceGetter>())
            Console.WriteLine($"WRLD {w.EditorID} music={Id(w.Music.FormKey)}");
        foreach (var l in cache.PriorityOrder.WinningOverrides<ILocationGetter>())
            if (!l.Music.IsNull) Console.WriteLine($"LCTN {l.EditorID} music={Id(l.Music.FormKey)}");
        foreach (var r in cache.PriorityOrder.WinningOverrides<IRegionGetter>())
            Console.WriteLine($"REGN {r.EditorID} world={Id(r.Worldspace.FormKey)} music={(r.Sounds is { } s && !s.Music.IsNull ? Id(s.Music.FormKey) : "-")} prio={r.Sounds?.Priority} flags={r.Sounds?.Flags} areas={r.RegionAreas.Count} points={r.RegionAreas.Sum(x => x.RegionPointListData.Count)}");
        var seen = new HashSet<FormKey>();
        foreach (var m in Enumerable.Reverse(mods))
            foreach (var w in m.Worldspaces)
                foreach (var b in w.SubCells) foreach (var sb in b.Items) foreach (var c in sb.Items)
                {
                    if (!seen.Add(c.FormKey)) continue;
                    var regs = string.Join(",", (c.Regions ?? []).Select(r => Id(r.FormKey)));
                    bool town = regs.Contains("Town") || regs.Contains("City") || regs.Contains("WeatherWhiterun");
                    if (w.EditorID == "Tamriel") Console.WriteLine($"TCELL {(c.Music.IsNull ? "none" : "set")} {(c.Regions ?? []).Count}");
                    if (!c.Music.IsNull || town)
                        Console.WriteLine($"CELL {w.EditorID} {c.Grid?.Point} {c.EditorID} music={Id(c.Music.FormKey)} loc={Id(c.Location.FormKey)} regions={regs}");
                }
        // Interiors: every interior cell, its own music type (XCMO; "-" plays what the engine falls back to), its
        // location and that location's parent, so a hall's music can be set against its town's houses and shops.
        var seenI = new HashSet<FormKey>();
        foreach (var m in Enumerable.Reverse(mods))
            foreach (var b in m.Cells.Records) foreach (var sb in b.SubBlocks) foreach (var c in sb.Cells)
            {
                if (!seenI.Add(c.FormKey)) continue;
                var loc = cache.TryResolve<ILocationGetter>(c.Location.FormKey, out var l) ? l : null;
                var parent = loc is null ? "-" : Id(loc.ParentLocation.FormKey);
                Console.WriteLine($"ICELL {c.EditorID} music={Id(c.Music.FormKey)} loc={Id(c.Location.FormKey)} parent={parent} name={c.Name?.String}");
            }
        return 0;
    }
}
