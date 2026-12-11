using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Strings;


// The name the player reads on a creature and its loot where the author's does not fit: a kind's `shown_name` and the
// author's word it replaces (`shown_replaces`) in newworld/sources/ecology/bindings.json. The world file's copies of
// the kind's records (its band actors and the ingredients and misc items copied with them, whose editor id holds one of
// the kind's) are overridden here with that word replaced in their name and nothing else changed, so the name reaches
// the game with the places' game files, no world rebuild needed.
public static class ShownNames
{
    public static void Build(SkyrimMod mod, ISkyrimModGetter world, string bindings)
    {
        if (!File.Exists(bindings)) return;
        int n = 0;
        foreach (var k in JsonDocument.Parse(File.ReadAllText(bindings)).RootElement.GetProperty("kinds").EnumerateObject())
        {
            if (!k.Value.TryGetProperty("shown_name", out var sn) || !k.Value.TryGetProperty("shown_replaces", out var sr)) continue;
            var (to, from) = (sn.GetString()!, sr.GetString()!);
            var eds = k.Value.GetProperty("records").EnumerateArray().Select(r => r.GetString()!.Split(':', 2)[1]).ToList();
            bool Ours(string? ed) => ed != null && eds.Any(e => ed.Contains(e, StringComparison.Ordinal));
            TranslatedString? Renamed(ITranslatedStringGetter? s) => s?.String is { } t && t.Contains(from) ? new TranslatedString(Language.English, t.Replace(from, to)) : null;
            foreach (var r in world.Npcs.Where(x => Ours(x.EditorID)))
                if (Renamed(r.Name) is { } nm) { var o = (Npc)r.DeepCopy(); o.Name = nm; mod.Npcs.Set(o); n++; }
            foreach (var r in world.Ingredients.Where(x => Ours(x.EditorID)))
                if (Renamed(r.Name) is { } nm) { var o = (Ingredient)r.DeepCopy(); o.Name = nm; mod.Ingredients.Set(o); n++; }
            foreach (var r in world.MiscItems.Where(x => Ours(x.EditorID)))
                if (Renamed(r.Name) is { } nm) { var o = (MiscItem)r.DeepCopy(); o.Name = nm; mod.MiscItems.Set(o); n++; }
        }
        Console.WriteLine($"shown names: {n} of the world file's records renamed");
    }
}
