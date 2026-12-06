using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

// havokstudy <plugins in load order...>: how Bethesda places the loose things a quest names. For every placed loose
// item (MISC, INGR, BOOK, ALCH, WEAP, ARMO, KEYM, SLGM, AMMO) that a quest alias forces, its REFR record flags: the
// share with Don't Havok Settle (0x20000000), and a few of each. Editor ids and numbers only.
static class HavokStudy
{
    const uint DontHavokSettle = 0x20000000;
    public static int Run(string[] paths)
    {
        var mods = Survey.Load(paths);
        var loose = new Dictionary<FormKey, string>();
        foreach (var m in mods)
            foreach (var r in m.EnumerateMajorRecords())
                if (r is IMiscItemGetter or IIngredientGetter or IBookGetter or IIngestibleGetter or IWeaponGetter or IArmorGetter
                    or IKeyGetter or ISoulGemGetter or IAmmunitionGetter)
                    loose[r.FormKey] = $"{r.GetType().Name.Replace("BinaryOverlay", "")} {r.EditorID}";
        var forced = new Dictionary<FormKey, string>();
        foreach (var m in mods) foreach (var q in m.Quests)
            foreach (var a in q.Aliases.Where(a => !a.ForcedReference.IsNull)) forced[a.ForcedReference.FormKey] = $"{q.EditorID}.{a.Name}";
        int on = 0, off = 0; var shown = new Dictionary<bool, int>();
        foreach (var m in mods)
            foreach (var r in m.EnumerateMajorRecords<IPlacedObjectGetter>())
            {
                if (!forced.TryGetValue(r.FormKey, out var who) || !loose.TryGetValue(r.Base.FormKey, out var bs)) continue;
                var set = (r.MajorRecordFlagsRaw & DontHavokSettle) != 0;
                if (set) on++; else off++;
                if (shown.GetValueOrDefault(set) < 12)
                {
                    shown[set] = shown.GetValueOrDefault(set) + 1;
                    Console.WriteLine($"REF {r.FormKey} {bs} alias {who} flags 0x{r.MajorRecordFlagsRaw:X} dont_havok_settle={set} z={r.Placement?.Position.Z:F1}");
                }
            }
        Console.WriteLine($"SUM quest-forced loose items: {on} with Don't Havok Settle, {off} without");
        return 0;
    }
}
