using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Noggog;

// Alarm calls (docs/design/soundscape.md "Alarm calls"): when a predator is near the player and neither is in combat,
// the animals around it give their alarm, from the predator's side. Bethesda's cloak, measured in Skyrim.esm and the DLCs
// (`alarmstudy`): a constant ability holds a Cloak effect whose radius is its magnitude in feet; the cloak applies a spell
// to every actor in reach about once a second; that spell's effects carry conditions on the actor hit (DLC2Whirlwind:
// GetRandomPercent) and play sounds on it (the Vampire Lord's Night Cloak, DLC1BatsDmg: OnHit at the target); a cloak can
// apply a Script effect, not hostile, flagged NoHitEvent and Painless (DLC1FalmerHealerHealCheck). Ours:
//   - ANW_AlarmQuest (start-game enabled) gives the player the ability through its player alias (alias spells: no script);
//   - ANW_AlarmCloakAbility: one Cloak effect, radius from the spec, while the player is out of combat in our world;
//   - ANW_AlarmCall, the spell the cloak applies: per voice, an effect that plays the voice's call On Hit at the predator
//     (global ANW_AlarmCallScript 0, the default) or runs ANW_AlarmCall.psc to play it (the global at 1, the fallback),
//     each gated on the player's region (IsPlayerInRegion), the hours of its voice, the target's keyword ANW_AlarmPredator, the
//     target out of combat and alive, and no cooldown on the target; plus a cooldown effect (keyword
//     ANW_AlarmCooldown, the spec's seconds) so a predator standing near calls the alarm once per cooldown;
//   - ANW_AlarmPredator goes on every ecology actor whose kind is in the spec's predators (NewWorld.Ecology), and
//     ANW_AlarmPredatorAir on those in air_predators: the aerial voice (the seet) answers only them, the mobbing never;
//   - the hush: ANW_AlarmHushEffect in the call holds the global ANW_AlarmHush up for the spec's hush_s by the generic
//     ANW_GlobalForDuration script; the frog and insect layers' sound copies are gated on it (NewWorldAtmosphere).
// Ids: 0x090380 + i (the idspace row `soundscape`). Never levelled: nothing here reads the player's level.
static class NewWorldAlarm
{
    public const uint IdBase = 0x090380, IdEnd = 0x0903FF;
    public static JsonElement? Spec;                     // atmosphere.json "alarm" (soundscape.py spec)
    public static Dictionary<string, FormKey> SoundKeys = new();
    static Keyword? predator, air;
    static GlobalShort? hush;
    static readonly FormKey PlayerRef = FormKey.Factory("000014:Skyrim.esm");
    // a voice still waiting for its own piece plays the load order's nearest call
    static readonly Dictionary<string, (string plugin, string edid)> Fallback = new()
    {
        ["wetland"] = ("Skyrim.esm", "AMBBirdTreeFlyAwaySD"), ["canopy"] = ("Skyrim.esm", "AMBBirdTreeFlyAwaySD"),
        ["highland"] = ("Skyrim.esm", "AMBBirdTreeFlyAwaySD"), ["coast"] = ("Tropical Skyrim -- Birds.esp", "01BOSAudioSeagull"),
    };

    static FormKey K(SkyrimMod mod, uint i)
    {
        if (IdBase + i > IdEnd) throw new InvalidDataException("alarm: ids run out of their range");
        return new FormKey(mod.ModKey, IdBase + i);
    }

    // The keyword an ecology actor of a predator kind carries (called from NewWorld.Ecology for each actor).
    public static void Mark(SkyrimMod mod, Npc n, string kind)
    {
        if (Spec is not { } s || !s.GetProperty("predators").EnumerateArray().Any(p => p.GetString() == kind)) return;
        if (predator is null)
        {
            predator = new Keyword(K(mod, 0), SkyrimRelease.SkyrimSE) { EditorID = "ANW_AlarmPredator" };
            mod.Keywords.Add(predator);
        }
        n.Keywords ??= new();
        if (!n.Keywords.Any(k => k.FormKey == predator.FormKey)) n.Keywords.Add(predator.ToLink());
        // a predator that hunts from the air: the aerial voice (the seet) answers it, not the mobbing
        if (s.TryGetProperty("air_predators", out var ap) && ap.EnumerateArray().Any(p => p.GetString() == kind))
        {
            var a = Air(mod);
            if (!n.Keywords.Any(k => k.FormKey == a.FormKey)) n.Keywords.Add(a.ToLink());
        }
    }

    // The global the hushed soundscape layers are gated on (NewWorldAtmosphere): above 0 while an alarm's hush runs.
    public static GlobalShort HushGlobal(SkyrimMod mod)
    {
        if (hush is null) { hush = new GlobalShort(K(mod, 8), SkyrimRelease.SkyrimSE) { EditorID = "ANW_AlarmHush", Data = 0 }; mod.Globals.Add(hush); }
        return hush;
    }

