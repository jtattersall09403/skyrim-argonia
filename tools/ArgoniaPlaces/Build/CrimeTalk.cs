// CrimeTalk: our guards' arrest dialogue, built as Dragonborn built Solstheim's (measured, `crime <Data>
// DLC2DialogueCrimeGuards Dragonborn.esm`): a quest of its own (DLC2DialogueCrimeGuards) whose dialogue conditions
// are IsGuard and a guard dialogue faction of its own (DLC2RavenRockGuardFaction), with its own branches and topics of
// the same subtypes as Skyrim's DialogueCrimeGuards (the force-greet, the wanted and blocking-hello topics, pay, go to
// jail, resist, never mind, persuade, bribe), each line running the same compiled fragment its vanilla twin runs. Our
// guards are in our guard dialogue faction and never in Skyrim's GuardDialogueFaction, so no stock arrest line (the
// Jarl, the hold, the Thane) reaches them; tools/places/people.py puts them there, tools/places/check.py checks it.
// Two laws (docs/design/law.md): a native place's guards (the Owing) and a foreign one's (the Archwardens' cells), one
// faction each; every line of ours is conditioned on its law's faction. The words: tools/places/arrest_talk.json.
// Fixed ids (below ForeignCopy's range, one set per plugin): never renumbered.
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Binary.Parameters;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Strings;

static class CrimeTalk
{
    public const uint NativeFaction = 0x000E00, ForeignFaction = 0x000E01, QuestId = 0x000E02;
    static FormKey S(uint id) => new(ModKey.FromFileName("Skyrim.esm"), id);
    // vanilla branch -> our id; vanilla topic -> our id (DialogueCrimeGuards' own, measured)
    static readonly (uint Van, uint Ours)[] Branches = { (0x0267ED, 0xE03), (0x02A382, 0xE04), (0x03403E, 0xE05) };
    public const uint ForceGreet = 0xE06, Wanted = 0xE07, Blocking = 0xE08, Pay = 0xE09, GoToJail = 0xE0A, Resist = 0xE0B,
        NeverMind = 0xE0C, Persuade = 0xE0D, Bribe = 0xE0E, Pursuit = 0xE0F, KnockOver = 0xE10;
    static readonly (uint Van, uint Ours)[] Topics = {
        (0x0267DE, ForceGreet), (0x02A37F, Wanted), (0x034035, Blocking), (0x0267DB, Pay), (0x0267DD, GoToJail),
        (0x0267DC, Resist), (0x034034, NeverMind), (0x109BA9, Persuade), (0x0CDE60, Bribe), (0x02C15F, Pursuit), (0x0A2C2D, KnockOver) };
    // each slot of arrest_talk.json: the topic it is said in, the vanilla line whose conditions, flags, links and
    // fragment it carries, and its prompt slot (the player's line) where the player chooses it
    static readonly (string Slot, uint Topic, uint[] Template, string? Prompt)[] Slots = {
        ("forcegreet", ForceGreet, new uint[] { 0x02A37C }, null),
        ("wanted_petty", Wanted, new uint[] { 0x034037 }, null),
        ("wanted", Wanted, new uint[] { 0x020F9A }, null),
        ("blocking_hello", Blocking, new uint[] { 0x0CD9E9, 0x0CD9EA }, null),
        ("pay", Pay, new uint[] { 0x0267E0, 0x03ADAE }, "pay_prompt"),
        ("jail", GoToJail, new uint[] { 0x0267E1 }, "jail_prompt"),
        ("resist", Resist, new uint[] { 0x0267E2 }, "resist_prompt"),
        ("never_mind", NeverMind, new uint[] { 0x03403B }, "never_mind_prompt"),
        ("persuade", Persuade, new uint[] { 0x109BAC }, "persuade_prompt"),
        ("bribe", Bribe, new uint[] { 0x0CEFC3 }, "bribe_prompt"),
        ("pursuit", Pursuit, new uint[] { 0x02C170 }, null),
        ("knock_over", KnockOver, new uint[] { 0x0A2C51 }, null),
    };
    // conditions of a vanilla line that tie it to Skyrim (a hold's crime faction, a Skyrim quest, the Thieves Guild,
    // a werewolf, the player's sex for a he/she word): dropped from our copy; the mechanics (crime gold, alarm, speech,
    // the bribe) stay
    static readonly HashSet<uint> SkyrimTies = new() { 0x0210CD, 0x021556, 0x029DA9, 0x0CDD84 };
    static readonly HashSet<ModKey> Built = new();
    static readonly Dictionary<ModKey, HashSet<string>> LawsBuilt = new();

