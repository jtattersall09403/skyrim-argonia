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
    /// Each form's core windows: (the person's placed actor, the quest's editor id, the core stages).
    public static List<(FormKey who, string quest, SortedSet<int> stages)> Windows(IEnumerable<(string path, JsonElement form)> forms)
    {
        var o = new List<(FormKey, string, SortedSet<int>)>();
        foreach (var (_, f) in forms)
        {
            if (!f.TryGetProperty("lines", out var lines)) continue;
            var edid = f.GetProperty("quest").GetProperty("editor_id").GetString()!;
            var order = f.GetProperty("stages").EnumerateArray().Select(s => s.GetProperty("number").GetInt32()).OrderBy(n => n).ToList();
            var refs = f.GetProperty("refs").EnumerateArray().ToDictionary(r => r.GetProperty("id").GetString()!);
            var by = new Dictionary<string, SortedSet<int>>();
            foreach (var l in lines.EnumerateArray())
            {
                if (!l.TryGetProperty("core", out var c) || c.ValueKind != JsonValueKind.True) continue;
                var sp = l.GetProperty("speaker").GetString()!;
                int a = l.GetProperty("first_stage").GetInt32(), b = l.GetProperty("last_stage").GetInt32();
                if (!by.TryGetValue(sp, out var set)) by[sp] = set = [];
                foreach (var n in order.Where(n => n >= a && n <= b)) set.Add(n);
            }
            foreach (var (sp, set) in by.OrderBy(x => x.Key, StringComparer.Ordinal))
            {
                if (!refs.TryGetValue(sp, out var r) || !r.GetProperty("placement").TryGetProperty("existing", out var ex))
                { Console.WriteLine($"core holds: {edid} {sp} is placed by the quest itself, so no other talk of theirs is held"); continue; }
                o.Add((FormKey.Factory(ex.GetString()!), edid, set));
            }
        }
        return o;
    }

    /// Adds the holds to `mod`'s player-chosen INFOs (topics in a Top-level branch) spoken by a held person, other than
    /// the holding quest's own; a quest not found in `mod` or the load order holds nothing (it is not built). Returns
    /// the number of INFOs held.
    public static int Apply(SkyrimMod mod, IReadOnlyList<ISkyrimModGetter> mods, IEnumerable<(string path, JsonElement form)> forms)
    {
        var w = Windows(forms);
        if (w.Count == 0) return 0;
        var topLevel = mod.DialogBranches.Where(b => (b.Flags & DialogBranch.Flag.TopLevel) != 0).Select(b => b.FormKey).ToHashSet();
        FormKey? QuestKey(string edid) => mod.Quests.FirstOrDefault(q => q.EditorID == edid)?.FormKey
            ?? mods.SelectMany(m => m.Quests).LastOrDefault(q => q.EditorID == edid)?.FormKey;
        var held = 0;
        foreach (var (who, edid, stages) in w)
        {
            if (QuestKey(edid) is not { } qk) { Console.WriteLine($"core holds: {edid} is not built, so it holds nothing"); continue; }
            foreach (var t in mod.DialogTopics.Where(t => topLevel.Contains(t.Branch.FormKey) && t.Quest.FormKey != qk))
                foreach (var info in t.Responses.Where(i => i.Conditions.Any(c => c.Data is IGetIsReferenceConditionDataGetter g && g.Target.Link.FormKey == who && c.CompareOperator == CompareOperator.EqualTo)))
                {
                    foreach (var n in stages)
                    {
                        var d = new GetStageConditionData(); d.Quest.Link.SetTo(qk);
                        info.Conditions.Add(new ConditionFloat { Data = d, CompareOperator = CompareOperator.NotEqualTo, ComparisonValue = n });
                    }
                    held++;
                }
        }
        Console.WriteLine($"core holds: {w.Count} core window(s), {held} other INFO(s) held while one is open");
        return held;
    }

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
        Topic(q, 0x910, DialogBranch.Flag.TopLevel, own);
        Topic(other, 0x920, DialogBranch.Flag.TopLevel, place, bos);
        Topic(other, 0x930, DialogBranch.Flag.Blocking, forced);
        var form = JsonDocument.Parse("""
            {"quest":{"editor_id":"ARG_CORE"},"stages":[{"number":10},{"number":20},{"number":30}],
             "refs":[{"id":"npc.a","placement":{"existing":"010001:ArgoniaNWPlaces.esp"}}],
             "lines":[{"speaker":"npc.a","first_stage":10,"last_stage":20,"core":true},
                      {"speaker":"npc.a","first_stage":30,"last_stage":30}]}
            """).RootElement;
        var n = Apply(mod, [], [("fixture", form)]);
        static int[] Holds(DialogResponses i) => [.. i.Conditions.Where(c => c.Data is GetStageConditionData && c.CompareOperator == CompareOperator.NotEqualTo).Select(c => (int)((ConditionFloat)c).ComparisonValue)];
        Check(n == 1, $"one other INFO held (got {n})");
        Check(Holds(place).SequenceEqual([10, 20]), "the person's place talk is held at the core stages 10 and 20, and not at 30");
        Check(Holds(own).Length == 0, "the quest's own line is never held by its own window");
        Check(Holds(bos).Length == 0, "another person's talk is not held");
        Check(Holds(forced).Length == 0, "a line that is not player-chosen (a Blocking branch) is not held");
        foreach (var f in fails) Console.WriteLine("FAIL " + f);
        Console.WriteLine(fails.Count == 0 ? "core holds selftest: PASS" : $"core holds selftest: {fails.Count} FAIL");
        return fails.Count == 0 ? 0 : 1;
    }
}
