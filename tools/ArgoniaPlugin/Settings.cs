using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;
using Noggog;

// The player's settings page "Argonia" (MCM Helper's menu, mcm/MCM/Config/Argonia/config.json): quest markers, map fast
// travel and the major cities on the map. One start-game-enabled quest, ARG_Settings, holds papyrus/ARG_Settings.psc
// (extends MCM_ConfigBase), which reads the three settings and applies them on every game load and every change; its
// player alias carries SkyUI's SKI_PlayerLoadGameAlias, which is how an MCM menu hears a game load. The cities are
// newworld/sources/map/cities_on_map.json, each found by its map marker's editor id in the load order (the world file).
// Form ids from the registry (block "settings"), so where this runs in the seed moves no other id.
static class Settings
{
    static readonly FormKey PlayerRef = FormKey.Factory("000014:Skyrim.esm");
    public static string CitiesPath = Path.Combine("newworld", "sources", "map", "cities_on_map.json");

    public static void Add(SkyrimMod mod, List<ISkyrimModGetter> mods, FormIds ids)
    {
        var cities = JsonDocument.Parse(File.ReadAllText(CitiesPath)).RootElement.GetProperty("cities")
            .EnumerateArray().Select(e => e.GetString()!).ToList();
        var markers = new Dictionary<string, FormKey>();
        foreach (var m in mods)
            foreach (var r in m.EnumerateMajorRecords<IPlacedObjectGetter>())
                if (r.EditorID is { } e && e.StartsWith("ANW_MapMarker_")) markers[e] = r.FormKey;
        var refs = cities.Select(c => markers.TryGetValue("ANW_MapMarker_" + c.Replace("-", "_"), out var k) ? k
            : throw new InvalidDataException($"settings: no map marker ANW_MapMarker_{c} in the load order ({CitiesPath})")).ToList();
        var q = new Quest(new FormKey(mod.ModKey, ids.Take("settings", "quest:ARG_Settings")), SkyrimRelease.SkyrimSE)
        {
            EditorID = "ARG_Settings", Flags = Quest.Flag.StartGameEnabled, Priority = 0, Type = Quest.TypeEnum.None,
        };
        var alias = new QuestAlias { ID = 0, Type = QuestAlias.TypeEnum.Reference, Name = "Player" };
        alias.ForcedReference.SetTo(PlayerRef);
        q.Aliases.Add(alias);
        var f = new QuestFragmentAlias { Property = new ScriptObjectProperty { Name = "", Object = new FormLink<ISkyrimMajorRecordGetter>(q.FormKey), Alias = 0 } };
        f.Scripts.Add(new ScriptEntry { Name = "SKI_PlayerLoadGameAlias" });
        q.VirtualMachineAdapter = new QuestAdapter
        {
            Scripts = { new ScriptEntry { Name = "ARG_Settings", Properties = {
                new ScriptObjectListProperty { Name = "Cities", Objects = refs.Select(k => new ScriptObjectProperty { Object = new FormLink<ISkyrimMajorRecordGetter>(k) }).ToExtendedList() } } } },
            Aliases = { f },
        };
        mod.Quests.Add(q);
        Console.WriteLine($"  settings: ARG_Settings with {refs.Count} city markers");
    }
}
