using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;


// The model the inventory, barter and container menus show, and the ground shows when dropped, for an armour we sell,
// set out or hand out whose maker's record carries only its worn mesh (Skyrim.esm gives every ARMO a ground model in
// MOD2, e.g. ArmorIronCuirass's cuirasslightgnd.nif): newworld/sources/own/ground_models.json gives each the maker's
// own ground mesh. The world file's copy of the armour (`copy:<id>:<plugin>` in newworld/sources/world_formids.json) is
// overridden here with that world model and nothing else changed, so it reaches the game with the places' game files,
// no world rebuild needed. tools/places/stock/ground.py checks every item we use has a model the card holds.
public static class GroundModels
{
    public static void Build(SkyrimMod mod, ISkyrimModGetter world, string table, string formIds)
    {
        if (!File.Exists(table)) return;
        var ids = JsonDocument.Parse(File.ReadAllText(formIds)).RootElement.GetProperty("ids");
        int n = 0;
        foreach (var it in JsonDocument.Parse(File.ReadAllText(table)).RootElement.GetProperty("items").EnumerateObject())
        {
            var (plugin, local) = (it.Name.Split(':')[0], it.Name.Split(':')[1]);
            // the ids are kept per kind of record (`ids.base`, ...): the copy's key is looked up in each
            var key = $"copy:{local}:{plugin}";
            var hex = ids.EnumerateObject().Select(t => t.Value.TryGetProperty(key, out var h) ? h.GetString() : null)
                         .FirstOrDefault(h => h != null);
            if (hex == null)
                throw new InvalidOperationException($"ground models: {it.Name} has no copy in the world file (world_formids.json)");
            var fk = new FormKey(world.ModKey, Convert.ToUInt32(hex, 16));
            var src = world.Armors.TryGetValue(fk)
                ?? throw new InvalidOperationException($"ground models: the world file holds no armour {fk} for {it.Name}");
            var model = it.Value.GetProperty("model").GetString()!;
            var o = (Armor)src.DeepCopy();
            o.WorldModel = new GenderedItem<ArmorModel?>(new ArmorModel { Model = new Model { File = model } },
                                                         new ArmorModel { Model = new Model { File = model } });
            mod.Armors.Set(o);
            n++;
        }
        Console.WriteLine($"ground models: {n} of the world file's armours given their maker's ground model");
    }
}
