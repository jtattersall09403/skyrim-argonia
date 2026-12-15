using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

// Core exchange first (docs/design/blocks.md): while a person's core exchange of a quest is open (a stage at which
// the quest offers that person a line marked `core`), the person offers no other player-chosen topic: not another
// quest's, not the place's talk, not a rumour. Skyrim does it with a Blocking branch whose start topic pre-empts the
// person's other dialogue while its stage window holds (docs/research/skyrim/core-exchange-first.md); our quests
// already keep their own general topics off the core stages by their stage windows, so this pass adds, to every
// other player-chosen INFO of that person in the plugin being built, GetStage(quest) != n for each core stage n. The
// general topics come back the moment the stage moves on.
public static class CoreHolds
{
    const string GreetTag = "#greetings";   // a window that holds greetings (Hello) only
    const string AliasTag = "|alias:";      // a window whose person the quest places: resolved by its alias
    /// The window's quest editor id, whether it holds greetings only, and its person (an alias's forced reference for
    /// one the quest places; FormKey.Null when the quest is not built).
    static (string edid, bool greet, FormKey who) Resolve(FormKey who, string tagged, Func<string, IQuestGetter?> quest)
    {
        var greet = tagged.EndsWith(GreetTag); var t = greet ? tagged[..^GreetTag.Length] : tagged;
        var i = t.IndexOf(AliasTag, StringComparison.Ordinal);
        if (i < 0) return (t, greet, who);
        var edid = t[..i]; var sp = t[(i + AliasTag.Length)..];
        var a = quest(edid)?.Aliases.FirstOrDefault(x => x.Name == sp);
        return (edid, greet, a?.ForcedReference.FormKey ?? FormKey.Null);
    }
    static bool Hello(IDialogTopicGetter t) => t.Subtype == DialogTopic.SubtypeEnum.Hello;
    /// Each form's core windows: (the person's placed actor, the quest's editor id, the core stages: those of the
    /// person's core lines, less any stage a line skips by its own GetStage != n).
    public static List<(FormKey who, string quest, SortedSet<int> stages)> Windows(IEnumerable<(string path, JsonElement form)> forms)
    {
        var o = new List<(FormKey, string, SortedSet<int>)>();
        foreach (var (_, f) in forms)
        {
            if (!f.TryGetProperty("lines", out var lines)) continue;
            var edid = f.GetProperty("quest").GetProperty("editor_id").GetString()!;
            var qid = f.GetProperty("quest").TryGetProperty("id", out var qi) ? qi.GetString() : null;
            var order = f.GetProperty("stages").EnumerateArray().Select(s => s.GetProperty("number").GetInt32()).OrderBy(n => n).ToList();
            var refs = f.GetProperty("refs").EnumerateArray().ToDictionary(r => r.GetProperty("id").GetString()!);
            var by = new Dictionary<string, SortedSet<int>>();
            foreach (var l in lines.EnumerateArray())
            {
                if (!l.TryGetProperty("core", out var c) || c.ValueKind != JsonValueKind.True) continue;
                var sp = l.GetProperty("speaker").GetString()!;
                int a = l.GetProperty("first_stage").GetInt32(), b = l.GetProperty("last_stage").GetInt32();
                var skips = l.TryGetProperty("conditions", out var cs) ? cs.EnumerateArray()
                    .Where(x => x.TryGetProperty("is", out var k) && k.GetString() == "stage_is" && x.TryGetProperty("not", out var nt) && nt.ValueKind == JsonValueKind.True
                                && (!x.TryGetProperty("quest", out var xq) || xq.GetString() == qid))
                    .Select(x => x.GetProperty("stage").GetInt32()).ToHashSet() : [];
                if (!by.TryGetValue(sp, out var set)) by[sp] = set = [];
                foreach (var n in order.Where(n => n >= a && n <= b && !skips.Contains(n))) set.Add(n);
            }
            foreach (var (sp, set) in by.OrderBy(x => x.Key, StringComparer.Ordinal))
            {
                if (!refs.TryGetValue(sp, out var r)) continue;
                // one the quest places is found by the quest alias named for them (its forced reference), once built
                if (!r.GetProperty("placement").TryGetProperty("existing", out var ex)) { o.Add((FormKey.Null, edid + AliasTag + sp, set)); continue; }
                o.Add((FormKey.Factory(ex.GetString()!), edid, set));
            }
            // greetings: every person of the place the quest casts says no place greeting while any of its core
            // exchanges is open (a captive in the hold is not welcomed to the town)
            var all = new SortedSet<int>(by.Values.SelectMany(x => x));
            if (all.Count > 0)
                foreach (var r in refs.Values.Where(r => r.TryGetProperty("kind", out var rk) && rk.GetString() == "person" && r.GetProperty("placement").TryGetProperty("existing", out _)))
                    o.Add((FormKey.Factory(r.GetProperty("placement").GetProperty("existing").GetString()!), edid + GreetTag, all));
        }
        return o;
    }

