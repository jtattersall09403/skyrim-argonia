// Barks: King of the Murkmire's generic Argonian barks (greetings, goodbyes, combat, trespass, knocked-over things...)
// spoken by our people, so a place's Argonians speak with KotM's four male and two female Argonian voices.
// KotM's plugin is asset-only (never active): its six Argonian voice types and its generic dialogue quest
// KoTMDialogueGeneric are carried into the place layer as ours, written by `write` (Write.cs) before any place, at fixed
// ids (First..Last, below ForeignCopy's counted range) so a person's voice and every line's audio path stay put:
//   - each voice type: a copy of ours in the place layer (People.cs sets a voice by its editor id);
//   - ANWP_BarkVoices: the six, as KotM's ALPAGenericVoicetypes lists them (its Naga and human voices left out);
//   - ANWPBarks: a start-game dialogue quest with KotM's quest conditions, the voice list ours;
//   - each generic topic (not KotM's Custom player topics: services and quests of KotM's own people) and each line
//     whose conditions name only the six voices, our masters' records and engine functions; a line that needs a KotM
//     faction, person or quest stage is left out; a KotM faction or person tested for absence (== 0) is true of every
//     person of ours, so that test is dropped and the line kept.
// Beside the plugin, <esp>.voices.json: {from: KotM's loose file, to: ours} for every kept line and speaker, the paths
// the engine reads (VoicePath); infra/gpu-box/places_deploy.sh lays them on the play machine from the owner's own KotM
// files (decision 0003: never committed). `barks <manifest.json> [world.esm]` writes only the manifest and the counts.
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

static class Barks
{
    public const uint First = 0x000800, Last = 0x000FFF;
    public const string Kotm = "King of the Murkmire.esp", QuestEdid = "ANWPBarks", ListEdid = "ANWP_BarkVoices";
    static readonly ModKey KotmKey = ModKey.FromFileName(Kotm);
    /// The six voices, in the order of their fixed ids (First + i).
    public static readonly (string Edid, uint Id)[] VoiceList =
    {
        ("ALPAMaleArgonianYoung", 0x69752F), ("ALPAMaleArgonianRough", 0x69752E), ("ALPAMaleArgonianAlternate", 0x697530),
        ("ALPAMaleArgonianGuard", 0x697531), ("ALPAFemaleArgonianYoung", 0x1DB5D4), ("ALPAFemaleArgonianRough", 0x69752D),
    };
    const uint SourceQuest = 0x69752C, SourceList = 0x697532;

    /// Where the engine reads a line's audio: sound/voice/<the line's plugin>/<the speaker's voice type editor id>/
    /// <quest edid, 10 chars>_<topic edid, 15 chars>_<the line's form id, load-order byte 00>_<response number>.fuz
    public static string VoicePath(string plugin, string voiceEdid, string questEdid, string topicEdid, uint infoId, int response) =>
        $"sound/voice/{plugin}/{voiceEdid}/{Cut(questEdid, 10)}_{Cut(topicEdid, 15)}_{infoId & 0xFFFFFF:x8}_{response}.fuz".ToLowerInvariant();
    static string Cut(string s, int n) => s.Length > n ? s[..n] : s;

    /// One condition as the filter sees it: its function, the form keys it names (C.Key), whether it ORs with the next,
    /// and whether it tests for absence (== 0 or != 1).
    public sealed record Fact(string Fn, string[] Links, bool Or, bool Absence);

    /// The filter's verdict on one line: kept or the reason it is not; the conditions kept (indices) with each one's
    /// OR flag as it must now be; the speakers (indices into VoiceList).
    public sealed record Verdict(bool Keep, string Reason, List<(int index, bool or)> Conds, SortedSet<int> Speakers);