    static Keyword Air(SkyrimMod mod)
    {
        if (air is null) { air = new Keyword(K(mod, 10), SkyrimRelease.SkyrimSE) { EditorID = "ANW_AlarmPredatorAir" }; mod.Keywords.Add(air); }
        return air;
    }

    public static int Attach(SkyrimMod mod, Worldspace ws, ForeignCopy fc)
    {
        if (Spec is not { } s) return 0;
        if (predator is null) { predator = new Keyword(K(mod, 0), SkyrimRelease.SkyrimSE) { EditorID = "ANW_AlarmPredator" }; mod.Keywords.Add(predator); }
        var cool = new Keyword(K(mod, 1), SkyrimRelease.SkyrimSE) { EditorID = "ANW_AlarmCooldown" };
        mod.Keywords.Add(cool);
        var sw = new GlobalShort(K(mod, 2), SkyrimRelease.SkyrimSE) { EditorID = "ANW_AlarmCallScript", Data = 0 };
        mod.Globals.Add(sw);
        var loc = mod.Regions.Where(r => r.EditorID?.StartsWith("ANW_Region_") == true)
            .ToDictionary(r => r.EditorID!["ANW_Region_".Length..].Replace("_", "-"), r => r.FormKey);
        var pieces = s.GetProperty("pieces");
        float cooldown = s.GetProperty("cooldown_s").GetSingle();

        var call = new Spell(K(mod, 5), SkyrimRelease.SkyrimSE)
        {
            EditorID = "ANW_AlarmCall", Type = SpellType.Spell, CastType = CastType.Concentration, TargetType = TargetType.Aimed,
            Flags = SpellDataFlag.NoAbsorbOrReflect | SpellDataFlag.IgnoreResistance, Effects = new(),
        };
        // the voices: day voices by region class, the night voice over every land voice's regions
        var voices = new List<(string voice, List<string> regions, float a, float b)>();
        var hours = s.GetProperty("hours");
        float H(string w, int i) => hours.GetProperty(w)[i].GetSingle();
        var land = new List<string>();
        List<string>? aerial = null;
        foreach (var v in s.GetProperty("voices").EnumerateObject())
        {
            var rs = v.Value.EnumerateArray().Select(x => x.GetString()!).Where(loc.ContainsKey).ToList();
            if (v.Name == "aerial") { aerial = rs; continue; }
            voices.Add((v.Name, rs, H("day", 0), H("day", 1)));
            if (v.Name != "coast") land.AddRange(rs);
        }
        voices.Add(("night", land, H("night", 0), H("night", 1)));
        if (aerial is not null) voices.Add(("aerial", aerial, H("day", 0), H("day", 1)));
        var airKw = Air(mod);
        uint i = 0x10;
        int made = 0;
        foreach (var (voice, regions, a, b) in voices)
        {
            if (regions.Count == 0) { i += 4; continue; }
            var pid = $"alarm-{voice}";
            bool ours = pieces.TryGetProperty(pid, out var pc) && !(pc.TryGetProperty("pending", out var pe) && pe.GetBoolean());
            if (!ours && !Fallback.ContainsKey(voice)) { i += 4; continue; }   // the night voice has no load-order stand-in
            var (fp, fe) = ours ? ("Skyrim.esm", "AMBBirdTreeFlyAwaySD") : Fallback[voice];
            var d = (SoundDescriptor)fc.Find(fp, fe).Duplicate(K(mod, i));
            d.EditorID = $"ANW_AlarmSnd_{voice}";
            if (ours)
            {
                d.SoundFiles.Clear();
                d.SoundFiles.Add(new Mutagen.Bethesda.Plugins.Assets.AssetLink<Mutagen.Bethesda.Skyrim.Assets.SkyrimSoundAssetType>($"fx\\argonia\\amb\\{pid}.wav"));
            }
            // pitch and volume variance against repetition, and the piece's output model (the aerial call spread wide)
            if (ours)
            {
                if (pc.TryGetProperty("freq_variance_pct", out var fv)) d.PercentFrequencyVariance = (sbyte)fv.GetInt32();
                if (pc.TryGetProperty("db_variance", out var dv)) d.Variance = (byte)dv.GetInt32();
                if (pc.TryGetProperty("output", out var om) && om.ValueKind == JsonValueKind.String)
                {
                    var o = om.GetString()!.Split(':');
                    d.OutputModel.SetTo(fc.Get(o[0], o[1]));
                }
            }
            mod.SoundDescriptors.Add(d);
            var marker = new SoundMarker(K(mod, i + 1), SkyrimRelease.SkyrimSE) { EditorID = $"ANW_AlarmSoun_{voice}" };
            marker.SoundDescriptor.SetTo(d.FormKey);
            mod.SoundMarkers.Add(marker);
            for (int mode = 0; mode < 2; mode++)
            {
                var e = new MagicEffect(K(mod, i + 2 + (uint)mode), SkyrimRelease.SkyrimSE)
                {
                    EditorID = $"ANW_AlarmCall_{voice}{(mode == 1 ? "_Script" : "")}",
                    Flags = MagicEffect.Flag.Painless | MagicEffect.Flag.HideInUI | MagicEffect.Flag.NoArea | MagicEffect.Flag.NoDuration
                            | MagicEffect.Flag.NoMagnitude | MagicEffect.Flag.NoDeathDispel | (mode == 1 ? MagicEffect.Flag.NoHitEvent : 0),
                    Archetype = new MagicEffectArchetype(MagicEffectArchetype.TypeEnum.Script),
                    CastType = CastType.Concentration, TargetType = TargetType.Aimed,
                    MagicSkill = ActorValue.None, ResistValue = ActorValue.None, SecondActorValue = ActorValue.None,
                    Sounds = new(),
                };
                if (mode == 0) e.Sounds.Add(HitSound(d.FormKey));
                else e.VirtualMachineAdapter = new VirtualMachineAdapter { Scripts = { new ScriptEntry { Name = "ANW_AlarmCall",
                    Properties = { new ScriptObjectProperty { Name = "Call", Object = marker.ToLink() } } } } };
                mod.MagicEffects.Add(e);
                var fx = new Effect { BaseEffect = e.ToNullableLink(), Data = new EffectData { Magnitude = 0, Area = 0, Duration = 0 } };
                for (int r = 0; r < regions.Count; r++)
                {
                    var ir = new IsPlayerInRegionConditionData();
                    ir.Region.Link.SetTo(loc[regions[r]]);
                    fx.Conditions.Add(Cond(ir, 1, or: r < regions.Count - 1));
                }
                foreach (var h in Hours(a, b)) fx.Conditions.Add(h);
                fx.Conditions.Add(Cond(new GetGlobalValueConditionData { Global = { Link = { FormKey = sw.FormKey } } }, mode));
                Target(fx.Conditions, cool.FormKey);
                // the air and the ground sound different: the aerial voice only for a flying predator, the mobbing never for one
                if (voice != "night")
                    fx.Conditions.Add(Cond(new HasKeywordConditionData { Keyword = { Link = { FormKey = airKw.FormKey } } }, voice == "aerial" ? 1 : 0));
                call.Effects.Add(fx);
                made++;
            }
            i += 4;
        }
        // the cooldown: the same targets, marked for the spec's seconds (the call effects need it absent)
        var ce = new MagicEffect(K(mod, 7), SkyrimRelease.SkyrimSE)
        {
            EditorID = "ANW_AlarmCooldownEffect",
            Flags = MagicEffect.Flag.Painless | MagicEffect.Flag.HideInUI | MagicEffect.Flag.NoArea | MagicEffect.Flag.NoMagnitude
                    | MagicEffect.Flag.NoHitEvent | MagicEffect.Flag.NoDeathDispel,
            Archetype = new MagicEffectArchetype(MagicEffectArchetype.TypeEnum.Script),
            CastType = CastType.Concentration, TargetType = TargetType.Aimed,
            MagicSkill = ActorValue.None, ResistValue = ActorValue.None, SecondActorValue = ActorValue.None,
            Keywords = new() { cool.ToLink() },
        };
        mod.MagicEffects.Add(ce);
        // the hush: when a predator calls, the frogs and insects near the player fall quiet for the spec's seconds. No record
        // can raise a global and no condition on the player sees a predator near, so a generic script effect holds the global
        // (ANW_GlobalForDuration: +1 at its start, -1 at its end); without the script the calls still play and nothing hushes
        var hg = HushGlobal(mod);
        var he = new MagicEffect(K(mod, 9), SkyrimRelease.SkyrimSE)
        {
            EditorID = "ANW_AlarmHushEffect",
            Flags = MagicEffect.Flag.Painless | MagicEffect.Flag.HideInUI | MagicEffect.Flag.NoArea | MagicEffect.Flag.NoMagnitude
                    | MagicEffect.Flag.NoHitEvent | MagicEffect.Flag.NoDeathDispel,
            Archetype = new MagicEffectArchetype(MagicEffectArchetype.TypeEnum.Script),
            CastType = CastType.Concentration, TargetType = TargetType.Aimed,
            MagicSkill = ActorValue.None, ResistValue = ActorValue.None, SecondActorValue = ActorValue.None,
            VirtualMachineAdapter = new VirtualMachineAdapter { Scripts = { new ScriptEntry { Name = "ANW_GlobalForDuration",
                Properties = { new ScriptObjectProperty { Name = "Held", Object = hg.ToLink() } } } } },
        };
        mod.MagicEffects.Add(he);
        var hfx = new Effect { BaseEffect = he.ToNullableLink(), Data = new EffectData { Magnitude = 0, Area = 0, Duration = s.GetProperty("hush_s").GetInt32() } };
        Target(hfx.Conditions, cool.FormKey);
        call.Effects.Add(hfx);
        var cfx = new Effect { BaseEffect = ce.ToNullableLink(), Data = new EffectData { Magnitude = 0, Area = 0, Duration = (int)cooldown } };
        Target(cfx.Conditions, cool.FormKey);
        call.Effects.Add(cfx);
        mod.Spells.Add(call);

        var cloak = new MagicEffect(K(mod, 3), SkyrimRelease.SkyrimSE)
        {
            EditorID = "ANW_AlarmCloak",
            Flags = MagicEffect.Flag.HideInUI | MagicEffect.Flag.NoArea | MagicEffect.Flag.NoDeathDispel,
            Archetype = new MagicEffectCloakArchetype { Association = call.ToLink<ISpellGetter>() },
            CastType = CastType.ConstantEffect, TargetType = TargetType.Self,
            MagicSkill = ActorValue.None, ResistValue = ActorValue.None, SecondActorValue = ActorValue.None,
        };
        mod.MagicEffects.Add(cloak);
        var ab = new Spell(K(mod, 4), SkyrimRelease.SkyrimSE)
        {
            EditorID = "ANW_AlarmCloakAbility", Type = SpellType.Ability, CastType = CastType.ConstantEffect, TargetType = TargetType.Self,
            Effects = new(),
        };
        ab.EquipmentType.SetTo(FormKey.Factory("013F44:Skyrim.esm")); // EitherHand, as vanilla abilities
        var afx = new Effect { BaseEffect = cloak.ToNullableLink(), Data = new EffectData { Magnitude = s.GetProperty("radius_ft").GetSingle(), Area = 0, Duration = 0 } };
        var inWorld = new GetInWorldspaceConditionData();
        inWorld.WorldspaceOrList.Link.SetTo(ws.FormKey);
        afx.Conditions.Add(Cond(inWorld, 1));
        afx.Conditions.Add(Cond(new GetCombatStateConditionData(), 0));
        ab.Effects.Add(afx);
        mod.Spells.Add(ab);

        var q = new Quest(K(mod, 6), SkyrimRelease.SkyrimSE)
        {
            EditorID = "ANW_AlarmQuest", Flags = Quest.Flag.StartGameEnabled, Priority = 0,
        };
        var alias = new QuestAlias { ID = 0, Type = QuestAlias.TypeEnum.Reference, Name = "Player", Spells = new() { ab.ToLink() } };
        alias.ForcedReference.SetTo(PlayerRef);
        q.Aliases.Add(alias);
        mod.Quests.Add(q);
        Console.WriteLine($"  alarm calls: {made} call effects over {voices.Count(v => v.regions.Count > 0)} voices, cloak {s.GetProperty("radius_ft")} ft, cooldown {cooldown} s");
        return made;
    }

