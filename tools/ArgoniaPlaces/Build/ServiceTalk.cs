using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Binary.Parameters;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Strings;

// ServiceTalk: our traders' "What have you got for sale?" and our trainers' "Can you train me ...?" (Training, below), built as Bruma and the Solstheim of Dragonborn give their
// own people their own service lines: a quest of ours with its own copy of Skyrim's services branch and topic
// (DialogueGeneric ServicesBranch / OfferServicesTopic: the same prompt, category and subtype), and one line, a copy
// of Skyrim's general merchant line (07F6BC "Take a look.", its barter fragment), conditioned on our barter faction
// and GetOffersServicesNow, never Random. Our traders are in our barter faction and never in JobMerchantFaction, so
// no vanilla barter line passes for them: Skyrim's lines are Random, and the engine showed the topic in only some
// conversations for our people (measured in the game, 2026-12-10: one open in five, two in four, none in four). With
// one line that is ours and always passes in their hours, the topic shows every time. tools/places/people.py puts
// the traders in the faction; tools/places/check.py checks it.
// Fixed ids (below ForeignCopy's range, one set per plugin): never renumbered.

static class ServiceTalk
{
    public const uint BarterFaction = 0x000F00, QuestId = 0x000F01, BranchId = 0x000F02, TopicId = 0x000F03, LineId = 0x000F04,
        TrainFaction = 0x000F05, TrainBranchId = 0x000F06, TrainTopicId = 0x000F07, TrainLineFirst = 0x000F10;
    static readonly FormKey VanillaLine = new(ModKey.FromFileName("Skyrim.esm"), 0x07F6BC);      // "Take a look."
    static readonly HashSet<ModKey> Built = new();

    static FormKey Ours(SkyrimMod mod, uint id) => new(mod.ModKey, id);

    static ConditionFloat InFaction(FormKey f)
    {
        var d = new GetInFactionConditionData(); d.Faction.Link.SetTo(f);
        return new ConditionFloat { CompareOperator = CompareOperator.EqualTo, ComparisonValue = 1, Data = d };
    }

    /// The factions, quest, branches, topics and lines, once per plugin (the first place with a trader or a trainer
    /// builds them). words: tools/places/service_talk.json.
    public static void Frame(Write.Ctx ctx, ILinkCache cache, System.Text.Json.JsonElement words)
    {
        string W(string k) => words.GetProperty(k).GetString()!;
        string prompt = W("prompt"), answer = W("answer");
        var mod = ctx.Mod;
        if (!Built.Add(mod.ModKey)) return;
        mod.Factions.Add(new Faction(Ours(mod, BarterFaction), C.Rel)
            { EditorID = "ANP_ServiceTalkBarterFaction", Name = new TranslatedString(Language.English, "our traders") });
        var q = new Quest(Ours(mod, QuestId), C.Rel)
        {
            EditorID = "ANP_ServiceTalk", Flags = Quest.Flag.StartGameEnabled, Priority = 50, Type = Quest.TypeEnum.Misc,
        };
        mod.Quests.Add(q);
        if (!cache.TryResolve<IDialogTopicGetter>("OfferServicesTopic", out var vt))
            throw new InvalidDataException("service talk: Skyrim's OfferServicesTopic does not resolve");
        var vb = cache.Resolve<IDialogBranchGetter>(vt.Branch.FormKey);
        var b = (DialogBranch)vb.Duplicate(Ours(mod, BranchId));
        b.EditorID = "ANP_ServiceTalkBranch"; b.Quest.SetTo(q.FormKey); b.StartingTopic.SetTo(Ours(mod, TopicId));
        mod.DialogBranches.Add(b);
        var t = (DialogTopic)vt.Duplicate(Ours(mod, TopicId));
        t.EditorID = "ANP_ServiceTalkOfferServicesTopic"; t.Quest.SetTo(q.FormKey); t.Branch.SetTo(b.FormKey);
        t.Name = new TranslatedString(Language.English, prompt);   // our words (tools/places/service_talk.json)
        t.Responses.Clear();
        var van = cache.Resolve<IDialogResponsesGetter>(VanillaLine);
        var info = (DialogResponses)van.Duplicate(Ours(mod, LineId));
        info.EditorID = null;
        info.Conditions.Clear();
        info.Conditions.Add(InFaction(Ours(mod, BarterFaction)));
        info.Conditions.Add(new ConditionFloat { CompareOperator = CompareOperator.EqualTo, ComparisonValue = 1, Data = new GetOffersServicesNowConditionData() });
        info.Flags = new DialogResponseFlags { Flags = 0 };   // one line, never a Random pick
        info.PreviousDialog.Clear();
        info.ResponseData.Clear();
        info.Prompt = null;
        var emo = van.Responses.FirstOrDefault();
        info.Responses.Clear();
        info.Responses.Add(new DialogResponse { Text = new TranslatedString(Language.English, answer), ResponseNumber = 1,
            Emotion = emo?.Emotion ?? Emotion.Happy, EmotionValue = emo?.EmotionValue ?? 0 });
        t.Responses.Add(info);
        mod.DialogTopics.Add(t);
        Training(mod, cache, q, words);
    }