    /// The condition filter (pure: the selftest and the build run it alike). `masters`: the plugins a kept condition may
    /// name; `voice`: KotM voice key -> index in VoiceList; `list`: KotM's generic voice list's key.
    public static Verdict Filter(IReadOnlyList<Fact> facts, ISet<string> masters, IReadOnlyDictionary<string, int> voice, string list)
    {
        static string Plugin(string key) => key[..key.LastIndexOf(':')];
        var all = Enumerable.Range(0, VoiceList.Length);
        var speakers = new SortedSet<int>(all);
        var kept = new List<(int, bool)>();
        // OR groups: a run of conditions each ORed with the next
        var groups = new List<List<int>>(); var cur = new List<int>();
        for (int i = 0; i < facts.Count; i++) { cur.Add(i); if (!facts[i].Or) { groups.Add(cur); cur = new(); } }
        if (cur.Count > 0) groups.Add(cur);
        foreach (var g in groups)
        {
            var keep = new List<int>();
            HashSet<int>? said = null;   // the voices this group lets speak, when it is a voice test
            bool other = false;
            foreach (var i in g)
            {
                var f = facts[i];
                var foreign = f.Links.Where(k => !masters.Contains(Plugin(k))).ToList();
                if (f.Fn == "GetIsVoiceType" && f.Links.Length == 1 && !f.Absence)
                {
                    var k = f.Links[0];
                    if (voice.TryGetValue(k, out var vi)) { (said ??= new()).Add(vi); keep.Add(i); }
                    else if (k == list) { (said ??= new()).UnionWith(all); keep.Add(i); }
                    else if (foreign.Count > 0) said ??= new();          // a voice left out: no speaker of ours
                    else { keep.Add(i); other = true; }                     // a vanilla voice: not one of ours, kept as is
                    continue;
                }
                if (foreign.Count == 0) { keep.Add(i); other = true; continue; }
                if (f.Absence && g.Count == 1 && f.Fn is "GetInFaction" or "GetIsID") continue;   // true of every person of ours
                return new(false, $"needs a KotM record: {f.Fn}({string.Join(",", foreign)})", new(), new());
            }
            if (g.Count > 0 && keep.Count == 0 && said is { Count: 0 }) return new(false, "only voices left out", new(), new());
            if (said != null && !other) speakers.IntersectWith(said);
            for (int j = 0; j < keep.Count; j++) kept.Add((keep[j], j < keep.Count - 1));
        }
        if (speakers.Count == 0) return new(false, "no speaker of ours", new(), new());
        return new(true, "", kept, speakers);
    }

    static string FnName(IConditionDataGetter d) => d.GetType().Name.Replace("ConditionData", "").Replace("BinaryOverlay", "").Replace("Getter", "");

    static Fact FactOf(IConditionGetter c)
    {
        var links = c.Data.EnumerateFormLinks().Select(l => l.FormKey).Where(k => !k.IsNull).Select(C.Key).Distinct().ToArray();
        var v = c is IConditionFloatGetter cf ? cf.ComparisonValue : float.NaN;
        var absence = c.CompareOperator == CompareOperator.EqualTo && v == 0 || c.CompareOperator == CompareOperator.NotEqualTo && v == 1;
        return new(FnName(c.Data), links, c.Flags.HasFlag(Condition.Flag.OR), absence);
    }

    public sealed class Result
    {
        public required Dictionary<FormKey, FormKey> Voices;   // KotM voice -> ours (the world's copy or this plugin's)
        public required List<Dictionary<string, object>> Manifest;
        public required Dictionary<string, int> PerVoice, PerTopic;
        public required Dictionary<string, int> Dropped;
        public int Lines;
    }

