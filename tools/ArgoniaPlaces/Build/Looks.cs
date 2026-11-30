// What each race allows a face to be, measured from the load order (docs/design/appearances.md, the look step):
//   racelooks <out.json> <race edid...>
// per race and sex: the playable head parts valid for it by type, its tint masks with their preset colours, and the
// range of every face morph, face part and weight over the load order's own people of that race and sex.
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Skyrim;

static class Looks
{
    public static float[] Morphs(INpcFaceMorphGetter m) => new[] { m.NoseLongVsShort, m.NoseUpVsDown, m.JawUpVsDown, m.JawNarrowVsWide, m.JawForwardVsBack, m.CheeksUpVsDown, m.CheeksForwardVsBack, m.EyesUpVsDown, m.EyesInVsOut, m.BrowsUpVsDown, m.BrowsInVsOut, m.BrowsForwardVsBack, m.LipsUpVsDown, m.LipsInVsOut, m.ChinNarrowVsWide, m.ChinUpVsDown, m.ChinUnderbiteVsOverbite, m.EyesForwardVsBack };

    public static int Run(string outPath, string[] races)
    {
        var cache = People.Cache;
        var env = cache.PriorityOrder;
        var parts = env.WinningOverrides<IHeadPartGetter>().ToList();
        var lists = new Dictionary<FormKey, HashSet<FormKey>>();
        HashSet<FormKey> Members(FormKey fl)
        {
            if (!lists.TryGetValue(fl, out var s))
                lists[fl] = s = cache.TryResolve<IFormListGetter>(fl, out var l) ? l.Items.Select(i => i.FormKey).ToHashSet() : new();
            return s;
        }
        var npcs = env.WinningOverrides<INpcGetter>().Where(n => n.Template.IsNull || !n.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.Traits)).ToList();
        var outRaces = new Dictionary<string, object?>();
        foreach (var edid in races)
        {
            var race = env.WinningOverrides<IRaceGetter>().FirstOrDefault(r => r.EditorID == edid);
            if (race is null) { outRaces[edid] = null; continue; }
            var bySex = new Dictionary<string, object?>();
            foreach (var female in new[] { false, true })
            {
                var sex = female ? "female" : "male";
                var hp = parts.Where(p => p.Flags.HasFlag(HeadPart.Flag.Playable) && !p.Flags.HasFlag(HeadPart.Flag.IsExtraPart)
                        && (female ? p.Flags.HasFlag(HeadPart.Flag.Female) : p.Flags.HasFlag(HeadPart.Flag.Male))
                        && !p.ValidRaces.IsNull && Members(p.ValidRaces.FormKey).Contains(race.FormKey))
                    .GroupBy(p => p.Type?.ToString() ?? "None")
                    .ToDictionary(g => g.Key, g => g.OrderBy(p => p.EditorID).Select(p => new Dictionary<string, object?> { ["fk"] = C.Key(p.FormKey), ["edid"] = p.EditorID }).ToList());
                var head = female ? race.HeadData?.Female : race.HeadData?.Male;
                var defaults = head?.HeadParts.Select(h => new Dictionary<string, object?> { ["fk"] = C.Key(h.Head.FormKey), ["edid"] = cache.TryResolve<IHeadPartGetter>(h.Head.FormKey, out var x) ? x.EditorID : null, ["type"] = x?.Type?.ToString() }).ToList();
                var tints = head?.TintMasks.Select(t => new Dictionary<string, object?>
                {
                    ["index"] = t.Index, ["file"] = t.FileName?.GivenPath, ["type"] = t.MaskType?.ToString(),
                    ["presets"] = t.Presets.Select(p => new Dictionary<string, object?>
                    {
                        ["color"] = C.Key(p.Color.FormKey), ["value"] = p.DefaultValue, ["index"] = p.Index,
                        ["rgb"] = cache.TryResolve<IColorRecordGetter>(p.Color.FormKey, out var c) ? new[] { (int)c.Color.R, c.Color.G, c.Color.B } : null,
                    }).ToList(),
                }).ToList();
                var mine = npcs.Where(n => n.Race.FormKey == race.FormKey && n.Configuration.Flags.HasFlag(NpcConfiguration.Flag.Female) == female && n.FaceMorph is not null).ToList();
                var morphs = mine.Select(n => Morphs(n.FaceMorph!)).ToList();
                var ranges = Enumerable.Range(0, 18).Select(i => morphs.Count == 0 ? new[] { 0f, 0f } : new[] { morphs.Min(m => m[i]), morphs.Max(m => m[i]) }).ToList();
                var fp = mine.Where(n => n.FaceParts is not null).Select(n => n.FaceParts!).ToList();
                bySex[sex] = new Dictionary<string, object?>
                {
                    ["head_parts"] = hp, ["defaults"] = defaults, ["tints"] = tints, ["people"] = mine.Count,
                    ["morph_ranges"] = ranges, ["noses"] = fp.Select(f => f.Nose).Distinct().OrderBy(v => v).ToList(),
                    ["eyes"] = fp.Select(f => f.Eyes).Distinct().OrderBy(v => v).ToList(), ["mouths"] = fp.Select(f => f.Mouth).Distinct().OrderBy(v => v).ToList(),
                    ["weight"] = mine.Count == 0 ? null : new[] { mine.Min(n => n.Weight), mine.Max(n => n.Weight) },
                };
            }
            outRaces[edid] = new Dictionary<string, object?> { ["fk"] = C.Key(race.FormKey), ["sexes"] = bySex };
        }
        File.WriteAllText(outPath, JsonSerializer.Serialize(new Dictionary<string, object?> { ["morph_names"] = MorphNames, ["races"] = outRaces }, new JsonSerializerOptions { WriteIndented = true }));
        return 0;
    }

    public static readonly string[] MorphNames = { "NoseLongVsShort", "NoseUpVsDown", "JawUpVsDown", "JawNarrowVsWide", "JawForwardVsBack", "CheeksUpVsDown", "CheeksForwardVsBack", "EyesUpVsDown", "EyesInVsOut", "BrowsUpVsDown", "BrowsInVsOut", "BrowsForwardVsBack", "LipsUpVsDown", "LipsInVsOut", "ChinNarrowVsWide", "ChinUpVsDown", "ChinUnderbiteVsOverbite", "EyesForwardVsBack" };
}
