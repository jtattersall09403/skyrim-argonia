using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

// locationstudy <Skyrim.esm> [editor ids..]: how Skyrim.esm gives a place its location (docs/design/blocks.md, "A place's
// location"): each location's name, parent, keywords, world location marker and radius, its static references by type
// (the map marker's MapMarkerRefType row), how many exterior and interior cells name it, and the map marker refs that
// carry it.
static class LocationStudy
{
    static readonly string[] Default = { "WhiterunLocation", "RiverwoodLocation", "RiverwoodSleepingGiantInnLocation",
        "WhiterunBreezehomeLocation", "WhiterunJorrvaskrLocation", "HalfmoonMillLocation", "BleakFallsBarrowLocation",
        "BrokenTuskGiantCampLocation", "HalldirsCairnLocation", "ValtheimTowersLocation", "WhiterunHoldLocation" };

    static IEnumerable<ILocationRefTypeReferenceGetter> Statics(ILocationGetter l) => l.LocationRefTypeReferencesStatic ?? [];
    public static int Run(string[] a)
    {
        var mod = SkyrimMod.CreateFromBinaryOverlay(a[0], SkyrimRelease.SkyrimSE, Survey.NoStrings);
        if (a.Length > 1 && a[1] == "ids")
        {
            foreach (var r in mod.EnumerateMajorRecords().Where(r => r.EditorID != null && (r.EditorID.StartsWith("LocType") || r.EditorID.StartsWith("LocSet") || r.EditorID is "MapMarkerRefType" or "LocationCenterMarker")))
                Console.WriteLine($"{r.EditorID} {r.FormKey}");
            return 0;
        }
        var want = a.Length > 1 ? a[1..] : Default;
        var ed = mod.EnumerateMajorRecords().Where(r => r.EditorID != null).GroupBy(r => r.FormKey).ToDictionary(g => g.Key, g => g.First().EditorID!);
        string E(FormKey k) => k.IsNull ? "-" : ed.TryGetValue(k, out var e) ? e : k.ToString();
        var ext = new Dictionary<FormKey, int>(); var inn = new Dictionary<FormKey, List<string>>();
        foreach (var ws in mod.Worldspaces)
            foreach (var b in ws.SubCells) foreach (var sb in b.Items) foreach (var c in sb.Items)
                if (!c.Location.IsNull) ext[c.Location.FormKey] = ext.GetValueOrDefault(c.Location.FormKey) + 1;
        foreach (var b in mod.Cells) foreach (var sb in b.SubBlocks) foreach (var c in sb.Cells)
            if (!c.Location.IsNull) { if (!inn.TryGetValue(c.Location.FormKey, out var l)) inn[c.Location.FormKey] = l = new(); l.Add(c.EditorID ?? "?"); }
        var markers = mod.Worldspaces.Where(w => w.TopCell != null).SelectMany(w => w.TopCell!.Persistent.OfType<IPlacedObjectGetter>())
            .Where(r => r.MapMarker != null).ToList();
        foreach (var name in want)
        {
            var l = mod.Locations.FirstOrDefault(x => x.EditorID == name);
            if (l == null) { Console.WriteLine($"{name}: none"); continue; }
            Console.WriteLine($"{name} {l.FormKey} parent {E(l.ParentLocation.FormKey)}");
            Console.WriteLine($"  keywords {string.Join(",", (l.Keywords ?? []).Select(k => E(k.FormKey)))}");
            Console.WriteLine($"  world marker {E(l.WorldLocationMarkerRef.FormKey)} radius {l.WorldLocationRadius} crime {E(l.UnreportedCrimeFaction.FormKey)} music {E(l.Music.FormKey)}");
            Console.WriteLine($"  static refs: {string.Join(", ", Statics(l).GroupBy(s => E(s.LocationRefType.FormKey)).Select(g => $"{g.Key} x{g.Count()}"))}");
            foreach (var s in Statics(l).Where(s => E(s.LocationRefType.FormKey) == "MapMarkerRefType"))
                Console.WriteLine($"    map marker row: ref {E(s.Ref.FormKey)} {s.Ref.FormKey} in {E(s.Location.FormKey)} grid {s.Grid}");
            Console.WriteLine($"  exterior cells {ext.GetValueOrDefault(l.FormKey)}; interior cells {inn.GetValueOrDefault(l.FormKey)?.Count ?? 0}: {string.Join(",", (inn.GetValueOrDefault(l.FormKey) ?? []).Take(6))}");
            foreach (var m in markers.Where(m => m.PersistentLocation.FormKey == l.FormKey || Statics(l).Any(s => s.Ref.FormKey == m.FormKey)))
                Console.WriteLine($"  marker {m.FormKey} type {m.MapMarker.Type} XLCN {E(m.PersistentLocation.FormKey)} reftypes {string.Join(",", (m.LocationRefTypes ?? []).Select(k => E(k.FormKey)))}");
        }
        var kids = mod.Locations.Where(x => want.Take(2).Any(w => E(x.ParentLocation.FormKey) == w)).Select(x => x.EditorID);
        Console.WriteLine($"children of {string.Join("/", want.Take(2))}: {string.Join(",", kids)}");
        return 0;
    }
}
