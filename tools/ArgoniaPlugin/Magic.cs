using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Strings;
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

    // EquipType Voice: the slot of every power and lesser power we author, as Skyrim.esm's own (its 24 of 28 powers and
    // 2 of 3 lesser powers); a hand slot puts the power in the hands, where a left click casts it (walk fault jal-veesa F060)
    public static readonly FormKey VoiceSlot = FormKey.Factory("025BEE:Skyrim.esm");

    /// A record named "plugin:editor id" or "plugin:#form id" in the load order's winners.
    static (T rec, ModKey from) Find<T>(Dictionary<FormKey, (T rec, ModKey from)> all, string name) where T : class, IMajorRecordGetter
    {
        var q = name.Split(':', 2);
        if (q[1].StartsWith('#')) return all.TryGetValue(FormKey.Factory($"{q[1][1..]}:{q[0]}"), out var x) ? x : throw new InvalidOperationException($"magic: no {typeof(T).Name} {name}");
        var hit = all.Where(kv => kv.Value.rec.EditorID == q[1] && kv.Key.ModKey.FileName.String.Equals(q[0], StringComparison.OrdinalIgnoreCase)).ToList();
        if (hit.Count == 0) hit = all.Where(kv => kv.Value.rec.EditorID == q[1]).ToList();
        return hit.Count > 0 ? hit[^1].Value : throw new InvalidOperationException($"magic: no {typeof(T).Name} {name}");
    }

    static void Master(ModKey m) { if (!Overrides.Masters.Contains(m)) Overrides.Masters.Add(m); }

    /// An effect of a named magic effect, its magnitude, area and duration as the row gives them.
    static Effect EffectOf(Dictionary<FormKey, (IMagicEffectGetter rec, ModKey from)> mgef, JsonElement e, double k = 1)
    {
        var (m, from) = Find(mgef, e.GetProperty("mgef").GetString()!);
        Master(from);
        float G(string p) => e.TryGetProperty(p, out var v) ? v.GetSingle() : 0;
        return new Effect
        {
            BaseEffect = new FormLinkNullable<IMagicEffectGetter>(m.FormKey),
            Data = new EffectData { Magnitude = (float)(G("mag") * k), Area = (int)G("area"), Duration = (int)Math.Round(G("dur") * k) },
        };
    }

    /// The spells and powers of ours (patch.json `spells`, `powers`), their form ids from the registry, kind `magic`.
    public static void BuildNew(SkyrimMod mod, List<ISkyrimModGetter> mods, FormIds ids)
    {
        if (!File.Exists(PatchPath)) return;
        var plan = JsonDocument.Parse(File.ReadAllText(PatchPath)).RootElement;
        var spells = Survey.Winners<ISpellGetter>(mods);
        var mgef = Survey.Winners<IMagicEffectGetter>(mods);
        var perks = Survey.Winners<IPerkGetter>(mods);
        var books = Survey.Winners<IBookGetter>(mods);
        FormKey Perk(string e) => perks.First(p => p.Value.rec.EditorID == e).Key;
        int ns = 0, np = 0;
        if (plan.TryGetProperty("spells", out var sp))
        {
            var (tomeT, tfrom) = Find(books, plan.GetProperty("tome_template").GetString()!);
            Master(tfrom);
            foreach (var r in sp.EnumerateArray())
            {
                var edid = r.GetProperty("edid").GetString()!;
                var (tpl, from) = Find(spells, r.GetProperty("template").GetString()!);
                Master(from);
                var s = tpl.Duplicate(new FormKey(mod.ModKey, ids.Take("magic", "spell:" + edid)));
                s.EditorID = edid;
                s.Name = new TranslatedString(Language.English, r.GetProperty("name").GetString()!);
                s.BaseCost = r.GetProperty("cost").GetUInt32();
                s.Flags |= SpellDataFlag.ManualCostCalc;
                s.HalfCostPerk.SetTo(Perk(r.GetProperty("perk").GetString()!));
                s.Effects.Clear();
                int i = 0;
                foreach (var e in r.GetProperty("effects").EnumerateArray())
                {
                    var eff = EffectOf(mgef, e);
                    // an effect of the spell's own school: a copy of the named effect with its school (the skill it
                    // trains and the menu it shows in) and its minimum level set, as Skyrim gives each school its own
                    if (e.TryGetProperty("school", out var sc))
                    {
                        var (src, _) = mgef[eff.BaseEffect.FormKey];
                        var own = src.Duplicate(new FormKey(mod.ModKey, ids.Take("magic", $"effect:{edid}:{i}")));
                        own.EditorID = $"{edid}Effect{i}";
                        own.MagicSkill = Enum.Parse<ActorValue>(sc.GetString()!);
                        own.MinimumSkillLevel = e.GetProperty("level").GetUInt32();
                        mod.MagicEffects.Add(own);
                        eff.BaseEffect.SetTo(own.FormKey);
                    }
                    s.Effects.Add(eff);
                    i++;
                }
                mod.Spells.Add(s);
                var t = r.GetProperty("tome");
                var b = tomeT.Duplicate(new FormKey(mod.ModKey, ids.Take("magic", "tome:" + edid)));
                b.EditorID = edid.Replace("ARG_Spell", "ARG_SpellTome");
                b.Name = new TranslatedString(Language.English, t.GetProperty("name").GetString()!);
                b.Value = t.GetProperty("value").GetUInt32();
                b.Teaches = new BookSpell { Spell = new FormLinkNullable<ISpellGetter>(s.FormKey) };
                mod.Books.Add(b);
                ns++;
            }
        }
        if (plan.TryGetProperty("powers", out var pw))
        {
            var k = plan.GetProperty("strong").GetDouble();
            foreach (var r in pw.EnumerateArray())
                foreach (var strong in new[] { false, true })
                {
                    var edid = r.GetProperty("edid").GetString()! + (strong ? "Strong" : "");
                    var f = strong ? k : 1;
                    var srcs = r.GetProperty("sources").EnumerateArray().Select(x => Find(spells, x.GetString()!)).ToList();
                    var first = srcs.FirstOrDefault().rec;
                    var p = new Spell(new FormKey(mod.ModKey, ids.Take("magic", "power:" + edid)), SkyrimRelease.SkyrimSE)
                    {
                        EditorID = edid,
                        Name = new TranslatedString(Language.English, r.GetProperty("name").GetString()!),
                        Type = SpellType.Power, CastType = CastType.FireAndForget, BaseCost = 0,
                        TargetType = first?.TargetType ?? TargetType.Self,
                        Flags = SpellDataFlag.ManualCostCalc | (first?.Flags & SpellDataFlag.AreaEffectIgnoresLOS ?? 0),
                        ChargeTime = 0.5f,
                    };
                    p.EquipmentType.SetTo(VoiceSlot);
                    if (first != null) p.MenuDisplayObject.SetTo(first.MenuDisplayObject.FormKeyNullable);
                    foreach (var (src, from) in srcs)
                    {
                        Master(from);
                        foreach (var e in src.Effects)
                        {
                            var c = e.DeepCopy();
                            c.Data ??= new EffectData();
                            if (r.TryGetProperty("dur", out var d) && c.Data.Duration > 0) c.Data.Duration = (int)Math.Round(d.GetDouble() * f);
                            else c.Data.Duration = (int)Math.Round(c.Data.Duration * f);
                            if (r.TryGetProperty("area", out var a) && c.Data.Area > 0) c.Data.Area = a.GetInt32();
                            if (r.TryGetProperty("mag", out var m) && c.Data.Magnitude > 0) c.Data.Magnitude = (float)(m.GetDouble() * f);
                            else c.Data.Magnitude = (float)(c.Data.Magnitude * f);
                            p.Effects.Add(c);
                        }
                    }
                    if (r.TryGetProperty("effects", out var ex)) foreach (var e in ex.EnumerateArray()) p.Effects.Add(EffectOf(mgef, e, f));
                    mod.Spells.Add(p);
                    np++;
                }
        }
        int nc = 0;
        if (plan.TryGetProperty("summons", out var su))
        {
            var npcs = Survey.Winners<INpcGetter>(mods);
            var (tpl, tfrom) = Find(spells, plan.GetProperty("summon_template").GetString()!);
            Master(tfrom);
            var tplEffect = tpl.Effects.First(e => mgef.TryGetValue(e.BaseEffect.FormKey, out var x) && x.rec.Archetype is IMagicEffectSummonCreatureArchetypeGetter);
            var (tplMgef, mfrom) = mgef[tplEffect.BaseEffect.FormKey];
            Master(mfrom);
            var (tomeT, _) = Find(books, plan.GetProperty("tome_template").GetString()!);
            foreach (var r in su.EnumerateArray())
            {
                var edid = r.GetProperty("edid").GetString()!;
                var power = r.TryGetProperty("power", out var pv) && pv.GetBoolean();
                var (src, sfrom) = Find(npcs, r.GetProperty("creature").GetString()!);
                Master(sfrom);
                // the creature: our copy, summonable, at its own fixed level (decision 0035), never unique or essential
                var n = (Npc)src.Duplicate(new FormKey(mod.ModKey, ids.Take("magic", "summon-actor:" + edid)));
                n.EditorID = edid + "Actor";
                var cfg = n.Configuration;
                if (cfg.Level is not NpcLevel) cfg.Level = new NpcLevel { Level = 1 };
                cfg.Flags |= NpcConfiguration.Flag.Summonable;
                cfg.Flags &= ~(NpcConfiguration.Flag.Unique | NpcConfiguration.Flag.Essential | NpcConfiguration.Flag.Protected);
                mod.Npcs.Add(n);
                var m = tplMgef.Duplicate(new FormKey(mod.ModKey, ids.Take("magic", "summon-effect:" + edid)));
                m.EditorID = edid + "Effect";
                m.Name = new TranslatedString(Language.English, r.GetProperty("name").GetString()!);
                var arch = new MagicEffectSummonCreatureArchetype();
                arch.Association.SetTo(n.FormKey);
                m.Archetype = arch;
                mod.MagicEffects.Add(m);
                var s = tpl.Duplicate(new FormKey(mod.ModKey, ids.Take("magic", (power ? "power:" : "spell:") + edid)));
                s.EditorID = edid;
                s.Name = new TranslatedString(Language.English, r.GetProperty("name").GetString()!);
                s.Effects.Clear();
                s.Effects.Add(new Effect { BaseEffect = new FormLinkNullable<IMagicEffectGetter>(m.FormKey), Data = new EffectData { Magnitude = 0, Area = 0, Duration = 60 } });
                if (power)
                {
                    s.Type = SpellType.Power; s.BaseCost = 0; s.Flags |= SpellDataFlag.ManualCostCalc; s.HalfCostPerk.Clear();
                    s.EquipmentType.SetTo(VoiceSlot);
                }
                else
                {
                    s.BaseCost = r.GetProperty("cost").GetUInt32(); s.Flags |= SpellDataFlag.ManualCostCalc;
                    s.HalfCostPerk.SetTo(Perk(r.GetProperty("perk").GetString()!));
                    var t = r.GetProperty("tome");
                    var b = tomeT.Duplicate(new FormKey(mod.ModKey, ids.Take("magic", "tome:" + edid)));
                    b.EditorID = edid.Replace("ARG_Spell", "ARG_SpellTome");
                    b.Name = new TranslatedString(Language.English, t.GetProperty("name").GetString()!);
                    b.Value = t.GetProperty("value").GetUInt32();
                    b.Teaches = new BookSpell { Spell = new FormLinkNullable<ISpellGetter>(s.FormKey) };
                    mod.Books.Add(b);
                }
                mod.Spells.Add(s);
                if (power)   // the "Use" ending's stronger copy: the summon stays the strong factor longer
                {
                    var st = s.Duplicate(new FormKey(mod.ModKey, ids.Take("magic", "power:" + edid + "Strong")));
                    st.EditorID = edid + "Strong";
                    foreach (var e in st.Effects) e.Data!.Duration = (int)Math.Round(e.Data.Duration * plan.GetProperty("strong").GetDouble());
                    mod.Spells.Add(st);
                }
                nc++;
            }
        }
        Console.WriteLine($"magic: {ns} spells with their tomes, {np} powers (with their stronger copies), {nc} summons");
    }
}
