using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

// The world map's light and grade (owner, #131): overrides of the map weather WTHR 0A6858 (WorldMapWeather) and its day
// image space IMGS 0681F6, each copied from the load order's winner, changing only the fields of
// newworld/sources/map/map_look.json. In-game weathers are not touched. Called from Generate after Settings.
static class MapLook
{
    public static void Add(SkyrimMod mod, List<ISkyrimModGetter> mods)
    {
        var spec = JsonDocument.Parse(File.ReadAllText(Path.Combine("newworld", "sources", "map", "map_look.json"))).RootElement;
        var w = spec.GetProperty("weather");
        var wk = FormKey.Factory(w.GetProperty("form").GetString()!);
        var weather = Survey.Winners<IWeatherGetter>(mods)[wk].rec;
        if (weather.EditorID != "WorldMapWeather") throw new Exception($"{wk}: {weather.EditorID}, expected WorldMapWeather");
        var wc = weather.DeepCopy();
        NewWorldAtmosphere.Apply(wc, w.GetProperty("set"));
        mod.Weathers.Add(wc);
        var i = spec.GetProperty("imagespace");
        var ik = FormKey.Factory(i.GetProperty("form").GetString()!);
        var img = Survey.Winners<IImageSpaceGetter>(mods)[ik].rec;
        var ic = img.DeepCopy();
        NewWorldAtmosphere.Apply(ic, i.GetProperty("set"));
        mod.ImageSpaces.Add(ic);
    }
}
