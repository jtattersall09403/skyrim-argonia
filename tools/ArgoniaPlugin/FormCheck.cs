using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

// The rules for quests built by the generic quest builder (QuestForm.cs), part of `questcheck`. A form-built quest is a quest
// of ours whose script adapter names ARG_QuestStages; its stage work is rows in that script's properties (Op, What, Num, and
// Stages with StageFrom/StageTo: the rows of Stages[k] are [StageFrom[k], StageTo[k])). The watch (ARG_MortalWatch) is the
// always-running quest whose aliases carry ARG_AliasEffects. Each rule is a pure function over the small model FQ, unit-tested
// by `questcheck --selftest`; the loader fills the model from the plugin and the load order's winning records.
//   runonce      Run Once is set (not on the watch, nor on a town scene's quest: the Actor Dialogue event starts it again)
//   aliases      every alias is a forced reference or a create-in-container alias (a town scene's quest also has its two
//                aliases filled from the Actor Dialogue event); every forced reference is persistent
//                (record flag 0x400) in its winning record, or the player
//   scripts      the quest's only script is ARG_QuestStages (the watch: none); alias scripts only ARG_AliasEffects (the watch, and a who-must-live death within a window),
//                defaultSetStageOnPlayerAcquire, defaultSetStageAliasScript, defaultSetStageOnCloseBook,
//                defaultSetStageOnDeathRefAlias; every response of the quest's topics carries no script but ARG_LineEffects
//   package      the quest's aliases carry at most one package in all, and it has the ForceGreet template (03C1C4:Skyrim.esm)
//   zones-scenes no placed reference of ours carries defaultSetStageTrigScript but the quest's own arrival boxes (OwnZone),
//                and no scene has the quest as its quest but its own ending scene with speakers (dialogue actions by its aliases
//                only), which in a town scene's quest begins with the quest and stops it, and in a hall's first hearing stops it
//   target-on    for each stage that shows an objective (op 2), each target alias's forced reference is on there: enabled
//                from the start, or left on by every stage of another quest that starts this one (its StartOnStage or
//                StartQuest row), or switched on (op 29) at or below the stage with no later switch off (op 30) at or below
//                it, or the speaker of every line that sets the stage, when nothing else sets it (spoken to, so there);
//                a create-in-container target counts as on (the form's rule objective-target-on, tools/questform/rules.py)
//   spell-gated  a spell the quest teaches (op 37) has no effect gated on a quest's state (GetStage, GetStageDone,
//                GetQuestRunning, GetQuestCompleted, GetVMQuestVariable, GetGlobalValue) in the spell's effect conditions
//                or its magic effect's own: a reused vanilla spell built for its quest does nothing for the player
//   mortal       (whole plugin) no base of a person placed in our plugin (our places' people, whatever mod they were carried from) (through Use Base Data
//                templates) is Essential or Protected in its winning record, and no alias of a quest of ours is either
sealed class FA
{
    public int Id; public string Name = ""; public string? Forced; public bool Create, Event, Persistent = true, On = true;
    public List<string> Scripts = []; public List<string?> Packs = []; // each package's PackageTemplate key (null when it has none)
}
sealed class FQ
{
    public string Edid = "", Key = ""; public bool Watch, RunOnce, Town; public List<string> Scripts = []; public List<FA> Aliases = [];
    public List<(int op, string what, float num)> Rows = []; public Dictionary<int, (int from, int to)> StageRows = [];
    public Dictionary<int, List<int>> Targets = []; // objective index -> target alias ids
    public List<(string topic, List<string> scripts)> Responses = []; public int Scenes; public List<(string id, bool own)> Zones = [];
    public HashSet<string> StartOn = []; // references left on by every stage of another quest that starts this one
    public Dictionary<int, HashSet<string>> SetBy = []; // stage -> what sets it: a line's speaker (its reference), or "" for anything else
    public Dictionary<string, List<string>> SpellGates = []; // a taught spell -> its quest-state condition functions (effect or magic effect)
}
static partial class QuestCheck
{
    public const string ForceGreetKey = "03C1C4:Skyrim.esm";
    public const string SandboxKey = "01C254:Skyrim.esm";   // a person waiting at her post (QuestForm.Waits)
    static readonly HashSet<string> AliasScriptsOk = new(StringComparer.OrdinalIgnoreCase)
        { "defaultSetStageOnPlayerAcquire", "defaultSetStageAliasScript", "defaultSetStageOnCloseBook", "defaultSetStageOnDeathRefAlias" };
    static string FFail(FQ q, string rule, string what) => $"FAIL {q.Edid} {rule}: {what}";

