// A place's own foes (its foes.jsonl, planned by tools/places/foes.py): the dead, beasts and guardians that stand in
// its rooms or on its ground as placed references of bases of ours. Each base is a copy of a held creature that keeps
// what it looks, sounds and fights like, at one fixed level with fixed gear (decision 0035), hostile to the player and
// at peace with the place's other foes through one faction of the place.
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Strings;
using Noggog;

static class Foes
{
    /// The record a templated actor takes one group of its values from: itself, or the end of the chain its flag
    /// follows. A chain that reaches a levelled list has no one record.
    public static INpcGetter Holder(INpcGetter n, NpcConfiguration.TemplateFlag part, ILinkCache cache)
    {
        var cur = n;
        for (var depth = 0; depth < 16; depth++)
        {
            if (cur.Template.IsNull || !cur.Configuration.TemplateFlags.HasFlag(part)) return cur;
            if (!cache.TryResolve<INpcGetter>(cur.Template.FormKey, out var t))
                throw new InvalidDataException($"{n.EditorID ?? C.Key(n.FormKey)} takes its {part} from the levelled list {C.Key(cur.Template.FormKey)}: no source for a foe (decision 0035)");
            cur = t;
        }
        return cur;
    }

    /// What a creature is, for choosing one: `foeread <plugin:id>...`.
    public static int Read(string[] keys)
    {
        var cache = C.Cache(Write.Masters.Concat(keys.Select(k => k[..k.LastIndexOf(':')])).Distinct().ToArray());
        foreach (var k in keys)
        {
            if (!cache.TryResolve<INpcGetter>(C.Fk(k), out var n)) { Console.WriteLine($"{k}: not held"); continue; }
            INpcGetter st, inv, ai, sp;
            try
            {
                st = Holder(n, NpcConfiguration.TemplateFlag.Stats, cache); inv = Holder(n, NpcConfiguration.TemplateFlag.Inventory, cache);
                ai = Holder(n, NpcConfiguration.TemplateFlag.AIData, cache); sp = Holder(n, NpcConfiguration.TemplateFlag.SpellList, cache);
                Holder(n, NpcConfiguration.TemplateFlag.Traits, cache);
            }
            catch (InvalidDataException e) { Console.WriteLine($"{k}: {e.Message}"); continue; }
            string Ed(FormKey f) => cache.TryResolve<IMajorRecordGetter>(f, out var r) ? $"{r.EditorID}[{C.Key(f)}]" : C.Key(f);
            Console.WriteLine($"{k} {n.EditorID} \"{n.Name}\" template {(n.Template.IsNull ? "none" : Ed(n.Template.FormKey))} ({n.Configuration.TemplateFlags}); level "
                + (st.Configuration.Level is INpcLevelGetter l ? l.Level.ToString() : "scales with the player")
                + $", health {st.PlayerSkills?.Health} offset {st.Configuration.HealthOffset}, race {Ed(n.Race.FormKey)}, class {Ed(st.Class.FormKey)}, flags {n.Configuration.Flags}"
                + $"\n   ai {ai.AIData.Aggression}/{ai.AIData.Confidence}/{ai.AIData.Assistance}, style {Ed(n.CombatStyle.FormKey)}, voice {Ed(n.Voice.FormKey)}, factions {string.Join(" ", n.Factions.Select(f => Ed(f.Faction.FormKey)))}"
                + $"\n   carries {string.Join(" ", (inv.Items ?? new List<IContainerEntryGetter>()).Select(i => $"{Ed(i.Item.Item.FormKey)}x{i.Item.Count}"))}; wears {string.Join(" ", cache.TryResolve<IOutfitGetter>(inv.DefaultOutfit.FormKey, out var o) ? (o.Items ?? new List<IFormLinkGetter<IOutfitTargetGetter>>()).Select(i => Ed(i.FormKey)) : new[] { "nothing" })}; death {Ed(n.DeathItem.FormKey)}"
                + $"\n   spells {string.Join(" ", (sp.ActorEffect ?? new List<IFormLinkGetter<ISpellRecordGetter>>()).Select(i => Ed(i.FormKey)))}; scripts {string.Join(" ", n.VirtualMachineAdapter?.Scripts.Select(s => s.Name) ?? Array.Empty<string>())}; packages {string.Join(" ", n.Packages.Select(p => Ed(p.FormKey)))}; skin {Ed(n.WornArmor.FormKey)}, size {n.Height}");
        }
        return 0;
    }

