// `wavestudy <Data dir> <plugin names...> -- <descriptor edid substring>`: how the load order plays a sound by placed
// markers rather than by region, for the shore waves (docs/design/soundscape.md "Shore waves"): every sound marker (SOUN)
// whose descriptor's editor id holds the substring, its descriptor's output model, and each placed reference of it in an
// exterior worldspace (worldspace, position, the cell's water height, the land height under it read from the cell's
// heightmap). Prints tab-separated rows; nothing is written.
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Skyrim;
using Noggog;

static class WaveStudy
{
    public static int Run(string[] a)
    {
        int sep = Array.IndexOf(a, "--");
        var mods = a[1..sep].Select(p => SkyrimMod.CreateFromBinaryOverlay(Path.Combine(a[0], p), SkyrimRelease.SkyrimSE, Survey.NoStrings)).ToList();
        var cache = mods.Cast<ISkyrimModGetter>().ToImmutableLinkCache<ISkyrimMod, ISkyrimModGetter>();
        var pat = a[sep + 1];
        var markers = new Dictionary<FormKey, string>();
        foreach (var s in cache.PriorityOrder.WinningOverrides<ISoundMarkerGetter>())
        {
            if (!cache.TryResolve<ISoundDescriptorGetter>(s.SoundDescriptor.FormKey, out var d) || d.EditorID is null || !d.EditorID.Contains(pat)) continue;
            var om = cache.TryResolve<ISoundOutputModelGetter>(d.OutputModel.FormKey, out var o) ? o : null;
            markers[s.FormKey] = s.EditorID ?? s.FormKey.ToString();
            Console.WriteLine($"SOUN\t{s.EditorID}\t{d.EditorID}\tatt={d.StaticAttenuation}\tmodel={om?.EditorID}\tmin={om?.Attenuation?.MinDistance}\tmax={om?.Attenuation?.MaxDistance}\tcurve={string.Join(",", om?.Attenuation?.Curve ?? Array.Empty<byte>())}");
        }
        foreach (var m in mods) foreach (var ws in m.Worldspaces) foreach (var bl in ws.SubCells) foreach (var sb in bl.Items) foreach (var cell in sb.Items)
        foreach (var r in (cell.Temporary ?? []).Concat(cell.Persistent ?? []).OfType<IPlacedObjectGetter>())
        {
            if (!markers.TryGetValue(r.Base.FormKey, out var name) || r.Placement is null) continue;
            var p = r.Placement.Position;
            float water = cell.WaterHeight is float wh && wh < 1e6 && !float.IsNaN(wh) ? wh : ws.LandDefaults?.DefaultWaterHeight ?? 0;
            string land = "";
            if (cell.Landscape?.VertexHeightMap is { } hm && cell.Grid is { } g)
            {
                // 33 x 33 vertices, 128 units apart, from the cell's south-west corner; heights accumulate from the offset (x8)
                int ix = Math.Clamp((int)Math.Round((p.X - g.Point.X * 4096f) / 128f), 0, 32), iy = Math.Clamp((int)Math.Round((p.Y - g.Point.Y * 4096f) / 128f), 0, 32);
                float row = hm.Offset, h = 0;
                for (int y = 0; y <= iy; y++)
                {
                    row += hm.HeightMap[new P2Int(0, y)];
                    h = row;
                    if (y == iy) for (int x = 1; x <= ix; x++) h += hm.HeightMap[new P2Int(x, y)];
                }
                land = (h * 8).ToString("0");
            }
            Console.WriteLine($"REF\t{name}\t{ws.EditorID}\t{p.X:0}\t{p.Y:0}\t{p.Z:0}\twater={water:0}\tland={land}");
        }
        return 0;
    }
}
