using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

// Combat and movement overrides from the owner's walk of 2026-11-07, called last from Generate (after Talk), so the two
// new records here never move an earlier form id.
static class Combat
{
    public static void Add(SkyrimMod mod, List<ISkyrimModGetter> mods)
    {
        // Run with a weapon drawn: AMMCO.esp (Mern edit) wins NPC_1HM_MT and NPC_2HM_MT with run 170 and 130, a fast walk.
        // The run fields take Dark Souls Movement's run (300 every way), the same speed as the sheathed run
        // (NPC_Default_MT, Dark Souls Movement); walk and turn speeds stay AMMCO's.
        var movts = Survey.Winners<IMovementTypeGetter>(mods);
        foreach (var id in new[] { "NPC_1HM_MT", "NPC_2HM_MT" })
        {
            var (w, from) = movts.Values.Single(v => v.rec.EditorID == id);
            if (from.FileName != "AMMCO.esp") throw new Exception($"{id}: winner is {from}, not AMMCO.esp");
            var t = w.DeepCopy();
            t.LeftRun = t.RightRun = t.ForwardRun = t.BackRun = 300f;
            mod.MovementTypes.Add(t);
        }

        // No health regeneration for the player; magicka and stamina regenerate as before. Bethesda's way for a constant
        // change to a regen rate is an ability whose effect is a Value Modifier on the rate's multiplier (the races'
        // and diseases' regen abilities); HealRateMult at 0 stops health regen, potions and spells still heal.
        var mgef = mod.MagicEffects.AddNew("ARG_NoHealthRegenEffect");
        mgef.Flags = MagicEffect.Flag.Detrimental | MagicEffect.Flag.Recover | MagicEffect.Flag.HideInUI | MagicEffect.Flag.NoArea;
        mgef.Archetype = new MagicEffectArchetype(MagicEffectArchetype.TypeEnum.ValueModifier) { ActorValue = ActorValue.HealRateMult };
        mgef.CastType = CastType.ConstantEffect;
        mgef.TargetType = TargetType.Self;
        mgef.MagicSkill = ActorValue.None;
        mgef.ResistValue = ActorValue.None;
        mgef.SecondActorValue = ActorValue.None;
        var spel = mod.Spells.AddNew("ARG_NoHealthRegen");
        spel.Name = "No Health Regeneration";
        spel.Type = SpellType.Ability;
        spel.CastType = CastType.ConstantEffect;
        spel.TargetType = TargetType.Self;
        spel.EquipmentType.SetTo(FormKey.Factory("013F44:Skyrim.esm")); // EitherHand, as vanilla abilities
        spel.Effects.Add(new Effect { BaseEffect = mgef.ToNullableLink(), Data = new EffectData { Magnitude = 100, Area = 0, Duration = 0 } });
        // On the player's base record, as the player's starting abilities are: holds on every new game, no script.
        var key = FormKey.Factory("000007:Skyrim.esm");
        var player = mod.Npcs.FirstOrDefault(n => n.FormKey == key) ?? (Npc)Survey.Winners<INpcGetter>(mods)[key].rec.DeepCopy();
        player.ActorEffect ??= new();
        player.ActorEffect.Add(spel.ToLink<ISpellRecordGetter>());
        // No starting spell: the opening's trade teaches one novice spell per school it raises
        // (newworld/story/data/opening-school-spells.yaml), so Skyrim's Flames and Healing leave the base record.
        player.ActorEffect.RemoveAll(l => l.FormKey == FormKey.Factory("012FCD:Skyrim.esm") || l.FormKey == FormKey.Factory("012FCC:Skyrim.esm"));
        // The race menu opens on the player's base race (owner, #128 item 8): Argonian, set here so every seed carries it.
        player.Race.SetTo(FormKey.Factory("013740:Skyrim.esm"));
        if (!mod.Npcs.Any(n => n.FormKey == key)) mod.Npcs.Add(player);

        BackstabReach(mod, mods);
    }

    // Rim Parry's backstab (owner walk 2026-11-07: block + attack from behind parried and never staggered). Every player
    // bash clip carries PIE.$EldenCounterattackSA, which Payload Interpreter casts as EldenBlockCounterSA (0x822, overridden
    // by EREP_patchSA.esp to BackStabShoot + ExeBackStab): an aimed spell with no target, so it lands only if its projectile
    // BackStabProjectile (0xA3C) reaches the back. Its range is 100 units (collision radius 32), less than an arm's length
    // apart under TDM's lock-on; it vanished in the air. The range goes to 250, about a sword's reach plus a step. ExeBackStab's
    // own conditions still decide (headings within 30 degrees, i.e. behind; hostile; alive), so from the front the bash
    // stays Elden Parry's parry.
    public const float BackstabRange = 250f;
    static void BackstabReach(SkyrimMod mod, List<ISkyrimModGetter> mods)
    {
        var k = FormKey.Factory("000A3C:RimExecutionHitSA.esp");
        var (w, _) = Survey.Winners<IProjectileGetter>(mods)[k];
        if (w.EditorID != "BackStabProjectile" || w.Range != 100f) throw new Exception($"BackStabProjectile: {w.EditorID} range {w.Range}, expected 100");
        var p = w.DeepCopy();
        p.Range = BackstabRange;
        p.Name = null; // never shown (an empty FX projectile); its Chinese name would be re-encoded wrongly
        mod.Projectiles.Add(p);
        BackstabAngle(mod, mods);
    }

    // The Dark Souls backstab (owner walk 3, "extremely fiddly"): our SKSE plugin casts EldenBlockCounterSA on a light
    // attack from behind (skse/ArgoniaDodgeBuffer/core/backstab.h). The effects it carries, BackStabShoot (0xA3B) and
    // ExeBackStab (0xA34), each test GetRelativeAngle(Player, Z) < 30 or > 330 on the target: the two headings within
    // 30 degrees. Widened to 45 each side (Dark Souls' backstab forgives about that much), the plugin's own facing rule.
    public const float BackstabFacingDegrees = 45f;
    static void BackstabAngle(SkyrimMod mod, List<ISkyrimModGetter> mods)
    {
        var mgefs = Survey.Winners<IMagicEffectGetter>(mods);
        foreach (var (id, edid) in new[] { ("000A3B", "BackStabShoot"), ("000A34", "ExeBackStab") })
        {
            var (w, _) = mgefs[FormKey.Factory($"{id}:RimExecutionHitSA.esp")];
            if (w.EditorID != edid) throw new Exception($"{id}: {w.EditorID}, expected {edid}");
            var m = w.DeepCopy();
            var n = 0;
            foreach (var c in m.Conditions.OfType<ConditionFloat>().Where(c => c.Data is GetRelativeAngleConditionData))
            {
                if (c.ComparisonValue == 30f) { c.ComparisonValue = BackstabFacingDegrees; n++; }
                else if (c.ComparisonValue == 330f) { c.ComparisonValue = 360f - BackstabFacingDegrees; n++; }
            }
            if (n != 2) throw new Exception($"{edid}: {n} of 2 GetRelativeAngle conditions at 30/330");
            m.Name = null; m.Description = null; // never shown; their Chinese text would be re-encoded wrongly
            mod.MagicEffects.Add(m);
        }
    }
}
