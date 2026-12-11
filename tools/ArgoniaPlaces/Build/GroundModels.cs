using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Noggog;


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
            var model = it.Value.TryGetProperty("model", out var mv) ? mv.GetString() : null;
            ObjectBounds? bounds = null;
            if (it.Value.TryGetProperty("bounds", out var bv))
            {
                P3Int16 P(JsonElement a) => new((short)a[0].GetInt32(), (short)a[1].GetInt32(), (short)a[2].GetInt32());
                bounds = new ObjectBounds { First = P(bv[0]), Second = P(bv[1]) };
            }
            if (world.Armors.TryGetValue(fk) is { } arm)
            {
                var o = (Armor)arm.DeepCopy();
                if (model != null)
                    o.WorldModel = new GenderedItem<ArmorModel?>(new ArmorModel { Model = new Model { File = model } },
                                                                 new ArmorModel { Model = new Model { File = model } });
                if (bounds != null) o.ObjectBounds = bounds;
                mod.Armors.Set(o);
            }
            else if (world.Weapons.TryGetValue(fk) is { } wea)
            {
                var o = (Weapon)wea.DeepCopy();
                if (model != null) o.Model = new Model { File = model };
                if (bounds != null) o.ObjectBounds = bounds;
                mod.Weapons.Set(o);
            }
            else throw new InvalidOperationException($"ground models: the world file holds no armour or weapon {fk} for {it.Name}");
            n++;
        }
        Console.WriteLine($"ground models: {n} of the world file's armours given their ground model or bounds");
    }
}
