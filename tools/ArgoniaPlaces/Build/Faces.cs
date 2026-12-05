// The face bake's own plugin (docs/design/appearances.md section 5):
//   faces <places.esp> <out.esp>
// A copy of the places plugin, under the same name and with the same form ids, that holds only its people's faces:
// each person with race, head parts, hair colour, skin, tint layers, morphs, face parts, height and weight, and every
// head part, texture set, colour and form list of the plugin. Everything else (inventory, packages, factions,
// outfits, scripts, the world's records) is left out, so the Creation Kit loads it without ArgoniaNewWorld.esm, whose
// references overflow the kit's handle table and stall it at loading. FaceGen names its files by the person's form id
// without the load index, so the files baked from this copy are the places plugin's own. Fails when a kept field
// still points into ArgoniaNewWorld.esm.
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Binary.Parameters;
using Mutagen.Bethesda.Skyrim;

static class Faces
{
    static readonly ModKey World = ModKey.FromFileName("ArgoniaNewWorld.esm");

    public static int Run(string inPath, string outPath)
    {
        using var src = SkyrimMod.CreateFromBinaryOverlay(inPath, SkyrimRelease.SkyrimSE);
        var mod = new SkyrimMod(src.ModKey, SkyrimRelease.SkyrimSE);
        foreach (var r in src.HeadParts) mod.HeadParts.Add(r.DeepCopy());
        foreach (var r in src.TextureSets) mod.TextureSets.Add(r.DeepCopy());
        foreach (var r in src.Colors) mod.Colors.Add(r.DeepCopy());
        foreach (var r in src.FormLists) mod.FormLists.Add(r.DeepCopy());
        foreach (var r in src.Races) mod.Races.Add(r.DeepCopy());
        foreach (var r in src.Classes) mod.Classes.Add(r.DeepCopy());
        int n = 0;
        foreach (var s in src.Npcs)
        {
            if (s.Configuration.Flags.HasFlag(NpcConfiguration.Flag.IsCharGenFacePreset))
            { Console.Error.WriteLine($"faces: {s.FormKey} {s.EditorID} is a character-creation preset: the kit bakes no face for it (rebuild the plugin)"); return 1; }
            var o = s.DeepCopy();
            o.Items = null; o.Packages.Clear(); o.Factions.Clear(); o.Perks = null; o.ActorEffect = null;
            o.VirtualMachineAdapter = null; o.DefaultOutfit.Clear(); o.SleepingOutfit.Clear(); o.CombatStyle.Clear();
            o.Keywords = null; o.DeathItem.Clear(); o.SpectatorOverridePackageList.Clear();
            o.ObserveDeadBodyOverridePackageList.Clear(); o.GuardWarnOverridePackageList.Clear();
            o.CombatOverridePackageList.Clear(); o.DefaultPackageList.Clear(); o.CrimeFaction.Clear();
            o.GiftFilter.Clear(); o.Voice.Clear(); o.AttackRace.Clear(); o.Sound = null;
            o.Attacks.Clear();  // an attack names its spell (a KotM creature base's disease), which a face bake never needs
            o.Template.Clear(); o.Configuration.TemplateFlags = 0;
            mod.Npcs.Add(o); n++;
        }
        // what the kept records point at in the plugin is kept too (a race's skin, its armour addons ...)
        var all = src.EnumerateMajorRecords().ToDictionary(r => r.FormKey);
        var own = mod.EnumerateMajorRecords().Select(r => r.FormKey).ToHashSet();
        for (var more = true; more;)
        {
            more = false;
            foreach (var fk in mod.EnumerateMajorRecords().SelectMany(r => r.EnumerateFormLinks()).Select(l => l.FormKey)
                         .Where(k => k.ModKey == src.ModKey && !own.Contains(k)).Distinct().ToList())
            {
                if (!all.TryGetValue(fk, out var r)) continue;
                switch (r)
                {
                    case IArmorGetter a: mod.Armors.Add(a.DeepCopy()); break;
                    case IArmorAddonGetter a: mod.ArmorAddons.Add(a.DeepCopy()); break;
                    case IVoiceTypeGetter a: mod.VoiceTypes.Add(a.DeepCopy()); break;
                    default: continue;
                }
                own.Add(fk); more = true;
            }
        }
        var bad = mod.EnumerateMajorRecords().SelectMany(r => r.EnumerateFormLinks().Where(l => l.FormKey.ModKey == World
                || (l.FormKey.ModKey == src.ModKey && !own.Contains(l.FormKey)))
            .Select(l => $"{r.FormKey} {r.EditorID} -> {l.FormKey}")).ToList();
        foreach (var b in bad.Take(20)) Console.Error.WriteLine($"faces: still points into the world or at a record left out: {b}");
        if (bad.Count > 0) { Console.Error.WriteLine($"faces: {bad.Count} links into {World} or at records left out"); return 1; }
        mod.WriteToBinary(outPath, new BinaryWriteParameters { MastersListOrdering = new MastersListOrderingByLoadOrder(src.ModHeader.MasterReferences.Select(m => m.Master).ToArray()) });
        Console.WriteLine($"faces: {n} people, {mod.HeadParts.Count} head parts, {mod.TextureSets.Count} texture sets -> {outPath}");
        return 0;
    }
}
