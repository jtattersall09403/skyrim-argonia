using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

// precedentstudy <Skyrim.esm>: the Skyrim.esm precedents the approved blocks are built to (docs/design/blocks.md, "How each approved
// block is built"): a quest's alias scripts with their properties (MG01's spell test, DGIntimidateQuest's brawl), the
// set-stage trigger boxes (their bases, box sizes and properties), the word walls' activator and its script, and the
// fade image spaces.
static class PrecedentStudy
{
    static string Props(IScriptEntryGetter s) => string.Join(", ", s.Properties.Select(p => p switch
    {
        IScriptObjectPropertyGetter o => $"{p.Name}={o.Object.FormKey}",
        IScriptIntPropertyGetter i => $"{p.Name}={i.Data}",
        IScriptFloatPropertyGetter f => $"{p.Name}={f.Data}",
        IScriptBoolPropertyGetter b => $"{p.Name}={b.Data}",
        IScriptStringPropertyGetter t => $"{p.Name}='{t.Data}'",
        _ => p.Name,
    }));

    public static void Run(string esm)
    {
        var mod = SkyrimMod.CreateFromBinaryOverlay(esm, SkyrimRelease.SkyrimSE, Survey.NoStrings);
        foreach (var edid in new[] { "MG01", "MG01Pt2", "DGIntimidateQuest", "MQ101", "MQ102", "MQ102A", "MQ104", "MQ105" })
        {
            var q = mod.Quests.FirstOrDefault(x => x.EditorID == edid);
            if (q == null) { Console.WriteLine($"{edid}: none"); continue; }
            Console.WriteLine($"{edid} {q.FormKey} priority {q.Priority} flags {q.Flags} scripts: {string.Join("; ", q.VirtualMachineAdapter?.Scripts.Select(s => s.Name + "(" + Props(s) + ")") ?? [])}");
            var aliasScripts = q.VirtualMachineAdapter?.Aliases.ToDictionary(a => a.Property.Alias, a => a.Scripts) ?? [];
            foreach (var a in q.Aliases)
            {
                var sc = aliasScripts.TryGetValue((short)a.ID, out var l) ? string.Join("; ", l.Select(s => s.Name + "(" + Props(s) + ")")) : "";
                Console.WriteLine($"  alias {a.ID} {a.Name} flags {a.Flags} factions [{string.Join(",", a.Factions ?? [])}] spells [{string.Join(",", a.Spells ?? [])}] forced {a.ForcedReference?.FormKey} {sc}");
            }
        }
        var trig = mod.EnumerateMajorRecords<IPlacedObjectGetter>()
            .Select(r => (r, s: r.VirtualMachineAdapter?.Scripts.FirstOrDefault(s => s.Name.Equals("defaultSetStageTrigScript", StringComparison.OrdinalIgnoreCase))))
            .Where(x => x.s != null).ToList();
        Console.WriteLine($"set-stage trigger boxes: {trig.Count}; bases: {string.Join(", ", trig.GroupBy(t => t.r.Base.FormKey).OrderByDescending(g => g.Count()).Take(4).Select(g => $"{g.Key} x{g.Count()}"))}");
        foreach (var (r, s) in trig.Take(4))
            Console.WriteLine($"  {r.FormKey} base {r.Base.FormKey} box {r.Primitive?.Bounds} type {r.Primitive?.Type} color {r.Primitive?.Color} flags {r.MajorRecordFlagsRaw:X} props {Props(s!)}");
        foreach (var (r, s) in trig.Where(t => t.r.Base.FormKey == QuestForm.ZoneBase).Take(3))
            Console.WriteLine($"  box {r.FormKey} bounds {r.Primitive?.Bounds} type {r.Primitive?.Type} unknown {r.Primitive?.Unknown} flags {r.MajorRecordFlagsRaw:X} scale {r.Scale} props [{Props(s!)}]");
        if (mod.Activators.FirstOrDefault(a => a.FormKey == QuestForm.ZoneBase) is { } zb)
            Console.WriteLine($"  base {zb.EditorID} flags {zb.MajorRecordFlagsRaw:X} actflags {zb.Flags} bounds {zb.ObjectBounds?.First}..{zb.ObjectBounds?.Second} scripts {string.Join(",", zb.VirtualMachineAdapter?.Scripts.Select(x => x.Name) ?? [])}");
        // quests whose own scripts hold a message box with buttons (a choice shown from a stage fragment)
        var msgs = mod.Messages.Where(m => m.MenuButtons.Count >= 2).ToDictionary(m => m.FormKey);
        foreach (var q in mod.Quests.Where(q => q.VirtualMachineAdapter?.Scripts.Any(s => s.Properties.OfType<IScriptObjectPropertyGetter>().Any(p => msgs.ContainsKey(p.Object.FormKey))) == true).Take(6))
        {
            var s = q.VirtualMachineAdapter!.Scripts.First(s => s.Properties.OfType<IScriptObjectPropertyGetter>().Any(p => msgs.ContainsKey(p.Object.FormKey)));
            var p = s.Properties.OfType<IScriptObjectPropertyGetter>().First(p => msgs.ContainsKey(p.Object.FormKey));
            var m = msgs[p.Object.FormKey];
            Console.WriteLine($"choice: {q.EditorID} script {s.Name} (fragment file {q.VirtualMachineAdapter.FileName}) property {p.Name} = {m.EditorID} buttons {m.MenuButtons.Count}, with conditions {m.MenuButtons.Count(b => b.Conditions.Count > 0)}");
        }
        var props = trig.SelectMany(t => t.s!.Properties.Select(p => p.Name)).GroupBy(x => x, StringComparer.OrdinalIgnoreCase);
        Console.WriteLine($"  property names: {string.Join(", ", props.Select(g => $"{g.Key} x{g.Count()}"))}");
        var acts = mod.Activators.ToDictionary(a => a.FormKey);
        foreach (var b in trig.Select(t => t.r.Base.FormKey).Distinct().Take(3))
            if (acts.TryGetValue(b, out var a)) Console.WriteLine($"  base {b} {a.EditorID} model {a.Model?.File}");
        foreach (var a in mod.Activators.Where(a => (a.EditorID ?? "").Contains("WordWall", StringComparison.OrdinalIgnoreCase)).Take(8))
            Console.WriteLine($"word wall activator {a.FormKey} {a.EditorID} model {a.Model?.File} scripts {string.Join("; ", a.VirtualMachineAdapter?.Scripts.Select(s => s.Name + "(" + Props(s) + ")") ?? [])}");
        foreach (var e in mod.EffectShaders.Where(a => (a.EditorID ?? "").Contains("Word", StringComparison.OrdinalIgnoreCase) || (a.EditorID ?? "").Contains("Absorb", StringComparison.OrdinalIgnoreCase)).Take(8))
            Console.WriteLine($"effect shader {e.FormKey} {e.EditorID}");
        foreach (var i in mod.ImageSpaceAdapters.Where(a => (a.EditorID ?? "").Contains("Fade", StringComparison.OrdinalIgnoreCase)).Take(10))
            Console.WriteLine($"image space modifier {i.FormKey} {i.EditorID}");
        foreach (var sd in mod.SoundDescriptors.Where(a => (a.EditorID ?? "").Contains("WordWall", StringComparison.OrdinalIgnoreCase) || (a.EditorID ?? "").Contains("Greybeard", StringComparison.OrdinalIgnoreCase) || (a.EditorID ?? "").Contains("LearnWord", StringComparison.OrdinalIgnoreCase)).Take(12))
            Console.WriteLine($"sound descriptor {sd.FormKey} {sd.EditorID}");
        foreach (var sm in mod.SoundMarkers.Where(a => (a.EditorID ?? "").Contains("WordWall", StringComparison.OrdinalIgnoreCase) || (a.EditorID ?? "").Contains("Word", StringComparison.OrdinalIgnoreCase)).Take(12))
            Console.WriteLine($"sound marker {sm.FormKey} {sm.EditorID} {sm.SoundDescriptor.FormKey}");
        foreach (var a in mod.Activators.Where(a => a.EditorID is "WordWallTrigger" or "WordWallTriggerActivator" || (a.VirtualMachineAdapter?.Scripts.Any(s => s.Name.Contains("WordWall", StringComparison.OrdinalIgnoreCase)) ?? false)).Take(5))
            Console.WriteLine($"word wall trigger {a.FormKey} {a.EditorID} scripts {string.Join("; ", a.VirtualMachineAdapter!.Scripts.Select(s => s.Name + "(" + Props(s) + ")"))}");
        foreach (var f in mod.Factions.Where(a => a.EditorID is "DGIntimidateFaction")) Console.WriteLine($"faction {f.FormKey} {f.EditorID}");
        foreach (var fl in mod.FormLists.Where(a => a.EditorID is "VoicesBrawling")) Console.WriteLine($"formlist {fl.FormKey} {fl.EditorID} {fl.Items.Count}");
    }
}
