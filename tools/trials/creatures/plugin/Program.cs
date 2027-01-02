// The creature trials' plugin: quests with one script each and its properties, started by hand from the console, and creatures that
// have one blow each. From a JSON {quests: [{id, edid, script, props: [{name, type, value}]}], bodies: [{id, from}], beasts: [{id, race,
// edid, actor, event, body, reach}], files: {plugin: path}}; it never goes to a player.
//   dotnet Trial.dll <trial.json> <out.esp> <master with the order>...
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Binary.Parameters;
using Mutagen.Bethesda.Skyrim;
using Noggog;

// names are left out: the strings' files aren't asked for
var empty = Directory.CreateTempSubdirectory().FullName;
var noStrings = new BinaryReadParameters { StringsParam = new Mutagen.Bethesda.Strings.StringsReadParameters { StringsFolderOverride = empty, BsaFolderOverride = empty } };
ISkyrimModGetter Open(string path) => SkyrimMod.CreateFromBinaryOverlay(path, SkyrimRelease.SkyrimSE, noStrings);
FormKey Fk(string s) { var i = s.LastIndexOf(':'); return new FormKey(ModKey.FromNameAndExtension(s[..i]), Convert.ToUInt32(s[(i + 1)..], 16)); }
ScriptObjectProperty Obj(string name, string key) { var o = new ScriptObjectProperty { Name = name, Flags = ScriptProperty.Flag.Edited, Alias = -1 }; o.Object.SetTo(Fk(key)); return o; }
ScriptProperty Prop(JsonElement p)
{
    var name = p.GetProperty("name").GetString()!; var v = p.GetProperty("value");
    const ScriptProperty.Flag E = ScriptProperty.Flag.Edited;
    switch (p.GetProperty("type").GetString())
    {
        case "object": return Obj(name, v.GetString()!);
        case "string": return new ScriptStringProperty { Name = name, Flags = E, Data = v.GetString()! };
        case "int": return new ScriptIntProperty { Name = name, Flags = E, Data = v.GetInt32() };
        case "float": return new ScriptFloatProperty { Name = name, Flags = E, Data = v.GetSingle() };
        case "objects": { var l = new ScriptObjectListProperty { Name = name, Flags = E }; l.Objects.AddRange(v.EnumerateArray().Select(x => Obj("", x.GetString()!))); return l; }
        case "strings": { var l = new ScriptStringListProperty { Name = name, Flags = E }; l.Data.AddRange(v.EnumerateArray().Select(x => x.GetString()!)); return l; }
        case "ints": { var l = new ScriptIntListProperty { Name = name, Flags = E }; l.Data.AddRange(v.EnumerateArray().Select(x => x.GetInt32())); return l; }
        case "floats": { var l = new ScriptFloatListProperty { Name = name, Flags = E }; l.Data.AddRange(v.EnumerateArray().Select(x => x.GetSingle())); return l; }
    }
    throw new InvalidDataException(name);
}

