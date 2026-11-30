// `soundfiles <out dir> <Data dir> <plugin names...> -- <plugin:edid...>`: the files of each named sound descriptor, as
// the load order resolves them (loose files first, then the plugins' archives and Skyrim's), written under <out dir> at
// their own relative paths, with <out dir>/index.json: descriptor -> {files, loop, attenuation_db}. Read only from the
// game; the copies are a local cache for the soundscape's preview mixes (tools/newworld/soundscape_mix.py), never
// committed or published (decision 0003).
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Archives;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Skyrim;
using Noggog;

static class SoundFiles
{
    public static int Run(string[] a)
    {
        int sep = Array.IndexOf(a, "--");
        string outDir = a[0], data = a[1];
        var plugins = a[2..sep];
        var want = a[(sep + 1)..];
        var mods = plugins.Select(p => SkyrimMod.CreateFromBinaryOverlay(Path.Combine(data, p), SkyrimRelease.SkyrimSE, Survey.NoStrings)).ToList();
        var cache = mods.Cast<ISkyrimModGetter>().ToImmutableLinkCache<ISkyrimMod, ISkyrimModGetter>();
        // every archive file once: later archives win, as the game loads them
        var inArchive = new Dictionary<string, IArchiveFile>(StringComparer.OrdinalIgnoreCase);
        var stems = plugins.Select(Path.GetFileNameWithoutExtension).ToList();
        foreach (var b in Directory.GetFiles(data, "*.bsa").Where(b => Path.GetFileName(b).StartsWith("Skyrim - ", StringComparison.OrdinalIgnoreCase)
                     || stems.Any(s => Path.GetFileName(b).StartsWith(s!, StringComparison.OrdinalIgnoreCase))).OrderBy(b => b))
            foreach (var f in Archive.CreateReader(GameRelease.SkyrimSE, new FilePath(b)).Files)
                inArchive[f.Path.Replace('/', '\\')] = f;
        var index = new Dictionary<string, object>();
        int wrote = 0;
        foreach (var w in want)
        {
            var sp = w.Split(':', 2);
            var d = mods.Where(m => m.ModKey.FileName == sp[0]).SelectMany(m => m.SoundDescriptors).FirstOrDefault(x => x.EditorID == sp[1]);
            if (d is null) { index[w] = new { missing = true }; continue; }
            var files = new List<string>(); var absent = new List<string>();
            foreach (var sf in d.SoundFiles)
            {
                var rel = "sound\\" + sf.DataRelativePath.Path.Replace('/', '\\').TrimStart('\\');
                if (rel.StartsWith("sound\\sound\\", StringComparison.OrdinalIgnoreCase)) rel = rel[6..];
                var dst = Path.Combine(outDir, rel.Replace('\\', '/').ToLowerInvariant());
                if (!File.Exists(dst))
                {
                    byte[]? bytes = null;
                    var loose = Path.Combine(data, rel.Replace('\\', '/'));
                    loose = LooseCi(data, rel) ?? loose;   // Windows paths: a loose file's case need not match the record's
                    if (File.Exists(loose)) bytes = File.ReadAllBytes(loose);
                    else if (inArchive.TryGetValue(rel, out var af)) bytes = af.GetBytes();
                    if (bytes is null) { absent.Add(rel); continue; }
                    Directory.CreateDirectory(Path.GetDirectoryName(dst)!);
                    File.WriteAllBytes(dst, bytes);
                    wrote++;
                }
                files.Add(rel.Replace('\\', '/').ToLowerInvariant());
            }
            index[w] = new { files, missing_files = absent, loop = d.LoopAndRumble?.Loop.ToString() ?? "None", attenuation_db = d.StaticAttenuation };
        }
        Directory.CreateDirectory(outDir);
        File.WriteAllText(Path.Combine(outDir, "index.json"), JsonSerializer.Serialize(index, new JsonSerializerOptions { WriteIndented = true }));
        Console.WriteLine($"soundfiles: {want.Length} descriptors, {wrote} files written -> {outDir}");
        return 0;
    }

    /// <summary>A loose file under <paramref name="data"/> matched part by part ignoring case, as Windows resolves it; null when none.</summary>
    static string? LooseCi(string data, string rel)
    {
        var cur = data;
        foreach (var part in rel.Split('\\', StringSplitOptions.RemoveEmptyEntries))
        {
            if (!Directory.Exists(cur)) return null;
            var hit = Directory.EnumerateFileSystemEntries(cur).FirstOrDefault(e => string.Equals(Path.GetFileName(e), part, StringComparison.OrdinalIgnoreCase));
            if (hit is null) return null;
            cur = hit;
        }
        return File.Exists(cur) ? cur : null;
    }
}
