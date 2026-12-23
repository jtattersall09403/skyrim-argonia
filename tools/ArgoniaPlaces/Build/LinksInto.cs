// LinksInto: whether the plugins laid after the places plugin still name in it what they were built to name.
//   linksinto <places.esp> <was.json|-> <out.json> <plugin...>
// `places.esp`: the record must be there, be of a kind the link takes, and be the record it was when the linking plugin
// was built (`was.json`: form key -> "TYPE editor id", the `out.json` of the set those plugins came from; `-` when they
// were built over this very places plugin). `out.json` is written when nothing is wrong. Each fault names the linking record, what it names, and what stands there now.
// 2026-12-23: a places plugin sent alone had given a wardrobe's id to a keyword; the scenes' override of that wardrobe's
// ref crashed every new game.
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

static class LinksInto
{
    const string Gone = "(no record)";
    static string Is(IMajorRecordGetter r) => $"{r.Registration.Name} {r.EditorID}".TrimEnd();

    public static int Run(string esp, string wasJson, string outJson, string[] rest)
    {
        var places = C.Open(esp);
        var kept = wasJson == "-" ? null : JsonSerializer.Deserialize<SortedDictionary<string, string>>(File.ReadAllText(wasJson))!;
        var named = new Dictionary<FormKey, (HashSet<Type> kinds, string by)>();
        var links = 0;
        void Name(FormKey k, Type? kind, string by)
        {
            if (k.ModKey != places.ModKey) return;
            links++;
            if (!named.TryGetValue(k, out var n)) named[k] = n = ([], by);
            if (kind != null) n.kinds.Add(kind);
        }
        foreach (var p in rest)
        {
            var m = C.Open(p);
            foreach (var r in m.EnumerateMajorRecords())
            {
                var by = $"{m.ModKey.FileName} {r.Registration.Name} {r.FormKey.ID:X6} {r.EditorID}".TrimEnd();
                Name(r.FormKey, r.Registration.GetterType, by + " (its override)");
                foreach (var l in r.EnumerateFormLinks()) if (!l.IsNull) Name(l.FormKey, l.Type, by);
            }
        }
        var there = places.EnumerateMajorRecords().Where(r => named.ContainsKey(r.FormKey)).GroupBy(r => r.FormKey).ToDictionary(g => g.Key, g => g.First());
        var bad = 0; var now = new SortedDictionary<string, string>(StringComparer.Ordinal);
        foreach (var (k, (kinds, by)) in named.OrderBy(e => e.Key.ID))
        {
            var key = C.Key(k); var was = kept is not null && kept.TryGetValue(key, out var w) ? w : null;
            string? why = null;
            // a link that led nowhere on the day it was built is that build's fault, said and never this places plugin's
            if (!there.ContainsKey(k) && (kept is null || was == Gone))
            { now[key] = Gone; Console.WriteLine($"owed: {by} names {key}, a record the places plugin did not hold when it was built"); continue; }
            if (!there.TryGetValue(k, out var r)) why = "no record there";
            else
            {
                now[key] = Is(r);
                if (kinds.FirstOrDefault(t => !t.IsInstanceOfType(r)) is { } t0) why = $"a {Is(r)}, no {t0.Name}";
                else if (was is not null && was != Is(r)) why = $"now {Is(r)}";
            }
            if (why is null) continue;
            bad++;
            Console.WriteLine($"FAIL {by} names {key}{(was is null ? "" : $", built as {was}")}: {why}");
        }
        if (bad == 0) C.WriteJson(outJson, now);
        Console.WriteLine($"links into {places.ModKey.FileName}: {links} links to {named.Count} records from {rest.Length} plugins, {bad} wrong");
        return bad == 0 ? 0 : 1;
    }
}
