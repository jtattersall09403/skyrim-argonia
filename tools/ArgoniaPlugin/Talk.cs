using System.Text.Json;
using System.Text.RegularExpressions;
using Noggog;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

// Talk: the running quest ARG_Talk and its silent voice type, which the new world's places talk through, and the voice
// every person we place gets when its base has none (a base with no voice leaves the person with no dialogue at all).
static class Talk
{
    public static void Add(SkyrimMod mod)
    {
        var q = mod.Quests.AddNew("ARG_Talk");
        q.Name = "Talk";
        q.Flags = Quest.Flag.StartGameEnabled;
        q.Priority = 20;
        q.Type = Quest.TypeEnum.Misc;
        q.Stages.Add(new QuestStage { Index = 0, Flags = QuestStage.Flag.StartUpStage, LogEntries = { new QuestLogEntry { Flags = 0 } } });
        mod.VoiceTypes.AddNew("ARG_TalkSilentVoice");
    }

    // Every person we place has a voice: a base of ours drawn through Use Traits speaks with its template's voice, and a
    // voiceless BM&V template (1DE49D, ArgonianMaleTribeLeader1) leaves the person with no dialogue at all. The template at
    // the end of the Traits chain is overridden with ARG_TalkSilentVoice, as Add does for voiceless talkers.
    public static void Voices(SkyrimMod mod, List<ISkyrimModGetter> mods)
    {
        var npcs = Survey.Winners<INpcGetter>(mods);
        foreach (var n in mod.Npcs) npcs[n.FormKey] = (n, mod.ModKey);
        var silent = mod.VoiceTypes.First(v => v.EditorID == "ARG_TalkSilentVoice");
        var races = Survey.Winners<IRaceGetter>(mods);
        var done = new List<string>();
        foreach (var r in mod.EnumerateMajorRecords<IPlacedNpcGetter>().ToList())
        {
            if (!npcs.TryGetValue(r.Base.FormKey, out var b) || b.rec.FormKey.ModKey != mod.ModKey) continue;
            if (!races.TryGetValue(b.rec.Race.FormKey, out var race) || !race.rec.Flags.HasFlag(Race.Flag.Playable)) continue; // people, not creatures
            var v = b.rec;
            for (var i = 0; i < 8 && v.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.Traits) && npcs.TryGetValue(v.Template.FormKey, out var t); i++) v = t.rec;
            if (!v.Voice.IsNull) continue;
            var own = mod.Npcs.FirstOrDefault(x => x.FormKey == v.FormKey);
            if (own == null) { own = (Npc)v.DeepCopy(); mod.Npcs.Add(own); }
            own.Voice.SetTo(silent.FormKey);
            npcs[own.FormKey] = (own, mod.ModKey);
            done.Add(own.EditorID ?? own.FormKey.ToString());
        }
        Console.WriteLine($"voices: {done.Count} voiceless bases given ARG_TalkSilentVoice ({string.Join(", ", done)})");
    }
}
