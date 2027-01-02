// The creature trials' plugin: quests with one script each and its properties, started by hand from the console. From a JSON
// list of {id, edid, script, props: [{name, type, value}]}; it never goes to a player.
//   dotnet Trial.dll <quests.json> <out.esp> <master with the order>...
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Binary.Parameters;
using Mutagen.Bethesda.Skyrim;
using Noggog;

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
foreach (var q in JsonDocument.Parse(File.ReadAllText(args[0])).RootElement.EnumerateArray())
{
    var o = new Quest(new FormKey(mod.ModKey, Convert.ToUInt32(q.GetProperty("id").GetString()!, 16)), SkyrimRelease.SkyrimSE) { EditorID = q.GetProperty("edid").GetString() };
    o.Name = o.EditorID;
    o.VirtualMachineAdapter = new QuestAdapter();
    var s = new ScriptEntry { Name = q.GetProperty("script").GetString()! };
    s.Properties.AddRange(q.GetProperty("props").EnumerateArray().Select(Prop));
    o.VirtualMachineAdapter.Scripts.Add(s);
    mod.Quests.Add(o);
}
mod.ModHeader.Stats.NextFormID = 0x900;
mod.WriteToBinary(to, new BinaryWriteParameters { MastersListOrdering = new MastersListOrderingByLoadOrder(args[2..].Select(x => ModKey.FromNameAndExtension(x))) });
Console.WriteLine($"{to}: {mod.Quests.Count} quests, masters {string.Join(" ", SkyrimMod.CreateFromBinaryOverlay(to, SkyrimRelease.SkyrimSE).ModHeader.MasterReferences.Select(m => m.Master.FileName))}");
