// `musicwin <Data dir> <plugins in load order...>`: for Skyrim's default music types (combat, boss, death, level-up) and
// every track they list, each plugin of the load order that holds a copy of the record, in order, with the copy's
// track list or conditions; the last line of each record is the load order's winner. Read only. Plugins not found in
// the Data dir may be given as absolute paths.
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

static class MusicWin
{
    static readonly string[] Types = ["03418E:Skyrim.esm", "0D777A:Skyrim.esm", "013686:Skyrim.esm", "03B565:Skyrim.esm"];

    public static int Run(string[] a)
    {
        var mods = a[1..].Select(p => (ISkyrimModGetter)SkyrimMod.CreateFromBinaryOverlay(Path.IsPathRooted(p) ? p : Path.Combine(a[0], p), SkyrimRelease.SkyrimSE, Survey.NoStrings)).ToList();
        string Cond(IConditionGetter c) => $"{c.Data.GetType().Name.Replace("ConditionData", "")}{(c.Flags.HasFlag(Condition.Flag.OR) ? "|OR" : "")} {c.CompareOperator} {(c as IConditionFloatGetter)?.ComparisonValue} runon={c.Data.RunOnType}";
        var tracks = new HashSet<FormKey>();
        foreach (var t in Types)
        {
            var fk = FormKey.Factory(t);
            foreach (var m in mods)
                foreach (var r in m.MusicTypes.Where(x => x.FormKey == fk))
                {
                    var ts = (r.Tracks ?? []).Select(x => x.FormKey).ToList();
                    ts.ForEach(x => tracks.Add(x));
                    Console.WriteLine($"MUSC {fk} {r.EditorID} in {m.ModKey}: {ts.Count} tracks [{string.Join(" ", ts.Select(x => x.ModKey == ModKey.FromNameAndExtension("Skyrim.esm") ? "S:" + x.ID.ToString("X6") : x.ToString()))}]");
                }
        }
        foreach (var fk in tracks)
            foreach (var m in mods)
                foreach (var r in m.MusicTracks.Where(x => x.FormKey == fk))
                    Console.WriteLine($"MUST {fk} {r.EditorID} in {m.ModKey}: {string.Join("; ", (r.Conditions ?? []).Select(Cond))}");
        return 0;
    }
}