    /// The factions of a placed person's base, from the load order (a pool's answer is gated on them).
    static HashSet<FormKey> FactionsOf(FormKey who, IEnumerable<ISkyrimModGetter> mods)
    {
        var refr = mods.Where(m => m.ModKey == who.ModKey).SelectMany(m => m.EnumerateMajorRecords<IPlacedNpcGetter>()).FirstOrDefault(r => r.FormKey == who);
        if (refr == null) return [];
        var npc = mods.SelectMany(m => m.Npcs).LastOrDefault(n => n.FormKey == refr.Base.FormKey);
        return npc?.Factions.Select(f => f.Faction.FormKey).ToHashSet() ?? [];
    }

    /// How a response is said by the person: 1 their own (GetIsReference), 2 a pool's they belong to (GetInFaction on
    /// the speaker), 0 not theirs.
    static int Says(IReadOnlyList<IConditionGetter> conds, FormKey who, HashSet<FormKey> factions)
    {
        // GetIsReference(x) == 1 says whose a response is; == 0 is a hold pair's (another person's hold), never an owner
        static bool Is1(IConditionGetter c) => c.CompareOperator == CompareOperator.EqualTo && c is IConditionFloatGetter f && f.ComparisonValue == 1;
        if (conds.Any(c => Is1(c) && c.Data is IGetIsReferenceConditionDataGetter g && g.Target.Link.FormKey == who)) return 1;
        if (conds.Any(c => c.Data is IGetIsReferenceConditionDataGetter && Is1(c))) return 0;
        return conds.Any(c => c.CompareOperator == CompareOperator.EqualTo && c.Data is IGetInFactionConditionDataGetter f
            && f.RunOnType == Mutagen.Bethesda.Skyrim.Condition.RunOnType.Subject && factions.Contains(f.Faction.Link.FormKey)) ? 2 : 0;
    }

    /// Whether a response can be said at the quest's stage n by its own stage conditions on that quest (AND only: a
    /// response with OR groups on the quest's stage is read as possible).
    static bool OpenAt(IReadOnlyList<IConditionGetter> conds, FormKey q, int n, FormKey who)
    {
        for (var i = 0; i < conds.Count; i++)
        {
            var c = conds[i];
            // a hold pair (GetIsReference(who) == 0 OR GetStage != n) shuts n for the person
            if ((c.Flags & Condition.Flag.OR) != 0)
            {
                if (c.Data is IGetIsReferenceConditionDataGetter g && g.Target.Link.FormKey == who && c.CompareOperator == CompareOperator.EqualTo
                    && c is IConditionFloatGetter c0 && c0.ComparisonValue == 0 && i + 1 < conds.Count && conds[i + 1].Data is IGetStageConditionDataGetter s2
                    && s2.Quest.Link.FormKey == q && conds[i + 1].CompareOperator == CompareOperator.NotEqualTo && conds[i + 1] is IConditionFloatGetter c1 && (int)c1.ComparisonValue == n)
                    return false;
                i++; continue;
            }
            if (c.Data is not IGetStageConditionDataGetter s || s.Quest.Link.FormKey != q) continue;
            if (c is not IConditionFloatGetter cf) continue; var v = cf.ComparisonValue;
            var ok = c.CompareOperator switch
            {
                CompareOperator.EqualTo => n == v, CompareOperator.NotEqualTo => n != v, CompareOperator.LessThan => n < v,
                CompareOperator.LessThanOrEqualTo => n <= v, CompareOperator.GreaterThan => n > v, _ => n >= v,
            };
            if (!ok) return false;
        }
        return true;
    }

