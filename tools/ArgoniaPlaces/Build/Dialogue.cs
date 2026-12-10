// dialogue <out dir> <plugin path...>: every dialogue topic and INFO of a load order as JSONL, for studying how a game's
// people talk (docs/research/skyrim/dialogue-measures.md). Game text is resolved from the plugins' string tables
// (their Strings folder or BSAs), so the output is game text: it is written only outside the repo (decision 0003).
// Writes <out>/infos.jsonl (one row per INFO: plugin, quest, branch, topic, its prompt, category and subtype, the
// INFO's prompt, flags, conditions and its responses in order) and <out>/npcs.jsonl (each NPC base: edid, name,
// voice type, factions, unique). dialtest <dir> writes a tiny synthetic plugin and dumps it (the test's fixture).
using System.Reflection;
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Strings;

static class Dialogue
{
    public static int Run(string outDir, string[] plugins)
    {
        Directory.CreateDirectory(outDir);
        var mods = plugins.Select(p => SkyrimMod.CreateFromBinaryOverlay(p, SkyrimRelease.SkyrimSE, Strings(p, plugins))).ToList();
        var cache = mods.ToImmutableLinkCache();
        string Ed(FormKey k) => cache.TryResolve<IMajorRecordGetter>(k, out var r) ? (r.EditorID ?? k.ToString()) : k.ToString();
        int n = 0;
        using (var w = new StreamWriter(Path.Combine(outDir, "infos.jsonl")))
            foreach (var m in mods)
                foreach (var t in m.DialogTopics)
                {
                    var topic = new
                    {
                        edid = t.EditorID, quest = t.Quest.IsNull ? null : Ed(t.Quest.FormKey),
                        branch = t.Branch.IsNull ? null : Ed(t.Branch.FormKey), prompt = S(t.Name),
                        category = t.Category.ToString(), subtype = t.Subtype.ToString(), 
                    };
                    foreach (var i in t.Responses)
                    {
                        w.WriteLine(JsonSerializer.Serialize(new
                        {
                            plugin = m.ModKey.FileName.String, topic, info = i.FormKey.ToString(), infoEdid = i.EditorID,
                            prompt = S(i.Prompt), flags = i.Flags?.Flags.ToString(),
                            shared = i.ResponseData.IsNull ? null : Ed(i.ResponseData.FormKey),
                            previous = i.PreviousDialog.IsNull ? null : i.PreviousDialog.FormKey.ToString(),
                            reset_hours = i.Flags?.ResetHours, favor = i.FavorLevel.ToString(), script = i.VirtualMachineAdapter?.ScriptFragments != null,
                            conditions = i.Conditions.Select(c => Cond(c, Ed)).ToList(),
                            responses = i.Responses.Select(r => new { n = r.ResponseNumber, text = S(r.Text), emotion = r.Emotion.ToString() }).ToList(),
                        }));
                        n++;
                    }
                }
        using (var w = new StreamWriter(Path.Combine(outDir, "npcs.jsonl")))
            foreach (var m in mods)
                foreach (var p in m.Npcs)
                    w.WriteLine(JsonSerializer.Serialize(new
                    {
                        plugin = m.ModKey.FileName.String, edid = p.EditorID, form = p.FormKey.ToString(), name = S(p.Name),
                        voice = p.Voice.IsNull ? null : Ed(p.Voice.FormKey), race = p.Race.IsNull ? null : Ed(p.Race.FormKey), female = p.Configuration.Flags.HasFlag(NpcConfiguration.Flag.Female),
                        factions = p.Factions.Select(f => Ed(f.Faction.FormKey)).ToList(),
                        unique = p.Configuration.Flags.HasFlag(NpcConfiguration.Flag.Unique),
                    }));
        if (stringsDir is not null) Directory.Delete(stringsDir, true);
        Console.WriteLine($"dialogue: {n} infos from {mods.Count} plugins -> {outDir}");
        return 0;
    }