    static MagicEffectSound HitSound(FormKey snd)
    {
        var m = new MagicEffectSound();
        m.Sound.SetTo(snd);
        foreach (var p in typeof(MagicEffectSound).GetProperties().Where(p => p.PropertyType.IsEnum && p.CanWrite))
            p.SetValue(m, Enum.Parse(p.PropertyType, "OnHit"));
        return m;
    }

    static ConditionFloat Cond(ConditionData d, float value, CompareOperator op = CompareOperator.EqualTo, bool or = false) =>
        new() { Data = d, CompareOperator = op, ComparisonValue = value, Flags = or ? Condition.Flag.OR : 0 };

    // the target (the actor the cloak hit): a predator, out of combat, alive, not cooling down
    static void Target(ExtendedList<Condition> c, FormKey cool)
    {
        c.Add(Cond(new HasKeywordConditionData { Keyword = { Link = { FormKey = predator!.FormKey } } }, 1));
        c.Add(Cond(new GetCombatStateConditionData(), 0));
        c.Add(Cond(new GetDeadConditionData(), 0));
        c.Add(Cond(new HasMagicEffectKeywordConditionData { Keyword = { Link = { FormKey = cool } } }, 0));
    }

    // a voice's hours [a, b): `>= a AND < b`, or across midnight `< b OR >= a`
    static IEnumerable<ConditionFloat> Hours(float a, float b) => a < b
        ? [Cond(new GetCurrentTimeConditionData(), a, CompareOperator.GreaterThanOrEqualTo), Cond(new GetCurrentTimeConditionData(), b, CompareOperator.LessThan)]
        : [Cond(new GetCurrentTimeConditionData(), b, CompareOperator.LessThan, or: true), Cond(new GetCurrentTimeConditionData(), a, CompareOperator.GreaterThanOrEqualTo)];
}