    /// The voices, list, quest, topics and lines into `mod` (the place layer), registered in `fc.Map` so a KotM person
    /// copied later speaks with the same voice record. `world`: the world file, whose copy of a voice is linked.
    public static Result Add(SkyrimMod mod, ForeignCopy fc, ISkyrimModGetter? world, IEnumerable<string> masters)
    {
        var kotm = fc.Plugin(Kotm);
        var ids = First;
        FormKey Next() => ids <= Last ? new FormKey(mod.ModKey, ids++) : throw new InvalidDataException($"barks: the id block {First:X6}..{Last:X6} is full");
        // the voices: the place layer's own copy at its fixed slot
        var voices = new Dictionary<FormKey, FormKey>();
        var voiceEdid = new Dictionary<FormKey, string>();   // ours -> its editor id (the audio folder)
        foreach (var (edid, id) in VoiceList)
        {
            var src = new FormKey(KotmKey, id);
            var slot = Next();
            var ourEdid = $"ANW_{ForeignCopy.Initials(Kotm)}_{edid}";
            var ours = fc.CopyAs(fc.InFile(Kotm, src) ?? throw new InvalidDataException($"barks: {edid} not in {Kotm}"), Kotm, slot.ID);
            fc.Map[src] = ours;
            voices[src] = ours; voiceEdid[ours] = ourEdid;
        }
        var list = new FormList(Next(), C.Rel) { EditorID = ListEdid };
        foreach (var v in voices.Values) list.Items.Add(v);
        mod.FormLists.Add(list);

        var srcQuest = kotm.Quests.First(q => q.FormKey == new FormKey(KotmKey, SourceQuest));
        var quest = new Quest(Next(), C.Rel) { EditorID = QuestEdid, Flags = srcQuest.Flags, Priority = srcQuest.Priority, Type = srcQuest.Type };
        var map = new Dictionary<FormKey, FormKey>(voices) { [new FormKey(KotmKey, SourceList)] = list.FormKey, [srcQuest.FormKey] = quest.FormKey };
        foreach (var c in srcQuest.DialogConditions) quest.DialogConditions.Add(c.DeepCopy());
        mod.Quests.Add(quest);

        var masterSet = masters.ToHashSet(StringComparer.OrdinalIgnoreCase);
        var voiceIx = VoiceList.Select((v, i) => (C.Key(new FormKey(KotmKey, v.Id)), i)).ToDictionary(t => t.Item1, t => t.i);
        var listKey = C.Key(new FormKey(KotmKey, SourceList));
        var topics = kotm.DialogTopics.Where(t => t.Quest.FormKey == srcQuest.FormKey && t.Subtype != DialogTopic.SubtypeEnum.Custom).ToList();
        var dropped = new Dictionary<string, int>();
        // pass 1: each line's verdict on its conditions, its other links and its script
        var verdicts = new Dictionary<FormKey, Verdict>();
        foreach (var t in topics)
            foreach (var r in t.Responses)
            {
                var v = Filter(r.Conditions.Select(FactOf).ToList(), masterSet, voiceIx, listKey);
                if (v.Keep && r.VirtualMachineAdapter != null) v = v with { Keep = false, Reason = "carries a script" };
                if (v.Keep && r.EnumerateFormLinks().Select(l => l.FormKey).Except(r.Conditions.SelectMany(c => c.Data.EnumerateFormLinks().Select(l => l.FormKey)))
                        .Any(k => !k.IsNull && k.ModKey == KotmKey && k != t.FormKey && !(k == r.ResponseData.FormKey) && !(k == r.PreviousDialog.FormKey)))
                    v = v with { Keep = false, Reason = "links a KotM record" };
                verdicts[r.FormKey] = v;
                if (!v.Keep) dropped[v.Reason.Split(':')[0]] = dropped.GetValueOrDefault(v.Reason.Split(':')[0]) + 1;
            }
        // pass 2: a line that speaks a shared line's audio is kept only with it
        foreach (var t in topics)
            foreach (var r in t.Responses)
                if (verdicts[r.FormKey].Keep && !r.ResponseData.IsNull && !(verdicts.TryGetValue(r.ResponseData.FormKey, out var s) && s.Keep))
                {
                    verdicts[r.FormKey] = verdicts[r.FormKey] with { Keep = false, Reason = "its shared line is left out" };
                    dropped["its shared line is left out"] = dropped.GetValueOrDefault("its shared line is left out") + 1;
                }
        // ids, topics first then their lines, in KotM's order
        var ourTopic = new Dictionary<FormKey, DialogTopic>();
        foreach (var t in topics)
        {
            if (!t.Responses.Any(r => verdicts[r.FormKey].Keep)) continue;
            var o = new DialogTopic(Next(), C.Rel)
            {
                EditorID = "ANWP" + (t.EditorID ?? "").Replace("KoTM", "", StringComparison.OrdinalIgnoreCase),
                Quest = quest.ToNullableLink(), Category = t.Category, Subtype = t.Subtype, SubtypeName = t.SubtypeName, Priority = t.Priority,
                TopicFlags = t.TopicFlags,
            };
            map[t.FormKey] = o.FormKey; ourTopic[t.FormKey] = o;
        }
        foreach (var t in topics)
            foreach (var r in t.Responses)
                if (verdicts[r.FormKey].Keep) map[r.FormKey] = Next();
        // the lines, their conditions filtered and every link remapped
        var manifest = new List<Dictionary<string, object>>();
        var perVoice = new Dictionary<string, int>(); var perTopic = new Dictionary<string, int>();
        int lines = 0;
        foreach (var t in topics)
        {
            if (!ourTopic.TryGetValue(t.FormKey, out var ot)) continue;
            foreach (var r in t.Responses)
            {
                var v = verdicts[r.FormKey];
                if (!v.Keep) continue;
                var o = (DialogResponses)r.Duplicate(map[r.FormKey]);
                o.EditorID = null;
                var conds = r.Conditions.Select(c => c.DeepCopy()).ToList();
                o.Conditions.Clear();
                foreach (var (i, or) in v.Conds)
                {
                    var c = conds[i];
                    c.Flags = or ? c.Flags | Condition.Flag.OR : c.Flags & ~Condition.Flag.OR;
                    o.Conditions.Add(c);
                }
                if (!o.PreviousDialog.IsNull && !map.ContainsKey(o.PreviousDialog.FormKey)) o.PreviousDialog.Clear();
                o.RemapLinks(map);
                ot.Responses.Add(o);
                lines++;
                perTopic[ot.EditorID!] = perTopic.GetValueOrDefault(ot.EditorID!) + 1;
                foreach (var si in v.Speakers)
                {
                    var (kEdid, kId) = VoiceList[si];
                    var ours = voices[new FormKey(KotmKey, kId)];
                    perVoice[voiceEdid[ours]] = perVoice.GetValueOrDefault(voiceEdid[ours]) + 1;
                    if (!r.ResponseData.IsNull) continue;   // its audio is the shared line's
                    foreach (var resp in r.Responses)
                        manifest.Add(new()
                        {
                            ["from"] = VoicePath(Kotm, kEdid, srcQuest.EditorID!, t.EditorID!, r.FormKey.ID, resp.ResponseNumber),
                            ["to"] = VoicePath(mod.ModKey.FileName, voiceEdid[ours], QuestEdid, ot.EditorID!, o.FormKey.ID, resp.ResponseNumber),
                            ["voice"] = voiceEdid[ours], ["quest"] = QuestEdid, ["topic"] = ot.EditorID!, ["info"] = $"{o.FormKey.ID:X6}", ["response"] = (int)resp.ResponseNumber,
                        });
                }
            }
            mod.DialogTopics.Add(ot);
        }
        // the voice types: each as one entry, folder to folder, so the lay and the check see every voice
        return new Result { Voices = voices, Manifest = manifest, PerVoice = perVoice, PerTopic = perTopic, Dropped = dropped, Lines = lines };
    }