    static TranslatedString T(string s) => new(Language.English, s);
    static FormKey Ours(SkyrimMod mod, uint id) => new(mod.ModKey, id);

    static bool Keep(IConditionGetter c)
    {
        var d = c.Data;
        if (d is IGetPCIsSexConditionDataGetter) return false;
        if (d is IGetInFactionConditionDataGetter f && f.Faction.Link.FormKey.ModKey.FileName == "Skyrim.esm"
            && f.Faction.Link.FormKey.ID != 0) return false;   // a hold's crime faction, the Thieves Guild
        foreach (var l in d.EnumerateFormLinks())
            if (l.FormKey.ModKey.FileName == "Skyrim.esm" && SkyrimTies.Contains(l.FormKey.ID)) return false;
        return true;
    }

    /// The quest, its two factions, branches and topics, once per plugin (the first place with a sentence builds them).
    static void Frame(Write.Ctx ctx, Mutagen.Bethesda.Plugins.Cache.ILinkCache cache)
    {
        var mod = ctx.Mod;
        if (!Built.Add(mod.ModKey)) return;
        foreach (var (id, edid, name) in new[] { (NativeFaction, "ANP_GuardTalkNativeFaction", "native law's guards"), (ForeignFaction, "ANP_GuardTalkForeignFaction", "foreign law's guards") })
            mod.Factions.Add(new Faction(Ours(mod, id), C.Rel) { EditorID = edid, Name = T(name) });   // as GuardDialogueFaction: no flags, no relations
        var vq = cache.Resolve<IQuestGetter>(S(0x0267EB));   // DialogueCrimeGuards
        var q = (Quest)vq.Duplicate(Ours(mod, QuestId));
        q.EditorID = "ANP_DialogueCrimeGuards"; q.Name = null;
        q.DialogConditions.Clear();
        q.DialogConditions.Add(new ConditionFloat { CompareOperator = CompareOperator.EqualTo, ComparisonValue = 1, Data = new IsGuardConditionData() });
        foreach (var (fid, last) in new[] { (NativeFaction, false), (ForeignFaction, true) })
        {
            var inF = new GetInFactionConditionData(); inF.Faction.Link.SetTo(Ours(mod, fid));
            q.DialogConditions.Add(new ConditionFloat { CompareOperator = CompareOperator.EqualTo, ComparisonValue = 1, Data = inF, Flags = last ? 0 : Condition.Flag.OR });
        }
        mod.Quests.Add(q);
        var bmap = Branches.ToDictionary(b => S(b.Van), b => Ours(mod, b.Ours));
        var tmap = Topics.ToDictionary(t => S(t.Van), t => Ours(mod, t.Ours));
        foreach (var (van, ours) in Branches)
        {
            var b = (DialogBranch)cache.Resolve<IDialogBranchGetter>(S(van)).Duplicate(Ours(mod, ours));
            b.EditorID = "ANP_" + b.EditorID; b.Quest.SetTo(q.FormKey);
            if (tmap.TryGetValue(b.StartingTopic.FormKey, out var st)) b.StartingTopic.SetTo(st);
            mod.DialogBranches.Add(b);
        }
        foreach (var (van, ours) in Topics)
        {
            var t = (DialogTopic)cache.Resolve<IDialogTopicGetter>(S(van)).Duplicate(Ours(mod, ours));
            t.EditorID = "ANP_" + (t.EditorID ?? $"DGCrime{van:X6}"); t.Quest.SetTo(q.FormKey); t.Name = null;
            if (!t.Branch.IsNull) t.Branch.SetTo(bmap.TryGetValue(t.Branch.FormKey, out var bk) ? bk : t.Branch.FormKey);
            t.Responses.Clear();
            mod.DialogTopics.Add(t);
        }
    }

