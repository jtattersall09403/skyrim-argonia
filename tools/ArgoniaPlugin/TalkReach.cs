using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

// talkreach <esp> [--seq <seq>] [--dump <edid>...]: would the engine offer a plugin's talk. The read-back compares built
// with designed; this asks what the engine needs before it shows a line:
//   - every quest that owns dialogue and is Start Game Enabled is listed in the plugin's SEQ file (a new game starts only
//     the quests a SEQ lists before its first frame; one missing has no dialogue: Seq.cs);
//   - every player topic (Topic category) is linked from an answer or starts a top-level (or blocking: a speaks-first)
//     branch of its own quest;
//   - every greeting is a Hello-subtype topic of Misc category (a greeting under a Topic-category DIAL never fires);
//   - every INFO's speaker condition (GetIsReference, GetInFaction) names a form of a master the plugin lists, and runs
//     on the subject.
// --dump prints, field by field, each named quest's or topic's records (quest, its branches, topics and INFOs).
static class TalkReach
{
    public static int Run(string[] a)
    {
        if (a.Length > 0 && a[0] == "--selftest") return SelfTest();
        var esp = a[0]; string? seq = null; var dump = new List<string>();
        for (var i = 1; i < a.Length; i++)
            if (a[i] == "--seq") seq = a[++i];
            else if (a[i] == "--dump") { while (i + 1 < a.Length && !a[i + 1].StartsWith("--")) dump.Add(a[++i]); }
        var mod = SkyrimMod.CreateFromBinaryOverlay(esp, SkyrimRelease.SkyrimSE, Survey.NoStrings);
        foreach (var d in dump) Dump(mod, d);
        var faults = Check(mod, seq == null ? null : ReadSeq(seq, mod));
        foreach (var f in faults) Console.WriteLine("FAIL " + f);
        Console.WriteLine($"talkreach: {Path.GetFileName(esp)}: {faults.Count} fault(s)");
        return faults.Count == 0 ? 0 : 1;
    }

    /// The local form ids a SEQ file lists for this plugin (its own index is the count of its masters).
    public static HashSet<uint> ReadSeq(string path, ISkyrimModGetter mod)
    {
        var own = (uint)mod.ModHeader.MasterReferences.Count; var b = File.ReadAllBytes(path); var s = new HashSet<uint>();
        for (var i = 0; i + 4 <= b.Length; i += 4) { var v = BitConverter.ToUInt32(b, i); if (v >> 24 == own) s.Add(v & 0xFFFFFF); }
        return s;
    }

    public static List<string> Check(ISkyrimModGetter mod, HashSet<uint>? seq)
    {
        var f = new List<string>();
        var masters = mod.ModHeader.MasterReferences.Select(m => m.Master).Append(mod.ModKey).ToHashSet();
        var quests = mod.Quests.ToDictionary(q => q.FormKey);
        var branches = mod.DialogBranches.ToDictionary(b => b.FormKey);
        // a topic another INFO links to (TCLT) is reached from that answer; any other must start a top-level branch
        var linked = mod.DialogTopics.SelectMany(t => t.Responses).SelectMany(r => r.LinkTo).Select(l => l.FormKey).ToHashSet();
        foreach (var q in mod.Quests.Where(q => q.FormKey.ModKey == mod.ModKey && q.Flags.HasFlag(Quest.Flag.StartGameEnabled)))
        {
            if (!mod.DialogTopics.Any(t => t.Quest.FormKey == q.FormKey)) continue;
            if (seq == null) f.Add($"{q.EditorID}: Start Game Enabled with dialogue, and no SEQ file given for the plugin");
            else if (!seq.Contains(q.FormKey.ID)) f.Add($"{q.EditorID}: Start Game Enabled with dialogue, not in the plugin's SEQ file");
        }
        // an override of an earlier plugin's topic (the places' talk held during a core exchange) is reached there
        foreach (var t in mod.DialogTopics.Where(t => t.FormKey.ModKey == mod.ModKey))
        {
            var name = t.EditorID ?? t.FormKey.ToString();
            if (t.Quest.IsNull || !quests.ContainsKey(t.Quest.FormKey) && t.Quest.FormKey.ModKey == mod.ModKey) f.Add($"{name}: no quest of the plugin owns it");
            if (t.Subtype == DialogTopic.SubtypeEnum.Hello && t.Category != DialogTopic.CategoryEnum.Misc) f.Add($"{name}: a Hello topic in category {t.Category} (greetings are Misc)");
            if (t.Category == DialogTopic.CategoryEnum.Topic && t.Subtype == DialogTopic.SubtypeEnum.Custom)
            {
                if (t.Branch.IsNull || !branches.TryGetValue(t.Branch.FormKey, out var br)) f.Add($"{name}: a player topic with no branch");
                else if (br.StartingTopic.FormKey == t.FormKey && !linked.Contains(t.FormKey) && (((br.Flags ?? 0) & (DialogBranch.Flag.TopLevel | DialogBranch.Flag.Blocking)) == 0 || br.Quest.FormKey != t.Quest.FormKey))
                    f.Add($"{name}: starts branch {br.EditorID}, which is neither top-level nor blocking in the topic's own quest");
            }
            foreach (var r in t.Responses)
                foreach (var c in r.Conditions)
                {
                    FormKey? k = c.Data switch { IGetIsReferenceConditionDataGetter g => g.Target.Link.FormKey, IGetInFactionConditionDataGetter g => g.Faction.Link.FormKey, _ => null };
                    if (k is { } key && !key.IsNull && !masters.Contains(key.ModKey)) f.Add($"{name} {r.FormKey}: a condition names {key}, of no master of the plugin");
                }
        }
        return f;
    }

