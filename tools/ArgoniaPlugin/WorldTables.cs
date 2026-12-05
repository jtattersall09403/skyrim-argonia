// The load order's winners by form key without holding the world in memory. A table of the world's record objects
// (1.56 million refs of the new world's load order) costs gigabytes of heap; one walk over them that keeps only small
// values costs a second or two and a few hundred megabytes. A record object is read only when a lookup asks for it.
//   PlacedTable: every placed ref (as Survey.Winners<IPlacedGetter>): its winning plugin and where it stands in it.
//   RecordTable: every other record (as an untyped link cache): its winning plugin and its record type.
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

public sealed class PlacedTable
{
    // a cell's place in its plugin: the worldspace's index (-1 for an interior), then the block, sub-block and cell
    // indices of its group, or for a worldspace's persistent cell block -1
    readonly record struct CellAt(int Mod, int World, int Block, int Sub, int Cell);
    readonly List<ISkyrimModGetter> mods;
    readonly List<CellAt> cells = [];
    // the ref's form key -> its winning cell (index into cells) and where it stands (x, y; NaN with no placement)
    readonly Dictionary<FormKey, (int cell, float x, float y, int type)> winner = [];
    readonly List<Type> types = [];
    readonly Dictionary<FormKey, CellAt> cellWinner = [];   // every cell walked (persistent, exterior, interior) -> its winner
    readonly Dictionary<FormKey, (ICellGetter rec, ModKey from)> cellRead = [];
    readonly List<CellAt> walked = [];                          // every cell of every plugin, in the walk's order
    readonly Dictionary<FormKey, List<int>> copies = [];        // a cell's form key -> each plugin's copy (into walked)   // the refs' record types (overlay classes): placed objects, actors, hazards...
    // a cell's refs once read, by form key: one read of a cell for all the refs asked of it (each read of a cell
    // copies its group's bytes, which every record read from it holds)
    readonly Dictionary<int, Dictionary<FormKey, IPlacedGetter>> cellRefs = [];
    readonly Func<IPlacedGetter, bool>? keep;
    readonly bool persistentTop = false;

    /// Every placed ref of the load order; or, given a world, only that world's (its persistent cell's persistent refs
    /// and its exterior cells'), and given keep, only the refs it keeps (a ref it drops leaves an earlier winner standing).
    public PlacedTable(List<ISkyrimModGetter> mods, FormKey? world = null, Func<IPlacedGetter, bool>? keep = null)
    {
        this.mods = mods; this.keep = keep; persistentTop = world != null;
        for (var mi = 0; mi < mods.Count; mi++)
        {
            var m = mods[mi];
            var wi = 0;
            foreach (var w in m.Worldspaces)
            {
                if (world != null && w.FormKey != world) { wi++; continue; }
                if (w.TopCell is { } tc) Add(new CellAt(mi, wi, -1, 0, 0), tc);
                var bi = 0;
                foreach (var b in w.SubCells)
                {
                    var si = 0;
                    foreach (var s in b.Items)
                    {
                        var ci = 0;
                        foreach (var c in s.Items) Add(new CellAt(mi, wi, bi, si, ci++), c);
                        si++;
                    }
                    bi++;
                }
                wi++;
            }
            if (world != null) continue;
            var ib = 0;
            foreach (var b in m.Cells.Records)
            {
                var si = 0;
                foreach (var s in b.SubBlocks)
                {
                    var ci = 0;
                    foreach (var c in s.Cells) Add(new CellAt(mi, -1, ib, si, ci++), c);
                    si++;
                }
                ib++;
            }
        }
    }

