using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Noggog;

// The loading screens (owner, #128, 2026-12-15: "Implement that for our game now, including our rotating selection of
// Argonia facts"; docs/design/menus.md). Skyrim's way, read from Skyrim.esm: one loading screen record (LSCR) per text,
// each with a model (a STAT) drawn behind the loading menu, conditions choosing where it may show, and the engine picking
// one eligible record at random on each load (Dragonborn's screens are held to Solstheim by GetInWorldspace). Ours:
//   - one LSCR per fact of story/lore/loading-facts.json (ARG_Load_<slug>), its text the fact's, its model ARG_LoadPlate
//     (meshes/argonia/menus/loadplate.nif: one flat plane carrying the Hist plate, made by tools/newart/menus.py);
//   - a fact with regions shows only while the player is in one of them (IsPlayerInRegion over the new world's
//     ANW_Region_<id>, as the alarm calls are held to theirs); a fact with none shows anywhere;
//   - every other loading screen of the load order (Skyrim's, the DLCs', the patches' and mods') is overridden with one
//     condition that is never true (the global ARG_LoadNever, 0, compared to 1), so the new world shows only ours
//     (decision 0012: Skyrim's loading screens are quarantined).
// Form ids from the registry (block "loading"), so where this runs in the seed moves no other id.
static class Loading
{
    public static string FactsPath = Path.Combine("story", "lore", "loading-facts.json");
    public const string PlateModel = @"argonia\menus\loadplate.nif";
    // The plane's placement, as Skyrim's own screens carry theirs (scale, rotation, translation; the camera is the menu's):
    // measured in game 2026-11-01, a model 140 units across fills the screen and its centre stands at the screen's centre
    // when moved to (-53, 0, -5) (x+ is screen left); the plane is 150 across (newworld/sources/art/menus.json), so it
    // overfills a little, and it never turns (the player's rotation held at 0)
    const float Scale = 1.0f;
    static readonly P3Float Centre = new(-53, 0, -5);

    static ConditionFloat Cond(ConditionData d, float value, bool or = false) =>
        new() { Data = d, CompareOperator = CompareOperator.EqualTo, ComparisonValue = value, Flags = or ? Condition.Flag.OR : 0 };

    public static string Slug(string factId) => (factId.StartsWith("fact.") ? factId[5..] : factId).Replace('-', '_').Replace('.', '_');

    public static void Add(SkyrimMod mod, List<ISkyrimModGetter> mods, FormIds ids)
    {
        var facts = JsonDocument.Parse(File.ReadAllText(FactsPath)).RootElement.GetProperty("facts").EnumerateArray().ToList();
        var regions = new Dictionary<string, FormKey>();
        foreach (var m in mods)
            foreach (var r in m.Regions)
                if (r.EditorID is { } e && e.StartsWith("ANW_Region_")) regions[e["ANW_Region_".Length..].Replace("_", "-")] = r.FormKey;
        var never = new GlobalShort(new FormKey(mod.ModKey, ids.Take("loading", "glob:ARG_LoadNever")), SkyrimRelease.SkyrimSE)
        { EditorID = "ARG_LoadNever", Data = 0 };
        mod.Globals.Add(never);
        var plate = new Static(new FormKey(mod.ModKey, ids.Take("loading", "stat:ARG_LoadPlate")), SkyrimRelease.SkyrimSE)
        { EditorID = "ARG_LoadPlate", Model = new Model { File = PlateModel } };
        mod.Statics.Add(plate);
        int made = 0, regional = 0;
        foreach (var f in facts)
        {
            var id = f.GetProperty("id").GetString()!;
            var text = f.GetProperty("text").GetString()!;
            if (string.IsNullOrWhiteSpace(text)) throw new InvalidDataException($"loading: {id} has no text ({FactsPath})");
            if (text.Any(c => c > 126)) throw new InvalidDataException($"loading: {id} is not plain ASCII ({FactsPath})");
            var ls = new LoadScreen(new FormKey(mod.ModKey, ids.Take("loading", "lscr:" + id)), SkyrimRelease.SkyrimSE)
            {
                EditorID = "ARG_Load_" + Slug(id), Description = text, InitialScale = Scale,
                InitialRotation = new P3Int16(0, 0, 0), RotationOffsetConstraints = new Int16MinMax { Min = 0, Max = 0 },
                InitialTranslationOffset = Centre,
            };
            ls.LoadingScreenNif.SetTo(plate.FormKey);
            var rs = f.TryGetProperty("regions", out var ra) ? ra.EnumerateArray().Select(x => x.GetString()!).ToList() : [];
            var missing = rs.Where(r => !regions.ContainsKey(r)).ToList();
            if (missing.Count > 0) throw new InvalidDataException($"loading: {id} names regions with no ANW_Region_ record: {string.Join(", ", missing)}");
            for (int i = 0; i < rs.Count; i++)
            {
                var ir = new IsPlayerInRegionConditionData();
                ir.Region.Link.SetTo(regions[rs[i]]);
                ls.Conditions.Add(Cond(ir, 1, or: i < rs.Count - 1));
            }
            if (rs.Count > 0) regional++;
            mod.LoadScreens.Add(ls);
            made++;
        }
        // every other loading screen held off: the load order's winner of each, with one never-true condition
        int held = 0;
        foreach (var (key, (win, from)) in Survey.Winners<ILoadScreenGetter>(mods))
        {
            if (key.ModKey == mod.ModKey) continue;
            var o = (LoadScreen)win.DeepCopy();
            // the never-true condition stands alone: added after the record's own, it was OR-ed with them wherever the
            // last of them carries the OR flag (32 of Skyrim's and the DLCs' screens, CrimeAutoAttack among them,
            // measured in Argonia.esp, #131), and those screens still showed
            o.Conditions.Clear();
            o.Conditions.Add(Cond(new GetGlobalValueConditionData { Global = { Link = { FormKey = never.FormKey } } }, 1));
            if (o.Conditions.Count != 1) throw new InvalidOperationException($"loading: {key} is not held off by the never-true condition alone");
            mod.LoadScreens.Add(o);
            if (!Overrides.Masters.Contains(from)) Overrides.Masters.Add(from);
            held++;
        }
        Console.WriteLine($"  loading: {made} screens of ours ({regional} held to their regions), {held} others held off");
    }
}