    static void Dump(ISkyrimModGetter mod, string edid)
    {
        var q = mod.Quests.FirstOrDefault(x => x.EditorID == edid);
        var topics = q != null ? mod.DialogTopics.Where(t => t.Quest.FormKey == q.FormKey).ToList() : mod.DialogTopics.Where(t => t.EditorID == edid).ToList();
        if (q != null) Console.WriteLine($"QUST {q.EditorID} {q.FormKey}: flags={q.Flags} priority={q.Priority} type={q.Type} formVersion={q.FormVersion} stages={q.Stages.Count} aliases={q.Aliases.Count} dialogConds={q.DialogConditions.Count} eventConds={q.EventConditions.Count}");
        foreach (var b in mod.DialogBranches.Where(b => topics.Any(t => t.Branch.FormKey == b.FormKey)))
            Console.WriteLine($"  DLBR {b.EditorID} {b.FormKey}: flags={b.Flags} category={b.Category} start={b.StartingTopic.FormKey} quest={b.Quest.FormKey}");
        foreach (var t in topics.Take(6))
        {
            Console.WriteLine($"  DIAL {t.EditorID} {t.FormKey}: name='{t.Name?.String}' category={t.Category} subtype={t.Subtype} snam={t.SubtypeName} priority={t.Priority} branch={t.Branch.FormKey} topicFlags={t.TopicFlags} infos={t.Responses.Count} formVersion={t.FormVersion}");
            foreach (var r in t.Responses.Take(2))
            {
                Console.WriteLine($"    INFO {r.FormKey}: flags={r.Flags?.Flags} resetHours={r.Flags?.ResetHours} prompt='{r.Prompt?.String}' prev={r.PreviousDialog.FormKey} favor={r.FavorLevel} responses={r.Responses.Count} formVersion={r.FormVersion}");
                foreach (var c in r.Conditions)
                    Console.WriteLine($"      CTDA {c.Data.GetType().Name.Replace("ConditionData", "")} op={c.CompareOperator} flags={c.Flags} runOn={c.Data.RunOnType} ref={c.Data.Reference.FormKey} {(c is IConditionFloatGetter cf ? "value=" + cf.ComparisonValue : "global")} {c.Data switch { IGetIsReferenceConditionDataGetter g => "target=" + g.Target.Link.FormKey, IGetInFactionConditionDataGetter g => "faction=" + g.Faction.Link.FormKey, IGetRelationshipRankConditionDataGetter g => "npc=" + g.TargetNpc.Link.FormKey, _ => "" }}");
                foreach (var x in r.Responses.Take(1)) Console.WriteLine($"      TRDT emotion={x.Emotion}/{x.EmotionValue} n={x.ResponseNumber} flags={x.Flags} sound={x.Sound.FormKey} text='{x.Text.String}'");
            }
        }
    }

