using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

// survey <plugin paths in load order...>: the Start Game Enabled quests (load-order winners) and the story-manager tree.
static class Survey
{
    /// Set by `many` (Many.cs): a plugin opened once is kept for the process's later commands, by its full path.
    public static bool Keep;
    static readonly Dictionary<string, ISkyrimModGetter> Kept = new(StringComparer.Ordinal);
    public static ISkyrimModGetter One(string p)
    {
        if (!Keep) return SkyrimMod.CreateFromBinaryOverlay(p, SkyrimRelease.SkyrimSE, NoStrings);
        var full = Path.GetFullPath(p);
        if (!Kept.TryGetValue(full, out var m)) Kept[full] = m = SkyrimMod.CreateFromBinaryOverlay(p, SkyrimRelease.SkyrimSE, NoStrings);
        return m;
    }
    public static List<ISkyrimModGetter> Load(IEnumerable<string> paths) => paths.Select(One).ToList();

    /// Under `many` (Keep), one list for every list of the same opened plugins in the same order: the tables kept per
    /// load order (Placed, Navs, WorldWinner) are then made once for the process, where each command and each check
    /// that built its own list (`mods.Append(ours).ToList()`) made them again. Without Keep, the list itself.
    static readonly Dictionary<string, List<ISkyrimModGetter>> same = new(StringComparer.Ordinal);
    public static List<ISkyrimModGetter> Same(List<ISkyrimModGetter> mods)
    {
        if (!Keep) return mods;
        var key = string.Join("|", mods.Select(m => $"{m.ModKey.FileName}@{System.Runtime.CompilerServices.RuntimeHelpers.GetHashCode(m)}"));
        lock (same)
        {
            if (same.TryGetValue(key, out var hit) && hit.Count == mods.Count && hit.Zip(mods).All(p => ReferenceEquals(p.First, p.Second))) return hit;
            same[key] = mods; return mods;
        }
    }

    /// With ARGONIA_MEMLOG set, one stderr line per step: seconds since start, the managed heap and the process's peak.
    static readonly System.Diagnostics.Stopwatch Clock = System.Diagnostics.Stopwatch.StartNew();
    /// Every run also appends each step to ARGONIA_PHASES (a JSONL file: plugin.sh names one per plugin under
    /// ~/.argonia/state/seed-phases), so the real runs carry their own phase table.
    static readonly string? Phases = Environment.GetEnvironmentVariable("ARGONIA_PHASES");
    static readonly string RunAt = DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ");
    /// Seconds spent in each costly search since the last step (walks, nearest points, surfaces): a step's line names them.
    static readonly Dictionary<string, long> spent = [];
    public static void Spend(string what, long t0) { lock (spent) spent[what] = spent.GetValueOrDefault(what) + System.Diagnostics.Stopwatch.GetTimestamp() - t0; }
    static string Spent()
    {
        lock (spent)
        {
            var s = string.Join(",", spent.Where(k => k.Value > 0).Select(k => $"\"{k.Key}\":{(double)k.Value / System.Diagnostics.Stopwatch.Frequency:F1}"));
            spent.Clear();
            return s;
        }
    }
    public static void Lap(string step)
    {
        if (Phases != null)
        {
            var pr = System.Diagnostics.Process.GetCurrentProcess();
            try { File.AppendAllText(Phases, $"{{\"run\":\"{RunAt}\",\"step\":{System.Text.Json.JsonSerializer.Serialize(step)},\"s\":{Clock.Elapsed.TotalSeconds:F1},\"heap_mb\":{GC.GetTotalMemory(false) >> 20},\"rss_mb\":{pr.WorkingSet64 >> 20},\"peak_mb\":{pr.PeakWorkingSet64 >> 20},\"spent\":{{{Spent()}}}}}\n"); } catch (IOException) { }
        }
        if (Environment.GetEnvironmentVariable("ARGONIA_MEMLOG") == null) return;
        if (Environment.GetEnvironmentVariable("ARGONIA_MEMLOG") == "gc") GC.Collect();   // the live heap, not what waits to be collected
        var p = System.Diagnostics.Process.GetCurrentProcess();
        Console.Error.WriteLine($"memlog {step}: {Clock.Elapsed.TotalSeconds:F1} s, heap {GC.GetTotalMemory(false) >> 20} MB, peak {p.PeakWorkingSet64 >> 20} MB");
    }

    // NoStrings reads a localized plugin's names as empty: for surveys and reads only, never for a plugin a record is
    // copied out of (Localized below), or the copy reaches the game with no name (a chest with no prompt, an
    // ingredient shown as <missing name>; owner, #128 item 33).
    /// A scratch folder that goes when the process ends, however it ends short of a kill: a tool that makes one and
    /// leaves it fills /tmp (590 folders of 38 MB, 2026-12-16).
    public static string Scratch(string prefix)
    {
        var d = Directory.CreateTempSubdirectory(prefix).FullName;
        AppDomain.CurrentDomain.ProcessExit += (_, _) => { try { Directory.Delete(d, true); } catch (Exception) { } };
        return d;
    }
    static readonly string Empty = Scratch("argonia-nostrings");
    public static readonly Mutagen.Bethesda.Plugins.Binary.Parameters.BinaryReadParameters NoStrings = new()
    {
        StringsParam = new Mutagen.Bethesda.Strings.StringsReadParameters { StringsFolderOverride = Empty, BsaFolderOverride = Empty },
    };