    static string? S(JsonElement e, string k) => e.TryGetProperty(k, out var v) && v.ValueKind == JsonValueKind.String ? v.GetString() : null;

    /// The source base, from a master, the world file or the plugin of a mod we hold.
    static (INpcGetter Npc, ILinkCache Cache) Source(Write.Ctx ctx, string key)
    {
        var fk = C.Fk(key);
        if (fk.ModKey == ctx.Mod.ModKey) throw new InvalidDataException($"{key} is ours: not a source");
        var file = fk.ModKey == ctx.World.ModKey ? ctx.World : People.Cache.TryResolve<INpcGetter>(fk, out _) ? null : ctx.Fc.Plugin(fk.ModKey.FileName);
        var cache = file is null ? People.Cache : new ISkyrimModGetter[] { C.Open("Skyrim.esm"), C.Open("Update.esm"), C.Open("Dawnguard.esm"), C.Open("Dragonborn.esm"), file }.ToImmutableLinkCache();
        if (!cache.TryResolve<INpcGetter>(fk, out var n)) throw new InvalidDataException($"{key}: no creature of {fk.ModKey.FileName}");
        return (n, cache);
    }

    public static void Build(Write.Ctx ctx, JsonElement foes, Dictionary<string, Cell> interiors)
    {
        var mod = ctx.Mod;
        var fac = foes.GetProperty("faction");
        // at peace with itself, as Skyrim's bandits and beasts are: the place's dead and its beasts fight the player, not each other
        var faction = new Faction(C.Fk(fac.GetProperty("fk").GetString()!), C.Rel)
        {
            EditorID = fac.GetProperty("edid").GetString(), Name = new TranslatedString(Language.English, fac.GetProperty("name").GetString()),
        };
        faction.Relations.Add(new Relation { Target = new FormLink<IRelatableGetter>(faction.FormKey), Reaction = CombatReaction.Ally });
        mod.Factions.Add(faction);
        foreach (var n in foes.GetProperty("npcs").EnumerateArray()) mod.Npcs.Add(Base(ctx, n, faction.FormKey));
        foreach (var a in foes.GetProperty("actors").EnumerateArray())
        {
            var o = new PlacedNpc(C.Fk(a.GetProperty("fk").GetString()!), C.Rel) { MajorRecordFlagsRaw = 0x400 };
            o.Base.SetTo(C.Fk(a.GetProperty("base").GetString()!));
            var p = a.GetProperty("pos"); var r = a.GetProperty("rot");
            o.Placement = new Placement { Position = new P3Float((float)p[0].GetDouble(), (float)p[1].GetDouble(), (float)p[2].GetDouble()),
                Rotation = new P3Float((float)r[0].GetDouble(), (float)r[1].GetDouble(), (float)r[2].GetDouble()) };
            var space = a.GetProperty("space").GetString()!;
            if (space == "exterior") C.World(mod.Worldspaces, People.WorldEdid, mod.ModKey.FileName).TopCell!.Persistent.Add(o);
            else interiors[space].Persistent.Add(o);
        }
    }