    public static IEnumerable<string> FRunOnce(FQ q) { if (!q.Watch && !q.Town && !q.RunOnce) yield return FFail(q, "runonce", "Run Once is not set"); }

    public static IEnumerable<string> FAliases(FQ q)
    {
        foreach (var a in q.Aliases)
        {
            if (q.Town && a.Event) continue;
            if (a.Forced == null && !a.Create) yield return FFail(q, "aliases", $"alias {a.Name} is neither a forced reference nor a create-in-container alias");
            if (a.Forced != null && !a.Persistent) yield return FFail(q, "aliases", $"alias {a.Name}: forced reference {a.Forced} is not persistent");
        }
    }

    public static IEnumerable<string> FScripts(FQ q)
    {
        foreach (var s in q.Scripts)
            if (q.Watch || !s.Equals(QuestForm.StagesScript, StringComparison.OrdinalIgnoreCase)) yield return FFail(q, "scripts", $"quest script {s} is not allowed");
        if (!q.Watch && !q.Scripts.Contains(QuestForm.StagesScript, StringComparer.OrdinalIgnoreCase)) yield return FFail(q, "scripts", "the quest does not carry ARG_QuestStages");
        foreach (var a in q.Aliases)
            foreach (var s in a.Scripts)
                if (!(AliasScriptsOk.Contains(s) || s.Equals(QuestForm.AliasScript, StringComparison.OrdinalIgnoreCase) || s.Equals(QuestForm.CastScript, StringComparison.OrdinalIgnoreCase) || s.Equals(QuestForm.CastBesideScript, StringComparison.OrdinalIgnoreCase) || s.Equals(QuestForm.EntryScript, StringComparison.OrdinalIgnoreCase)))
                    yield return FFail(q, "scripts", $"alias {a.Name}: script {s} is not allowed");
        foreach (var (topic, scripts) in q.Responses)
            foreach (var s in scripts.Where(s => !s.Equals(QuestForm.LineScript, StringComparison.OrdinalIgnoreCase)))
                yield return FFail(q, "scripts", $"a response of topic {topic} carries {s}");
    }

    public static IEnumerable<string> FPackage(FQ q)
    {
        // one force-greet a quest (its speaks-first line), and on any alias one wait at a post (a sandbox: QuestForm.Waits)
        var all = q.Aliases.SelectMany(a => a.Packs).ToList();
        var greets = all.Count(t => t == ForceGreetKey);
        if (greets > 1) yield return FFail(q, "package", $"aliases carry {greets} force-greets, at most one is allowed");
        foreach (var a in q.Aliases.Where(a => a.Packs.Count(t => t == SandboxKey) > 1))
            yield return FFail(q, "package", $"alias {a.Name} waits at two posts");
        foreach (var t in all.Where(t => t != ForceGreetKey && t != SandboxKey)) yield return FFail(q, "package", $"a package has template {t ?? "none"}, not ForceGreet or Sandbox");
    }