    /// The lines of one law, once per plugin: each slot's variants, each a copy of its vanilla twin (conditions less the
    /// ties to Skyrim, flags, links into our topics, fragment) with our words and the law's faction.
    public static void Law(Write.Ctx ctx, string law, JsonElement words)
    {
        var mod = ctx.Mod;
        var cache = People.Cache;
        Frame(ctx, cache);
        var done = LawsBuilt.TryGetValue(mod.ModKey, out var h) ? h : LawsBuilt[mod.ModKey] = new();
        if (!done.Add(law)) return;
        var faction = Ours(mod, law == "native" ? NativeFaction : ForeignFaction);
        var tmap = Topics.ToDictionary(t => S(t.Van), t => Ours(mod, t.Ours));
        uint next = law == "native" ? 0xE20u : 0xE60u;
        foreach (var (slot, topic, template, prompt) in Slots)
        {
            if (!words.TryGetProperty(slot, out var lines)) continue;   // a slot the law has none of (native jail, resist: the place's own)
            var texts = lines.ValueKind == JsonValueKind.Array ? lines.EnumerateArray().Select(x => x.GetString()!).ToList() : new() { lines.GetString()! };
            var t = mod.DialogTopics.First(x => x.FormKey == Ours(mod, topic));
            for (int i = 0; i < texts.Count; i++)
            {
                var van = cache.Resolve<IDialogResponsesGetter>(S(template[Math.Min(i, template.Length - 1)]));
                var info = (DialogResponses)van.Duplicate(Ours(mod, next++));
                info.EditorID = null;
                info.Conditions.Clear();
                // the law's faction first: Skyrim's lines end on an OR pair (the speech check or the bounty size), and a
                // condition after it would join that OR group, so the line would hold for any guard
                var inF = new GetInFactionConditionData(); inF.Faction.Link.SetTo(faction);
                info.Conditions.Add(new ConditionFloat { CompareOperator = CompareOperator.EqualTo, ComparisonValue = 1, Data = inF });
                info.Conditions.AddRange(van.Conditions.Where(Keep).Select(c => c.DeepCopy()));
                info.LinkTo.Clear();
                info.LinkTo.AddRange(van.LinkTo.Where(l => tmap.ContainsKey(l.FormKey)).Select(l => (IFormLinkGetter<IDialogTopicGetter>)new FormLink<IDialogTopicGetter>(tmap[l.FormKey])));
                info.Responses.Clear();
                info.Responses.Add(new DialogResponse { Text = T(texts[i]), ResponseNumber = 1, Emotion = van.Responses.FirstOrDefault()?.Emotion ?? Emotion.Neutral,
                    EmotionValue = van.Responses.FirstOrDefault()?.EmotionValue ?? 0 });
                info.Prompt = prompt != null && words.TryGetProperty(prompt, out var p) ? T(p.GetString()!) : null;
                info.ResponseData.Clear();   // our words, never a shared vanilla line
                if (texts.Count > 1 && van.Flags is { } fl)
                    info.Flags = new DialogResponseFlags { Flags = (fl.Flags | DialogResponses.Flag.Random) & ~DialogResponses.Flag.RandomEnd
                        | (i == texts.Count - 1 ? DialogResponses.Flag.RandomEnd : 0) };
                t.Responses.Add(info);
            }
        }
    }

    /// Our topic of this vanilla arrest topic (go to jail, resist), for a place's own Owing and resist lines.
    public static FormKey Topic(Write.Ctx ctx, FormKey vanilla) =>
        Topics.Where(t => S(t.Van) == vanilla).Select(t => Ours(ctx.Mod, t.Ours)).DefaultIfEmpty(vanilla).First();

    /// crimetalktest <dir> <arrest_talk.json>: both laws' lines alone in a plugin named as ours, written and dumped
    /// as JSONL (Dialogue.Run), for the test of their shape (tools/tests/test_arrest_talk.py).
    public static int Test(string dir, string words)
    {
        Directory.CreateDirectory(dir);
        var mod = new SkyrimMod(ModKey.FromFileName("ArgoniaNWPlaces.esp"), SkyrimRelease.SkyrimSE);
        var ctx = new Write.Ctx { Mod = mod, Fc = null!, World = null! };
        using var doc = JsonDocument.Parse(File.ReadAllText(words));
        foreach (var law in new[] { "native", "foreign" }) Law(ctx, law, doc.RootElement.GetProperty(law));
        var path = Path.Combine(dir, "ArgoniaNWPlaces.esp");
        mod.WriteToBinary(path, new BinaryWriteParameters { MastersListOrdering = new MastersListOrderingByLoadOrder(Write.Masters.Select(m => ModKey.FromFileName(m))) });
        return Dialogue.Run(dir, new[] { path });
    }
}