    static Npc Base(Write.Ctx ctx, JsonElement n, FormKey faction)
    {
        var (src, cache) = Source(ctx, S(n, "from")!);
        if (Holder(src, NpcConfiguration.TemplateFlag.Traits, cache) != src)
            throw new InvalidDataException($"{S(n, "id")}: {C.Key(src.FormKey)} takes its looks from a template; give that one as base_from");
        var o = (Npc)src.Duplicate(C.Fk(S(n, "fk")!));
        o.EditorID = S(n, "edid");
        o.Name = new TranslatedString(Language.English, S(n, "name")); o.ShortName = null;
        // each group of values the source takes from its template is written into ours, which then has no template
        var st = Holder(src, NpcConfiguration.TemplateFlag.Stats, cache).DeepCopy();
        o.PlayerSkills = st.PlayerSkills; o.Class.SetTo(st.Class);
        (o.Configuration.HealthOffset, o.Configuration.MagickaOffset, o.Configuration.StaminaOffset, o.Configuration.SpeedMultiplier)
            = (st.Configuration.HealthOffset, st.Configuration.MagickaOffset, st.Configuration.StaminaOffset, st.Configuration.SpeedMultiplier);
        var sp = Holder(src, NpcConfiguration.TemplateFlag.SpellList, cache).DeepCopy(); o.ActorEffect = sp.ActorEffect; o.Perks = sp.Perks;
        var ai = Holder(src, NpcConfiguration.TemplateFlag.AIData, cache).DeepCopy(); o.AIData = ai.AIData; o.CombatStyle.SetTo(ai.CombatStyle);
        var pk = Holder(src, NpcConfiguration.TemplateFlag.AIPackages, cache).DeepCopy();
        var iv = Holder(src, NpcConfiguration.TemplateFlag.Inventory, cache).DeepCopy(); o.Items = iv.Items; o.DefaultOutfit.SetTo(iv.DefaultOutfit);
        var kw = Holder(src, NpcConfiguration.TemplateFlag.Keywords, cache).DeepCopy(); o.Keywords = kw.Keywords;
        o.AttackRace.SetTo(Holder(src, NpcConfiguration.TemplateFlag.AttackData, cache).AttackRace);
        o.Template.Clear(); o.Configuration.TemplateFlags = 0;
        o.Configuration.Flags &= ~(NpcConfiguration.Flag.Unique | NpcConfiguration.Flag.Essential | NpcConfiguration.Flag.Protected | NpcConfiguration.Flag.IsCharGenFacePreset);
        o.Configuration.Level = new NpcLevel { Level = (short)n.GetProperty("level").GetInt32() };
        if (n.TryGetProperty("height", out var h) && h.ValueKind == JsonValueKind.Number) o.Height = (float)h.GetDouble();
        var calm = n.TryGetProperty("calm", out var cm) && cm.ValueKind == JsonValueKind.True;     // a frog: its own nature, in its own factions
        if (calm) { var fc = Holder(src, NpcConfiguration.TemplateFlag.Factions, cache).DeepCopy(); o.Factions.Clear(); o.Factions.AddRange(fc.Factions); }
        else
        {
            o.AIData.Aggression = Aggression.VeryAggressive; o.AIData.Confidence = Confidence.Foolhardy; o.AIData.Assistance = Assistance.HelpsAllies;
            o.AIData.AggroRadiusBehavior = false;
            o.Factions.Clear(); o.Factions.Add(new RankPlacement { Faction = new FormLink<IFactionGetter>(faction), Rank = 0 });
        }
        o.CrimeFaction.Clear();
        // its idle life is the source's, but for an ambush's, which waits on a script and markers it does not have here
        var ambush = src.VirtualMachineAdapter?.Scripts.Any(s => s.Name.Equals("masterambushscript", StringComparison.OrdinalIgnoreCase)) == true;
        o.Packages.Clear(); if (!ambush) o.Packages.AddRange(pk.Packages);
        // of its scripts only the ghost's own (its glow, its end as a pool of ectoplasm); a mod's quest scripts stay out
        if (o.VirtualMachineAdapter is { } vm)
        {
            vm.Scripts.RemoveAll(s => !s.Name.Equals("defaultGhostScript", StringComparison.OrdinalIgnoreCase));
            if (vm.Scripts.Count == 0) o.VirtualMachineAdapter = null;
        }
        if (n.TryGetProperty("spells", out var sps) && sps.ValueKind == JsonValueKind.Array)
        {
            var keep = sps.EnumerateArray().Select(e => C.Fk(e.GetString()!)).ToHashSet();
            o.ActorEffect?.RemoveAll(s => !keep.Contains(s.FormKey));
            if ((o.ActorEffect?.Count ?? 0) != keep.Count) throw new InvalidDataException($"{S(n, "id")}: a spell of its row is not one of {C.Key(src.FormKey)}'s");
        }
        // what it carries is its row's, so its weapon and its pay are fixed; nothing more falls from it
        o.DeathItem.Clear();
        o.Items = new ExtendedList<ContainerEntry>(n.GetProperty("carries").EnumerateArray().Select(e => new ContainerEntry
            { Item = new ContainerItem { Item = new FormLink<IItemGetter>(ctx.Link(e[0].GetString()!)), Count = e[1].GetInt32() } }));
        if (n.TryGetProperty("bare", out var b) && b.ValueKind == JsonValueKind.True) o.DefaultOutfit.Clear();
        if (S(n, "outfit") is { } of) o.DefaultOutfit.SetTo(ctx.Link(of));
        ctx.Localize(o);
        return o;
    }
}