    /// An arrival's box as QuestForm builds it: the forced reference of one of the quest's aliases, on defaultSetStageTRIG,
    /// a box primitive, and vanilla's set-stage trigger script with this quest, the stage and its prerequisite only.
    public static bool OwnZone(IPlacedObjectGetter r, FormKey quest, HashSet<FormKey> forced)
    {
        var s = r.VirtualMachineAdapter!.Scripts.Where(x => x.Name.Equals(QuestForm.ZoneScript, StringComparison.OrdinalIgnoreCase)).ToList();
        if (s.Count != 1 || r.VirtualMachineAdapter.Scripts.Count != 1) return false;
        var names = s[0].Properties.Select(p => p.Name).OrderBy(n => n, StringComparer.Ordinal).ToList();
        return forced.Contains(r.FormKey) && r.Base.FormKey == QuestForm.ZoneBase && r.Primitive is { Type: PlacedPrimitive.TypeEnum.Box }
            && names.SequenceEqual(["myQuest", "prereqStageOPT", "stage"])
            && s[0].Properties.OfType<IScriptObjectPropertyGetter>().All(p => p.Object.FormKey == quest);
    }
    public static IEnumerable<string> FZonesScenes(FQ q)
    {
        foreach (var (z, own) in q.Zones.Where(z => !z.own)) yield return FFail(q, "zones-scenes", $"placed reference {z} carries defaultSetStageTrigScript and is not one of the quest's arrivals (a box of its own on defaultSetStageTRIG, its alias's reference, the script naming only this quest, a stage and its prerequisite)");
        if (q.Scenes > 0) yield return FFail(q, "zones-scenes", $"{q.Scenes} scene(s) have this quest as their quest");
    }

    // Is the alias's forced reference on once stage `stage` has run: its start state, then the switch rows of the stages up to it in order.
    static bool OnAt(FQ q, FA a, int stage)
    {
        if (a.Forced == null) return a.Create;
        var on = a.On || q.StartOn.Contains(a.Forced);
        foreach (var (_, (from, to)) in q.StageRows.Where(kv => kv.Key <= stage).OrderBy(kv => kv.Key))
            for (var i = from; i < to && i < q.Rows.Count; i++)
            {
                var r = q.Rows[i];
                if (r.what != a.Forced) continue;
                // bringing a person to the player switches them on (ARG_Effects op 60)
                if (r.op is QuestForm.Op.SwitchOn or QuestForm.Op.BringToPlayer) on = true; else if (r.op == QuestForm.Op.SwitchOff) on = false;
            }
        return on;
    }

    public static IEnumerable<string> FTargetOn(FQ q)
    {
        foreach (var (s, (from, to)) in q.StageRows.OrderBy(kv => kv.Key))
            for (var i = from; i < to && i < q.Rows.Count; i++)
            {
                if (q.Rows[i].op != QuestForm.Op.ShowObjective) continue;
                var obj = (int)q.Rows[i].num;
                foreach (var id in q.Targets.GetValueOrDefault(obj) ?? [])
                    if (q.Aliases.FirstOrDefault(a => a.Id == id) is { } a && !OnAt(q, a, s)
                        && !(a.Forced != null && q.SetBy.TryGetValue(s, out var by) && by.SetEquals([a.Forced])))
                        yield return FFail(q, "target-on", $"stage {s} shows objective {obj} but its target alias {a.Name} ({a.Forced}) is not on");
            }
    }

    // Each quest's StartOn: the references every stage that starts it (a StartOnStage or StartQuest row naming it) leaves on,
    // reading that stage's switch rows in order.
    public static void SetStartOn(List<FQ> qs)
    {
        var found = new Dictionary<string, List<HashSet<string>>>();
        foreach (var q in qs)
            foreach (var (_, (from, to)) in q.StageRows)
            {
                var rows = q.Rows.Skip(from).Take(Math.Max(0, Math.Min(to, q.Rows.Count) - from)).ToList();
                var starts = rows.Where(r => r.op == QuestForm.Op.StartOnStage || r.op == QuestForm.Op.StartQuest).Select(r => r.what).Distinct().ToList();
                if (starts.Count == 0) continue;
                var on = new Dictionary<string, bool>();
                foreach (var r in rows)
                    if (r.op == QuestForm.Op.SwitchOn) on[r.what] = true; else if (r.op == QuestForm.Op.SwitchOff) on[r.what] = false;
                var set = on.Where(kv => kv.Value).Select(kv => kv.Key).ToHashSet();
                foreach (var w in starts) (found.TryGetValue(w, out var l) ? l : found[w] = []).Add(set);
            }
        foreach (var q in qs)
            q.StartOn = found.TryGetValue(q.Key, out var l) ? l.Aggregate((a, b) => a.Intersect(b).ToHashSet()) : [];
    }