var to = args[1];
var mod = new SkyrimMod(ModKey.FromNameAndExtension(Path.GetFileName(to)), SkyrimRelease.SkyrimSE);
var root = JsonDocument.Parse(File.ReadAllText(args[0])).RootElement;
FormKey Own(string id) => new(mod.ModKey, Convert.ToUInt32(id, 16));
if (root.TryGetProperty("beasts", out var beasts))
{
    var files = root.GetProperty("files").EnumerateObject().Select(f => Open(f.Value.GetString()!)).ToArray();
    var held = files.ToImmutableLinkCache();
    // a body part data of its own, which Precision picks the block by
    foreach (var b in root.GetProperty("bodies").EnumerateArray())
        mod.BodyParts.Add((BodyPartData)held.Resolve<IBodyPartDataGetter>(Fk(b.GetProperty("from").GetString()!)).Duplicate(Own(b.GetProperty("id").GetString()!)));
    foreach (var b in beasts.EnumerateArray())
    {
        var was = held.Resolve<INpcGetter>(Fk(b.GetProperty("actor").GetString()!));
        var ev = b.GetProperty("event").GetString()!;
        var raceWas = held.Resolve<IRaceGetter>(was.Race.FormKey);
        var race = (Race)raceWas.Duplicate(Own(b.GetProperty("race").GetString()!));
        race.EditorID = b.GetProperty("edid").GetString() + "Race";
        if (race.ArmorRace.IsNull) race.ArmorRace.SetTo(raceWas.FormKey);                 // it wears what its race wears
        if (b.GetProperty("body").ValueKind == JsonValueKind.String) race.BodyPartData.SetTo(Own(b.GetProperty("body").GetString()!));
        if (ev != "") race.UnarmedReach = b.GetProperty("reach").GetSingle();
        if (ev != "") race.Attacks.RemoveAll(a => !string.Equals(a.AttackEvent, ev, StringComparison.OrdinalIgnoreCase));
        if (race.Attacks.Count == 0) throw new InvalidDataException($"{race.EditorID}: no blow {ev}");
        foreach (var a in race.Attacks.Where(_ => ev != ""))                                  // no event: the whole creature, as its author made it
        {
            a.AttackData ??= new AttackData();
            a.AttackData.Chance = 1; a.AttackData.DamageMult = 1; a.AttackData.RecoveryTime = 0; a.AttackData.Stagger = 0; a.AttackData.Knockdown = 0;
            a.AttackData.AttackAngle = 0; a.AttackData.StrikeAngle = 60; a.AttackData.Spell.Clear();
            a.AttackData.Flags &= ~AttackData.Flag.IgnoreWeapon;
        }
        mod.Races.Add(race);
        var o = (Npc)was.Duplicate(Own(b.GetProperty("id").GetString()!));
        o.EditorID = b.GetProperty("edid").GetString(); o.Name = o.EditorID;
        o.Race.SetTo(race.FormKey); o.Template.Clear(); o.Configuration.TemplateFlags = 0; o.VirtualMachineAdapter = null;
        if (ev != "") { o.Attacks.Clear(); o.ActorEffect?.Clear(); }
        o.Factions.Clear(); o.Packages.Clear(); o.Items?.Clear(); o.DeathItem.Clear(); o.CrimeFaction.Clear();
        o.Configuration.Level = new NpcLevel { Level = 20 };
        o.AIData.Aggression = Aggression.Aggressive; o.AIData.Confidence = Confidence.Foolhardy;
        mod.Npcs.Add(o);
    }
}
foreach (var q in root.GetProperty("quests").EnumerateArray())
{
    var o = new Quest(new FormKey(mod.ModKey, Convert.ToUInt32(q.GetProperty("id").GetString()!, 16)), SkyrimRelease.SkyrimSE) { EditorID = q.GetProperty("edid").GetString() };
    o.Name = o.EditorID;
    o.VirtualMachineAdapter = new QuestAdapter();
    var s = new ScriptEntry { Name = q.GetProperty("script").GetString()! };
    s.Properties.AddRange(q.GetProperty("props").EnumerateArray().Select(Prop));
    o.VirtualMachineAdapter.Scripts.Add(s);
    mod.Quests.Add(o);
}
// the plugins of the mods we take creatures from are never active in our game, so what the beasts use of them comes along
mod.ModHeader.Stats.NextFormID = 0xA00;
if (root.TryGetProperty("files", out var from))
{
    var all = from.EnumerateObject().Select(f => Open(f.Value.GetString()!)).ToArray();
    var cache = all.ToImmutableLinkCache();
    var copied = root.GetProperty("copied").EnumerateArray().Select(m => ModKey.FromNameAndExtension(m.GetString()!)).ToHashSet();
    var given = new Dictionary<FormKey, FormKey>();
    for (; ; )
    {
        var asked = mod.EnumerateMajorRecords().SelectMany(r => r.EnumerateFormLinks()).Select(l => l.FormKey).Where(k => copied.Contains(k.ModKey) && !given.ContainsKey(k)).Distinct().ToList();
        if (asked.Count == 0) break;
        foreach (var k in asked)
        {
            // what the author's own plugin points at and doesn't hold is pointed at nothing
            if (!cache.TryResolve<ISkyrimMajorRecordGetter>(k, out var r)) { given[k] = FormKey.Null; Console.WriteLine($"gone: {k}"); continue; }
            var c = (SkyrimMajorRecord)r.Duplicate(given[k] = mod.GetNextFormKey());
            mod.GetTopLevelGroup(Loqui.LoquiRegistration.GetRegister(c.GetType()).GetterType).AddUntyped(c);
        }
    }
    mod.RemapLinks(given);
    Console.WriteLine($"{given.Count} records taken along: {string.Join(", ", mod.EnumerateMajorRecords().GroupBy(r => r.GetType().Name).Select(g => $"{g.Count()} {g.Key}"))}");
}
mod.WriteToBinary(to, new BinaryWriteParameters { MastersListOrdering = new MastersListOrderingByLoadOrder(args[2..].Select(x => ModKey.FromNameAndExtension(x))) });
Console.WriteLine($"{to}: {mod.Quests.Count} quests, {mod.Npcs.Count} beasts, masters {string.Join(" ", SkyrimMod.CreateFromBinaryOverlay(to, SkyrimRelease.SkyrimSE).ModHeader.MasterReferences.Select(m => m.Master.FileName))}");
