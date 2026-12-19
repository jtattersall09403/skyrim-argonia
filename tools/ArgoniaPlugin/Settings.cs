using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;
using Noggog;

// The player's settings page "Argonia" (MCM Helper's menu, mcm/MCM/Config/Argonia/config.json): quest markers, the compass
// bar and the major cities on the map. One start-game-enabled quest, ARG_Settings, holds papyrus/ARG_Settings.psc
// (extends MCM_ConfigBase), which reads the three settings and applies them on every game load and every change; its
// player alias carries SkyUI's SKI_PlayerLoadGameAlias, which is how an MCM menu hears a game load. The cities are
// newworld/sources/map/cities_on_map.json, each found by its map marker's editor id in the load order (the world file),
// as two FormList records the script reads by GetFormFromFile: ARG_CitiesOnMap (the cities) and ARG_MapMarkersRetired
// (markers an older list put on the map in saves made before 2026-12-15, hidden again unless found).
// Form ids from the registry (block "settings"), so where this runs in the seed moves no other id.
static class Settings
{
    static readonly FormKey PlayerRef = FormKey.Factory("000014:Skyrim.esm");
    public static string CitiesPath = Path.Combine("newworld", "sources", "map", "cities_on_map.json");

    public static void Add(SkyrimMod mod, List<ISkyrimModGetter> mods, FormIds ids)
    {
        var root = JsonDocument.Parse(File.ReadAllText(CitiesPath)).RootElement;
        var cities = root.GetProperty("cities").EnumerateArray().Select(e => e.GetString()!).ToList();
        var retired = root.GetProperty("retired").EnumerateArray().Select(e => e.GetString()!).ToList();
        var markers = new Dictionary<string, FormKey>();
        foreach (var m in mods)
            foreach (var r in m.EnumerateMajorRecords<IPlacedObjectGetter>())
                if (r.EditorID is { } e && e.StartsWith("ANW_MapMarker_")) markers[e] = r.FormKey;
        List<FormKey> Resolve(List<string> names) => names.Select(c => markers.TryGetValue("ANW_MapMarker_" + c.Replace("-", "_"), out var k) ? k
            : throw new InvalidDataException($"settings: no map marker ANW_MapMarker_{c} in the load order ({CitiesPath})")).ToList();
        var refs = Resolve(cities);
        var retiredRefs = Resolve(retired);
        // the two lists are records the script reads by GetFormFromFile, never properties: a save keeps the property
        // values a script first had, so a list held as a property would never change in a game already running
        void AddList(string key, string edid, List<FormKey> items)
        {
            var l = new FormList(new FormKey(mod.ModKey, ids.Take("settings", key)), SkyrimRelease.SkyrimSE) { EditorID = edid };
            foreach (var k in items) l.Items.Add(new FormLink<ISkyrimMajorRecordGetter>(k));
            mod.FormLists.Add(l);
        }
        AddList("flst:ARG_CitiesOnMap", "ARG_CitiesOnMap", refs);
        AddList("flst:ARG_MapMarkersRetired", "ARG_MapMarkersRetired", retiredRefs);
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
        Console.WriteLine($"  settings: ARG_Settings, ARG_CitiesOnMap {refs.Count} markers, ARG_MapMarkersRetired {retiredRefs.Count}");
    }
}
