using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

// BM&V's own openings (the captain's welcome, Valenwood's two start quests) are Start Game Enabled in the mods we depend on;
// our override of each turns the flag off, so none starts with a new game. A new game starts in the new world through MQ101
// (papyrus/ARG_QF_MQ101.psc); the BM&V opening's hold, doors and start marker are retired.
static class Opening
{
    public static readonly FormKey Welcome = FormKey.Factory("03B21E:Black Marsh.esm");
    public static readonly string[] Valenwood = ["0BCC51:Valenwood.esp", "0F0F3E:Valenwood.esp"];

    public static void Add(SkyrimMod mod, List<ISkyrimModGetter> mods)
    {
        var quests = Survey.Winners<IQuestGetter>(mods);
        foreach (var k in Valenwood.Select(v => FormKey.Factory(v)).Append(Welcome))
        {
            var q = quests[k].rec.DeepCopy();
            q.Flags &= ~Quest.Flag.StartGameEnabled;
            mod.Quests.Add(q);
        }
    }
}
