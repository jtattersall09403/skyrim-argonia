using Noggog;
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

// seed <out.esp> <plugin paths in load order...>: Argonia.esp from shutdown.json, the start quest, ARG_Talk and the quest forms.
static class Generate
{
    static readonly ModKey Ours = ModKey.FromFileName("Argonia.esp");
    static FormLink<ISkyrimMajorRecordGetter> Fk(string k) => new(FormKey.Factory(k));
    // The quests' old builders allocated their records up to here; nothing given since reuses one of their ids.
    const uint RetiredQuestIds = 0xF22;
    // Where ARG_Talk (the quest and its voice) and Combat's records begin: the BM&V talk records between them are retired, their ids left unused.
    const uint FirstTalkId = 0x833, FirstCombatId = 0xC16;

    public static void Run(string outPath, string[] paths) => Seed(outPath, Survey.Load(paths), QuestForm.Load(QuestForm.Dirs()));

    static void Seed(string outPath, List<ISkyrimModGetter> mods, List<(string path, JsonElement form)> all)
    {
        var plan = JsonDocument.Parse(File.ReadAllText(Path.Combine(AppContext.BaseDirectory, "shutdown.json"))).RootElement;
        var quests = Survey.Winners<IQuestGetter>(mods);
        var nodes = Survey.Winners<IAStoryManagerNodeGetter>(mods);
        var byEdid = quests.Values.Where(v => v.rec.EditorID != null).GroupBy(v => v.rec.EditorID!).ToDictionary(g => g.Key, g => g.Last().rec);
        var nodeByEdid = nodes.Values.Where(v => v.rec.EditorID != null).GroupBy(v => v.rec.EditorID!).ToDictionary(g => g.Key, g => g.Last().rec);

        var mod = new SkyrimMod(Ours, SkyrimRelease.SkyrimSE);
        mod.ModHeader.Author = "The Elder Scrolls Argonia";
        mod.ModHeader.Description = "Built from plugin/Argonia (Spriggit YAML); seeded by tools/ArgoniaPlugin.";

        // Our records: allocate in a fixed order so form ids are stable.
        var global = mod.Globals.AddNewShort("ARG_VanillaStoryManager");
        global.Data = 0;
        // ARG_Opening (0x801) and the block test's ids (to 0x832) are retired with the BM&V opening; they stay unused so no kept id moves.
        while (mod.ModHeader.Stats.NextFormID < FirstTalkId) mod.GetNextFormKey();

        // MQ101, the engine's new-game quest: the Helgen intro replaced by one stage-0 fragment that moves the player to
        // the new world's start marker and runs its character creation (LAL's method; nothing of Helgen is kept).
        var mq101 = new Quest(FormKey.Factory("03372B:Skyrim.esm"), SkyrimRelease.SkyrimSE)
        {
            EditorID = "MQ101", Flags = Quest.Flag.RunOnce, Priority = 80, Type = Quest.TypeEnum.MainQuest,
            Stages = { new QuestStage { Index = 0, Flags = QuestStage.Flag.StartUpStage, LogEntries = { new QuestLogEntry { Flags = 0 } } } },
            VirtualMachineAdapter = new QuestAdapter
            {
                FileName = "ARG_QF_MQ101",
                Scripts =
                {
                    new ScriptEntry
                    {
                        Name = "ARG_QF_MQ101",
                    },
                },
                Fragments = { new QuestScriptFragment { Stage = 0, StageIndex = 0, ScriptName = "ARG_QF_MQ101", FragmentName = "Fragment_0" } },
            },
        };
        mod.Quests.Add(mq101);

        // The shutdown: Start Game Enabled off, text stripped (these quests never run).
        var strip = new Quest.TranslationMask(true)
        {
            Name = false, Description = false, Objectives = false,
            Stages = new QuestStage.TranslationMask(true) { LogEntries = new QuestLogEntry.TranslationMask(true) { Entry = false } },
        };
        foreach (var group in plan.GetProperty("quests_sge_off").EnumerateObject())
            foreach (var e in group.Value.EnumerateArray())
            {
                var id = e.GetString()!;
                if (!byEdid.TryGetValue(id, out var q)) throw new Exception($"no quest {id}");
                if (!q.Flags.HasFlag(Quest.Flag.StartGameEnabled)) throw new Exception($"{id} is not Start Game Enabled");
                var copy = q.DeepCopy(strip);
                copy.Flags &= ~Quest.Flag.StartGameEnabled;
                copy.Name = null; copy.Description = null;
                foreach (var st in copy.Stages) foreach (var le in st.LogEntries) le.Entry = null;
                foreach (var o in copy.Objectives) o.DisplayText = null;
                mod.Quests.Add(copy);
            }
        var cond = new ConditionFloat
        {
            CompareOperator = CompareOperator.EqualTo, ComparisonValue = 1,
            Data = new GetGlobalValueConditionData { Global = { Link = { FormKey = global.FormKey } } },
        };
        foreach (var group in plan.GetProperty("story_nodes_off").EnumerateObject())
            foreach (var e in group.Value.EnumerateArray())
            {
                var id = e.GetString()!;
                var n = id.Contains(':') ? nodes[FormKey.Factory(id)].rec : nodeByEdid.TryGetValue(id, out var x) ? x : throw new Exception($"no node {id}");
                var copy = (IAStoryManagerNode)n.DeepCopy();
                copy.Conditions.Insert(0, cond.DeepCopy());
                switch (copy)
                {
                    case StoryManagerQuestNode qn: mod.StoryManagerQuestNodes.Add(qn); break;
                    case StoryManagerBranchNode bn: mod.StoryManagerBranchNodes.Add(bn); break;
                    default: throw new Exception($"{id}: not a quest or branch node");
                }
            }
        // Talk (Talk.cs): the ARG_Talk quest and its voice; the new world's places talk through them.
        Talk.Add(mod);
        while (mod.ModHeader.Stats.NextFormID < FirstCombatId) mod.GetNextFormKey();
        // Combat (Combat.cs): drawn-weapon run speeds and no player health regen; allocated after Talk.
        Combat.Add(mod, mods);
        // The quests' old builders allocated their records here, up to 0xF22; nothing given since reuses one of their ids.
        while (mod.GetNextFormKey().ID < RetiredQuestIds) { }
        // BM&V's own openings held off (Opening.cs).
        Opening.Add(mod, mods);
        // Every quest with a quest form (QuestForm.cs): its form ids from the registry, so its place in this order moves none.
        // QUESTFORM_REFUSED_OK=1: a form the builder refuses is left out and listed (with every form that then fails for
        // want of it), each found by a trial build on a copy of the plugin; QUESTFORM_REFUSED_OK=<quest,...>: the same, but
        // the seed fails when a quest off that list is refused; unset, the first refusal stops the seed.
        var ids = FormIds.Load(QuestForm.FormIdsPath);
        Magic.BuildNew(mod, mods, ids); // the magic patch's own spells, tomes and powers (Magic.cs), before the quests that teach them
        Settings.Add(mod, mods, ids); // the player's settings page and the quest that applies it (Settings.cs)
        MapLook.Add(mod, mods); // the world map weather's light and grade (MapLook.cs)
        Loading.Add(mod, mods, ids); // the loading screens: the facts on the Hist plate, every other held off (Loading.cs)
        var refused = new List<string>();
        var retired = plan.GetProperty("quests_retired").EnumerateArray().Select(e => e.GetString()!).ToHashSet();
        var forms = all.Where(f => !retired.Contains(QuestForm.QuestIdOf(f.form))).ToList(); // BM&V-era quest records: in the story data, left out of the build
        var refusedOk = Environment.GetEnvironmentVariable("QUESTFORM_REFUSED_OK");
        if (!string.IsNullOrEmpty(refusedOk))
            for (var (kit, masters) = (QuestKit.Taken(), Overrides.Masters.ToList()); ; QuestKit.Taken(kit), Overrides.Masters.Clear(), Overrides.Masters.AddRange(masters))
            {
                forms = [.. all.Where(f => !retired.Contains(QuestForm.QuestIdOf(f.form)) && !refused.Contains(QuestForm.QuestIdOf(f.form)))];
                var outw = Console.Out; Console.SetOut(TextWriter.Null);
                try { QuestForm.Build((SkyrimMod)mod.DeepCopy(), mods, forms, FormIds.Load(QuestForm.FormIdsPath)); Console.SetOut(outw); QuestKit.Taken(kit); Overrides.Masters.Clear(); Overrides.Masters.AddRange(masters); break; }
                catch (QuestForm.Refused e) when (e.Quest.Length > 0)
                {
                    Console.SetOut(outw);
                    Console.WriteLine($"{e.Message} (left out)");
                    refused.Add(e.Quest);
                }
                finally { Console.SetOut(outw); }
            }
        if (refusedOk is { Length: > 0 } and not "1" && refused.Except(refusedOk.Split(',')).ToList() is { Count: > 0 } off)
            throw new InvalidOperationException($"questform: refused and not on the list of quests being rewritten ({refusedOk}): {string.Join(", ", off)}");
        var built = QuestForm.Build(mod, mods, forms, ids);
        if (refused.Count > 0) Console.WriteLine($"questform: {refused.Count} quests refused, not built ({string.Join(", ", refused)})");
        Console.WriteLine($"questform: {built.Count} quests built from forms ({string.Join(", ", built)})");
        CoreHolds.Apply(mod, mods, forms); // a person in a core exchange offers no other quest's topic (blocks.md: core exchange first)
        Talk.SaveWindows(Environment.GetEnvironmentVariable("QUEST_WINDOWS") ?? Path.Combine("out", "questform-windows.json"), forms); // each quest's start window, for its rumours in ArgoniaScenes.esp
        ids.Save();
        Magic.Build(mod, mods); // the magic patch: other mods' spells re-costed and re-tiered (Magic.cs)
        Talk.Voices(mod, mods); // every person we place has a voice, the quests' people too
        Mortality.Clear(mod, mods); // nobody essential or protected, after every builder
        // Every object rests on the surface under it (PlaceCheck: floating or sunk more than 10 moves onto it); after every builder.
        Heights.Fix(mod, mods); // people at their race's height (Heights.cs)
        PlaceCheck.Settle(mod, mods, Surface.Paths);
        InfoOrder(mod);
        var order = mods.Select(m => m.ModKey).Append(Ours).ToList();
        mod.BeginWrite.ToPath(outPath).WithLoadOrder(order).WithNoDataFolder().WithExtraIncludedMasters([.. Overrides.Masters]).Write();
        Console.WriteLine($"wrote {outPath}: {mod.EnumerateMajorRecords().Count()} records");
    }

    /// The order a topic's lines are tried in, written into the records: each response of ours names the one before it
    /// (PNAM, Previous INFO), as the Creation Kit writes it, so the order survives the YAML round trip, whose files carry
    /// none, and the reader reads it back from the records.
    public static void InfoOrder(SkyrimMod mod)
    {
        foreach (var t in mod.DialogTopics)
        {
            DialogResponses? before = null;
            foreach (var r in t.Responses.Where(r => r.FormKey.ModKey == mod.ModKey))
            {
                if (before == null) r.PreviousDialog.Clear(); else r.PreviousDialog.SetTo(before.FormKey);
                before = r;
            }
        }
    }
}