    // A plugin read with its own string tables, so a record copied out of a localized plugin (Skyrim.esm, the DLC,
    // Creation Club files) carries its name into our plugin as plain text. The tables come from the Strings folder and
    // the BSAs beside each plugin, copied once per plugin into one throwaway folder (Mutagen's own BSA lookup needs the
    // game's ini, which Linux has not got). The plugin we write is a derived file made on the player's machine from
    // his own game, never committed (decisions 0003, 0014).
    /// A plugin's loose English string tables wherever its mod holds them: a strings folder (any case) beside the
    /// plugin, and in every staged mod (~/.argonia/stack/MO2/mods/*/strings) the tables named after the plugin, since
    /// a plugin the catalogue unpacked (out/places/catalogue/plugins/<mod>/) lies apart from its mod's strings folder.
    public static IEnumerable<string> LooseTables(string dir, string stem, string? modsRoot = null)
    {
        modsRoot ??= Path.Combine(Environment.GetEnvironmentVariable("HOME") ?? "", ".argonia/stack/MO2/mods");
        static IEnumerable<string> StringsDirs(string d) => Directory.Exists(d)
            ? Directory.EnumerateDirectories(d).Where(x => string.Equals(Path.GetFileName(x), "strings", StringComparison.OrdinalIgnoreCase))
            : [];
        var seen = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (var f in StringsDirs(dir).SelectMany(Directory.EnumerateFiles).Order(StringComparer.Ordinal))
            if (f.Contains("_english.", StringComparison.OrdinalIgnoreCase) && seen.Add(Path.GetFileName(f))) yield return f;
        if (!Directory.Exists(modsRoot)) yield break;
        foreach (var f in Directory.EnumerateDirectories(modsRoot).Order(StringComparer.Ordinal).SelectMany(StringsDirs).SelectMany(Directory.EnumerateFiles))
        {
            var n = Path.GetFileName(f);
            if (n.StartsWith(stem + "_english.", StringComparison.OrdinalIgnoreCase) && seen.Add(n)) yield return f;
        }
    }

    static string? stringsDir;
    static readonly HashSet<string> stringsFrom = new(StringComparer.Ordinal);
    public static Mutagen.Bethesda.Plugins.Binary.Parameters.BinaryReadParameters Localized(string pluginPath)
    {
        var dir = Path.GetDirectoryName(Path.GetFullPath(pluginPath))!;
        var stem = Path.GetFileNameWithoutExtension(pluginPath);
        stringsDir ??= Scratch("argonia-strings");
        if (stringsFrom.Add(Path.GetFullPath(pluginPath)))
        {
            void Put(string name, byte[] bytes)
            {
                // Linux is case-sensitive and archives store names in lower case: write the spellings Mutagen may ask for
                var nstem = Path.GetFileNameWithoutExtension(name); var ext = Path.GetExtension(name);
                var cut = nstem.LastIndexOf('_'); if (cut < 1) return;
                var mod = nstem[..cut]; var lang = nstem[(cut + 1)..].ToLowerInvariant();
                var plugin = Directory.EnumerateFiles(dir).Select(Path.GetFileNameWithoutExtension)
                    .FirstOrDefault(p => string.Equals(p, mod, StringComparison.OrdinalIgnoreCase)) ?? mod;
                var Lang = char.ToUpper(lang[0]) + lang[1..];
                foreach (var n in new[] { name, $"{plugin}_{lang}{ext}", $"{plugin}_{Lang}{ext}", $"{plugin}_{Lang}{ext.ToUpperInvariant()}", $"{plugin}_{lang}{ext.ToUpperInvariant()}" })
                    File.WriteAllBytes(Path.Combine(stringsDir, n), bytes);
            }
            foreach (var f in LooseTables(dir, stem)) Put(Path.GetFileName(f), File.ReadAllBytes(f));
            // the archives the game opens for this plugin: those named after it, and Skyrim - Interface.bsa, which
            // holds the string tables of the base game and its three DLCs (measured: Dragonborn.esm's are not in
            // Dragonborn.bsa), each archive read once
            bool Its(string bsa) => (Path.GetFileNameWithoutExtension(bsa).StartsWith(stem, StringComparison.OrdinalIgnoreCase)
                || Path.GetFileName(bsa).Equals("Skyrim - Interface.bsa", StringComparison.OrdinalIgnoreCase)) && stringsFrom.Add(bsa);
            foreach (var bsa in Directory.GetFiles(dir, "*.bsa").Where(Its))
                foreach (var e in Mutagen.Bethesda.Archives.Archive.CreateReader(Mutagen.Bethesda.GameRelease.SkyrimSE, bsa).Files)
                    if (e.Path.Replace('\\', '/').StartsWith("strings/", StringComparison.OrdinalIgnoreCase) && e.Path.Contains("_english.", StringComparison.OrdinalIgnoreCase))
                        Put(Path.GetFileName(e.Path.Replace('\\', '/')), e.GetBytes());
        }
        return new() { StringsParam = new Mutagen.Bethesda.Strings.StringsReadParameters { StringsFolderOverride = stringsDir, BsaFolderOverride = Empty } };
    }

