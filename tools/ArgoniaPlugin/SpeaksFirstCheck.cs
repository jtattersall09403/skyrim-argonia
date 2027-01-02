using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

// speaks-first-leads, on the built plugin (blocks.md: speaks first): each Blocking start topic of a quest is a
// force-greet's: one ForceGreet package names it and sits on a quest alias's package list (an alias's packages
// outrank the actor's own, so a person of a place leaves his routine for it); every opening response holds only
// while that package is the speaker's current one; an opening that links on to answers runs no fragment (the
// answers move the stage); and every response it links to exists and belongs to the quest.
public static class SpeaksFirstCheck
{
    public static int Run(string esp)
    {
        var m = SkyrimMod.CreateFromBinaryOverlay(esp, SkyrimRelease.SkyrimSE);
        var blocking = m.DialogBranches.Where(b => (b.Flags & DialogBranch.Flag.Blocking) != 0).ToList();
        var topics = m.DialogTopics.ToDictionary(t => t.FormKey);
        var fails = new List<string>(); var n = 0;
        foreach (var br in blocking)
        {
            if (!topics.TryGetValue(br.StartingTopic.FormKey, out var t)) continue;
            var q = m.Quests.FirstOrDefault(x => x.FormKey == t.Quest.FormKey);
            if (q == null) continue;
            n++;
            var name = $"{q.EditorID} {t.EditorID}";
            var packs = m.Packages.Where(p => p.Data.Values.OfType<IPackageDataTopicGetter>().Any(d => d.Topics.OfType<ITopicReferenceGetter>().Any(r => r.Reference.FormKey == t.FormKey))).ToList();
            if (packs.Count != 1) { fails.Add($"{name}: {packs.Count} force-greet package(s) name the opening, not one"); continue; }
            var pk = packs[0];
            var on = q.Aliases.Where(a => a.PackageData.Any(l => l.FormKey == pk.FormKey)).ToList();
            if (on.Count != 1) fails.Add($"{name}: package {pk.EditorID} is on {on.Count} alias(es) of the quest, not one: the person's routine would outrank it");
            foreach (var i in t.Responses)
            {
                var gated = i.Conditions.Any(c => c.Data is IGetIsCurrentPackageConditionDataGetter g && g.Package.Link.FormKey == pk.FormKey && c.CompareOperator == CompareOperator.EqualTo && ((IConditionFloatGetter)c).ComparisonValue == 1);
                if (!gated) fails.Add($"{name} {i.FormKey}: an opening not held to its force-greet (GetIsCurrentPackage {pk.EditorID})");
                var frag = i.VirtualMachineAdapter?.ScriptFragments is { } f && (f.OnBegin != null || f.OnEnd != null);
                if (i.LinkTo.Count > 0 && frag) fails.Add($"{name} {i.FormKey}: an opening that links on runs a fragment: its answers move the stage, never the opening");
                foreach (var l in i.LinkTo.Where(l => !topics.TryGetValue(l.FormKey, out var lt) || lt.Quest.FormKey != q.FormKey))
                    fails.Add($"{name} {i.FormKey}: links to {l.FormKey}, no topic of the quest");
            }
        }
        // an exchange in order: a step a line links to (its reply) is never also offered on its own as a top-level
        // topic, so it comes only after the line before it; a force-greet's continuation is the one exception
        var starts = m.DialogBranches.Where(b => (b.Flags & DialogBranch.Flag.TopLevel) != 0).Select(b => b.StartingTopic.FormKey).ToHashSet();
        var openings = blocking.Select(b => b.StartingTopic.FormKey).ToHashSet();
        foreach (var t in m.DialogTopics.Where(t => t.FormKey.ModKey == m.ModKey && !openings.Contains(t.FormKey)))
            foreach (var l in t.Responses.SelectMany(i => i.LinkTo).Select(l => l.FormKey).Distinct().Where(starts.Contains))
                fails.Add($"{t.EditorID}: its reply {(topics.TryGetValue(l, out var lt) ? lt.EditorID : l.ToString())} is also a top-level topic, offered before the line it follows");
        // an optional step: a reply linked from a line that also links to the reply's own replies is offered alone; each
        // response of a later step holds only once the optional step is said (a number) or when the optional step's own
        // gate fails (the same condition, negated), as Bethesda pairs a topic's responses
        static string Sig(IConditionGetter c) => c.Data.GetType().Name + c.Data.RunOnType + c.Data.Reference.FormKey + string.Join(",", c.Data.GetType().GetProperties()
            .Where(p => p.Name is "Item" or "Reference" or "Global" or "Faction" or "Quest" or "Target" or "ActorValue")
            .Select(p => p.GetValue(c.Data)?.ToString()));
        // the gate that makes a step optional is one the player may or may not meet; who speaks and the quest's own stages
        // are on every line, so a question that only leads back to the same answers ("who are they?") is offered beside them
        static bool Gate(IConditionGetter c, FormKey quest) => c.Data is not IGetIsReferenceConditionDataGetter
            && !(c.Data is IGetStageConditionDataGetter g && g.Quest.Link.FormKey == quest);
        foreach (var t in m.DialogTopics.Where(t => t.FormKey.ModKey == m.ModKey))
            foreach (var i in t.Responses)
            {
                var links = i.LinkTo.Select(l => l.FormKey).ToHashSet();
                foreach (var o in links.Where(topics.ContainsKey).Select(k => topics[k]))
                    foreach (var oi in o.Responses.Where(oi => oi.Conditions.Any(c => Gate(c, t.Quest.FormKey))))
                        foreach (var later in oi.LinkTo.Select(l => l.FormKey).Where(links.Contains).Where(topics.ContainsKey).Select(k => topics[k]))
                            foreach (var li in later.Responses)
                            {
                                // held: a step number (set by the optional step) or the optional step's own gate exactly negated,
                                // on the same target, in a condition block with no OR (an OR would let the pair hold at once)
                                bool Held(IConditionGetter c) => c.Data is IGetGlobalValueConditionDataGetter && c.CompareOperator == CompareOperator.EqualTo && ((IConditionFloatGetter)c).ComparisonValue == 1
                                    || oi.Conditions.Any(g => Sig(g) == Sig(c) && ((IConditionFloatGetter)g).ComparisonValue == ((IConditionFloatGetter)c).ComparisonValue && c.CompareOperator == QuestForm.Negate(g.CompareOperator)
                                        && !li.Conditions.Any(x => Sig(x) == Sig(g) && x.CompareOperator == g.CompareOperator));
                                if (li.Conditions.Any(x => x.Flags.HasFlag(Condition.Flag.OR)) || !li.Conditions.Any(Held))
                                    fails.Add($"{t.EditorID}: offers {o.EditorID} and {later.EditorID} at once (response {li.FormKey} holds whether or not the optional step is said)");
                            }
            }
        foreach (var f in fails) Console.WriteLine($"FAIL speaks-first-leads {f}");
        Console.WriteLine($"speaks-first-leads: {n} opening(s), {fails.Count} fault(s) (openings and exchanges in order)");
        return fails.Count == 0 ? 0 : 1;
    }
}

