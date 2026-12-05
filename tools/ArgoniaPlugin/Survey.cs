using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

// survey <plugin paths in load order...>: the Start Game Enabled quests (load-order winners) and the story-manager tree.
static class Survey
{
    public static List<ISkyrimModGetter> Load(IEnumerable<string> paths) =>
        paths.Select(p => (ISkyrimModGetter)SkyrimMod.CreateFromBinaryOverlay(p, SkyrimRelease.SkyrimSE, NoStrings)).ToList();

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

    // Localized masters' strings are never read: no game text reaches our plugin (decision 0003).
    static readonly string Empty = Directory.CreateTempSubdirectory("argonia-nostrings").FullName;
    public static readonly Mutagen.Bethesda.Plugins.Binary.Parameters.BinaryReadParameters NoStrings = new()
    {
        StringsParam = new Mutagen.Bethesda.Strings.StringsReadParameters { StringsFolderOverride = Empty, BsaFolderOverride = Empty },
    };

    /// The load order's winning placed refs, as Winners<IPlacedGetter> gives them, without holding a record object of
    /// the world's refs: one pass keeps where each ref's winner stands (its plugin and its cell's place in that plugin's
    /// groups), and a record is read from its cell only when asked for.
    /// One table per load order (the list of plugins a command loaded), shared by every step that asks for it.
    public static PlacedTable Placed(List<ISkyrimModGetter> mods) => placedOf.GetValue(mods, m => new PlacedTable(m));
    static readonly System.Runtime.CompilerServices.ConditionalWeakTable<List<ISkyrimModGetter>, PlacedTable> placedOf = new();
    /// The load order's navmeshes (every copy), one table per load order.
    public static NavTable Navs(List<ISkyrimModGetter> mods) => navsOf.GetValue(mods, m => new NavTable(m));
    static readonly System.Runtime.CompilerServices.ConditionalWeakTable<List<ISkyrimModGetter>, NavTable> navsOf = new();

    /// The load order's winning records of every kind but refs, navmeshes and dialogue responses, by form key, read
    /// only when asked for: one pass keeps each key's winning plugin and record type; a lookup reads that plugin's
    /// records of that type once (one table per type asked for, never one of every record).
    public static RecordTable Records(List<ISkyrimModGetter> mods) => new(mods);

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
