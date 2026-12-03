using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

// doornamestudy <Skyrim.esm> <strings folder>: what a load door's destination gives the engine to name it by
// (docs/design/blocks.md, "A door's name"). For every load door whose destination door stands in an exterior cell of a
// worldspace: the worldspace and its name, whether the destination cell carries a name of its own and what, and the
// cell's location. Counts named and unnamed destination cells per worldspace and prints the named ones, so a door into
// a named exterior cell (Riverwood's, if it has one) can be read in game against what it shows. Console only: the
// strings are read to print names here and never reach a plugin of ours (decision 0003).
static class DoorNameStudy
{
    public static int Run(string[] a)
    {
        var p = new Mutagen.Bethesda.Plugins.Binary.Parameters.BinaryReadParameters
        {
            StringsParam = new Mutagen.Bethesda.Strings.StringsReadParameters { StringsFolderOverride = a[1], BsaFolderOverride = Directory.CreateTempSubdirectory("argonia-nobsa").FullName },
        };
        var mod = SkyrimMod.CreateFromBinaryOverlay(a[0], SkyrimRelease.SkyrimSE, p);
        var locName = mod.Locations.ToDictionary(l => l.FormKey, l => $"{l.EditorID} \"{l.Name?.String}\"");
        // every exterior cell by (worldspace, grid), and every ref's (worldspace, position) in a worldspace
        var cells = new Dictionary<(FormKey, int, int), ICellGetter>();
        var refPos = new Dictionary<FormKey, (IWorldspaceGetter ws, Noggog.P3Float pos)>();
        var refCell = new Dictionary<FormKey, string>();   // interior refs: their cell's editor id
        foreach (var ws in mod.Worldspaces)
        {
            if (ws.TopCell != null)
                foreach (var r in ws.TopCell.Persistent.OfType<IPlacedObjectGetter>()) if (r.Placement != null) refPos[r.FormKey] = (ws, r.Placement.Position);
            foreach (var b in ws.SubCells) foreach (var sb in b.Items) foreach (var c in sb.Items)
            {
                if (c.Grid != null) cells[(ws.FormKey, c.Grid.Point.X, c.Grid.Point.Y)] = c;
                foreach (var r in c.Persistent.Concat(c.Temporary).OfType<IPlacedObjectGetter>()) if (r.Placement != null) refPos[r.FormKey] = (ws, r.Placement.Position);
            }
        }
        foreach (var b in mod.Cells) foreach (var sb in b.SubBlocks) foreach (var c in sb.Cells)
            foreach (var r in c.Persistent.Concat(c.Temporary).OfType<IPlacedObjectGetter>()) refCell[r.FormKey] = $"{c.EditorID} \"{c.Name?.String}\"";
        var tally = new Dictionary<string, (int named, int unnamed)>();
        var shown = new HashSet<string>();
        foreach (var b in mod.Cells) foreach (var sb in b.SubBlocks) foreach (var c in sb.Cells)
            foreach (var r in c.Persistent.Concat(c.Temporary).OfType<IPlacedObjectGetter>())
            {
                if (r.TeleportDestination == null || !refPos.TryGetValue(r.TeleportDestination.Door.FormKey, out var dest)) continue;
                int gx = (int)Math.Floor(dest.pos.X / 4096f), gy = (int)Math.Floor(dest.pos.Y / 4096f);
                cells.TryGetValue((dest.ws.FormKey, gx, gy), out var dc);
                var nm = dc?.Name?.String;
                var key = $"{dest.ws.EditorID} \"{dest.ws.Name?.String}\"";
                var t = tally.GetValueOrDefault(key);
                tally[key] = string.IsNullOrEmpty(nm) ? (t.named, t.unnamed + 1) : (t.named + 1, t.unnamed);
                if (!string.IsNullOrEmpty(nm) && shown.Add($"{c.EditorID}>{gx},{gy}"))
                    Console.WriteLine($"named dest: from {c.EditorID} \"{c.Name?.String}\" door {r.FormKey} -> {dest.ws.EditorID} ({gx},{gy}) cell {dc!.EditorID} \"{nm}\" loc {(dc.Location.IsNull ? "-" : locName.GetValueOrDefault(dc.Location.FormKey))}");
            }
        foreach (var (k, v) in tally.OrderByDescending(kv => kv.Value.named + kv.Value.unnamed))
            Console.WriteLine($"worldspace {k}: doors into named exterior cells {v.named}, into unnamed {v.unnamed}");
        return 0;
    }
}