    void Add(CellAt at, ICellGetter c)
    {
        cellWinner[c.FormKey] = at;
        if (!copies.TryGetValue(c.FormKey, out var cl)) copies[c.FormKey] = cl = [];
        cl.Add(walked.Count); walked.Add(at);
        int? i = null;
        foreach (var r in at.Block < 0 && persistentTop ? c.Persistent : c.Persistent.Concat(c.Temporary))
        {
            if (keep != null && !keep(r)) continue;
            i ??= Push(at);
            var p = r switch { IPlacedObjectGetter o => o.Placement?.Position, IPlacedNpcGetter n => n.Placement?.Position, _ => null };
            var t = r.GetType(); var ti = types.IndexOf(t); if (ti < 0) { ti = types.Count; types.Add(t); }
            winner[r.FormKey] = (i.Value, p?.X ?? float.NaN, p?.Y ?? float.NaN, ti);
        }
    }
    int Push(CellAt at) { cells.Add(at); return cells.Count - 1; }

    ICellGetter CellOf(CellAt a) => Groups.Cell(mods, a.Mod, a.World, a.Block, a.Sub, a.Cell, groups);
    readonly Dictionary<(int, int, int), object> groups = [];

    public bool ContainsKey(FormKey k) => winner.ContainsKey(k);

    /// The winning record of a cell (as Survey.Winners<ICellGetter> gives it), read when first asked for.
    public bool TryGetCell(FormKey k, out (ICellGetter rec, ModKey from) v)
    {
        if (cellRead.TryGetValue(k, out v)) return true;
        if (!cellWinner.TryGetValue(k, out var a)) return false;
        cellRead[k] = v = (CellOf(a), mods[a.Mod].ModKey);
        return true;
    }
    /// Every plugin's copy of these cells, as EnumerateMajorRecords<ICellGetter> over the plugins in order meets them.
    public IEnumerable<ICellGetter> Copies(IEnumerable<FormKey> keys)
    {
        foreach (var i in keys.Distinct().SelectMany(k => copies.TryGetValue(k, out var l) ? l : []).Order())
            yield return CellOf(walked[i]);
    }

    public (ICellGetter rec, ModKey from) Cell(FormKey k) => TryGetCell(k, out var v) ? v : throw new KeyNotFoundException($"{k} is no cell of the load order");

    /// The winner's record type (its overlay class), or null, without reading the record.
    public Type? TypeOf(FormKey k) => winner.TryGetValue(k, out var w) ? types[w.type] : null;

    /// The winners standing within radius of x, y on both axes, in the order the walk first met them.
    public IEnumerable<IPlacedGetter> Near(float x, float y, float radius)
    {
        foreach (var (k, w) in winner)
            if (MathF.Abs(w.x - x) < radius && MathF.Abs(w.y - y) < radius && TryGetValue(k, out var v)) yield return v.rec;
    }
    public int Count => winner.Count;

    public bool TryGetValue(FormKey k, out (IPlacedGetter rec, ModKey from) v)
    {
        v = default;
        if (!winner.TryGetValue(k, out var w)) return false;
        var a = cells[w.cell];
        if (!cellRefs.TryGetValue(w.cell, out var refs))
        {
            cellRefs[w.cell] = refs = [];
            var c = CellOf(a);
            foreach (var x in a.Block < 0 && persistentTop ? c.Persistent : c.Persistent.Concat(c.Temporary)) if (keep == null || keep(x)) refs[x.FormKey] = x;
        }
        v = (refs[k], mods[a.Mod].ModKey);
        return true;
    }

    public (IPlacedGetter rec, ModKey from) this[FormKey k] => TryGetValue(k, out var v) ? v : throw new KeyNotFoundException($"{k} is no placed ref of the load order");
}

public sealed class RecordTable
{
    readonly List<ISkyrimModGetter> mods;
    readonly List<(Type concrete, Type getter)> types = [];
    readonly Dictionary<Type, int> typeIx = [];
    readonly Dictionary<FormKey, (int mod, int type)> winner = [];
    readonly Dictionary<(int mod, Type getter), Dictionary<FormKey, IMajorRecordGetter>> byType = [];

    public RecordTable(List<ISkyrimModGetter> mods)
    {
        this.mods = mods;
        for (var mi = 0; mi < mods.Count; mi++)
            foreach (var r in mods[mi].EnumerateMajorRecords())
            {
                if (r is IPlacedGetter) continue;
                var t = r.GetType();
                if (!typeIx.TryGetValue(t, out var ti)) { typeIx[t] = ti = types.Count; types.Add((t, r.Registration.GetterType)); }
                winner[r.FormKey] = (mi, ti);
            }
    }