    public static void WriteManifest(Result r, string path, string plugin)
    {
        var doc = new Dictionary<string, object>
        {
            ["plugin"] = plugin, ["source_mod"] = "king-of-the-murkmire",
            ["voices"] = VoiceList.Select(v => new Dictionary<string, string>
            {
                ["from"] = $"sound/voice/{Kotm}/{v.Edid}".ToLowerInvariant(), ["source_key"] = C.Key(new FormKey(KotmKey, v.Id)),
                ["key"] = C.Key(r.Voices[new FormKey(KotmKey, v.Id)]), ["edid"] = $"ANW_{ForeignCopy.Initials(Kotm)}_{v.Edid}",
                ["to"] = $"sound/voice/{plugin}/ANW_{ForeignCopy.Initials(Kotm)}_{v.Edid}".ToLowerInvariant(),
            }).ToList(),
            ["lines"] = r.Manifest,
        };
        File.WriteAllText(path, JsonSerializer.Serialize(doc, new JsonSerializerOptions { WriteIndented = true }));
    }

    public static void Print(Result r)
    {
        Console.WriteLine($"barks: {r.Lines} lines kept, {r.Manifest.Count} voice files; dropped: {string.Join(", ", r.Dropped.OrderBy(kv => kv.Key).Select(kv => $"{kv.Key} {kv.Value}"))}");
        foreach (var kv in r.Voices) Console.WriteLine($"barks: voice {C.Key(kv.Key)} -> {C.Key(kv.Value)}");
        foreach (var kv in r.PerVoice.OrderBy(kv => kv.Key)) Console.WriteLine($"barks: per voice {kv.Key} {kv.Value}");
        foreach (var kv in r.PerTopic.OrderBy(kv => kv.Key)) Console.WriteLine($"barks: per topic {kv.Key} {kv.Value}");
    }

