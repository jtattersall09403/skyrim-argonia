using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;
using Noggog;

// A region's area, Skyrim's way: every REGN of Skyrim.esm whose sound data names a music type (WeatherPineForest,
// WeatherSnow, WeatherTundra, WeatherReach, WeatherTundraMarsh ...) has region areas (RPLI/RPLD point lists, 4 to 127
// points), and its cells list it too (XCLR). Ours are drawn from the cells that list each region: one rectangle per run
// of neighbouring cells along a row (a region area is one polygon without holes). Border regions keep their own outline.
static class RegionAreas
{
    const float Cell = 4096;

    public static int Lay(SkyrimMod mod)
    {
        var runs = 0;
        var byRegion = new Dictionary<FormKey, List<(int x, int y)>>();
        foreach (var w in mod.Worldspaces)
            foreach (var b in w.SubCells) foreach (var sb in b.Items) foreach (var c in sb.Items)
                if (c.Grid is { } g)
                    foreach (var r in c.Regions ?? [])
                        (byRegion.TryGetValue(r.FormKey, out var l) ? l : byRegion[r.FormKey] = new()).Add((g.Point.X, g.Point.Y));
        foreach (var reg in mod.Regions)
        {
            if (reg.MajorFlags.HasFlag(Region.MajorFlag.BorderRegion) || !byRegion.TryGetValue(reg.FormKey, out var cells)) continue;
            reg.RegionAreas.Clear();
            foreach (var row in cells.Distinct().GroupBy(c => c.y).OrderBy(g => g.Key))
            {
                var xs = row.Select(c => c.x).OrderBy(x => x).ToList();
                for (int i = 0; i < xs.Count;)
                {
                    int j = i;
                    while (j + 1 < xs.Count && xs[j + 1] == xs[j] + 1) j++;
                    float x0 = xs[i] * Cell, x1 = (xs[j] + 1) * Cell, y0 = row.Key * Cell, y1 = y0 + Cell;
                    reg.RegionAreas.Add(new RegionArea
                    {
                        EdgeFallOff = 0,
                        RegionPointListData = new ExtendedList<P2Float> { new(x0, y0), new(x1, y0), new(x1, y1), new(x0, y1) },
                    });
                    runs++;
                    i = j + 1;
                }
            }
        }
        return runs;
    }
}
