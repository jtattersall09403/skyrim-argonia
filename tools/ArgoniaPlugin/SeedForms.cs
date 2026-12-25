// A forms-only quest seed over the new world: the quest forms in the given directories built by the one generic
// builder (QuestForm.Build) into a plugin of their own, over a load order that ends with the new world's plugins
// (ArgoniaNewWorld.esm, ArgoniaNWPlaces.esp), with nothing of the retired Black Marsh & Valenwood seed (Generate.cs).
// The same after-steps as every seed: voices, nobody essential, heights, everything on the surface under it.
//   seed-forms <out.esp> <form ids json> <dir[:dir...]> <load order...>
// The proving ground's stations are its first use (plugin.sh pg-test, docs/design/block-test.md); the opening act
// of the new world is built the same way (docs/design/quests-on-a-world.md, part 5).
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

static class SeedForms
{
    public static int Run(string outPath, string idsPath, string dirs, string[] paths)
    {
        Surface.Paths = paths;
        var mods = Survey.Load(paths);
        Survey.Lap("load");
        var forms = QuestForm.Load(dirs.Split(':', StringSplitOptions.RemoveEmptyEntries));
        var key = ModKey.FromFileName(Path.GetFileName(outPath));
        var mod = new SkyrimMod(key, SkyrimRelease.SkyrimSE);
        mod.ModHeader.Author = "The Elder Scrolls Argonia";
        mod.ModHeader.Description = "Quest forms seeded over the new world by tools/ArgoniaPlugin seed-forms.";
        var ids = FormIds.Load(idsPath); List<string>? prebuilt = null;
        // SEED_DRY=1: every form's refusal in one pass, nothing written while any is refused: a refused form is named and left out, and the
        // rest are built again, until all that remain build (one refusal a quest a pass; the form check before the seed
        // names every load-order key that is in no plugin)
        if (Environment.GetEnvironmentVariable("SEED_DRY") == "1")
        {
            // QUESTS_GO_ON=1 (the quest check, whose files go nowhere): the quests that build are written and read back
            // whatever another's refusal; the caller marks the refusal red
            var goOn = Environment.GetEnvironmentVariable("QUESTS_GO_ON") == "1";
            var left = forms.ToList(); var refused = 0; SkyrimMod? clean = null; FormIds? cleanIds = null; List<string>? cleanBuilt = null;
            while (left.Count > 0)
            {
                var dry = new SkyrimMod(key, SkyrimRelease.SkyrimSE);
                if (Environment.GetEnvironmentVariable("QUEST_TALK") == "1") Talk.Add(dry);
                var dryIds = FormIds.Load(idsPath);
                try { var got = QuestForm.Build(dry, mods, left, dryIds); if (refused == 0 || goOn) (clean, cleanIds, cleanBuilt) = (dry, dryIds, got); break; }
                catch (QuestForm.Refused r)
                {
                    Console.WriteLine(r.Message); refused++;
                    var q = r.Quest;
                    var n = left.RemoveAll(f => f.form.GetProperty("quest").GetProperty("id").GetString() == q);
                    if (n == 0) break;
                }
            }
            Console.WriteLine($"questform: dry seed, {refused} quest(s) refused, {forms.Count - refused} build");
            if (refused > 0 && (!goOn || left.Count == 0)) return 1;   // nothing written; with none refused the same load goes on to the seed
            // with none refused, the dry pass's build is the seed's: it is kept, never built a second time
            if (refused > 0) forms = left;
            if (clean != null) { mod = clean; ids = cleanIds!; prebuilt = cleanBuilt; }
        }
        // QUEST_TALK=1: the plugin holds its quests' lines that stay open once a quest has ended (an ending's greetings)
        // in its own always-running ARG_Talk, as Argonia.esp's seed does (the new world's quests, plugin.sh quests)
        if (prebuilt == null && Environment.GetEnvironmentVariable("QUEST_TALK") == "1") Talk.Add(mod);
        var built = prebuilt ?? QuestForm.Build(mod, mods, forms, ids);
        // the places' talk (Talk.cs), when TALK_DIR names its store: its speakers are ArgoniaNWPlaces.esp's people
        var talkDir = Environment.GetEnvironmentVariable("TALK_DIR"); var talkPlaces = Environment.GetEnvironmentVariable("TALK_PLACES") ?? Path.Combine("newworld", "places");
        // and the quests' rumours (RUMOUR_FORMS: the compiled quest forms; QUEST_WINDOWS: their start windows, which the
        // Argonia.esp seed writes): their tellers are the places' people too
        var rumourDir = Environment.GetEnvironmentVariable("RUMOUR_FORMS"); var windows = Environment.GetEnvironmentVariable("QUEST_WINDOWS");
        var rumourForms = rumourDir != null && windows != null && File.Exists(windows) ? QuestForm.Load([rumourDir]) : null;
        if (talkDir != null)
        {
            Talk.AddPlaceQuest(mod, ids); Talk.Place(mod, talkDir, talkPlaces, ids, Talk.PlaceQuest, mods);
            if (rumourForms != null) Talk.Rumours(mod, rumourForms, talkPlaces, ids, Talk.LoadWindows(windows!), Talk.PlaceQuest);
            // a person in a core exchange tells no place talk or rumour while it is open (blocks.md: core exchange first)
        }
        // a person's trade or training a quest number opens (ServiceGate.cs): the line that passes once the number is 1
        // (SERVICE_GATES names the gates file: the new world's quests seed, plugin.sh quests, sets it)
        if (talkDir == null && Environment.GetEnvironmentVariable("SERVICE_GATES") is { Length: > 0 } sg)
            ServiceGate.Apply(mod, mods, ids, sg, Path.Combine("newworld", "story", "data", "db", "place_give.jsonl"), talkPlaces);
        // a person in a core exchange offers no other player-chosen topic while it is open (blocks.md: core exchange
        // first). The holding quests are built here, so the holds are made here: on this plugin's own topics, and on
        // every earlier plugin's player-chosen topics (place talk, rumours, travel, the game's services and training)
        // and our plugins' greetings, overridden into it
        if (talkDir == null) CoreHolds.Apply(mod, mods, forms, ["*"]);
        Survey.Lap("build");
        Console.WriteLine($"questform: {built.Count} quests built from forms ({string.Join(", ", built)})");
        ids.Save();
        Survey.Lap("ids saved");
        // a voiceless base of the load order would leave a person with no dialogue (Talk.Voices); our stations' and
        // quests' people take voiced bases, and a seed that made the silent voice gives it to any that is not
        if (mod.VoiceTypes.Any(v => v.EditorID == "ARG_TalkSilentVoice")) Talk.Voices(mod, mods);
        Mortality.Clear(mod, mods);
        Survey.Lap("voices, mortality");
        Heights.Fix(mod, mods);
        Survey.Lap("heights");
        PlaceCheck.Settle(mod, mods, paths);
        Survey.Lap("settle");
        Generate.InfoOrder(mod);
        Console.WriteLine($"empty script arrays dropped: {DropEmptyArrays(mod)}");
        var order = mods.Select(m => m.ModKey).Append(key).ToList();
        mod.BeginWrite.ToPath(outPath).WithLoadOrder(order).WithNoDataFolder().WithExtraIncludedMasters([.. Overrides.Masters]).Write();
        Survey.Lap("written");
        Console.WriteLine($"wrote {outPath}: {mod.EnumerateMajorRecords().Count()} records");
        if (talkDir != null)
        {
            var d = Talk.ReadBack(outPath, talkDir, talkPlaces, Talk.PlaceQuest, mods);
            foreach (var x in d.Take(20)) Console.WriteLine($"talk read-back: {x}");
            if (rumourForms != null) d.AddRange(Talk.RumoursBack(outPath, rumourForms, talkPlaces, Talk.LoadWindows(windows!)));
            Console.WriteLine($"talk read-back: {d.Count} difference(s)");
            if (d.Count > 0) return 1;
        }
        return 0;
    }