    /// `barks <manifest.json> [world.esm]`: the build's barks into a scratch plugin of the place layer's name; the
    /// manifest and the counts only, nothing written but the manifest.
    public static int Run(string manifest, string? worldEsm)
    {
        var mod = new SkyrimMod(ModKey.FromFileName("ArgoniaNWPlaces.esp"), C.Rel);
        var world = worldEsm is null ? null : C.Open(worldEsm);
        var masters = Write.Masters.Select(m => ModKey.FromFileName(m)).Concat(world is null ? [] : [world.ModKey]).ToList();
        var fc = new ForeignCopy(mod, masters, C.Data, Write.CopyFirst);
        var r = Add(mod, fc, world, masters.Select(m => m.FileName.String));
        WriteManifest(r, manifest, mod.ModKey.FileName);
        Print(r);
        return 0;
    }

    /// `barkstest`: the filter and the path rule on cases made up here; prints each, exits 1 on any miss.
    public static int SelfTest()
    {
        var masters = new HashSet<string>(StringComparer.OrdinalIgnoreCase) { "Skyrim.esm", "Update.esm" };
        var voice = VoiceList.Select((v, i) => ($"{Kotm}:{v.Id:X6}", i)).ToDictionary(t => t.Item1, t => t.i);
        var list = $"{Kotm}:{SourceList:X6}";
        string V(uint id) => $"{Kotm}:{id:X6}";
        int bad = 0;
        void Case(string name, Fact[] facts, bool keep, int[]? speakers = null, int? nConds = null)
        {
            var r = Filter(facts, masters, voice, list);
            var ok = r.Keep == keep && (speakers is null || r.Speakers.SequenceEqual(speakers)) && (nConds is null || r.Conds.Count == nConds);
            Console.WriteLine($"{(ok ? "PASS" : "FAIL")} filter {name}: keep={r.Keep} {r.Reason} speakers=[{string.Join(",", r.Speakers)}] conds={r.Conds.Count}");
            if (!ok) bad++;
        }
        Case("voice only", [new("GetIsVoiceType", [V(0x69752F)], false, false)], true, [0], 1);
        Case("voice OR voice", [new("GetIsVoiceType", [V(0x69752F)], true, false), new("GetIsVoiceType", [V(0x1DB5D4)], false, false)], true, [0, 4], 2);
        Case("Lilmoth faction needed", [new("GetIsVoiceType", [V(0x69752F)], false, false), new("GetInFaction", [V(0x6ABADB)], false, false)], false);
        Case("hostile tribe absent", [new("GetIsVoiceType", [V(0x69752E)], false, false), new("GetInFaction", [V(0x73F566)], false, true)], true, [1], 1);
        Case("KotM person", [new("GetIsID", [V(0x8A8140)], false, false)], false);
        Case("KotM quest stage", [new("GetStageDone", [V(0x0A5BA4)], false, false)], false);
        Case("Naga only", [new("GetIsVoiceType", [V(0x1DB5D3)], false, false)], false);
        Case("human OR young", [new("GetIsVoiceType", [V(0x6B0CAC)], true, false), new("GetIsVoiceType", [V(0x69752F)], false, false)], true, [0], 1);
        Case("race and engine", [new("GetIsRace", ["Skyrim.esm:013740"], false, true), new("IsTrespassing", [], false, false)], true, [0, 1, 2, 3, 4, 5], 2);
        Case("generic list", [new("GetIsVoiceType", [list], false, false)], true, [0, 1, 2, 3, 4, 5], 1);
        Case("absence inside an OR", [new("GetInFaction", [V(0x73F566)], true, true), new("GetIsVoiceType", [V(0x69752F)], false, false)], false);
        void PathCase(string got, string want)
        {
            var ok = got == want;
            Console.WriteLine($"{(ok ? "PASS" : "FAIL")} path {got}");
            if (!ok) bad++;
        }
        PathCase(VoicePath(Kotm, "ALPAMaleArgonianYoung", "KoTMDialogueGeneric", "KoTMGenericHello", 0x6B0C6D, 1),
            "sound/voice/king of the murkmire.esp/alpamaleargonianyoung/kotmdialog_kotmgenerichell_006b0c6d_1.fuz");
        PathCase(VoicePath("ArgoniaNWPlaces.esp", "ANW_KotM_ALPAMaleArgonianGuard", QuestEdid, "ANWPGenericHello", 0x000812, 2),
            "sound/voice/argonianwplaces.esp/anw_kotm_alpamaleargonianguard/anwpbarks_anwpgenerichell_00000812_2.fuz");
        Console.WriteLine(bad == 0 ? "barkstest: all pass" : $"barkstest: {bad} failed");
        return bad == 0 ? 0 : 1;
    }
}