    static void Hold(DialogResponses info, int says, FormKey who, FormKey q, int n)
    {
        // the pair goes in front of the line's own conditions: a line's own last condition may carry OR (Skyrim's
        // spell trader lines end "JobSpellFaction OR JobCourtWizardFaction OR"), and anything added after it would
        // join that OR block and pass the line for everyone; in front, the pair closes on its own AND
        var d = new GetStageConditionData(); d.Quest.Link.SetTo(q);
        info.Conditions.Insert(0, new ConditionFloat { Data = d, CompareOperator = CompareOperator.NotEqualTo, ComparisonValue = n });
        if (says == 2)
        {
            // a pool's answer: shut for this person only (GetIsReference(who) == 0 OR GetStage(q) != n)
            var r = new GetIsReferenceConditionData(); r.Target.Link.SetTo(who);
            info.Conditions.Insert(0, new ConditionFloat { Data = r, CompareOperator = CompareOperator.EqualTo, ComparisonValue = 0, Flags = Condition.Flag.OR });
        }
    }

    /// Adds the holds to every player-chosen response (a topic in a Top-level branch) a held person can say at a core
    /// stage, other than the holding quest's own: `mod`'s own, and, overridden into `mod`, those of the earlier plugins
    /// named in `over` (the places' talk, ArgoniaScenes.esp, which the quests plugin loads after). A quest not built
    /// holds nothing. Returns the number of responses held.
    public static int Apply(SkyrimMod mod, IReadOnlyList<ISkyrimModGetter> mods, IEnumerable<(string path, JsonElement form)> forms, IReadOnlyCollection<string>? over = null)
    {
        var w = Windows(forms);
        if (w.Count == 0) return 0;
        Survey.Lap("core holds: windows");
        FormKey? QuestKey(string edid) => mod.Quests.FirstOrDefault(q => q.EditorID == edid)?.FormKey
            ?? mods.SelectMany(m => m.Quests).LastOrDefault(q => q.EditorID == edid)?.FormKey;
        var top = mods.Append(mod).SelectMany(m => m.DialogBranches).Where(b => (b.Flags & DialogBranch.Flag.TopLevel) != 0).Select(b => b.FormKey).ToHashSet();
        // every earlier plugin's player-chosen topics (the places' talk, travel, the game's services and training, as
        // Bethesda's DA06 gates a trainer's training on its stage) and our own plugins' greetings, at their winning copies
        var winT = new Dictionary<FormKey, IDialogTopicGetter>(); var winI = new Dictionary<FormKey, IDialogResponsesGetter>();
        if (over != null)
            foreach (var m in mods)
                foreach (var t in m.DialogTopics)
                {
                    if (!(top.Contains(t.Branch.FormKey) || Hello(t) && m.ModKey.FileName.String.StartsWith("Argonia"))) continue;
                    winT[t.FormKey] = t;
                    foreach (var i in t.Responses) winI[i.FormKey] = i;
                }
        var infosOf = new Dictionary<FormKey, List<IDialogResponsesGetter>>();
        foreach (var m in mods) foreach (var t in m.DialogTopics.Where(t => winT.ContainsKey(t.FormKey)))
            foreach (var i in t.Responses) { winI[i.FormKey] = i; if (!infosOf.TryGetValue(t.FormKey, out var l)) infosOf[t.FormKey] = l = []; if (l.All(x => x.FormKey != i.FormKey)) l.Add(i); }
        Survey.Lap("core holds: winning topics");
        var foreign = winT.Values.Where(t => !Hello(t)).ToList();
        var foreignHello = winT.Values.Where(Hello).ToList();
        var held = 0;
        var hellos = mods.Append(mod).SelectMany(m => m.DialogTopics).Where(Hello).Select(t => t.FormKey).ToHashSet();
        foreach (var (who0, tagged, stages) in w)
        {
            var who = who0;
            var (edid, greet, who2) = Resolve(who, tagged, e => mod.Quests.FirstOrDefault(q => q.EditorID == e));
            if (who2.IsNull) { Console.WriteLine($"core holds: {tagged}: no placed person built, so nothing held"); continue; }
            who = who2;
            if (QuestKey(edid) is not { } qk) { Console.WriteLine($"core holds: {edid} is not built, so it holds nothing"); continue; }
            var factions = FactionsOf(who, mods.Append(mod));
            if (Environment.GetEnvironmentVariable("CORE_TRACE") == "1") Console.WriteLine($"core holds: {tagged} {who} factions {string.Join(" ", factions)}");
            void Each(DialogTopic t)
            {
                foreach (var info in t.Responses)
                {
                    var conds = info.Conditions.Cast<IConditionGetter>().ToList();
                    var says = Says(conds, who, factions);
                    if (says == 0) continue;
                    var open = stages.Where(n => OpenAt(conds, qk, n, who)).ToList();
                    foreach (var n in open) Hold(info, says, who, qk, n);
                    if (open.Count > 0) held++;
                }
            }
            bool Mine(IDialogTopicGetter t) => greet ? hellos.Contains(t.FormKey) : top.Contains(t.Branch.FormKey);
            foreach (var t in mod.DialogTopics.Where(t => Mine(t) && t.Quest.FormKey != qk)) Each(t);
            foreach (var g in (greet ? foreignHello : foreign).Where(t => t.Quest.FormKey != qk))
            {
                var gi = infosOf.GetValueOrDefault(g.FormKey, []).Select(i => winI.TryGetValue(i.FormKey, out var w2) ? w2 : i).ToList();
                if (!gi.Any(i => { var cs = i.Conditions.Cast<IConditionGetter>().ToList(); return Says(cs, who, factions) > 0 && stages.Any(n => OpenAt(cs, qk, n, who)); })) continue;
                // the override carries the winning copies of the responses it holds (an override's INFOs are its own)
                var o = mod.DialogTopics.FirstOrDefault(x => x.FormKey == g.FormKey) ?? AddTopic(mod, g);
                foreach (var i in gi.Where(i => o.Responses.All(x => x.FormKey != i.FormKey)))
                {
                    var cs = i.Conditions.Cast<IConditionGetter>().ToList();
                    if (Says(cs, who, factions) > 0 && stages.Any(n => OpenAt(cs, qk, n, who))) o.Responses.Add(i.DeepCopy());
                }
                Each(o);
            }
        }
        Survey.Lap("core holds: held");
        Console.WriteLine($"core holds: {w.Count} core window(s), {held} other response(s) held while one is open");
        return held;
    }