    // An empty array property is refused at load ("cannot be initialized because the value is the incorrect type") and
    // left None, as an unset one is: the scripts read an unset array as nothing to do, so an empty one is not written.
    public static int DropEmptyArrays(SkyrimMod mod)
    {
        var n = 0;
        foreach (var rec in mod.EnumerateMajorRecords().OfType<IHaveVirtualMachineAdapter>())
            foreach (var sc in rec.VirtualMachineAdapter?.Scripts ?? [])
                n += sc.Properties.RemoveAll(p => p switch
                {
                    ScriptIntListProperty l => l.Data.Count == 0,
                    ScriptFloatListProperty l => l.Data.Count == 0,
                    ScriptStringListProperty l => l.Data.Count == 0,
                    ScriptBoolListProperty l => l.Data.Count == 0,
                    ScriptObjectListProperty l => l.Objects.Count == 0,
                    _ => false,
                });
        foreach (var info in mod.EnumerateMajorRecords<DialogResponses>())
            foreach (var sc in info.VirtualMachineAdapter?.Scripts ?? [])
                n += sc.Properties.RemoveAll(p => p is ScriptIntListProperty { Data.Count: 0 } or ScriptFloatListProperty { Data.Count: 0 } or ScriptObjectListProperty { Objects.Count: 0 } or ScriptStringListProperty { Data.Count: 0 });
        return n;
    }
}
