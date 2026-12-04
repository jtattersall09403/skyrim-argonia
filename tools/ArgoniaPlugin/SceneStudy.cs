// `scenestudy <Data dir> <filter> <plugins...>`: how Skyrim gates and ends its town scenes (blocks.md "A town scene"). Prints every scene whose
// editor id or quest's contains the filter: its flags and conditions, each actor's flags, each phase's start and
// completion conditions, each action's kind, phases, timer and flags, and its quest's flags, priority, conditions and
// aliases with their fill conditions; then counts over every scene of the load order. `dump:<quest editor id>` prints that
// quest's aliases and every Story Manager node above it whole. Read only.
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Skyrim;

static class SceneStudy
{
    public static int Run(string[] a)
    {
        var mods = a[2..].Select(p => SkyrimMod.CreateFromBinaryOverlay(Path.Combine(a[0], p), SkyrimRelease.SkyrimSE, Survey.NoStrings)).ToList();
        var cache = mods.Cast<ISkyrimModGetter>().ToImmutableLinkCache<ISkyrimMod, ISkyrimModGetter>();
        string Id(FormKey k) => k.IsNull ? "-" : cache.TryResolveIdentifier(k, out var e) && e is not null ? e : k.ToString();
        string C(IEnumerable<IConditionGetter>? cs) => cs is null ? "" : string.Join(" ; ", cs.Select(c =>
            $"{c.Data.GetType().Name.Replace("ConditionData", "")}[{c.Data.RunOnType}{(c.Data.RunOnType == Condition.RunOnType.QuestAlias ? ":" + c.Data.RunOnTypeIndex : "")}] {c.CompareOperator} {(c as IConditionFloatGetter)?.ComparisonValue}{((c.Flags & Condition.Flag.OR) != 0 ? " OR" : "")}"));
        var f = a[1];
        if (f.StartsWith("dump:")) { SceneStudyDump.Dump(cache, f[5..]); return 0; }
        var scenes = cache.PriorityOrder.WinningOverrides<ISceneGetter>().ToList();
        foreach (var s in scenes)
        {
            var q = Id(s.Quest.FormKey);
            if (!(s.EditorID ?? "").Contains(f, StringComparison.OrdinalIgnoreCase) && !q.Contains(f, StringComparison.OrdinalIgnoreCase)) continue;
            Console.WriteLine($"SCEN {s.EditorID} quest={q} flags={s.Flags} cond=[{C(s.Conditions)}]");
            foreach (var ac in s.Actors) Console.WriteLine($"  actor {ac.ID} flags={ac.Flags} behav={ac.BehaviorFlags}");
            for (int i = 0; i < s.Phases.Count; i++)
            {
                var p = s.Phases[i];
                Console.WriteLine($"  phase {i} {p.Name} start=[{C(p.StartConditions)}] done=[{C(p.CompletionConditions)}]");
            }
            foreach (var x in s.Actions)
                Console.WriteLine($"  action {x.Type} actor={x.ActorID} ph={x.StartPhase}-{x.EndPhase} flags={x.Flags} timer={x.TimerSeconds} topic={Id(x.Topic.FormKey)} pkgs={string.Join(",", x.Packages.Select(k => Id(k.FormKey)))} loop={x.LoopingMin}-{x.LoopingMax}");
        }
        foreach (var q in cache.PriorityOrder.WinningOverrides<IQuestGetter>())
        {
            if (!(q.EditorID ?? "").Contains(f, StringComparison.OrdinalIgnoreCase)) continue;
            Console.WriteLine($"QUST {q.EditorID} flags={q.Flags} prio={q.Priority} type={q.Type} event={q.Event} dlgcond=[{C(q.DialogConditions)}] evcond=[{C(q.EventConditions)}] scripts={string.Join(",", q.VirtualMachineAdapter?.Scripts.Select(x => x.Name) ?? [])}");
            foreach (var al in q.Aliases)
                if (al is IQuestAliasGetter r)
                    Console.WriteLine($"  alias {r.ID} {r.Type} {r.Name} flags={r.Flags} forced={Id(r.ForcedReference.FormKey)} unique={Id(r.UniqueActor.FormKey)} loc={r.Location is not null} cond=[{C(r.Conditions)}] pkgs={string.Join(",", r.PackageData.Select(k => Id(k.FormKey)))}");
        }
        Console.WriteLine($"ALL scenes={scenes.Count}");
        foreach (var g in scenes.GroupBy(s => s.Flags).OrderByDescending(g => g.Count())) Console.WriteLine($"  flags {g.Key}: {g.Count()}");
        Console.WriteLine($"  with scene conditions: {scenes.Count(s => s.Conditions.Count > 0)}; phases with completion conds: {scenes.Sum(s => s.Phases.Count(p => p.CompletionConditions.Count > 0))}; dialog actions with timer>0: {scenes.Sum(s => s.Actions.Count(x => x.TimerSeconds > 0))}");
        foreach (var g in scenes.SelectMany(s => s.Actors).GroupBy(x => x.BehaviorFlags).OrderByDescending(g => g.Count()).Take(6)) Console.WriteLine($"  actor behav {g.Key}: {g.Count()}");
        foreach (var g in scenes.SelectMany(s => s.Conditions).GroupBy(c => c.Data.GetType().Name).OrderByDescending(g => g.Count()).Take(15)) Console.WriteLine($"  scene cond {g.Key}: {g.Count()}");
        foreach (var g in scenes.SelectMany(s => s.Phases.SelectMany(p => p.CompletionConditions)).GroupBy(c => c.Data.GetType().Name).OrderByDescending(g => g.Count()).Take(10)) Console.WriteLine($"  phase done cond {g.Key}: {g.Count()}");
        return 0;
    }
}
static class SceneStudyDump
{
    // `scenestudy <Data> dump:<editor id> <plugins>`: a record and every SM quest node naming it, printed whole
    public static void Dump(Mutagen.Bethesda.Plugins.Cache.ILinkCache cache, string edid)
    {
        foreach (var q in cache.PriorityOrder.WinningOverrides<IQuestGetter>().Where(q => q.EditorID == edid))
        {
            Console.WriteLine(q.Aliases.Count > 0 ? string.Join("\n", q.Aliases.Select(a => a.Print())) : "");
            foreach (var n in cache.PriorityOrder.WinningOverrides<IStoryManagerQuestNodeGetter>().Where(n => n.Quests.Any(x => x.Quest.FormKey == q.FormKey)))
                { Console.WriteLine(n.Print()); var p = n.Parent.FormKey; while (!p.IsNull && cache.TryResolve<IAStoryManagerNodeGetter>(p, out var pn)) { Console.WriteLine(pn.Print()); p = pn.Parent.FormKey; } }
        }
    }
}
