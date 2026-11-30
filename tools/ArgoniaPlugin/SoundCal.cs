// `soundcal <Data dir> <plugin names...> -- <plugin:edid...>`: what the engine applies between a sound file and the ear,
// as records: every sound category (SNCT), every music type (MUSC), every output model (SOPM), and each named
// descriptor's category, output model and static attenuation; printed as JSON (the soundscape's mix calibration,
// tools/newworld/music/combos.py). Reads the plugins only.
using System.Collections;
using System.Reflection;
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Skyrim;
using Noggog;

static class SoundCal
{
    static object? Dump(object? o, ILinkCache<ISkyrimMod, ISkyrimModGetter> cache, int depth)
    {
        if (o is null) return null;
        var t = o.GetType();
        if (t.IsPrimitive || o is string || o is decimal || t.IsEnum) return o is float f && float.IsNaN(f) ? null : t.IsEnum ? o.ToString() : o;
        if (o is IFormLinkGetter l)
        {
            if (l.IsNull) return null;
            return cache.TryResolveIdentifier(l.FormKey, l.Type, out var ed) ? ed ?? l.FormKey.ToString() : l.FormKey.ToString();
        }
        if (o is FormKey fk) return fk.ToString();
        if (depth > 3) return o.ToString();
        if (o is IEnumerable e && o is not IDictionary) return e.Cast<object?>().Take(40).Select(x => Dump(x, cache, depth + 1)).ToList();
        var d = new SortedDictionary<string, object?>();
        foreach (var p in t.GetProperties(BindingFlags.Public | BindingFlags.Instance))
        {
            if (p.GetIndexParameters().Length > 0 || p.Name is "Registration" or "StaticRegistration" or "FormVersion" or "Version2"
                or "VersionControl" or "MajorRecordFlagsRaw" or "IsCompressed" or "IsDeleted" or "EnumerateFormLinks" or "ContainedFormLinks") continue;
            object? v;
            try { v = p.GetValue(o); } catch { continue; }
            if (v is ReadOnlyMemorySlice<byte> || v is byte[]) continue;
            d[p.Name] = Dump(v, cache, depth + 1);
        }
        return d;
    }

    public static int Run(string[] a)
    {
        int sep = Array.IndexOf(a, "--");
        string data = a[0];
        var plugins = sep < 0 ? a[1..] : a[1..sep];
        var want = sep < 0 ? Array.Empty<string>() : a[(sep + 1)..];
        var mods = plugins.Select(p => SkyrimMod.CreateFromBinaryOverlay(Path.Combine(data, p), SkyrimRelease.SkyrimSE, Survey.NoStrings)).ToList();
        var cache = mods.Cast<ISkyrimModGetter>().ToImmutableLinkCache<ISkyrimMod, ISkyrimModGetter>();
        var outp = new Dictionary<string, object?>
        {
            ["categories"] = cache.PriorityOrder.WinningOverrides<ISoundCategoryGetter>().Select(x => Dump(x, cache, 0)).ToList(),
            ["music_types"] = cache.PriorityOrder.WinningOverrides<IMusicTypeGetter>().Select(x => Dump(x, cache, 0)).ToList(),
            ["output_models"] = cache.PriorityOrder.WinningOverrides<ISoundOutputModelGetter>().Select(x => Dump(x, cache, 0)).ToList(),
            ["music_tracks"] = cache.PriorityOrder.WinningOverrides<IMusicTrackGetter>().Select(x => Dump(x, cache, 0)).ToList(),
        };
        var ds = new Dictionary<string, object?>();
        foreach (var w in want)
        {
            var sp = w.Split(':', 2);
            var d = mods.Where(m => m.ModKey.FileName == sp[0]).SelectMany(m => m.SoundDescriptors).FirstOrDefault(x => x.EditorID == sp[1]);
            ds[w] = Dump(d, cache, 0);
        }
        outp["descriptors"] = ds;
        Console.WriteLine(JsonSerializer.Serialize(outp, new JsonSerializerOptions { WriteIndented = true }));
        return 0;
    }
}