    public static readonly HashSet<string> QuestStateFns = new(StringComparer.Ordinal)
        { "GetStage", "GetStageDone", "GetQuestRunning", "GetQuestCompleted", "GetVMQuestVariable", "GetGlobalValue" };

    public static IEnumerable<string> FSpellGated(FQ q)
    {
        foreach (var r in q.Rows.Where(r => r.op == QuestForm.Op.TeachSpell).DistinctBy(r => r.what))
            if (q.SpellGates.TryGetValue(r.what, out var fns) && fns.Count > 0)
                yield return FFail(q, "spell-gated", $"spell {r.what} is taught, but its effects are gated on {string.Join(", ", fns)}: copy it without those conditions");
    }

    public static IEnumerable<string> FormRules(FQ q) =>
        new[] { FRunOnce(q), FAliases(q), FScripts(q), FPackage(q), FZonesScenes(q), FTargetOn(q), FSpellGated(q) }.SelectMany(x => x);

    public static IEnumerable<string> MortalRule(IEnumerable<(string who, bool essential, bool prot)> held) =>
        held.Where(h => h.essential || h.prot).Select(h => $"FAIL {h.who} mortal: {(h.essential ? "Essential" : "")}{(h.essential && h.prot ? " and " : "")}{(h.prot ? "Protected" : "")}");

    // ---- the loader
    /// A quest of the plugin being checked (`ours`, whatever its file is called: Argonia.esp, ArgoniaProvingGround.esp)
    /// that the generic builder made from a form.
    static bool IsFormBuilt(IQuestGetter q, ModKey ours) =>
        q.FormKey.ModKey == ours
        && (q.EditorID == QuestForm.WatchId || q.VirtualMachineAdapter?.FileName == QuestForm.StagesScript
            || q.VirtualMachineAdapter?.Scripts.Any(s => s.Name == QuestForm.StagesScript) == true);

    /// What sets each stage of the quest: each row that sets one (op 1) in a script of our plugin, a line's by its speaker.
    static Dictionary<int, HashSet<string>> SetBy(ISkyrimModGetter mine, IQuestGetter q)
    {
        var by = new Dictionary<int, HashSet<string>>();
        void Read(IEnumerable<IScriptPropertyGetter> props, FormKey owner, string who)
        {
            var ps = props.ToList();
            var op = ps.OfType<IScriptIntListPropertyGetter>().FirstOrDefault(p => p.Name == "Op")?.Data.ToList() ?? [];
            var num = ps.OfType<IScriptFloatListPropertyGetter>().FirstOrDefault(p => p.Name == "Num")?.Data.ToList() ?? [];
            var what = ps.OfType<IScriptObjectListPropertyGetter>().FirstOrDefault(p => p.Name == "What")?.Objects.Select(o => o.Object.FormKey).ToList() ?? [];
            for (var i = 0; i < op.Count && i < num.Count; i++)
                if (op[i] is QuestForm.Op.SetStage or QuestForm.Op.StartOnStage && (i < what.Count && !what[i].IsNull ? what[i] : owner) == q.FormKey)
                    (by.TryGetValue((int)num[i], out var l) ? l : by[(int)num[i]] = []).Add(who);
        }
        foreach (var o in mine.Quests)
        {
            foreach (var s in o.VirtualMachineAdapter?.Scripts ?? []) Read(s.Properties, o.FormKey, "");
            foreach (var s in o.VirtualMachineAdapter?.Aliases.SelectMany(a => a.Scripts) ?? [])
            {
                Read(s.Properties, o.FormKey, "");
                // the game's own alias scripts set the one stage their property says
                if (o.FormKey == q.FormKey && !s.Name.StartsWith("ARG_", StringComparison.OrdinalIgnoreCase))
                    foreach (var n in s.Properties.OfType<IScriptIntPropertyGetter>().Where(p => p.Name.Contains("stage", StringComparison.OrdinalIgnoreCase)))
                        (by.TryGetValue(n.Data, out var l) ? l : by[n.Data] = []).Add("");
            }
        }
        foreach (var t in mine.DialogTopics)
            foreach (var i in t.Responses)
            {
                var who = i.Conditions.Where(c => !c.Flags.HasFlag(Condition.Flag.OR)).Select(c => c.Data).OfType<IGetIsReferenceConditionDataGetter>()
                    .Where(d => d.RunOnType == Condition.RunOnType.Subject).Select(d => d.Target.Link.FormKey.ToString()).FirstOrDefault() ?? "";
                foreach (var s in i.VirtualMachineAdapter?.Scripts ?? []) Read(s.Properties, t.Quest.FormKey, who);
            }
        return by;
    }