    /// The built check (plugin.sh quests, which the places deploy runs before it seals): every player-chosen response a held person can say in the built
    /// plugins (their own, by GetIsReference, or a pool's, by GetInFaction of a faction their base is in) outside the
    /// holding quest carries, for each core stage n, a condition that is false when the quest's stage is n. Prints each
    /// miss and returns their count.
    public static int CheckBuilt(string questsEsp, IReadOnlyList<string> talkEsps, string placesEsp, string formsDir, bool verbose = false)
    {
        var forms = QuestForm.Load([formsDir]);
        var quests = SkyrimMod.CreateFromBinaryOverlay(questsEsp, SkyrimRelease.SkyrimSE);
        var places = SkyrimMod.CreateFromBinaryOverlay(placesEsp, SkyrimRelease.SkyrimSE);
        var talks = talkEsps.Select(t => SkyrimMod.CreateFromBinaryOverlay(t, SkyrimRelease.SkyrimSE)).ToList();
        var all = talks.Prepend(places).ToList();
        var top = all.SelectMany(m => m.DialogBranches).Where(b => (b.Flags & DialogBranch.Flag.TopLevel) != 0).Select(b => b.FormKey).ToHashSet();
        // the winning copy of each response: the last plugin's, as the game reads it
        var win = new Dictionary<FormKey, (IDialogTopicGetter t, IDialogResponsesGetter i, string esp)>();
        foreach (var m in talks)
            foreach (var t in m.DialogTopics.Where(t => top.Contains(t.Branch.FormKey) || Hello(t) && m.ModKey.FileName.String.StartsWith("Argonia")))
                foreach (var i in t.Responses) win[i.FormKey] = (t, i, Path.GetFileName(m.ModKey.FileName));
        var misses = 0;
        foreach (var (who0, tagged, stages) in Windows(forms))
        {
            var (edid, greet, who) = Resolve(who0, tagged, e => quests.Quests.FirstOrDefault(q => q.EditorID == e));
            if (who.IsNull) { Console.WriteLine($"core holds check: FAIL {tagged}: the person the quest places is not built"); misses++; continue; }
            var q = quests.Quests.FirstOrDefault(x => x.EditorID == edid);
            if (q == null) { Console.WriteLine($"core holds check: {edid} is not in {questsEsp}"); misses++; continue; }
            var factions = FactionsOf(who, all);
            foreach (var (t, info, esp) in win.Values.Where(x => x.t.Quest.FormKey != q.FormKey && Hello(x.t) == greet))
            {
                var conds = info.Conditions.ToList();
                if (Says(conds, who, factions) == 0) continue;
                var open = stages.Where(n => OpenAt(conds, q.FormKey, n, who)).ToList();
                if (open.Count == 0) { if (verbose) Console.WriteLine($"core holds check: ok {t.EditorID} {info.FormKey}"); continue; }
                misses++;
                Console.WriteLine($"core holds check: FAIL {esp} {t.EditorID} ({NameOf(t)}) {info.FormKey}: said by {who} at {edid} stage(s) {string.Join(",", open)}, its core exchange");
            }
        }
        if (verbose) foreach (var m in talks) foreach (var t in m.DialogTopics.Where(t => t.FormKey.ModKey != m.ModKey)) Console.WriteLine($"core holds check: {m.ModKey} overrides {t.EditorID} with {t.Responses.Count} response(s): {string.Join(" ", t.Responses.Select(i => i.FormKey.ID.ToString("X6") + "/" + i.Conditions.Count))}");
        Console.WriteLine($"core holds check: {misses} response(s) not held");
        return misses;
    }