    /// The load order's winning placed refs, as Winners<IPlacedGetter> gives them, without holding a record object of
    /// the world's refs: one pass keeps where each ref's winner stands (its plugin and its cell's place in that plugin's
    /// groups), and a record is read from its cell only when asked for.
    /// One table per load order (the list of plugins a command loaded), shared by every step that asks for it.
    public static PlacedTable Placed(List<ISkyrimModGetter> mods) => placedOf.GetValue(Same(mods), m => new PlacedTable(m));
    static readonly System.Runtime.CompilerServices.ConditionalWeakTable<List<ISkyrimModGetter>, PlacedTable> placedOf = new();
    /// The load order's navmeshes (every copy), one table per load order.
    public static NavTable Navs(List<ISkyrimModGetter> mods) => navsOf.GetValue(Same(mods), m => new NavTable(m));
    static readonly System.Runtime.CompilerServices.ConditionalWeakTable<List<ISkyrimModGetter>, NavTable> navsOf = new();

    /// The load order's winning records of every kind but refs, navmeshes and dialogue responses, by form key, read
    /// only when asked for: one pass keeps each key's winning plugin and record type; a lookup reads that plugin's
    /// records of that type once (one table per type asked for, never one of every record).
    public static RecordTable Records(List<ISkyrimModGetter> mods) => recordsOf.GetValue(Same(mods), m => new(m));
    static readonly System.Runtime.CompilerServices.ConditionalWeakTable<List<ISkyrimModGetter>, RecordTable> recordsOf = new();

    /// One world's winning record and its plugin: the last plugin whose Worldspaces group holds it, looked up by key
    /// and kept per load order. Never Winners<IWorldspaceGetter>: that enumerates every world of every plugin, and in an
    /// overlay each world's whole group is materialised (ArgoniaNewWorld.esm's world ran a 3.2 GB heap out of memory at
    /// every quest placement, so every quests seed ran again unbounded at 6.6 to 9.6 GB; 2026-12-15).
    public static (IWorldspaceGetter rec, ModKey from) WorldWinner(List<ISkyrimModGetter> mods, FormKey wk)
    {
        var byKey = worldsOf.GetValue(Same(mods), _ => new());
        lock (byKey)
        {
            if (byKey.TryGetValue(wk, out var hit)) return hit;
            for (var i = mods.Count - 1; i >= 0; i--)
                if (mods[i].Worldspaces.TryGetValue(wk, out var w)) return byKey[wk] = (w, mods[i].ModKey);
            throw new KeyNotFoundException($"world {wk} is in no plugin of the load order");
        }
    }
    static readonly System.Runtime.CompilerServices.ConditionalWeakTable<List<ISkyrimModGetter>, Dictionary<FormKey, (IWorldspaceGetter, ModKey)>> worldsOf = new();

    public static Dictionary<FormKey, (T rec, ModKey from)> Winners<T>(List<ISkyrimModGetter> mods) where T : class, IMajorRecordGetter
    {
        var w = new Dictionary<FormKey, (T, ModKey)>();
        foreach (var m in mods) foreach (var r in m.EnumerateMajorRecords<T>()) w[r.FormKey] = (r, m.ModKey);
        return w;
    }

    public static void Run(string[] paths)
    {
        var mods = Load(paths);
        var quests = Winners<IQuestGetter>(mods);
        foreach (var (fk, (q, from)) in quests.OrderBy(k => k.Key.ModKey.Name).ThenBy(k => k.Key.ID))
            if (q.Flags.HasFlag(Quest.Flag.StartGameEnabled))
                Console.WriteLine($"SGE\t{fk}\t{q.EditorID}\twinner={from}\tpri={q.Priority}");
        var nodes = Winners<IAStoryManagerNodeGetter>(mods);
        foreach (var (fk, (n, from)) in nodes.OrderBy(k => k.Key.ModKey.Name).ThenBy(k => k.Key.ID))
        {
            var parent = n.Parent.FormKey;
            var ptype = nodes.TryGetValue(parent, out var p) ? p.rec.GetType().Name.Replace("BinaryOverlay", "") : "none";
            var quest = n is IStoryManagerQuestNodeGetter qn ? string.Join(",", qn.Quests.Select(x => quests.TryGetValue(x.Quest.FormKey, out var qq) ? qq.rec.EditorID : x.Quest.FormKey.ToString())) : "";
            var ev = n is IStoryManagerEventNodeGetter en ? en.Type.ToString() : "";
            Console.WriteLine($"SMN\t{fk}\t{n.GetType().Name.Replace("BinaryOverlay", "")}\t{n.EditorID}\twinner={from}\tparent={parent}({ptype})\tconds={n.Conditions.Count}\t{ev}\t{quest}");
        }
    }
}
