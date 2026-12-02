// voices <out.json> <plugin...>: the voice types each plugin defines, which voice each plugin's people of each race
// speak with, and the game settings that space out greetings and idle chatter (town-life.md rule 32, the owner's
// "all Argonian males sound the same"). Read only; every plugin read on its own, its records keyed by form key.
using System.Text.Json;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

static class Voices
{
    /// lines <plugin> <quest edid part>: the dialogue quests whose editor id holds the part, their own conditions, and
    /// per topic of each the conditions its lines carry (function and argument), to see who may speak them.
    public static int Lines(string plugin, string part)
    {
        var m = C.Open(plugin);
        var quests = m.Quests.Where(q => q.FormKey.ModKey == m.ModKey && (q.EditorID ?? "").Contains(part, StringComparison.OrdinalIgnoreCase)).ToList();
        var qk = quests.Select(q => q.FormKey).ToHashSet();
        foreach (var v in m.VoiceTypes) Console.WriteLine($"VTYP {C.Key(v.FormKey)} {v.EditorID}");
        foreach (var f in m.FormLists.Where(f => (f.EditorID ?? "").Contains("Voice", StringComparison.OrdinalIgnoreCase)))
            Console.WriteLine($"FLST {C.Key(f.FormKey)} {f.EditorID}: {string.Join(", ", f.Items.Select(i => C.Key(i.FormKey)))}");
        foreach (var q in quests)
            Console.WriteLine($"QUEST {q.EditorID} {C.Key(q.FormKey)} flags={q.Flags} conds=[{string.Join("; ", q.DialogConditions.Select(Cond))}]");
        foreach (var t in m.DialogTopics)
        {
            if (t.Quest.IsNull || !qk.Contains(t.Quest.FormKey)) continue;
            var conds = t.Responses.SelectMany(r => r.Conditions.Select(Cond)).GroupBy(s => s).Select(g => $"{g.Key} x{g.Count()}");
            Console.WriteLine($"  TOPIC {t.EditorID} subtype={t.Subtype} lines={t.Responses.Count} conds=[{string.Join("; ", conds)}]");
        }
        return 0;
    }

    static string Cond(IConditionGetter c)
    {
        var d = c.Data;
        var fn = d.GetType().Name.Replace("ConditionData", "").Replace("BinaryOverlay", "").Replace("Getter", "");
        var arg = d switch
        {
            IGetIsVoiceTypeConditionDataGetter v => C.Key(v.VoiceTypeOrList.Link.FormKey),
            IGetInFactionConditionDataGetter f => C.Key(f.Faction.Link.FormKey),
            IGetIsRaceConditionDataGetter r => C.Key(r.Race.Link.FormKey),
            IGetInCurrentLocConditionDataGetter l => C.Key(l.Location.Link.FormKey),
            IGetIsIDConditionDataGetter i => C.Key(i.Object.Link.FormKey),
            IHasKeywordConditionDataGetter k => C.Key(k.Keyword.Link.FormKey),
            _ => "",
        };
        return $"{fn}({arg}){c.CompareOperator}{(c is IConditionFloatGetter cf ? cf.ComparisonValue : 0)} on {d.RunOnType}";
    }

    public static int Run(string outPath, string[] plugins)
    {
        var raceEdid = new Dictionary<FormKey, string>();
        var voiceEdid = new Dictionary<FormKey, string>();
        var mods = new List<ISkyrimModGetter>();
        foreach (var p in plugins)
        {
            try { mods.Add(C.Open(p)); }
            catch (Exception e) { Console.Error.WriteLine($"skip {p}: {e.Message}"); }
        }
        foreach (var m in mods)
        {
            foreach (var r in m.Races) if (r.EditorID is { } e) raceEdid[r.FormKey] = e;
            foreach (var v in m.VoiceTypes) if (v.EditorID is { } e) voiceEdid[v.FormKey] = e;
        }
        var defined = new List<object>();
        var spoken = new Dictionary<string, Dictionary<string, int>>();   // race|sex -> voice -> people
        var byPlugin = new Dictionary<string, Dictionary<string, int>>();  // plugin -> race|sex|voice -> people
        foreach (var m in mods)
        {
            foreach (var v in m.VoiceTypes)
                if (v.FormKey.ModKey == m.ModKey)
                    defined.Add(new Dictionary<string, object?> { ["plugin"] = m.ModKey.FileName, ["key"] = C.Key(v.FormKey), ["edid"] = v.EditorID });
            foreach (var n in m.Npcs)
            {
                if (n.FormKey.ModKey != m.ModKey) continue;
                var race = raceEdid.GetValueOrDefault(n.Race.FormKey, C.Key(n.Race.FormKey));
                if (!race.Contains("Argonian") && !race.Contains("Khajiit") && !race.Contains("DarkElf")) continue;
                var sex = n.Configuration.Flags.HasFlag(NpcConfiguration.Flag.Female) ? "F" : "M";
                var voice = n.Voice.IsNull ? "(none)" : voiceEdid.GetValueOrDefault(n.Voice.FormKey, C.Key(n.Voice.FormKey));
                if (!n.Template.IsNull) voice += " (templated)";
                var k = $"{race}|{sex}";
                spoken.TryAdd(k, new()); spoken[k][voice] = spoken[k].GetValueOrDefault(voice) + 1;
                var pk = m.ModKey.FileName; byPlugin.TryAdd(pk, new());
                byPlugin[pk][$"{k}|{voice}"] = byPlugin[pk].GetValueOrDefault($"{k}|{voice}") + 1;
            }
        }
        var gmst = new Dictionary<string, object?>();
        foreach (var m in mods)
            foreach (var g in m.GameSettings)
                if (g.EditorID is { } e && (e.Contains("Greet") || e.Contains("Chatter") || e.Contains("Hello") || e.Contains("Idle") && e.Contains("AI")))
                    gmst[e] = g switch
                    {
                        IGameSettingFloatGetter f => f.Data,
                        IGameSettingIntGetter i => i.Data,
                        IGameSettingBoolGetter b => b.Data,
                        _ => null,
                    };
        File.WriteAllText(outPath, JsonSerializer.Serialize(new Dictionary<string, object> { ["defined"] = defined, ["spoken"] = spoken, ["by_plugin"] = byPlugin, ["gmst"] = gmst },
            new JsonSerializerOptions { WriteIndented = true }));
        return 0;
    }
}
