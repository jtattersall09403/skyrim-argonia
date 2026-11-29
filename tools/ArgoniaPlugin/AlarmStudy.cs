// `alarmstudy <Data dir> <plugin names...>`: how Skyrim's cloaks work, as the alarm calls copy them
// (docs/design/soundscape.md "Alarm calls"): every Cloak magic effect, the spell it applies, and each of that spell's
// effects with its archetype, flags, duration, conditions' functions and the magic effect's sounds by kind. Prints editor
// ids and numbers only; nothing is written.
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Skyrim;

static class AlarmStudy
{
    public static int Run(string[] a)
    {
        var mods = a[1..].Select(p => SkyrimMod.CreateFromBinaryOverlay(Path.Combine(a[0], p), SkyrimRelease.SkyrimSE, Survey.NoStrings)).ToList();
        var cache = mods.Cast<ISkyrimModGetter>().ToImmutableLinkCache<ISkyrimMod, ISkyrimModGetter>();
        static string Kind(IMagicEffectSoundGetter s) => string.Join("/", s.GetType().GetProperties().Where(p => p.Name != "Sound" && p.PropertyType.IsEnum).Select(p => p.GetValue(s)?.ToString()));
        string Sounds(IMagicEffectGetter m) => string.Join(",", (m.Sounds ?? []).Select(s => $"{Kind(s)}={(cache.TryResolve<ISoundDescriptorGetter>(s.Sound.FormKey, out var d) ? d.EditorID : s.Sound.FormKey.ToString())}"));
        foreach (var pr in typeof(MagicEffectSound).GetProperties()) Console.WriteLine($"PROP\t{pr.Name}\t{pr.PropertyType.FullName}");
        foreach (var pr in typeof(QuestAlias).GetProperties().Where(p => p.Name is "Spells" or "ForcedReference" or "Flags" or "Type")) Console.WriteLine($"PROP\t{pr.Name}\t{pr.PropertyType.FullName}");
        int cloaks = 0, withHitSound = 0;
        foreach (var m in mods)
            foreach (var e in m.MagicEffects.Where(e => e.Archetype.Type == MagicEffectArchetype.TypeEnum.Cloak))
            {
                cloaks++;
                var fk = ((IMagicEffectCloakArchetypeGetter)e.Archetype).Association.FormKey;
                Console.WriteLine($"CLOAK\t{m.ModKey}\t{e.EditorID}\tflags={e.Flags}\tassoc={(cache.TryResolve<ISpellGetter>(fk, out var sp0) ? sp0.EditorID : fk.ToString())}\tsounds={Sounds(e)}");
                if (!cache.TryResolve<ISpellGetter>(fk, out var sp)) continue;
                foreach (var x in sp.Effects)
                {
                    if (!cache.TryResolve<IMagicEffectGetter>(x.BaseEffect.FormKey, out var me)) continue;
                    var hit = (me.Sounds ?? []).Any(s => Kind(s).Contains("Hit"));
                    if (hit) withHitSound++;
                    var conds = string.Join(",", x.Conditions.Select(c => c.Data.Function.ToString()));
                    Console.WriteLine($"  APPLIED\t{sp.EditorID}\t{me.EditorID}\t{me.Archetype.Type}\tdur={x.Data?.Duration}\tflags={me.Flags}\tconds={conds}\tsounds={Sounds(me)}\tscripts={me.VirtualMachineAdapter?.Scripts.Count ?? 0}");
                }
            }
        // the spells that carry a cloak: the cloak effect's magnitude, area and duration as each spell sets them
        var cloakKeys = mods.SelectMany(m => m.MagicEffects).Where(e => e.Archetype.Type == MagicEffectArchetype.TypeEnum.Cloak).Select(e => e.FormKey).ToHashSet();
        foreach (var m in mods)
            foreach (var s in m.Spells)
                foreach (var x in s.Effects.Where(x => cloakKeys.Contains(x.BaseEffect.FormKey)))
                    Console.WriteLine($"CARRIER\t{s.EditorID}\t{s.Type}\tmag={x.Data?.Magnitude}\tarea={x.Data?.Area}\tdur={x.Data?.Duration}\tconds={string.Join(",", x.Conditions.Select(c => c.Data.Function.ToString()))}");
        Console.WriteLine($"cloaks {cloaks}, applied effects with an OnHit sound {withHitSound}");
        return 0;
    }
}