    /// Our trainers' "Can you train me ...?": our copy of Skyrim's training topic, one line per skill, never Random,
    /// for our trainer faction and the skill's own JobTrainer<Skill>Faction, with the vanilla line's prompt for the
    /// skill and our answer. Our trainers are never in JobTrainerFaction, so none of Skyrim's Random training lines
    /// passes for them.
    static void Training(SkyrimMod mod, ILinkCache cache, Quest q, System.Text.Json.JsonElement words)
    {
        string answer = words.GetProperty("train_answer").GetString()!, ask = words.GetProperty("train_prompt").GetString()!;
        var names = words.GetProperty("skill_names");
        mod.Factions.Add(new Faction(Ours(mod, TrainFaction), C.Rel)
            { EditorID = "ANP_ServiceTalkTrainFaction", Name = new TranslatedString(Language.English, "our trainers") });
        if (!cache.TryResolve<IDialogTopicGetter>("OffersTrainingTopic", out var vt))
            throw new InvalidDataException("service talk: Skyrim's OffersTrainingTopic does not resolve");
        var b = (DialogBranch)cache.Resolve<IDialogBranchGetter>(vt.Branch.FormKey).Duplicate(Ours(mod, TrainBranchId));
        b.EditorID = "ANP_ServiceTalkTrainingBranch"; b.Quest.SetTo(q.FormKey); b.StartingTopic.SetTo(Ours(mod, TrainTopicId));
        mod.DialogBranches.Add(b);
        var t = (DialogTopic)vt.Duplicate(Ours(mod, TrainTopicId));
        t.EditorID = "ANP_ServiceTalkOffersTrainingTopic"; t.Quest.SetTo(q.FormKey); t.Branch.SetTo(b.FormKey);
        // our words: Skyrim's prompts are localized strings that a plugin of ours does not carry (they read "Empty")
        t.Name = new TranslatedString(Language.English, words.GetProperty("train_topic").GetString()!);
        t.Responses.Clear();
        var jobTrainer = cache.Resolve<IFactionGetter>("JobTrainerFaction").FormKey;
        // each skill Skyrim trains: its JobTrainer<Skill>Faction, read off every line that asks for JobTrainerFaction
        // and a skill faction (Skyrim has a generic line for only seven skills; the rest are named trainers' lines);
        // the player's prompt from a line of the skill that has one
        var lines = cache.ResolveAll<IDialogTopicGetter>(vt.FormKey).SelectMany(x => x.Responses)
            .GroupBy(r => r.FormKey).Select(g => g.Last()).OrderBy(r => r.FormKey.ID);
        var bySkill = new SortedDictionary<string, (FormKey Faction, IDialogResponsesGetter Line)>();
        foreach (var van in lines)
        {
            var fs = van.Conditions.Select(c => c.Data).OfType<IGetInFactionConditionDataGetter>().Select(d => d.Faction.Link.FormKey).ToList();
            if (!fs.Contains(jobTrainer)) continue;
            foreach (var f in fs.Where(f => f != jobTrainer))
            {
                if (!cache.TryResolve<IFactionGetter>(f, out var fa) || fa.EditorID is not { } e || !e.StartsWith("JobTrainer")) continue;
                if (!bySkill.TryGetValue(e, out var had) || (had.Line.Prompt == null && van.Prompt != null)) bySkill[e] = (f, van);
            }
        }
        uint next = TrainLineFirst;
        foreach (var (skill, (skillFaction, van)) in bySkill)
        {
            var info = (DialogResponses)van.Duplicate(Ours(mod, next++));
            info.EditorID = null;
            info.Conditions.Clear();
            info.Conditions.Add(InFaction(Ours(mod, TrainFaction)));
            info.Conditions.Add(InFaction(skillFaction));
            info.Flags = new DialogResponseFlags { Flags = 0 };
            info.PreviousDialog.Clear();
            info.ResponseData.Clear();   // our words, never a shared vanilla line
            var key = skill.Replace("JobTrainer", "").Replace("Faction", "");
            info.Prompt = new TranslatedString(Language.English, ask.Replace("{skill}",
                names.TryGetProperty(key, out var nm) ? nm.GetString()! : throw new InvalidDataException($"service talk: no words for {key}")));
            info.Responses.Clear();
            info.Responses.Add(new DialogResponse { Text = new TranslatedString(Language.English, answer), ResponseNumber = 1, Emotion = Emotion.Neutral });
            t.Responses.Add(info);
        }
        mod.DialogTopics.Add(t);
    }