    static List<string> FormLoadAndRun(List<ISkyrimModGetter> mods, out int quests)
    {
        var mine = mods[^1];
        var placed = Survey.Placed(mods);   // the winners' table: a ref is read from its cell when asked for, never all held
        var packs = Survey.Winners<IPackageGetter>(mods);
        var npcs = Survey.Winners<INpcGetter>(mods);
        var spells = Survey.Winners<ISpellGetter>(mods);
        var mgefs = Survey.Winners<IMagicEffectGetter>(mods);
        Survey.Lap("form: winners");
        var fails = new List<string>(); quests = 0; var fqs = new List<FQ>();
        foreach (var q in mine.Quests.Where(q => IsFormBuilt(q, mine.ModKey)))
        {
            quests++;
            var fq = new FQ { Key = q.FormKey.ToString(), Edid = q.EditorID ?? q.FormKey.ToString(), Watch = q.EditorID == QuestForm.WatchId, RunOnce = q.Flags.HasFlag(Quest.Flag.RunOnce),
                Town = q.Event is { } ev && ev.Type == "ADIA" };
            var vm = q.VirtualMachineAdapter;
            var stages = vm?.Scripts.FirstOrDefault(s => s.Name == QuestForm.StagesScript);
            fq.Scripts = vm?.Scripts.Select(s => s.Name).ToList() ?? [];
            if (stages != null)
            {
                List<int> Ints(string n) => stages.Properties.OfType<IScriptIntListPropertyGetter>().FirstOrDefault(p => p.Name == n)?.Data.ToList() ?? [];
                var op = Ints("Op"); var num = stages.Properties.OfType<IScriptFloatListPropertyGetter>().FirstOrDefault(p => p.Name == "Num")?.Data.ToList() ?? [];
                var what = stages.Properties.OfType<IScriptObjectListPropertyGetter>().FirstOrDefault(p => p.Name == "What")?.Objects.Select(o => o.Object.FormKey.ToString()).ToList() ?? [];
                for (var i = 0; i < op.Count; i++) fq.Rows.Add((op[i], i < what.Count ? what[i] : "", i < num.Count ? num[i] : 0));
                var st = Ints("Stages"); var f = Ints("StageFrom"); var t = Ints("StageTo");
                for (var k = 0; k < st.Count && k < f.Count && k < t.Count; k++) fq.StageRows[st[k]] = (f[k], t[k]);
            }
            foreach (var a in q.Aliases)
            {
                var fa = new FA { Id = (int)a.ID, Name = a.Name ?? "", Create = a.CreateReferenceToObject != null,
                    Event = a.FindMatchingRefFromEvent?.FromEvent is { } fe && fe.Type == "ADIA" };
                if (!a.ForcedReference.IsNull)
                {
                    fa.Forced = a.ForcedReference.FormKey.ToString();
                    if (placed.TryGetValue(a.ForcedReference.FormKey, out var w))
                    {
                        fa.Persistent = (w.rec.MajorRecordFlagsRaw & 0x400) != 0;
                        var ep = w.rec switch { IPlacedObjectGetter o => o.EnableParent, IPlacedNpcGetter n => n.EnableParent, _ => null };
                        fa.On = (w.rec.MajorRecordFlagsRaw & 0x800) == 0 && (ep == null || ep.Reference.IsNull);
                    }
                    else fa.Persistent = a.ForcedReference.FormKey == QuestForm.Player;   // the player's own alias: always persistent
                }
                foreach (var p in a.PackageData)
                    fa.Packs.Add(packs.TryGetValue(p.FormKey, out var pk) && !pk.rec.PackageTemplate.IsNull ? pk.rec.PackageTemplate.FormKey.ToString() : null);
                foreach (var al in vm?.Aliases.Where(x => x.Property.Alias == (int)a.ID) ?? [])
                    fa.Scripts.AddRange(al.Scripts.Select(s => s.Name));
                fq.Aliases.Add(fa);
            }
            foreach (var o in q.Objectives) fq.Targets[(int)o.Index] = o.Targets.Select(t => (int)t.AliasID).ToList();
            foreach (var t in mine.DialogTopics.Where(t => t.Quest.FormKey == q.FormKey))
                foreach (var r in t.Responses)
                    fq.Responses.Add((t.EditorID ?? t.FormKey.ToString(), (r.VirtualMachineAdapter?.Scripts.Select(s => s.Name) ?? []).Concat(
                        r.VirtualMachineAdapter?.ScriptFragments is { } sf ? new[] { sf.OnBegin?.ScriptName, sf.OnEnd?.ScriptName }.Where(n => !string.IsNullOrEmpty(n)).Select(n => n!) : []).Distinct().ToList()));
            fq.SetBy = SetBy(mine, q);
            // a scene of the quest's own ending with speakers (QuestForm.Scene) is the form's; any other is not
            var ids = q.Aliases.Select(a => (int)a.ID).ToHashSet();
            var townFlags = Scene.Flag.BeginOnQuestStart | Scene.Flag.StopQuestOnEnd;
            fq.Scenes = mine.Scenes.Count(s => s.Quest.FormKey == q.FormKey && !((s.Flags is null or 0 || fq.Town && s.Flags == townFlags || s.Flags == Scene.Flag.StopQuestOnEnd) && s.VirtualMachineAdapter == null
                && s.Actions.Count > 0 && s.Actions.All(x => x.Type == SceneAction.TypeEnum.Dialog && x.ActorID is { } id && ids.Contains(id))));
            var forced = q.Aliases.Select(a => a.ForcedReference.FormKey).Where(k => !k.IsNull).ToHashSet();
            foreach (var r in mine.EnumerateMajorRecords<IPlacedObjectGetter>())
                if (r.VirtualMachineAdapter?.Scripts.Any(s => s.Name.Equals(QuestForm.ZoneScript, StringComparison.OrdinalIgnoreCase)
                    && s.Properties.OfType<IScriptObjectPropertyGetter>().Any(p => p.Object.FormKey == q.FormKey)) == true)
                {
                    fq.Zones.Add((r.EditorID ?? r.FormKey.ToString(), OwnZone(r, q.FormKey, forced)));
                    foreach (var n in r.VirtualMachineAdapter.Scripts.SelectMany(x => x.Properties).OfType<IScriptIntPropertyGetter>().Where(p => p.Name == "stage"))
                        (fq.SetBy.TryGetValue(n.Data, out var l) ? l : fq.SetBy[n.Data] = []).Add("");
                }
            foreach (var w in fq.Rows.Where(r => r.op == QuestForm.Op.TeachSpell).Select(r => r.what).Distinct())
                if (spells.TryGetValue(FormKey.Factory(w), out var sp))
                    fq.SpellGates[w] = sp.rec.Effects.SelectMany(e => e.Conditions.Concat(mgefs.TryGetValue(e.BaseEffect.FormKey, out var mg) ? mg.rec.Conditions : []))
                        .Select(c => c.Data.GetType().Name.Replace("BinaryOverlay", "").Replace("ConditionData", "")).Where(QuestStateFns.Contains).Distinct().ToList();
            fqs.Add(fq);
        }
        Survey.Lap("form: quests");
        SetStartOn(fqs);
        foreach (var fq in fqs) fails.AddRange(FormRules(fq));
        // mortal, over the whole plugin
        var ours = mine.ModKey;
        INpcGetter? Npc(FormKey k) => npcs.TryGetValue(k, out var w) ? w.rec : null;
        var bases = mods.SelectMany(m => m.EnumerateMajorRecords<IPlacedNpcGetter>().Where(r => Mortality.Watched(r.FormKey.ModKey, ours)).Select(r => r.Base.FormKey)).ToList();
        var flags = new List<(string who, bool essential, bool prot)>();
        foreach (var k in Mortality.Holders(Npc, bases).Distinct())
        {
            var n = Npc(k)!; var e = n.Configuration.Flags;
            flags.Add(($"{n.EditorID ?? "?"} ({k})", e.HasFlag(NpcConfiguration.Flag.Essential), e.HasFlag(NpcConfiguration.Flag.Protected)));
        }
        // a fight to a yield's own quest (QuestForm.FightQuest): its one alias is Essential only while the fight runs, the
        // brawl's mechanism measured in DGIntimidateQuest, and the one Essential alias the rule allows
        foreach (var q in mine.Quests.Where(q => q.FormKey.ModKey == ours && !QuestForm.IsFight(q)))
            foreach (var a in q.Aliases)
                flags.Add(($"{q.EditorID} alias {a.Name}", a.Flags?.HasFlag(QuestAlias.Flag.Essential) == true, a.Flags?.HasFlag(QuestAlias.Flag.Protected) == true));
        var mortal = MortalRule(flags).ToList();
        Console.WriteLine($"mortal: {flags.Count} people's bases and aliases checked, {mortal.Count} Essential or Protected");
        fails.AddRange(mortal);
        return fails;
    }