    /// A start-enabled quest with a greeting and a player topic: refused without its SEQ entry, passed with it; a
    /// greeting moved to the Topic category and a topic whose branch is not top-level are refused.
    static int SelfTest()
    {
        var mod = new SkyrimMod(ModKey.FromFileName("ArgoniaScenes.esp"), SkyrimRelease.SkyrimSE);
        var q = mod.Quests.AddNew("ARG_PlaceTalk"); q.Flags = Quest.Flag.StartGameEnabled;
        var hello = mod.DialogTopics.AddNew("ARG_Talk_Hello"); hello.Quest.SetTo(q.FormKey); hello.Category = DialogTopic.CategoryEnum.Misc; hello.Subtype = DialogTopic.SubtypeEnum.Hello;
        var br = mod.DialogBranches.AddNew("ARG_Talk_SelfBranch"); br.Flags = DialogBranch.Flag.TopLevel; br.Quest.SetTo(q.FormKey);
        var t = mod.DialogTopics.AddNew("ARG_Talk_Self"); t.Quest.SetTo(q.FormKey); t.Category = DialogTopic.CategoryEnum.Topic; t.Subtype = DialogTopic.SubtypeEnum.Custom; t.Branch.SetTo(br.FormKey); br.StartingTopic.SetTo(t.FormKey);
        var info = new DialogResponses(mod.GetNextFormKey(), SkyrimRelease.SkyrimSE);
        var d = new GetIsReferenceConditionData(); d.Target.Link.SetTo(FormKey.Factory("011BCA:ArgoniaNWPlaces.esp"));
        info.Conditions.Add(new ConditionFloat { CompareOperator = CompareOperator.EqualTo, ComparisonValue = 1, Data = d }); t.Responses.Add(info);
        var dir = Directory.CreateTempSubdirectory("talkreach").FullName; var esp = Path.Combine(dir, "ArgoniaScenes.esp"); var seq = Path.Combine(dir, "ArgoniaScenes.seq");
        var fails = new List<string>();
        try
        {
            mod.BeginWrite.ToPath(esp).WithNoLoadOrder().WithExtraIncludedMasters([ModKey.FromFileName("ArgoniaNWPlaces.esp")]).Write();
            var back = SkyrimMod.CreateFromBinaryOverlay(esp, SkyrimRelease.SkyrimSE);
            var none = Check(back, null); if (!(none.Count == 1 && none[0].Contains("SEQ"))) fails.Add("no SEQ given: " + string.Join("; ", none));
            File.WriteAllBytes(seq, []); var miss = Check(back, ReadSeq(seq, back)); if (!(miss.Count == 1 && miss[0].Contains("not in the plugin's SEQ"))) fails.Add("SEQ without the quest: " + string.Join("; ", miss));
            if (Seq.Run(esp, seq) != 0) fails.Add("seq wrote nothing");
            var ok = Check(back, ReadSeq(seq, back)); if (ok.Count != 0) fails.Add("with its SEQ: " + string.Join("; ", ok));
            hello.Category = DialogTopic.CategoryEnum.Topic; br.Flags = 0;
            mod.BeginWrite.ToPath(esp).WithNoLoadOrder().WithExtraIncludedMasters([ModKey.FromFileName("ArgoniaNWPlaces.esp")]).Write();
            var bad = Check(SkyrimMod.CreateFromBinaryOverlay(esp, SkyrimRelease.SkyrimSE), ReadSeq(seq, back));
            if (!bad.Any(x => x.Contains("Hello topic in category"))) fails.Add("a Topic-category greeting passed");
            if (!bad.Any(x => x.Contains("neither top-level"))) fails.Add("a topic of a non-top-level branch passed");
        }
        finally { Directory.Delete(dir, true); }
        foreach (var f in fails) Console.WriteLine("FAIL " + f);
        Console.WriteLine(fails.Count == 0 ? "talkreach selftest: PASS" : $"talkreach selftest: {fails.Count} FAIL");
        return fails.Count == 0 ? 0 : 1;
    }
}