    /// servicetalktest <dir> <service_talk.json>: the service talk alone in a plugin named as ours, written and dumped as JSONL
    /// (Dialogue.Run), for the test of its shape (tools/tests/test_service_talk.py).
    public static int Test(string dir, string words)
    {
        Directory.CreateDirectory(dir);
        var mod = new SkyrimMod(ModKey.FromFileName("ArgoniaNWPlaces.esp"), SkyrimRelease.SkyrimSE);
        var ctx = new Write.Ctx { Mod = mod, Fc = null!, World = null! };
        using var doc = System.Text.Json.JsonDocument.Parse(File.ReadAllText(words));
        Frame(ctx, People.Cache, doc.RootElement);
        var path = Path.Combine(dir, "ArgoniaNWPlaces.esp");
        mod.WriteToBinary(path, new BinaryWriteParameters { MastersListOrdering = new MastersListOrderingByLoadOrder(Write.Masters.Select(m => ModKey.FromFileName(m))) });
        return Dialogue.Run(dir, new[] { path });
    }

    /// A class's Teaches as the game reads it: the skill's place in Skyrim's skill list from One-handed (0) to
    /// Enchanting (17), never the skill's actor value number (Mutagen's Skill enum is the actor value: Smithing 10,
    /// which the game reads as Alchemy, the eleventh skill).
    public static readonly string[] SkillOrder = { "OneHanded", "TwoHanded", "Archery", "Block", "Smithing", "HeavyArmor",
        "LightArmor", "Pickpocket", "Lockpicking", "Sneak", "Alchemy", "Speech", "Alteration", "Conjuration", "Destruction",
        "Illusion", "Restoration", "Enchanting" };
    public static Skill Teaches(string skill) => (Skill)Array.IndexOf(SkillOrder, skill) is var s && (int)s >= 0 ? s
        : throw new InvalidDataException($"class teaches: no skill {skill}");
    public static string? TeachesName(Skill? t) => t is { } s && (int)s >= 0 && (int)s < SkillOrder.Length ? SkillOrder[(int)s] : null;

    /// classtest: Skyrim's trainer classes, each its edid and the raw Teaches byte (as the game reads it), one per line,
    /// for the test that our classes are written in the same numbering (tools/tests/test_service_talk.py).
    public static int ClassTest()
    {
        foreach (var c in People.Cache.PriorityOrder.WinningOverrides<IClassGetter>())
            if (c.FormKey.ModKey.FileName == "Skyrim.esm" && (c.EditorID ?? "").Contains("Trainer") && c.Teaches is { } t)
                Console.WriteLine($"{c.EditorID}\t{(int)t}\t{c.MaxTrainingLevel}");
        return 0;
    }
}