    // ---- selftest fixtures
    static FQ FormFx()
    {
        var q = new FQ { Edid = "ARG_T", RunOnce = true, Scripts = [QuestForm.StagesScript] };
        q.Aliases.Add(new FA { Id = 0, Name = "Chest", Forced = "r1", On = false });
        q.Rows = [(QuestForm.Op.SwitchOn, "r1", 0), (QuestForm.Op.ShowObjective, "", 10)];
        q.StageRows = new() { [10] = (0, 2) };
        q.Targets[10] = [0];
        return q;
    }
    static int FormSelfTest()
    {
        var bad = 0;
        void T(string name, bool fails, Func<FQ, IEnumerable<string>> rule, Action<FQ>? tweak = null)
        {
            var q = FormFx(); tweak?.Invoke(q); var n = rule(q).Count();
            if ((n > 0) != fails) { bad++; Console.WriteLine($"SELFTEST FAIL {name}: expected {(fails ? "a finding" : "none")}, got {n}"); }
        }
        T("target-on pass: switched on at the stage", false, FTargetOn);
        T("target-on pass: enabled from the start", false, FTargetOn, q => { q.Aliases[0].On = true; q.Rows[0] = (0, "", 0); });
        T("target-on pass: create-in-container", false, FTargetOn, q => { q.Aliases[0].Forced = null; q.Aliases[0].Create = true; q.Rows[0] = (0, "", 0); });
        T("target-on fail: never switched on", true, FTargetOn, q => q.Rows[0] = (0, "", 0));
        T("target-on fail: switched on after the stage", true, FTargetOn, q => { q.Rows = [(QuestForm.Op.ShowObjective, "", 10), (QuestForm.Op.SwitchOn, "r1", 0)]; q.StageRows = new() { [10] = (0, 1), [20] = (1, 2) }; });
        T("target-on fail: switched off again", true, FTargetOn, q => { q.Rows.Insert(1, (QuestForm.Op.SwitchOff, "r1", 0)); q.StageRows[10] = (0, 3); });
        // switched on by the stage of another quest that starts this one (MQ01's ending starting MQ03)
        FQ Starter(params (int op, string what, float num)[] rows) => new FQ { Edid = "ARG_S", Key = "S", Rows = [.. rows], StageRows = new() { [90] = (0, rows.Length) } };
        T("target-on pass: switched on by the starting stage", false, FTargetOn, q => { q.Key = "Q"; q.Rows[0] = (0, "", 0);
            SetStartOn([Starter((QuestForm.Op.SwitchOn, "r1", 0), (QuestForm.Op.StartOnStage, "Q", 10)), q]); });
        T("target-on fail: the starting stage switches it off again", true, FTargetOn, q => { q.Key = "Q"; q.Rows[0] = (0, "", 0);
            SetStartOn([Starter((QuestForm.Op.SwitchOn, "r1", 0), (QuestForm.Op.SwitchOff, "r1", 0), (QuestForm.Op.StartQuest, "Q", 10)), q]); });
        T("target-on fail: a stage that starts another quest", true, FTargetOn, q => { q.Key = "Q"; q.Rows[0] = (0, "", 0);
            SetStartOn([Starter((QuestForm.Op.SwitchOn, "r1", 0), (QuestForm.Op.StartOnStage, "X", 10)), q]); });
        T("target-on pass: the target is who says every line that sets the stage", false, FTargetOn, q => { q.Rows[0] = (0, "", 0); q.SetBy[10] = ["r1"]; });
        T("target-on fail: a line of somebody else sets the stage too", true, FTargetOn, q => { q.Rows[0] = (0, "", 0); q.SetBy[10] = ["r1", "r2"]; });
        T("target-on fail: something else sets the stage too", true, FTargetOn, q => { q.Rows[0] = (0, "", 0); q.SetBy[10] = ["r1", ""]; });
        T("scripts pass", false, FScripts, q => { q.Aliases[0].Scripts.Add("defaultSetStageOnPlayerAcquire"); q.Responses.Add(("T", [QuestForm.LineScript])); });
        T("scripts fail: a second quest script", true, FScripts, q => q.Scripts.Add("QF_Old"));
        T("scripts fail: alias script not allowed", true, FScripts, q => q.Aliases[0].Scripts.Add("SomethingElse"));
        T("scripts fail: a script of no form", true, FScripts, q => q.Aliases[0].Scripts.Add("ARG_QF_MQ01"));
        T("scripts pass: AliasEffects on the watch", false, FScripts, q => { q.Watch = true; q.Scripts.Clear(); q.Aliases[0].Scripts.Add(QuestForm.AliasScript); });
        T("scripts fail: a response script", true, FScripts, q => q.Responses.Add(("T", ["TIF__Old"])));
        T("package pass: one ForceGreet", false, FPackage, q => q.Aliases[0].Packs.Add(ForceGreetKey));
        T("package fail: two", true, FPackage, q => q.Aliases[0].Packs.AddRange([ForceGreetKey, ForceGreetKey]));
        T("package fail: other template", true, FPackage, q => q.Aliases[0].Packs.Add("000001:Skyrim.esm"));
        T("package pass: a force-greet and a wait", false, FPackage, q => q.Aliases[0].Packs.AddRange([ForceGreetKey, SandboxKey]));
        T("package fail: two waits on one alias", true, FPackage, q => q.Aliases[0].Packs.AddRange([SandboxKey, SandboxKey]));
        T("aliases fail: not persistent", true, FAliases, q => q.Aliases[0].Persistent = false);
        T("aliases fail: neither forced nor created", true, FAliases, q => q.Aliases[0].Forced = null);
        T("runonce fail", true, FRunOnce, q => q.RunOnce = false);
        T("runonce pass: a town scene's quest", false, FRunOnce, q => { q.RunOnce = false; q.Town = true; });
        T("aliases pass: a town scene's event alias", false, FAliases, q => { q.Town = true; q.Aliases.Add(new FA { Id = 9, Name = "actor dialogue R1", Event = true }); });
        T("aliases fail: an event alias outside a town scene", true, FAliases, q => q.Aliases.Add(new FA { Id = 9, Name = "actor dialogue R1", Event = true }));
        T("zones-scenes fail: a scene", true, FZonesScenes, q => q.Scenes = 1);
        T("zones-scenes pass: the quest's own arrival", false, FZonesScenes, q => q.Zones.Add(("box", true)));
        T("zones-scenes fail: a box that is not an arrival", true, FZonesScenes, q => q.Zones.Add(("box", false)));
        T("spell-gated pass: a taught spell with no quest gate", false, FSpellGated, q => { q.Rows.Add((QuestForm.Op.TeachSpell, "s1", 0)); q.SpellGates["s1"] = []; });
        T("spell-gated fail: its effect asks a quest's stage", true, FSpellGated, q => { q.Rows.Add((QuestForm.Op.TeachSpell, "s1", 0)); q.SpellGates["s1"] = ["GetStage"]; });
        if (MortalRule([("a", false, false)]).Any() || !MortalRule([("b", true, false)]).Any()) { bad++; Console.WriteLine("SELFTEST FAIL mortal"); }
        return bad;
    }
}
