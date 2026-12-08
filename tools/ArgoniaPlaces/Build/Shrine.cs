// Shrines: the vanilla temple shrine (tools/places/build.py plan_shrines says how and why): an activator of ours with the
// old base's model and TempleBlessingScript, its blessing spell (a copy of a vanilla blessing whose fortify effect is ours),
// the magic effect (a copy of vanilla's Fire and Forget fortify effect, on another actor value) and a message.
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Strings;
using Noggog;

static class Shrine
{
    static ILinkCache? cache;
    static ILinkCache Cache => cache ??= C.Cache(Write.Masters);

    static TranslatedString T(string s) => new(Language.English, s);

    static string OneEffect(JsonElement s)
    {
        var mg = JsonSerializer.Deserialize<Dictionary<string, JsonElement>>(s.GetProperty("mgef").GetRawText())!;
        mg["magnitude"] = s.GetProperty("spell").GetProperty("magnitude");
        return JsonSerializer.Serialize(mg);
    }

    public static void Build(Write.Ctx ctx, JsonElement rows)
    {
        var mod = ctx.Mod;
        foreach (var s in rows.EnumerateArray())
        {
            // one magic effect per blessed value the record names (its own fortify effect on that actor value)
            var made = new List<(MagicEffect m, JsonElement row)>();
            // a shard planned before the blessing was read from the record holds one "mgef" and the spell's magnitude
            var mgefs = s.TryGetProperty("mgefs", out var many) ? many.EnumerateArray().ToList()
                : new List<JsonElement> { JsonDocument.Parse(OneEffect(s)).RootElement };
            foreach (var mg in mgefs)
            {
                var m = (MagicEffect)Cache.Resolve<IMagicEffectGetter>(C.Fk(mg.GetProperty("from").GetString()!)).Duplicate(C.Fk(mg.GetProperty("fk").GetString()!));
                m.EditorID = mg.GetProperty("edid").GetString();
                m.Name = T(mg.GetProperty("name").GetString()!);
                m.Description = T(mg.GetProperty("description").GetString()!);
                m.Archetype.ActorValue = Enum.Parse<ActorValue>(mg.GetProperty("actor_value").GetString()!);
                mod.MagicEffects.Add(m);
                made.Add((m, mg));
            }

            var sp = s.GetProperty("spell");
            var spell = (Spell)Cache.Resolve<ISpellGetter>(C.Fk(sp.GetProperty("from").GetString()!)).Duplicate(C.Fk(sp.GetProperty("fk").GetString()!));
            spell.EditorID = sp.GetProperty("edid").GetString();
            spell.Name = T(sp.GetProperty("name").GetString()!);
            var swap = C.Fk(sp.GetProperty("swap_effect").GetString()!);
            var at = spell.Effects.FindIndex(e => e.BaseEffect.FormKey == swap);
            if (at < 0 || spell.Effects.Count(e => e.BaseEffect.FormKey == swap) != 1)
                throw new InvalidDataException($"{spell.EditorID}: not one effect of {C.Key(swap)} in the vanilla blessing");
            var vanilla = spell.Effects[at];
            spell.Effects.RemoveAt(at);
            for (var k = 0; k < made.Count; k++)   // in the vanilla effect's place, in the order the record says them
            {
                var (m, row) = made[k];
                var e = vanilla.DeepCopy();
                e.BaseEffect.SetTo(m.FormKey);
                e.Data!.Magnitude = (float)row.GetProperty("magnitude").GetDouble();
                e.Data.Duration = sp.GetProperty("duration").GetInt32();
                if (row.TryGetProperty("race", out var race) && race.ValueKind == JsonValueKind.String)
                {   // a blessing for one race alone, or for every race but it ("for an Argonian, ...")
                    var d = new GetIsRaceConditionData();
                    d.Race.Link.SetTo(C.Fk(race.GetString()!));
                    e.Conditions.Add(new ConditionFloat { CompareOperator = CompareOperator.EqualTo,
                        ComparisonValue = row.GetProperty("race_is").GetBoolean() ? 1 : 0, Data = d });
                }
                spell.Effects.Insert(at + k, e);
            }
            mod.Spells.Add(spell);

            var ms = s.GetProperty("message");
            mod.Messages.Add(new Message(C.Fk(ms.GetProperty("fk").GetString()!), C.Rel)
            {
                EditorID = ms.GetProperty("edid").GetString(), Description = T(ms.GetProperty("text").GetString()!), DisplayTime = 2u,
            });

            var ac = s.GetProperty("activator");
            var from = C.Fk(ac.GetProperty("model_from").GetString()!);
            // a master's record by its type; any other plugin's through its own light index (a cache lookup of a key no master holds
            // falls to every record of every master)
            var src = (Write.Masters.Any(m => string.Equals(m, from.ModKey.FileName, StringComparison.OrdinalIgnoreCase)) ? C.Typed(Cache, from) : null)
                ?? ctx.Fc.InFile(from.ModKey.FileName, from) ?? throw new InvalidOperationException($"{from} is not in {from.ModKey.FileName}");
            var a = new Mutagen.Bethesda.Skyrim.Activator(C.Fk(ac.GetProperty("fk").GetString()!), C.Rel)
            {
                EditorID = ac.GetProperty("edid").GetString(), Name = T(ac.GetProperty("name").GetString()!),
                Model = (src as IModeledGetter)?.Model?.DeepCopy() ?? throw new InvalidDataException($"{C.Key(from)} has no model"),
                ObjectBounds = (src as IObjectBoundedGetter)?.ObjectBounds.DeepCopy() ?? new ObjectBounds(),
                VirtualMachineAdapter = C.Vmad(ac.GetProperty("scripts")),
            };
            ctx.Localize(a);
            mod.Activators.Add(a);
        }
    }
}
