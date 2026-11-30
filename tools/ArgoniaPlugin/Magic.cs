using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

// The magic patch (docs/phases/nw-magic.md), seeded into Argonia.esp from newworld/sources/magic/patch.json:
// spells of other mods overridden in place to the cost, half-cost perk and skill level the file names. A name the load
// order lacks stops the seed. Overrides keep their mod's form ids, so nothing is allocated here.
static class Magic
{
    public static string PatchPath = Environment.GetEnvironmentVariable("MAGIC_PATCH") ?? Path.Combine("newworld", "sources", "magic", "patch.json");

    public static void Build(SkyrimMod mod, List<ISkyrimModGetter> mods)
    {
        if (!File.Exists(PatchPath)) return;
        var plan = JsonDocument.Parse(File.ReadAllText(PatchPath)).RootElement;
        var spells = Survey.Winners<ISpellGetter>(mods);
        var effects = Survey.Winners<IMagicEffectGetter>(mods);
        var perks = Survey.Winners<IPerkGetter>(mods);
        var spellBy = spells.Where(s => s.Value.rec.EditorID != null).GroupBy(s => s.Value.rec.EditorID!).ToDictionary(g => g.Key, g => g.Last());
        var perkBy = perks.Where(s => s.Value.rec.EditorID != null).GroupBy(s => s.Value.rec.EditorID!).ToDictionary(g => g.Key, g => g.Last().Key);
        int n = 0;
        foreach (var r in plan.GetProperty("recost").EnumerateArray())
        {
            var edid = r.GetProperty("spell").GetString()!;
            if (!spellBy.TryGetValue(edid, out var w)) throw new InvalidOperationException($"magic: no spell {edid} in the load order");
            var (win, from) = w.Value;
            var s = mod.Spells.FirstOrDefault(x => x.FormKey == w.Key) ?? win.DeepCopy();
            if (!mod.Spells.ContainsKey(s.FormKey)) mod.Spells.Add(s);
            s.BaseCost = r.GetProperty("cost").GetUInt32();
            s.Flags |= SpellDataFlag.ManualCostCalc;
            var perk = r.GetProperty("perk").GetString()!;
            s.HalfCostPerk.SetTo(perkBy.TryGetValue(perk, out var pk) ? pk : throw new InvalidOperationException($"magic: no perk {perk}"));
            if (r.TryGetProperty("level", out var lv))
                foreach (var e in s.Effects)
                {
                    var (em, efrom) = effects[e.BaseEffect.FormKey];
                    var o = mod.MagicEffects.FirstOrDefault(x => x.FormKey == em.FormKey) ?? em.DeepCopy();
                    if (!mod.MagicEffects.ContainsKey(o.FormKey)) mod.MagicEffects.Add(o);
                    o.MinimumSkillLevel = lv.GetUInt32();
                    if (!Overrides.Masters.Contains(efrom)) Overrides.Masters.Add(efrom);
                }
            if (!Overrides.Masters.Contains(from)) Overrides.Masters.Add(from);
            n++;
        }
        Console.WriteLine($"magic: {n} spells re-costed");
    }
}
