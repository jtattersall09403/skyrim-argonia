// The face bake's own plugin (docs/design/appearances.md section 5):
//   faces <places.esp> <out.esp|-> <world.esm>      (- : the selection and the link check alone, nothing written)
// A copy of the places plugin, under the same name and with the same form ids, that holds only its people's faces:
// each person with race, head parts, hair colour, skin, tint layers, morphs, face parts, height and weight, and every
// head part, texture set, colour and form list of the plugin. Everything else (inventory, packages, factions,
// outfits, scripts, the world's records) is left out, so the Creation Kit loads it without ArgoniaNewWorld.esm, whose
// references overflow the kit's handle table and stall it at loading. FaceGen names its files by the person's form id
// without the load index, so the files baked from this copy are the places plugin's own. Fails when a kept field
// still points into ArgoniaNewWorld.esm.
// Only people are kept: an actor whose race lacks the FaceGen Head flag (RACE DATA flags, Race.Flag.FaceGenHead, as
// Skyrim.esm marks its playable and elder races and none of its creatures) has no face to bake and is left out, so a
// creature override of the plugin (a renamed world creature, ShownNames.cs) never reaches the kit.
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Binary.Parameters;
using Mutagen.Bethesda.Skyrim;

static class Faces
{
    static readonly ModKey World = ModKey.FromFileName("ArgoniaNewWorld.esm");

    /// A person has a face to bake: its race carries the FaceGen Head flag. The race is the plugin's own or resolved
    /// in the load order; an unresolved race is an error (null), never guessed.
    public static bool? IsPerson(INpcGetter npc, Func<FormKey, IRaceGetter?> race) =>
        race(npc.Race.FormKey) is { } r ? r.Flags.HasFlag(Race.Flag.FaceGenHead) : null;

    public static int Run(string inPath, string outPath, string worldPath)
    {
        using var src = SkyrimMod.CreateFromBinaryOverlay(inPath, SkyrimRelease.SkyrimSE);
        var cache = C.Cache(Write.Masters.Append(worldPath));
        IRaceGetter? RaceOf(FormKey k) => src.Races.TryGetValue(k, out var r) ? r : cache.TryResolve<IRaceGetter>(k, out var w) ? w : null;
        return Copy(src, outPath, RaceOf);
    }

    public static int Copy(ISkyrimModGetter src, string outPath, Func<FormKey, IRaceGetter?> raceOf)
    {
        var mod = new SkyrimMod(src.ModKey, SkyrimRelease.SkyrimSE);
        foreach (var r in src.HeadParts) mod.HeadParts.Add(r.DeepCopy());
        foreach (var r in src.TextureSets) mod.TextureSets.Add(r.DeepCopy());
        foreach (var r in src.Colors) mod.Colors.Add(r.DeepCopy());
        foreach (var r in src.FormLists) mod.FormLists.Add(r.DeepCopy());
        foreach (var r in src.Classes) mod.Classes.Add(r.DeepCopy());
        int n = 0, creatures = 0;
        foreach (var s in src.Npcs)
        {
            switch (IsPerson(s, raceOf))
            {
                case null: Console.Error.WriteLine($"faces: {s.FormKey} {s.EditorID}: its race {s.Race.FormKey} is in no file of the load order"); return 1;
                case false: creatures++; continue;
            }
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
        // what the kept records point at in the plugin is kept too (a person's race, its skin, its armour addons ...); a
        // race no person and no list has is a creature's and stays out (2026-12-23: four copied creature races named their
        // abilities and attack spells, which the bake leaves out, and no face was baked)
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
                    case IRaceGetter a: mod.Races.Add(FaceOf(a)); break;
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
        if (outPath == "-") { Console.WriteLine($"faces: {n} people to bake, {creatures} creatures left out; links checked, nothing written"); return 0; }
        mod.WriteToBinary(outPath, new BinaryWriteParameters { MastersListOrdering = new MastersListOrderingByLoadOrder(src.ModHeader.MasterReferences.Select(m => m.Master).ToArray()) });
        Console.WriteLine($"faces: {n} people ({creatures} creatures left out), {mod.HeadParts.Count} head parts, {mod.TextureSets.Count} texture sets -> {outPath}");
        return 0;
    }

    /// A race as a face bake needs it: without its abilities and attacks, which name spells the copy leaves out.
    static Race FaceOf(IRaceGetter r)
    {
        var o = r.DeepCopy();
        o.ActorEffect = null; o.Attacks.Clear();
        return o;
    }

    /// facestest: a creature override (race without FaceGen Head) is left out, a person is kept, and the link check passes.
    public static int Test()
    {
        var places = new SkyrimMod(ModKey.FromFileName("ArgoniaNWPlaces.esp"), SkyrimRelease.SkyrimSE);
        var world = new SkyrimMod(World, SkyrimRelease.SkyrimSE);
        var beast = world.Races.AddNew("TestCreatureRace");
        var skin = world.Armors.AddNew("TestCreatureSkin");
        beast.Skin.SetTo(skin);
        var folk = places.Races.AddNew("TestPersonRace"); folk.Flags = Race.Flag.FaceGenHead | Race.Flag.Playable;
        var creature = world.Npcs.AddNew("TestCreature"); creature.Race.SetTo(beast); creature.WornArmor.SetTo(skin);
        places.Npcs.Set((Npc)creature.DeepCopy());   // the override, as ShownNames.cs makes it
        var person = places.Npcs.AddNew("TestPerson"); person.Race.SetTo(folk);
        // a creature's race copied into the plugin, and a person's race with an ability and an attack of its own: neither
        // spell is in the bake's copy, and neither stops it
        var spell = places.Spells.AddNew("TestAbility");
        foreach (var race in new[] { places.Races.AddNew("TestCopiedCreatureRace"), folk })
        {
            race.ActorEffect = new() { spell };
            race.Attacks.Add(new Attack { AttackData = new AttackData { Spell = spell.ToLink<ISpellRecordGetter>() } });
        }
        IRaceGetter? RaceOf(FormKey k) => places.Races.TryGetValue(k, out var r) ? r : world.Races.TryGetValue(k, out var w) ? w : null;
        bool ok = IsPerson(creature, RaceOf) == false && IsPerson(person, RaceOf) == true && Copy(places, "-", RaceOf) == 0;
        var lost = places.Npcs.AddNew("TestLost"); lost.Race.SetTo(new FormKey(World, 0xFFF));
        ok &= IsPerson(lost, RaceOf) == null && Copy(places, "-", RaceOf) == 1;
        Console.WriteLine(ok ? "facestest: ok" : "facestest: FAILED");
        return ok ? 0 : 1;
    }
}