    static DialogTopic AddTopic(SkyrimMod mod, IDialogTopicGetter g)
    {
        var o = g.DeepCopy(); o.Responses.Clear(); mod.DialogTopics.Add(o); return o;
    }

    static string NameOf(IDialogTopicGetter t) { try { return t.Name?.String ?? ""; } catch (Exception) { return "?"; } }

    public static int SelfTest()
    {
        var fails = new List<string>();
        void Check(bool ok, string what) { if (!ok) fails.Add(what); }
        var mod = new SkyrimMod(ModKey.FromFileName("Argonia.esp"), SkyrimRelease.SkyrimSE);
        var q = new Quest(FormKey.Factory("000800:Argonia.esp"), SkyrimRelease.SkyrimSE) { EditorID = "ARG_CORE" };
        var other = new Quest(FormKey.Factory("000801:Argonia.esp"), SkyrimRelease.SkyrimSE) { EditorID = "ARG_Talk" };
        mod.Quests.Add(q); mod.Quests.Add(other);
        var who = FormKey.Factory("010001:ArgoniaNWPlaces.esp"); var bo = FormKey.Factory("010002:ArgoniaNWPlaces.esp");
        DialogResponses Info(FormKey speaker, uint id)
        {
            var i = new DialogResponses(new FormKey(mod.ModKey, id), SkyrimRelease.SkyrimSE);
            var d = new GetIsReferenceConditionData(); d.Target.Link.SetTo(speaker);
            i.Conditions.Add(new ConditionFloat { Data = d, CompareOperator = CompareOperator.EqualTo, ComparisonValue = 1 });
            return i;
        }
        DialogTopic Topic(Quest owner, uint id, DialogBranch.Flag flag, params DialogResponses[] infos)
        {
            var br = new DialogBranch(new FormKey(mod.ModKey, id + 1), SkyrimRelease.SkyrimSE) { Flags = flag };
            var t = new DialogTopic(new FormKey(mod.ModKey, id), SkyrimRelease.SkyrimSE);
            t.Quest.SetTo(owner.FormKey); t.Branch.SetTo(br.FormKey); br.StartingTopic.SetTo(t.FormKey);
            t.Responses.AddRange(infos); mod.DialogBranches.Add(br); mod.DialogTopics.Add(t);
            return t;
        }
        var own = Info(who, 0x900); var place = Info(who, 0x901); var bos = Info(bo, 0x902); var forced = Info(who, 0x903);
        var held = FormKey.Factory("010003:ArgoniaQuests.esp"); var placeHeld = Info(held, 0x904);
        Topic(q, 0x910, DialogBranch.Flag.TopLevel, own);
        Topic(other, 0x920, DialogBranch.Flag.TopLevel, place, bos, placeHeld);
        Topic(other, 0x930, DialogBranch.Flag.Blocking, forced);
        var form = JsonDocument.Parse("""
            {"quest":{"editor_id":"ARG_CORE"},"stages":[{"number":10},{"number":20},{"number":30}],
             "refs":[{"id":"npc.a","placement":{"existing":"010001:ArgoniaNWPlaces.esp"}}],
             "lines":[{"speaker":"npc.a","first_stage":10,"last_stage":20,"core":true},
                      {"speaker":"npc.a","first_stage":30,"last_stage":30}]}
            """).RootElement;
        // a person the quest places (no existing ref) is found by the quest's alias named for them
        var q2 = new Quest(FormKey.Factory("000802:Argonia.esp"), SkyrimRelease.SkyrimSE) { EditorID = "ARG_CORE2" };
        var alias = new QuestAlias { Name = "npc.b" }; alias.ForcedReference.SetTo(held); q2.Aliases.Add(alias);
        mod.Quests.Add(q2);
        var placedForm = JsonDocument.Parse("""
            {"quest":{"editor_id":"ARG_CORE2"},"stages":[{"number":40},{"number":50}],
             "refs":[{"id":"npc.b","placement":{"base":{"kind":"template_person","id":"000007:Skyrim.esm"}}}],
             "lines":[{"speaker":"npc.b","first_stage":40,"last_stage":40,"core":true}]}
            """).RootElement;
        // a line whose own last condition carries OR (as Skyrim's spell trader lines end): the holds must not join it
        var tail = new GetIsReferenceConditionData(); tail.Target.Link.SetTo(bo);
        place.Conditions.Add(new ConditionFloat { Data = tail, CompareOperator = CompareOperator.EqualTo, ComparisonValue = 1, Flags = Condition.Flag.OR });
        var n = Apply(mod, [], [("fixture", form), ("placed", placedForm)]);
        static int[] Holds(DialogResponses i) => [.. i.Conditions.Where(c => c.Data is GetStageConditionData && c.CompareOperator == CompareOperator.NotEqualTo).Select(c => (int)((ConditionFloat)c).ComparisonValue)];
        Check(n == 2, $"two other INFOs held (got {n})");
        Check(Holds(place).Order().SequenceEqual([10, 20]), "the person's place talk is held at the core stages 10 and 20, and not at 30");
        Check(place.Conditions[^1].Flags.HasFlag(Condition.Flag.OR)
              && place.Conditions.Take(place.Conditions.Count - 2).All(c => c.Data is GetStageConditionData),
              "the holds stand in front of the line's own conditions, so a trailing OR of its own joins nothing of ours");
        Check(place.Conditions[^1].Data is GetIsReferenceConditionData && place.Conditions[^2].Data is GetIsReferenceConditionData,
              "the line's own two conditions stay last and together");
        Check(Holds(placeHeld).Order().SequenceEqual([40]), "a person the quest places, found by its alias, has their place talk held at its core stage 40");
        Check(Holds(own).Length == 0, "the quest's own line is never held by its own window");
        Check(Holds(bos).Length == 0, "another person's talk is not held");
        Check(Holds(forced).Length == 0, "a line that is not player-chosen (a Blocking branch) is not held");
        foreach (var f in fails) Console.WriteLine("FAIL " + f);
        Console.WriteLine(fails.Count == 0 ? "core holds selftest: PASS" : $"core holds selftest: {fails.Count} FAIL");
        return fails.Count == 0 ? 0 : 1;
    }
}
