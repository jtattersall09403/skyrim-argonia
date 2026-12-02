// Measured facts of bodies, read from a load order (the weight, height, worn-skin and body-tint facts a look decision needs):
//   bodyfacts <out.json> <plugin...>
// per group (Argonian, Nord and Imperial people with no traits template): the spread of weight (NAM7) and height (NAM6);
// every NPC of Argonian race that sets a worn skin (WNAM) with its record; the skin armours that dress ArgonianRace
// (the race's own WNAM, and every ARMO whose armature serves it and whose editor id says skin); the race's tint masks
// and the Argonian people's QNAM texture lighting and tint layers.
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Skyrim;

static class BodyFacts
{
    static double[] Spread(List<float> v)
    {
        if (v.Count == 0) return new double[0];
        v.Sort();
        double Q(double p) { var i = p * (v.Count - 1); var lo = (int)Math.Floor(i); var hi = (int)Math.Ceiling(i); return v[lo] + (v[hi] - v[lo]) * (i - lo); }
        return new[] { v[0], Q(0.25), Q(0.5), Q(0.75), v[^1], v.Count };
    }

    public static int Run(string outPath, string[] plugins)
    {
        var mods = new List<ISkyrimModGetter>();
        var skipped = new List<string>();
        foreach (var p in plugins)
            try { mods.Add(C.Open(p)); } catch (Exception e) { skipped.Add($"{p}: {e.Message}"); }
        var cache = mods.ToImmutableLinkCache();
        var env = cache.PriorityOrder;
        string Edid(FormKey k) => cache.TryResolve<IMajorRecordGetter>(k, out var r) ? r.EditorID ?? "" : "";
        var races = env.WinningOverrides<IRaceGetter>().ToDictionary(r => r.FormKey);
        var argo = races.Values.Where(r => r.EditorID is "ArgonianRace" or "ArgonianRaceVampire").ToList();
        var argoKeys = argo.Select(r => r.FormKey).ToHashSet();
        var all = env.WinningOverrides<INpcGetter>().Where(n => n.Template.IsNull || !n.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.Traits)).ToList();
        object Group(Func<INpcGetter, bool> f, string label)
        {
            var g = all.Where(f).ToList();
            var bySex = new Dictionary<string, object>();
            foreach (var female in new[] { false, true })
            {
                var s = g.Where(n => n.Configuration.Flags.HasFlag(NpcConfiguration.Flag.Female) == female).ToList();
                bySex[female ? "female" : "male"] = new Dictionary<string, object> { ["weight_min_q1_med_q3_max_n"] = Spread(s.Select(n => n.Weight).ToList()), ["height_min_q1_med_q3_max_n"] = Spread(s.Select(n => n.Height).ToList()) };
            }
            return new Dictionary<string, object> { ["label"] = label, ["people"] = g.Count, ["weight_min_q1_med_q3_max_n"] = Spread(g.Select(n => n.Weight).ToList()), ["height_min_q1_med_q3_max_n"] = Spread(g.Select(n => n.Height).ToList()), ["by_sex"] = bySex };
        }
        bool Is(INpcGetter n, params string[] e) => races.TryGetValue(n.Race.FormKey, out var r) && e.Contains(r.EditorID);
        bool Skyrim(INpcGetter n) => n.FormKey.ModKey.FileName == "Skyrim.esm";
        var groups = new Dictionary<string, object>
        {
            ["argonian_all_plugins"] = Group(n => argoKeys.Contains(n.Race.FormKey), "ArgonianRace and vampire, every plugin read"),
            ["argonian_skyrim_esm"] = Group(n => Skyrim(n) && argoKeys.Contains(n.Race.FormKey), "Skyrim.esm Argonians"),
            ["nord_skyrim_esm"] = Group(n => Skyrim(n) && Is(n, "NordRace"), "Skyrim.esm Nords"),
            ["imperial_skyrim_esm"] = Group(n => Skyrim(n) && Is(n, "ImperialRace"), "Skyrim.esm Imperials"),
            ["nord_unique_skyrim_esm"] = Group(n => Skyrim(n) && Is(n, "NordRace") && n.Configuration.Flags.HasFlag(NpcConfiguration.Flag.Unique), "Skyrim.esm unique Nords"),
            ["imperial_unique_skyrim_esm"] = Group(n => Skyrim(n) && Is(n, "ImperialRace") && n.Configuration.Flags.HasFlag(NpcConfiguration.Flag.Unique), "Skyrim.esm unique Imperials"),
        };
        var worn = all.Where(n => argoKeys.Contains(n.Race.FormKey) && !n.WornArmor.IsNull)
            .Select(n => new Dictionary<string, object?> { ["npc"] = C.Key(n.FormKey), ["edid"] = n.EditorID, ["wnam"] = C.Key(n.WornArmor.FormKey), ["wnam_edid"] = Edid(n.WornArmor.FormKey) }).ToList();
        var allArgo = env.WinningOverrides<INpcGetter>().Where(n => argoKeys.Contains(n.Race.FormKey)).ToList();
        var wornAny = allArgo.Where(n => !n.WornArmor.IsNull).Select(n => new Dictionary<string, object?> { ["npc"] = C.Key(n.FormKey), ["edid"] = n.EditorID, ["wnam"] = C.Key(n.WornArmor.FormKey), ["templated_traits"] = !n.Template.IsNull && n.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.Traits) }).ToList();
        var raceSkins = argo.Select(r => new Dictionary<string, object?> { ["race"] = r.EditorID, ["fk"] = C.Key(r.FormKey), ["skin"] = C.Key(r.Skin.FormKey), ["skin_edid"] = Edid(r.Skin.FormKey) }).ToList();
        var armaOfArgo = env.WinningOverrides<IArmorAddonGetter>().Where(a => (!a.Race.IsNull && argoKeys.Contains(a.Race.FormKey)) || a.AdditionalRaces.Any(x => argoKeys.Contains(x.FormKey))).Select(a => a.FormKey).ToHashSet();
        var skinArmours = env.WinningOverrides<IArmorGetter>()
            .Where(a => a.Armature.Any(x => armaOfArgo.Contains(x.FormKey)) && ((a.EditorID ?? "").Contains("Skin", StringComparison.OrdinalIgnoreCase) || (a.EditorID ?? "").Contains("Naked", StringComparison.OrdinalIgnoreCase)))
            .Select(a => new Dictionary<string, object?> { ["fk"] = C.Key(a.FormKey), ["edid"] = a.EditorID, ["armatures"] = a.Armature.Select(x => C.Key(x.FormKey) + " " + Edid(x.FormKey)).ToList() }).ToList();
        var skinFlag = env.WinningOverrides<IArmorGetter>().Where(a => a.MajorFlags.HasFlag(Armor.MajorFlag.NonPlayable) && a.Armature.Any(x => armaOfArgo.Contains(x.FormKey)) && (a.BodyTemplate?.FirstPersonFlags.HasFlag(BipedObjectFlag.Body) ?? false) && !((a.EditorID ?? "").Contains("Skin", StringComparison.OrdinalIgnoreCase)))
            .Count();
        var tints = argo.Select(r => new Dictionary<string, object?>
        {
            ["race"] = r.EditorID,
            ["female"] = Tints(r.HeadData?.Female, cache), ["male"] = Tints(r.HeadData?.Male, cache),
        }).ToList();
        var lighting = allArgo.Where(n => n.TextureLighting is not null).GroupBy(n => n.TextureLighting.ToString()).Select(g => new Dictionary<string, object?> { ["qnam"] = g.Key, ["npcs"] = g.Count() }).OrderByDescending(d => (int)d["npcs"]!).Take(12).ToList();
        var nl = allArgo.Count(n => n.TextureLighting is null);
        var layers = allArgo.SelectMany(n => n.TintLayers).GroupBy(t => t.Index).OrderBy(g => g.Key).Select(g => new Dictionary<string, object?> { ["index"] = g.Key, ["layers"] = g.Count(), ["npcs"] = allArgo.Count(n => n.TintLayers.Any(t => t.Index == g.Key)) }).ToList();
        var npcsWithTints = allArgo.Count(n => n.TintLayers.Count > 0);
        File.WriteAllText(outPath, JsonSerializer.Serialize(new Dictionary<string, object?>
        {
            ["plugins_read"] = mods.Select(m => m.ModKey.FileName.String).ToList(), ["skipped"] = skipped,
            ["groups"] = groups, ["argonian_npcs_with_wnam_non_templated"] = worn, ["argonian_npcs_with_wnam_any"] = wornAny, ["argonian_npcs_total"] = allArgo.Count,
            ["race_skins"] = raceSkins, ["skin_armours_named_skin_or_naked"] = skinArmours, ["nonplayable_body_armours_not_named_skin"] = skinFlag,
            ["race_tints"] = tints, ["argonian_qnam_lighting_top"] = lighting, ["argonian_npcs_without_qnam"] = nl, ["argonian_tint_layers_by_index"] = layers, ["argonian_npcs_with_tint_layers"] = npcsWithTints,
        }, new JsonSerializerOptions { WriteIndented = true }));
        return 0;
    }

    static object? Tints(IHeadDataGetter? h, ILinkCache cache) => h?.TintMasks.Select(t => new Dictionary<string, object?>
    {
        ["index"] = t.Index, ["file"] = t.FileName?.GivenPath, ["type"] = t.MaskType?.ToString(), ["presets"] = t.Presets.Count,
        ["default_color"] = t.Presets.Count == 0 ? null : t.Presets.Select(p => cache.TryResolve<IColorRecordGetter>(p.Color.FormKey, out var c) ? $"{p.Index}:{c.Color.R},{c.Color.G},{c.Color.B}" : "?").Take(4).ToList(),
    }).ToList();
}
