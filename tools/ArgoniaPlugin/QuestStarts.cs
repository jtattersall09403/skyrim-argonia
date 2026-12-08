using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

// queststarts <plugin> <load order...>: will each ARG_ quest of the plugin start? The engine refuses to start a quest
// while any alias that is not Optional cannot fill, and then leaves every alias empty and the quest stopped. Each such
// alias must fill from what the plugin loads with: a forced ref that exists as a placed ref; a created ref whose base
// exists and whose spot (the alias or the placed ref it is created at) fills; a unique actor with a placed ref.
static class QuestStarts
{
    public static int Run(string[] a)
    {
        var mods = a.Select(p => (ISkyrimModGetter)SkyrimMod.CreateFromBinaryOverlay(p, SkyrimRelease.SkyrimSE, Survey.NoStrings)).ToList();
        var esp = mods[0];
        var order = mods.Skip(1).Append(esp).ToList();
        // the player (000014, PlayerRef) is the engine's own reference, in no plugin's records, and always fills a
        // forced alias (a timer's alias on the player, ARG_AliasEffects)
        var placed = new HashSet<FormKey> { QuestForm.Player };
        var disabled = new Dictionary<FormKey, string>();
        var persistent = new HashSet<FormKey> { QuestForm.Player };   // a forced ref must be persistent (the player always is): a temporary one exists only while its cell is loaded   // the winning record: initially disabled, or under an enable parent
        var placedBases = new HashSet<FormKey>();
        var bases = new HashSet<FormKey>();
        var cellOf = new Dictionary<FormKey, FormKey>();
        var cellOwners = new Dictionary<FormKey, ModKey>();   // the plugin that first defines each cell
        foreach (var m in order)
        {
            foreach (var cg in m.EnumerateMajorRecords<ICellGetter>())
            {
                cellOwners.TryAdd(cg.FormKey, m.ModKey);
                foreach (var r in cg.Temporary.Concat(cg.Persistent)) cellOf[r.FormKey] = cg.FormKey;
            }
            foreach (var r in m.EnumerateMajorRecords<IPlacedGetter>())
            {
                placed.Add(r.FormKey);
                var why = (r.MajorRecordFlagsRaw & 0x800) != 0 ? "initially disabled"
                    : r.EnableParent is { } ep && !ep.Reference.IsNull ? $"enabled by its parent {ep.Reference.FormKey}{(ep.Flags.HasFlag(EnableParent.Flag.SetEnableStateToOppositeOfParent) ? " (the opposite of it)" : "")}" : null;
                if (why != null) disabled[r.FormKey] = why; else disabled.Remove(r.FormKey);
                if ((r.MajorRecordFlagsRaw & 0x400) != 0) persistent.Add(r.FormKey); else persistent.Remove(r.FormKey);
                if (r is IPlacedNpcGetter n) placedBases.Add(n.Base.FormKey);
                if (r is IPlacedObjectGetter o) placedBases.Add(o.Base.FormKey);
            }
            foreach (var r in m.EnumerateMajorRecords<IMajorRecordGetter>()) bases.Add(r.FormKey);
        }
        var bad = 0;
        if (Environment.GetEnvironmentVariable("QS_VMAD") is { } vq)
            foreach (var q in esp.Quests.Where(q => q.EditorID == vq))
                foreach (var sc in q.VirtualMachineAdapter?.Scripts ?? [])
                    foreach (var pr in sc.Properties) Console.WriteLine($"{q.EditorID} {sc.Name}.{pr.Name}: {pr.GetType().Name.Replace("BinaryOverlay", "")} n={(pr is IScriptIntListPropertyGetter il ? il.Data.Count : pr is IScriptObjectListPropertyGetter ol ? ol.Objects.Count : pr is IScriptFloatListPropertyGetter fl ? fl.Data.Count : -1)}");
        if (Environment.GetEnvironmentVariable("QS_SHARE") is { } sq)
        {
            var mine = order.SelectMany(m => m.Quests).Where(q => q.EditorID == sq).SelectMany(q => q.Aliases).Select(x => x.ForcedReference.FormKey).Where(f => !f.IsNull).ToHashSet();
            foreach (var m in order) foreach (var q in m.Quests.Where(q => q.EditorID != sq))
                foreach (var al in q.Aliases.Where(x => mine.Contains(x.ForcedReference.FormKey)))
                    Console.WriteLine($"shared {al.ForcedReference.FormKey} by {q.EditorID} ({m.ModKey}) alias {al.Name} flags={al.Flags} questflags={q.Flags}");
        }
        if (Environment.GetEnvironmentVariable("QS_DUMP") is { } dq)
            foreach (var q in esp.Quests.Where(q => q.EditorID == dq))
            {
                Console.WriteLine($"{q.EditorID} flags={q.Flags} conds={q.DialogConditions.Count}/{q.EventConditions.Count} event={q.Event}");
                foreach (var al in q.Aliases) Console.WriteLine($"  {al.ID} {al.Type} {al.Name} flags={al.Flags} forced={al.ForcedReference.FormKey} create={al.CreateReferenceToObject?.Object.FormKey} conds={al.Conditions.Count} loc={al.SpecificLocation.FormKey} ext={al.External?.Quest.FormKey}");
            }
        foreach (var q in esp.Quests.Where(q => (q.EditorID ?? "").StartsWith("ARG_")))
        {
            var refs = q.Aliases.Where(x => x.Type == QuestAlias.TypeEnum.Reference).ToDictionary(x => (int)x.ID);
            var fillAt = q.Aliases.Select((x, i) => (x.ID, i)).GroupBy(x => x.ID).ToDictionary(g => g.Key, g => g.First().i);
            string? Why(IQuestAliasGetter al, int depth)
            {
                if (depth > 8) return "a loop of created-at aliases";
                if (!al.ForcedReference.IsNull)
                {
                    var f = al.ForcedReference.FormKey;
                    if (!placed.Contains(f)) return $"its forced ref {f} is not in the plugins it loads with";
                    if (cellOf.TryGetValue(f, out var cf) && cellOwners.TryGetValue(cf, out var om) && om == f.ModKey && f.ModKey != cf.ModKey)
                        return $"its forced ref {f} stands in cell {cf}, which only its own plugin defines";
                    if (Environment.GetEnvironmentVariable("QS_CELLS") != null) Console.WriteLine($"  {al.Name} {f} in cell {(cellOf.TryGetValue(f, out var c2) ? c2 + " first in " + cellOwners.GetValueOrDefault(c2) : "?")}");
                    if (!persistent.Contains(f)) return $"its forced ref {f} is not persistent, so it does not exist while its cell is not loaded";
                    // a forced ref that is disabled when the quest starts does not fill unless the alias allows it
                    if (disabled.TryGetValue(f, out var d) && !(al.Flags ?? 0).HasFlag(QuestAlias.Flag.AllowDisabled))
                        return $"its forced ref {f} is {d}, and the alias does not allow a disabled ref";
                    return null;
                }
                if (al.CreateReferenceToObject is { } cr)
                {
                    if (!bases.Contains(cr.Object.FormKey)) return $"it creates {cr.Object.FormKey}, which is in no plugin";
                    // the game fills a quest's aliases in their order: an alias created in another alias needs that one
                    // filled already, so it must come after it
                    if (cr.AliasID is { } before && refs.TryGetValue(before, out var hold) && fillAt[hold.ID] > fillAt[al.ID])
                        return $"it is created in alias {hold.Name}, which comes after it, so that one is still empty when it fills";
                    if (cr.AliasID is { } at && refs.TryGetValue(at, out var spot) && Why(spot, depth + 1) is { } sw)
                        return $"it is created at alias {spot.Name}, which cannot fill: {sw}";
                    return null;
                }
                if (!al.UniqueActor.IsNull)
                    return placedBases.Contains(al.UniqueActor.FormKey) ? null : $"its unique actor {al.UniqueActor.FormKey} has no placed ref";
                if (al.FindMatchingRefNearAlias is { } near && near.AliasID is { } nid && refs.TryGetValue(nid, out var up))
                    return Why(up, depth + 1) is { } w ? $"it is found near alias {up.Name}, which cannot fill: {w}" : null;
                return null;
            }
            foreach (var al in refs.Values)
            {
                if ((al.Flags ?? 0).HasFlag(QuestAlias.Flag.Optional)) continue;
                if (Why(al, 0) is { } why) { bad++; Console.WriteLine($"queststarts {q.EditorID}: alias {al.Name} cannot fill, so the quest will not start: {why}"); }
            }
        }
        // every script property of ours: its type is the one its source declares, and an array is never written empty (the
        // game refuses an empty array at load and leaves the property None)
        var decl = new Dictionary<(string, string), string>();
        foreach (var f in Directory.Exists("papyrus") ? Directory.GetFiles("papyrus", "*.psc") : [])
            foreach (var m in System.Text.RegularExpressions.Regex.Matches(File.ReadAllText(f), @"^\s*(\w+(?:\[\])?)\s+Property\s+(\w+)", System.Text.RegularExpressions.RegexOptions.Multiline | System.Text.RegularExpressions.RegexOptions.IgnoreCase).Cast<System.Text.RegularExpressions.Match>())
                decl[(Path.GetFileNameWithoutExtension(f).ToLowerInvariant(), m.Groups[2].Value.ToLowerInvariant())] = m.Groups[1].Value.ToLowerInvariant();
        static string Kind(IScriptPropertyGetter p) => p switch
        {
            IScriptIntListPropertyGetter => "int[]", IScriptFloatListPropertyGetter => "float[]", IScriptStringListPropertyGetter => "string[]",
            IScriptBoolListPropertyGetter => "bool[]", IScriptObjectListPropertyGetter => "object[]", IScriptIntPropertyGetter => "int",
            IScriptFloatPropertyGetter => "float", IScriptStringPropertyGetter => "string", IScriptBoolPropertyGetter => "bool",
            IScriptObjectPropertyGetter => "object", _ => "?",
        };
        static bool Empty(IScriptPropertyGetter p) => p switch
        {
            IScriptIntListPropertyGetter l => l.Data.Count == 0, IScriptFloatListPropertyGetter l => l.Data.Count == 0,
            IScriptStringListPropertyGetter l => l.Data.Count == 0, IScriptBoolListPropertyGetter l => l.Data.Count == 0,
            IScriptObjectListPropertyGetter l => l.Objects.Count == 0, _ => false,
        };
        var props = 0;
        foreach (var rec in esp.EnumerateMajorRecords<IMajorRecordGetter>())
        {
            var vm = (rec as IHaveVirtualMachineAdapterGetter)?.VirtualMachineAdapter;
            foreach (var sc in vm?.Scripts ?? [])
                foreach (var pr in sc.Properties)
                {
                    props++;
                    if (Empty(pr)) { bad++; Console.WriteLine($"queststarts {rec.EditorID ?? rec.FormKey.ToString()} ({rec.GetType().Name.Replace("BinaryOverlay", "")}): {sc.Name}.{pr.Name} is an empty array, which the game refuses at load"); }
                    if (decl.TryGetValue((sc.Name.ToLowerInvariant(), pr.Name.ToLowerInvariant()), out var d))
                    {
                        var want = d.EndsWith("[]") ? (d is "int[]" or "float[]" or "string[]" or "bool[]" ? d : "object[]") : (d is "int" or "float" or "string" or "bool" ? d : "object");
                        if (Kind(pr) != want) { bad++; Console.WriteLine($"queststarts {rec.EditorID ?? rec.FormKey.ToString()}: {sc.Name}.{pr.Name} is written as {Kind(pr)}, but {sc.Name}.psc declares {d}"); }
                    }
                }
        }
        Console.WriteLine($"queststarts: {props} script properties read against papyrus/*.psc");
        Console.WriteLine($"queststarts: {esp.Quests.Count(q => (q.EditorID ?? "").StartsWith("ARG_"))} quest(s), {bad} alias(es) that stop a start");
        return bad == 0 ? 0 : 1;
    }
}
