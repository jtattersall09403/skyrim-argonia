using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

// auditstudy <plugins in load order...>: how Bethesda builds the quest pieces the modding toolkits make claims about
// (docs/research/modding-skills/AUDIT.md, decision 0034). Prints counts, editor ids and flags only; no game text is read
// and nothing is written (decision 0003).
//   HELLO   the priority of every quest owning a Hello topic, and the topics' own priority
//   ALIAS   forced-reference aliases on placed people and on placed things: their flags
//   OWNED   things a quest's forced alias holds in an interior cell with an owner: the thing's own owner
//   STOPPED dialogue gated on another quest's stage at or past one of its ending stages (a quest that has ended)
//   BRANCH  the flags of branches whose starting topic a force-greet package names
static class AuditStudy
{
    public static int Run(string[] paths)
    {
        var mods = Survey.Load(paths);
        var quests = Survey.Winners<IQuestGetter>(mods);
        var topics = Survey.Winners<IDialogTopicGetter>(mods);
        var branches = Survey.Winners<IDialogBranchGetter>(mods);
        var packs = Survey.Winners<IPackageGetter>(mods);
        var cells = new Dictionary<FormKey, ICellGetter>();
        var placed = new Dictionary<FormKey, (IPlacedGetter r, FormKey cell)>();
        foreach (var m in mods)
        {
            void Cell(ICellGetter c, bool interior)
            {
                if (interior) cells[c.FormKey] = c;
                foreach (var r in c.Temporary.Concat(c.Persistent)) if (r is IPlacedGetter p) placed[r.FormKey] = (p, c.FormKey);
            }
            foreach (var b in m.Cells.Records) foreach (var sb in b.SubBlocks) foreach (var c in sb.Cells) Cell(c, true);
            foreach (var w in m.Worldspaces)
            {
                if (w.TopCell is { } top) Cell(top, false);
                foreach (var b in w.SubCells) foreach (var sb in b.Items) foreach (var c in sb.Items) Cell(c, false);
            }
        }
        var sum = new SortedDictionary<string, int>(StringComparer.Ordinal);
        void Add(string k) => sum[k] = sum.GetValueOrDefault(k) + 1;
        string Q(FormKey k) => quests.TryGetValue(k, out var q) ? q.rec.EditorID ?? k.ToString() : k.ToString();

        // HELLO
        foreach (var (_, (t, _)) in topics)
        {
            if (t.Subtype != DialogTopic.SubtypeEnum.Hello) continue;
            var qp = quests.TryGetValue(t.Quest.FormKey, out var q) ? q.rec.Priority : -1;
            Add($"HELLO quest-priority {qp:D3}");
            Add($"HELLO topic-priority {t.Priority:F0}");
            foreach (var i in t.Responses)
            {
                var fl = i.Flags?.Flags ?? 0;
                Add("HELLO info total");
                foreach (var x in new[] { DialogResponses.Flag.Random, DialogResponses.Flag.SayOnce, DialogResponses.Flag.RandomEnd, DialogResponses.Flag.Goodbye })
                    if (fl.HasFlag(x)) Add($"HELLO info {x}");
                if ((i.Flags?.ResetHours ?? 0) > 0) Add("HELLO info reset-hours>0");
            }
            if (q.rec?.EditorID is { } e && e.StartsWith("DialogueGeneric", StringComparison.Ordinal)) Console.WriteLine($"HELLO\t{e}\tpriority {qp}\tinfos {t.Responses.Count}");
        }

        // ALIAS and OWNED
        foreach (var (_, (q, _)) in quests)
            foreach (var a in q.Aliases)
            {
                if (a.ForcedReference.IsNull || !placed.TryGetValue(a.ForcedReference.FormKey, out var pr)) continue;
                var kind = pr.r is IPlacedNpcGetter ? "person" : "thing";
                var f = a.Flags ?? 0;
                Add($"ALIAS {kind} total");
                foreach (var fl in new[] { QuestAlias.Flag.AllowDead, QuestAlias.Flag.AllowDisabled, QuestAlias.Flag.Optional, QuestAlias.Flag.QuestObject, QuestAlias.Flag.Essential, QuestAlias.Flag.AllowReserved, QuestAlias.Flag.AllowReuseInQuest, QuestAlias.Flag.StoresText })
                    if (f.HasFlag(fl)) Add($"ALIAS {kind} {fl}");
                if (pr.r is IPlacedObjectGetter po && cells.TryGetValue(pr.cell, out var cell) && cell.Owner is { } co && !co.IsNull)
                {
                    var own = po.Owner.IsNull ? "none (the cell's)" : po.Owner.FormKey == new FormKey(ModKey.FromNameAndExtension("Skyrim.esm"), 0x7) ? "the player" :
                        po.Owner.FormKey == new FormKey(ModKey.FromNameAndExtension("Skyrim.esm"), 0xDB1) ? "PlayerFaction" : "another";
                    Add($"OWNED thing in an owned cell: owner {own}{(f.HasFlag(QuestAlias.Flag.QuestObject) ? ", quest object" : "")}");
                }
            }

        // STOPPED: a quest's ending stages (a log entry that completes or fails it)
        var ends = quests.ToDictionary(x => x.Key, x => x.Value.rec.Stages.Where(s => s.LogEntries.Any(l => (l.Flags ?? 0).HasFlag(QuestLogEntry.Flag.CompleteQuest) || (l.Flags ?? 0).HasFlag(QuestLogEntry.Flag.FailQuest))).Select(s => (int)s.Index).ToList());
        foreach (var (_, (t, _)) in topics)
            foreach (var info in t.Responses)
                foreach (var c in info.Conditions.OfType<IConditionFloatGetter>())
                {
                    var (qk, at, done) = c.Data switch
                    {
                        IGetStageConditionDataGetter g => (g.Quest.Link.FormKey, (int)c.ComparisonValue, false),
                        IGetStageDoneConditionDataGetter d => (d.Quest.Link.FormKey, d.Stage, true),
                        _ => (FormKey.Null, 0, false),
                    };
                    if (qk.IsNull || qk == t.Quest.FormKey || !ends.TryGetValue(qk, out var e) || e.Count == 0) continue;
                    if (e.Min() > at) continue;
                    var past = done ? c.ComparisonValue == 1 : c.CompareOperator is CompareOperator.GreaterThanOrEqualTo or CompareOperator.EqualTo or CompareOperator.GreaterThan;
                    if (!past) continue;
                    Add($"STOPPED {(done ? "GetStageDone" : "GetStage " + c.CompareOperator)} at an ending stage of another quest");
                    if (sum[$"STOPPED {(done ? "GetStageDone" : "GetStage " + c.CompareOperator)} at an ending stage of another quest"] <= 3) Console.WriteLine($"STOPPED\t{Q(t.Quest.FormKey)}\tasks {Q(qk)} {(done ? "done" : c.CompareOperator.ToString())} {at}");
                }

        // BRANCH: force-greet packages' topics
        foreach (var (_, (p, _)) in packs)
            foreach (var d in p.Data.Values.OfType<IPackageDataTopicGetter>())
                foreach (var tr in d.Topics.OfType<ITopicReferenceGetter>())
                    if (topics.TryGetValue(tr.Reference.FormKey, out var t))
                    {
                        Add($"BRANCH force-greet topic subtype {t.rec.SubtypeName}");
                        if (!t.rec.Branch.IsNull && branches.TryGetValue(t.rec.Branch.FormKey, out var br)) Add($"BRANCH force-greet topic's branch flags {br.rec.Flags}");
                    }

        // BRAWL: how vanilla builds the brawl (a fight that ends in a yield): its quests' flags, aliases and scripts
        foreach (var (_, (q, _)) in quests)
        {
            if (q.EditorID is not { } e || !(e.Contains("Brawl", StringComparison.OrdinalIgnoreCase) || e.StartsWith("DGIntimidate", StringComparison.OrdinalIgnoreCase))) continue;
            Console.WriteLine($"BRAWL\t{e}\tflags {q.Flags}\tpriority {q.Priority}\tscripts {string.Join(",", q.VirtualMachineAdapter?.Scripts.Select(s => s.Name) ?? [])}\tstages {string.Join(",", q.Stages.Select(s => s.Index))}");
            foreach (var a in q.Aliases)
                Console.WriteLine($"BRAWL\t{e}\talias {a.ID} {a.Name}\tflags {a.Flags}\tforced {(a.ForcedReference.IsNull ? "-" : "yes")}\tfactions {string.Join(",", a.Factions.Select(f => f.FormKey.ToString()))}\tpackages {a.PackageData.Count}\tspells {a.Spells.Count}");
            foreach (var fa in q.VirtualMachineAdapter?.Aliases ?? [])
                Console.WriteLine($"BRAWL\t{e}\talias-script {fa.Property.Alias}\t{string.Join(",", fa.Scripts.Select(s => s.Name + "(" + string.Join(" ", s.Properties.Select(p => p.Name)) + ")"))}");
        }
        foreach (var fl in Survey.Winners<IFormListGetter>(mods).Values)
            if (fl.rec.EditorID is { } fe && fe.Contains("Brawl", StringComparison.OrdinalIgnoreCase)) Console.WriteLine($"BRAWL\tformlist {fe}\t{fl.rec.Items.Count} items");

        // WORLD: each worldspace's extent in cells (the cells that hold land), against the +/-64 cells from the origin
        foreach (var m in mods)
            foreach (var w in m.Worldspaces)
            {
                var g = w.SubCells.SelectMany(b => b.Items).SelectMany(s => s.Items).Where(c => c.Grid != null && c.Landscape != null).Select(c => c.Grid!.Point).ToList();
                if (g.Count == 0) continue;
                Console.WriteLine($"WORLD\t{m.ModKey.FileName}\t{w.EditorID}\tcells {g.Count}\tx {g.Min(p => p.X)}..{g.Max(p => p.X)}\ty {g.Min(p => p.Y)}..{g.Max(p => p.Y)}\tbeyond 64: {g.Count(p => Math.Abs(p.X) > 64 || Math.Abs(p.Y) > 64)}");
                // where it is played: the cells with a navmesh, and those with a placed actor
                var cellsOf = w.SubCells.SelectMany(b => b.Items).SelectMany(s => s.Items).Where(c => c.Grid != null).ToList();
                var nav = cellsOf.Where(c => c.NavigationMeshes.Count > 0).Select(c => c.Grid!.Point).ToList();
                var act = cellsOf.Where(c => c.Persistent.Concat(c.Temporary).Any(r => r is IPlacedNpcGetter)).Select(c => c.Grid!.Point).ToList();
                foreach (var (what, l) in new[] { ("navmesh", nav), ("actors", act) })
                    if (l.Count > 0)
                        Console.WriteLine($"WORLD\t{m.ModKey.FileName}\t{w.EditorID}\t{what} cells {l.Count}\tx {l.Min(p => p.X)}..{l.Max(p => p.X)}\ty {l.Min(p => p.Y)}..{l.Max(p => p.Y)}\tbeyond 64 on x: {l.Count(p => Math.Abs(p.X) > 64)}\ton y: {l.Count(p => Math.Abs(p.Y) > 64)}");
            }

        // DOOR: load doors (a teleport) in interiors: how many carry a navmesh door link (XNDP)
        foreach (var (_, (r, cell)) in placed)
            if (r is IPlacedObjectGetter o && o.TeleportDestination is { } td && !td.Door.IsNull && cells.ContainsKey(cell))
                Add($"DOOR interior load door {(o.NavigationDoorLink is { } nl && !nl.NavMesh.IsNull ? "with" : "without")} a navmesh door link");

        foreach (var (k, v) in sum) Console.WriteLine($"SUM\t{k}\t{v}");
        return 0;
    }
}
