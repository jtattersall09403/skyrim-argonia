using System.Globalization;
using System.Text.Json;

/// The numbers of the references that carry none of their own: the producers' (mist, road pieces, verges, waves: NewWorld.cs)
/// and the far copies of the isles' scenery (NewWorldWorldspaces.cs). Each has the number it was first given for as long as it
/// stands, by what and where it is, so taking one out or putting one in renumbers no other (what is built stays built). A
/// number once given is never given again. The file is `ref-ids.json` beside the world file; a file not there yet numbers all
/// in the order they are written, as they always were.
sealed class StableIds
{
    sealed record Block(uint Next, Dictionary<string, uint> Ids);

    readonly string path;
    readonly Dictionary<string, Block> was = new(StringComparer.Ordinal);
    readonly Dictionary<string, SortedDictionary<string, uint>> now = new(StringComparer.Ordinal);
    readonly Dictionary<string, uint> next = new(StringComparer.Ordinal);
    public int New { get; private set; }

    StableIds(string path) { this.path = path; }

    public static StableIds Load(string folder)
    {
        var r = new StableIds(Path.Combine(folder, "ref-ids.json"));
        if (File.Exists(r.path))
            foreach (var b in JsonDocument.Parse(File.ReadAllText(r.path)).RootElement.EnumerateObject())
                r.was[b.Name] = new Block(b.Value.GetProperty("next").GetUInt32(),
                                          b.Value.GetProperty("ids").EnumerateObject().ToDictionary(e => e.Name, e => e.Value.GetUInt32(), StringComparer.Ordinal));
        return r;
    }

    public static string Key(object what, params float[] at) =>
        what + "|" + string.Join(",", at.Select(v => v.ToString("R", CultureInfo.InvariantCulture)));

    /// The number of `key` in a block of numbers [first, last]: the one it has, else the next never given.
    public uint Take(string block, string key, uint first, uint last)
    {
        if (!now.TryGetValue(block, out var mine)) now[block] = mine = new(StringComparer.Ordinal);
        var k = key;
        for (var n = 2; mine.ContainsKey(k); n++) k = $"{key}#{n}";     // the same thing twice in one spot
        if (was.TryGetValue(block, out var b) && b.Ids.TryGetValue(k, out var id)) { mine[k] = id; return id; }
        var v = next.TryGetValue(block, out var x) ? x : b?.Next ?? first;
        if (v < first || v > last) throw new InvalidDataException($"ref-ids: {block} ran to {v:X6}, past {last:X6}");
        next[block] = v + 1;
        mine[k] = v;
        New++;
        return v;
    }

    public void Save()
    {
        var doc = now.OrderBy(b => b.Key, StringComparer.Ordinal).ToDictionary(
            b => b.Key, b => new { next = next.TryGetValue(b.Key, out var v) ? v : was[b.Key].Next, ids = b.Value });
        // the other blocks as the file holds them now: the world's references and the isles' copies are given by two steps of one write
        foreach (var (name, b) in Load(Path.GetDirectoryName(path)!).was) if (!doc.ContainsKey(name)) doc[name] = new { next = b.Next, ids = new SortedDictionary<string, uint>(b.Ids, StringComparer.Ordinal) };
        var tmp = path + ".tmp";
        File.WriteAllText(tmp, JsonSerializer.Serialize(doc));
        File.Move(tmp, path, true);
    }
}