    // A plugin's string tables are taken from its Strings folder or, failing that, from the BSAs beside it, copied
    // to a throwaway folder (Mutagen's own BSA lookup needs the game's plugin list, which Linux has not got).
    static string? stringsDir;
    static Mutagen.Bethesda.Plugins.Binary.Parameters.BinaryReadParameters Strings(string plugin, string[] plugins)
    {
        var dir = Path.GetDirectoryName(Path.GetFullPath(plugin))!;
        if (stringsDir is null)
        {
            stringsDir = Directory.CreateTempSubdirectory("argonia-strings").FullName;
            var loose = Path.Combine(dir, "Strings");
            if (Directory.Exists(loose)) foreach (var f in Directory.GetFiles(loose)) File.Copy(f, Path.Combine(stringsDir, Path.GetFileName(f)), true);
            foreach (var bsa in Directory.GetFiles(dir, "*.bsa"))
                foreach (var e in Mutagen.Bethesda.Archives.Archive.CreateReader(GameRelease.SkyrimSE, bsa).Files)
                    if (e.Path.Replace('\\', '/').StartsWith("strings/", StringComparison.OrdinalIgnoreCase) && e.Path.Contains("_english.", StringComparison.OrdinalIgnoreCase))
                    {
                        // Linux is case-sensitive and archives store names in lower case: write the spellings Mutagen may ask for
                        var name = Path.GetFileName(e.Path.Replace('\\', '/'));
                        var stem = Path.GetFileNameWithoutExtension(name); var ext = Path.GetExtension(name);
                        var bytes = e.GetBytes();
                        var mod = Path.GetFileNameWithoutExtension(plugins.FirstOrDefault(x => stem.StartsWith(Path.GetFileNameWithoutExtension(x).ToLowerInvariant() + "_")) ?? stem);
                        var lang = stem[(stem.LastIndexOf('_') + 1)..];
                        foreach (var n in new[] { name, $"{mod}_{lang}{ext}", $"{mod}_{char.ToUpper(lang[0])}{lang[1..]}{ext}", $"{mod}_{char.ToUpper(lang[0])}{lang[1..]}{ext.ToUpperInvariant()}", $"{mod}_{lang}{ext.ToUpperInvariant()}" })
                            File.WriteAllBytes(Path.Combine(stringsDir, n), bytes);
                    }
        }
        return new() { StringsParam = new StringsReadParameters { StringsFolderOverride = stringsDir, BsaFolderOverride = Directory.CreateTempSubdirectory("argonia-nobsa").FullName } };
    }

    static string? S(ITranslatedStringGetter? s) => s?.String;

    // A condition as its function, run-on, comparison and every parameter (form links by editor id, other values as text).
    static object Cond(IConditionGetter c, Func<FormKey, string> ed)
    {
        var d = c.Data;
        var ps = new List<string>();
        foreach (var p in d.GetType().GetProperties(BindingFlags.Public | BindingFlags.Instance))
        {
            if (p.Name is "Function" or "RunOnType" or "Reference" or "Unknown3" or "UseAliases" or "UsePackageData" or "StaticRegistration" or "Type") continue;
            object? v; try { v = p.GetValue(d); } catch { continue; }
            if (v is not null && v is not IFormLinkGetter && v.GetType().GetProperty("Link")?.GetValue(v) is IFormLinkGetter inner) v = inner;
            if (v is IFormLinkGetter fl) { if (!fl.IsNull) ps.Add(ed(fl.FormKey)); }
            else if (v is null || v is IFormLinkGetter) continue;
            else if (v is string or int or uint or float or bool or Enum) { var s = v.ToString(); if (s is not ("0" or "-1" or "" or "False" or "None")) ps.Add(p.Name + "=" + s); }
        }
        return new
        {
            fn = d.Function.ToString(), on = d.RunOnType.ToString(), op = c.CompareOperator.ToString(),
            value = c is IConditionFloatGetter f ? f.ComparisonValue.ToString() : c is IConditionGlobalGetter g ? ed(g.ComparisonValue.FormKey) : null,
            or = c.Flags.HasFlag(Condition.Flag.OR), args = ps,
        };
    }

    // A tiny synthetic plugin: one quest, one Hello topic with an INFO conditioned on GetIsID of one NPC, two responses.
    public static int Test(string dir)
    {
        Directory.CreateDirectory(dir);
        var mod = new SkyrimMod(ModKey.FromFileName("DialTest.esp"), SkyrimRelease.SkyrimSE);
        var npc = mod.Npcs.AddNew("TestSpeaker"); npc.Name = "Test Speaker";
        var q = mod.Quests.AddNew("TestQuest");
        var t = mod.DialogTopics.AddNew("TestHello");
        t.Quest.SetTo(q); t.Subtype = DialogTopic.SubtypeEnum.Hello; t.Category = DialogTopic.CategoryEnum.Misc;
        var i = new DialogResponses(mod.GetNextFormKey(), SkyrimRelease.SkyrimSE) { EditorID = "TestInfo" };
        i.Conditions.Add(new ConditionFloat { CompareOperator = CompareOperator.EqualTo, ComparisonValue = 1, Data = new GetIsIDConditionData { Object = { Link = { FormKey = npc.FormKey } } } });
        i.Responses.Add(new DialogResponse { ResponseNumber = 1, Text = "First line." });
        i.Responses.Add(new DialogResponse { ResponseNumber = 2, Text = "Second line." });
        t.Responses.Add(i);
        var path = Path.Combine(dir, "DialTest.esp");
        mod.WriteToBinary(path);
        return Run(dir, new[] { path });
    }
}