// infos <esp> <text>: each response of the topics whose editor id or name holds the text, with its conditions (function,
// run on, operator, value, OR flag) and links: a read of the built records for a dialogue fault
public static class InfoDump
{
    public static int Run(string esp, string text)
    {
        var m = SkyrimMod.CreateFromBinaryOverlay(esp, SkyrimRelease.SkyrimSE);
        foreach (var t in m.DialogTopics.Where(t => (t.EditorID ?? "").Contains(text) || (t.Name?.String ?? "").Contains(text)))
            foreach (var i in t.Responses)
            {
                Console.WriteLine($"{t.EditorID} \"{t.Name?.String}\" {i.FormKey} links [{string.Join(" ", i.LinkTo.Select(l => l.FormKey.ID.ToString("X6")))}] frag {(i.VirtualMachineAdapter?.ScriptFragments is { } f ? (f.OnBegin != null ? "begin" : "") + (f.OnEnd != null ? "end" : "") : "-")}");
                foreach (var c in i.Conditions)
                    Console.WriteLine($"    {c.Data.GetType().Name} on {c.Data.RunOnType} {c.CompareOperator} {((IConditionFloatGetter)c).ComparisonValue} {(c.Flags.HasFlag(Condition.Flag.OR) ? "OR" : "")} {string.Join(",", c.Data.GetType().GetProperties().Where(p => p.Name is "Item" or "Global" or "Quest" or "Target" or "Faction").Select(p => p.GetValue(c.Data) is IFormLinkGetter fl ? fl.FormKey.ToString() : p.GetValue(c.Data) is { } v && v.GetType().GetProperty("Link")?.GetValue(v) is IFormLinkGetter l2 ? l2.FormKey.ToString() : "?"))} {(c.Data.RunOnType == Mutagen.Bethesda.Skyrim.Condition.RunOnType.Reference ? "ref " + c.Data.Reference.FormKey : "")}");
            }
        return 0;
    }
}

// npcfac <plugin...> <placed ref>: the factions of a placed person's base, as the last plugin gives them
public static class NpcFactions
{
    public static int Run(string[] a)
    {
        var who = FormKey.Factory(a[^1]);
        var mods = a[..^1].Select(p => (ISkyrimModGetter)SkyrimMod.CreateFromBinaryOverlay(p, SkyrimRelease.SkyrimSE)).ToList();
        var refr = mods.SelectMany(m => m.EnumerateMajorRecords<IPlacedNpcGetter>()).LastOrDefault(r => r.FormKey == who);
        Console.WriteLine($"ref {who}: {(refr == null ? "not found" : "base " + refr.Base.FormKey)}");
        if (refr == null) return 1;
        foreach (var m in mods) foreach (var n in m.Npcs.Where(n => n.FormKey == refr.Base.FormKey))
            Console.WriteLine($"  {m.ModKey}: {n.EditorID} factions {string.Join(" ", n.Factions.Select(f => f.Faction.FormKey.ToString()))} template {n.Template.FormKey}");
        return 0;
    }
}

// refsof <plugin> <base>: placed references of a base
public static class RefsOf
{
    public static int Run(string esp, string b)
    {
        var m = SkyrimMod.CreateFromBinaryOverlay(esp, SkyrimRelease.SkyrimSE); var k = FormKey.Factory(b);
        foreach (var r in m.EnumerateMajorRecords<IPlacedNpcGetter>().Where(r => r.Base.FormKey == k)) Console.WriteLine(r.FormKey);
        return 0;
    }
}
