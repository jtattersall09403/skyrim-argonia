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
        mod.ModHeader.Author = "Elder Souls: Argonia";
        mod.ModHeader.Description = "Quest forms seeded over the new world by tools/ArgoniaPlugin seed-forms.";
        var ids = FormIds.Load(idsPath);
        var built = QuestForm.Build(mod, mods, forms, ids);
        // the places' talk (Talk.cs), when TALK_DIR names its store: its speakers are ArgoniaNWPlaces.esp's people
        var talkDir = Environment.GetEnvironmentVariable("TALK_DIR"); var talkPlaces = Environment.GetEnvironmentVariable("TALK_PLACES") ?? Path.Combine("newworld", "places");
        // and the quests' rumours (RUMOUR_FORMS: the compiled quest forms; QUEST_WINDOWS: their start windows, which the
        // Argonia.esp seed writes): their tellers are the places' people too
        var rumourDir = Environment.GetEnvironmentVariable("RUMOUR_FORMS"); var windows = Environment.GetEnvironmentVariable("QUEST_WINDOWS");
        var rumourForms = rumourDir != null && windows != null && File.Exists(windows) ? QuestForm.Load([rumourDir]) : null;
        if (talkDir != null)
        {
            Talk.AddPlaceQuest(mod); Talk.Place(mod, talkDir, talkPlaces, ids, Talk.PlaceQuest);
            if (rumourForms != null) Talk.Rumours(mod, rumourForms, talkPlaces, ids, Talk.LoadWindows(windows!), Talk.PlaceQuest);
        }
        Survey.Lap("build");
        Console.WriteLine($"questform: {built.Count} quests built from forms ({string.Join(", ", built)})");
        ids.Save();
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
        var order = mods.Select(m => m.ModKey).Append(key).ToList();
        mod.BeginWrite.ToPath(outPath).WithLoadOrder(order).WithNoDataFolder().WithExtraIncludedMasters([.. Overrides.Masters]).Write();
        Console.WriteLine($"wrote {outPath}: {mod.EnumerateMajorRecords().Count()} records");
        if (talkDir != null)
        {
            var d = Talk.ReadBack(outPath, talkDir, talkPlaces);
            foreach (var x in d.Take(20)) Console.WriteLine($"talk read-back: {x}");
            if (rumourForms != null) d.AddRange(Talk.RumoursBack(outPath, rumourForms, talkPlaces, Talk.LoadWindows(windows!)));
            Console.WriteLine($"talk read-back: {d.Count} difference(s)");
            if (d.Count > 0) return 1;
        }
        return 0;
    }
}
