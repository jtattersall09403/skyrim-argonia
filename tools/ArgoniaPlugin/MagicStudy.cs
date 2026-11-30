using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

// magicstudy <regex> <plugins in load order...>: the load order's winning spells, magic effects, quests and books whose
// editor id matches, with what the magic patch reads (type, cost, manual flag, half-cost perk, cast and delivery, each
// effect's school, level, magnitude, area, duration). Editor ids and numbers only: no game text is read.
static class MagicStudy
{
    public static int Run(string[] args)
    {
        var rx = new System.Text.RegularExpressions.Regex(args[0], System.Text.RegularExpressions.RegexOptions.IgnoreCase);
        var mods = Survey.Load(args[1..]);
        var mgef = Survey.Winners<IMagicEffectGetter>(mods);
        var perks = Survey.Winners<IPerkGetter>(mods);
        string Perk(FormKey k) => k.IsNull ? "-" : perks.TryGetValue(k, out var p) ? p.rec.EditorID ?? k.ToString() : k.ToString();
        foreach (var (fk, (s, from)) in Survey.Winners<ISpellGetter>(mods))
        {
            if (s.EditorID == null || !rx.IsMatch(s.EditorID)) continue;
            Console.WriteLine($"SPEL\t{fk}\t{s.EditorID}\twin={from.FileName}\t{s.Type}\tcost={s.BaseCost}\tflags={s.Flags}\tperk={Perk(s.HalfCostPerk.FormKey)}\t{s.CastType}/{s.TargetType}");
            foreach (var e in s.Effects)
            {
                var m = mgef.TryGetValue(e.BaseEffect.FormKey, out var x) ? x.rec : null;
                Console.WriteLine($"  eff\t{e.BaseEffect.FormKey}\t{m?.EditorID}\t{m?.MagicSkill}\tlvl={m?.MinimumSkillLevel}\tbase={m?.BaseCost}\tmag={e.Data?.Magnitude}\tarea={e.Data?.Area}\tdur={e.Data?.Duration}\t{m?.Archetype?.Type}");
                foreach (var c in e.Conditions.Concat(m?.Conditions ?? []))
                    Console.WriteLine($"    cond\t{c.Data.GetType().Name.Replace("ConditionData", "")}\t{c.CompareOperator}\t{(c as IConditionFloatGetter)?.ComparisonValue}\t{c.Flags}\t{string.Join(",", c.Data.EnumerateFormLinks().Select(l => l.FormKey))}");
            }
        }
        foreach (var (fk, (m, from)) in mgef)
            if (m.EditorID != null && rx.IsMatch(m.EditorID))
                Console.WriteLine($"MGEF\t{fk}\t{m.EditorID}\twin={from.FileName}\t{m.MagicSkill}\tlvl={m.MinimumSkillLevel}\tbase={m.BaseCost}\t{m.Archetype.Type}\tav={m.Archetype.ActorValue}\tassoc={m.Archetype.AssociationKey}\t{m.CastType}/{m.TargetType}");
        foreach (var (fk, (q, from)) in Survey.Winners<IQuestGetter>(mods))
            if (q.EditorID != null && rx.IsMatch(q.EditorID)) Console.WriteLine($"QUST\t{fk}\t{q.EditorID}\twin={from.FileName}\tflags={q.Flags}");
        var spells = Survey.Winners<ISpellGetter>(mods);
        foreach (var (fk, (b, from)) in Survey.Winners<IBookGetter>(mods))
            if (b.EditorID != null && rx.IsMatch(b.EditorID))
            {
                var t = (b.Teaches as IBookSpellGetter)?.Spell.FormKey;
                var sp = t is { } tk && spells.TryGetValue(tk, out var x) ? x.rec : null;
                Console.WriteLine($"BOOK\t{fk}\t{b.EditorID}\twin={from.FileName}\tteaches={t}\t{sp?.EditorID}\tvalue={b.Value}\tcost={sp?.BaseCost}\tflags={sp?.Flags}\tperk={(sp == null ? "-" : Perk(sp.HalfCostPerk.FormKey))}\t{sp?.CastType}/{sp?.TargetType}");
            }
        foreach (var (fk, (n, from)) in Survey.Winners<INpcGetter>(mods))
            if (n.EditorID != null && rx.IsMatch(n.EditorID)) Console.WriteLine($"NPC_\t{fk}\t{n.EditorID}\twin={from.FileName}");
        return 0;
    }
}