    public int Count => winner.Count;

    /// The winner's record type (its overlay class), or null: enough to say whether a link of a given type resolves.
    public Type? TypeOf(FormKey k) => winner.TryGetValue(k, out var w) ? types[w.type].concrete : null;

    /// The winner of a key that is no navmesh or dialogue response (the records a form's text and names come from), or null.
    public IMajorRecordGetter? GetValueOrDefault(FormKey k) => Get(k) is { } r && r is not INavigationMeshGetter and not IDialogResponsesGetter ? r : null;

    public IMajorRecordGetter? Get(FormKey k)
    {
        if (!winner.TryGetValue(k, out var w)) return null;
        var g = types[w.type].getter;
        if (!byType.TryGetValue((w.mod, g), out var d))
        {
            byType[(w.mod, g)] = d = [];
            foreach (var r in mods[w.mod].EnumerateMajorRecords(g)) d[r.FormKey] = r;
        }
        return d.GetValueOrDefault(k);
    }
}

/// A cell read back from its place in a plugin's groups. Each read of a block or sub-block group copies its bytes, and
/// every record read from it keeps that copy: so the groups read are kept and shared by every cell read from them.
static class Groups
{
    // one cache per plugin, shared by every table that reads it: a block read by two tables is copied once
    static readonly System.Runtime.CompilerServices.ConditionalWeakTable<ISkyrimModGetter, Dictionary<(int, int, int), object>> shared = new();
    public static ICellGetter Cell(List<ISkyrimModGetter> mods, int mod, int world, int block, int sub, int cell, Dictionary<(int, int, int), object> _)
    {
        var m = mods[mod];
        var kept = shared.GetValue(m, k => []);
        mod = 0;
        if (world < 0)
        {
            var sb = (ICellSubBlockGetter)(kept.TryGetValue((mod, -1, block * 100 + sub), out var o) ? o
                : kept[(mod, -1, block * 100 + sub)] = m.Cells.Records.ElementAt(block).SubBlocks.ElementAt(sub));
            return sb.Cells.ElementAt(cell);
        }
        var w = (IWorldspaceGetter)(kept.TryGetValue((mod, world, int.MinValue), out var wo) ? wo : kept[(mod, world, int.MinValue)] = m.Worldspaces.ElementAt(world));
        if (block < 0) return w.TopCell!;
        var b = (IWorldspaceBlockGetter)(kept.TryGetValue((mod, world, block), out var bo) ? bo : kept[(mod, world, block)] = w.SubCells.ElementAt(block));
        return b.Items.ElementAt(sub).Items.ElementAt(cell);
    }
}

/// The load order's navmeshes by form key: every plugin's copy in load order, and where the first copy came in the walk
/// over every plugin's navmeshes (the order a dictionary filled by that walk would list them).
public sealed class NavTable
{
    readonly Dictionary<FormKey, (int first, List<INavigationMeshGetter> copies)> all = [];
    public NavTable(List<ISkyrimModGetter> mods)
    {
        var i = 0;
        foreach (var m in mods)
            foreach (var n in m.EnumerateMajorRecords<INavigationMeshGetter>())
            {
                if (!all.TryGetValue(n.FormKey, out var e)) all[n.FormKey] = e = (i, []);
                e.copies.Add(n); i++;
            }
    }
    /// The winners of these keys, in the order the walk first met each.
    public IEnumerable<(FormKey key, INavigationMeshGetter rec)> Winners(IEnumerable<FormKey> keys) =>
        keys.Where(all.ContainsKey).Distinct().OrderBy(k => all[k].first).Select(k => (k, all[k].copies[^1]));
    /// Every copy of these keys.
    public IEnumerable<INavigationMeshGetter> Copies(IEnumerable<FormKey> keys) => keys.Distinct().SelectMany(k => all.TryGetValue(k, out var e) ? e.copies : []);
}
