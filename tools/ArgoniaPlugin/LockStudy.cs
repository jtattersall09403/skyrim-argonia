using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

// lockstudy <plugins in load order...>: how Skyrim locks its town doors and times its people's days, read from the
// load order's winners (docs/research/skyrim/routines-and-locks.md). Prints editor ids, numbers and flags only; no game
// text is read and nothing is written (decision 0003).
//   CELL  <interior cell> public=<flag> owner=<cell owner> loc=<LocType> | the doors into it from outside: lock, key, owner
//   PACK  <npc> <package> template hour dur flags (the package's own lock/unlock flags among them)
//   KEY   <npc> carries <key>
//   SUM   aggregate counts by location type
static class LockStudy
{
    static readonly string[] Towns = ["Riverwood", "Whiterun", "Riften", "Ivarstead"];

    public static void Run(string[] paths)
    {
        var mods = Survey.Load(paths);
        foreach (var v in Enum.GetValues<Package.Flag>()) Console.WriteLine($"FLAG\t{v}\t0x{(uint)v:X}");
        foreach (var (_, (g, _)) in Survey.Winners<IGameSettingGetter>(mods))
            if (g.EditorID is { } ge && (ge.Contains("Lock", StringComparison.OrdinalIgnoreCase) || ge.Contains("Trespass", StringComparison.OrdinalIgnoreCase)))
                Console.WriteLine($"GMST\t{ge}\t{g switch { IGameSettingFloatGetter f => f.Data?.ToString(), IGameSettingIntGetter i => i.Data?.ToString(), IGameSettingBoolGetter b => b.Data?.ToString(), _ => "(text)" }}");
        var eid = new Dictionary<FormKey, string>();
        foreach (var m in mods) foreach (var r in m.EnumerateMajorRecords())
            if (r is not IPlacedGetter && r is not INavigationMeshGetter && r.EditorID is { } e) eid[r.FormKey] = e;
        string E(FormKey k) => k.IsNull ? "-" : eid.GetValueOrDefault(k) ?? k.ToString();
        var loc = Survey.Winners<ILocationGetter>(mods);
        var npcs = Survey.Winners<INpcGetter>(mods);
        var packs = Survey.Winners<IPackageGetter>(mods);
        var keys = Survey.Winners<IKeyGetter>(mods);
        var doors = Survey.Winners<IDoorGetter>(mods);

        var cells = new Dictionary<FormKey, (ICellGetter c, bool interior)>();
        var refs = new Dictionary<FormKey, (IPlacedObjectGetter r, FormKey cell)>();
        var actors = new Dictionary<FormKey, FormKey>();  // placed NPC -> base
        foreach (var m in mods)
        {
            void Cell(ICellGetter c, bool interior)
            {
                cells[c.FormKey] = (c, interior);
                foreach (var r in c.Temporary.Concat(c.Persistent))
                {
                    if (r is IPlacedObjectGetter po) refs[po.FormKey] = (po, c.FormKey);
                    if (r is IPlacedNpcGetter pn) actors[pn.FormKey] = pn.Base.FormKey;
                }
            }
            foreach (var b in m.Cells.Records) foreach (var sb in b.SubBlocks) foreach (var c in sb.Cells) Cell(c, true);
            foreach (var w in m.Worldspaces)
            {
                if (w.TopCell is { } top) Cell(top, false);
                foreach (var b in w.SubCells) foreach (var sb in b.Items) foreach (var c in sb.Items) Cell(c, false);
            }
        }
        string LocType(ICellGetter c)
        {
            if (c.Location.IsNull || !loc.TryGetValue(c.Location.FormKey, out var l)) return "none";
            var types = (l.rec.Keywords ?? []).Select(k => E(k.FormKey)).Where(s => s.StartsWith("LocType")).ToList();
            var pick = new[] { "LocTypeInn", "LocTypeStore", "LocTypeTemple", "LocTypeJail", "LocTypeBarracks", "LocTypeCastle",
                "LocTypeFarm", "LocTypePlayerHouse", "LocTypeHouse", "LocTypeGuild", "LocTypeMine" };
            return pick.FirstOrDefault(types.Contains) ?? (types.FirstOrDefault() ?? "untyped");
        }
        bool InTowns(string? e) => e != null && Towns.Any(t => e.StartsWith(t, StringComparison.OrdinalIgnoreCase));

        // the doors into each interior from an exterior cell
        var into = new Dictionary<FormKey, List<IPlacedObjectGetter>>();
        foreach (var (fk, (r, cell)) in refs)
        {
            if (!cells.TryGetValue(cell, out var from) || from.interior) continue;
            if (r.TeleportDestination is not { } td || td.Door.IsNull || !refs.TryGetValue(td.Door.FormKey, out var dest)) continue;
            if (!cells.TryGetValue(dest.cell, out var dc) || !dc.interior) continue;
            (into.TryGetValue(dest.cell, out var l) ? l : into[dest.cell] = []).Add(r);
        }
        var sum = new Dictionary<string, int>();
        void Add(string k) => sum[k] = sum.GetValueOrDefault(k) + 1;
        var keyDoor = new Dictionary<FormKey, string>();
        foreach (var (ck, (c, interior)) in cells.OrderBy(k => k.Value.c.EditorID))
        {
            if (!interior || !InTowns(c.EditorID) || !into.TryGetValue(ck, out var ds)) continue;
            var pub = c.Flags.HasFlag(Cell.Flag.PublicArea);
            var lt = LocType(c);
            var parts = ds.Select(d =>
            {
                var lk = d.Lock;
                var lvl = lk == null ? "none" : lk.Level.ToString();
                if (lk != null && !lk.Key.IsNull) keyDoor[lk.Key.FormKey] = c.EditorID ?? ck.ToString();
                Add($"{lt}\tpublic={pub}\tlock={lvl}\tdoorowner={(d.Owner.IsNull ? "no" : "yes")}\tcellowner={(c.Owner.IsNull ? "no" : "yes")}");
                var inner = d.TeleportDestination?.Door.FormKey is { } bk && refs.TryGetValue(bk, out var bd) ? bd.r.Lock : null;
                if (inner != null && !inner.Key.IsNull) keyDoor[inner.Key.FormKey] = c.EditorID ?? ck.ToString();
                var back = inner == null ? "none" : $"{inner.Level}{(inner.Key.IsNull ? "" : ":" + E(inner.Key.FormKey))}";
                Add($"inner\t{lt}\tpublic={pub}\t{(inner == null ? "none" : inner.Level.ToString())}\tkey={(inner == null || inner.Key.IsNull ? "no" : "yes")}");
                return $"door {d.FormKey.IDString()} inside={back} base={E(d.Base.FormKey)} lock={lvl}{(lk == null ? "" : $" key={E(lk.Key.FormKey)} lflags={lk.Flags}")} owner={E(d.Owner.FormKey)}";
            });
            Console.WriteLine($"CELL\t{c.EditorID}\tpublic={pub}\towner={E(c.Owner.FormKey)}\tloc={lt}\t{string.Join(" | ", parts)}");
        }
        // town people: their packages and their keys
        var townFactions = new[] { "TownRiverwoodFaction", "TownWhiterunFaction", "TownRiftenFaction", "TownIvarsteadFaction" };
        var placedBases = actors.Values.ToHashSet();
        foreach (var (nk, (n, _)) in npcs.OrderBy(k => k.Value.rec.EditorID))
        {
            if (!placedBases.Contains(nk)) continue;
            var facs = n.Factions.Select(f => E(f.Faction.FormKey)).ToList();
            var town = townFactions.FirstOrDefault(facs.Contains);
            if (town == null) continue;
            var job = string.Join(",", facs.Where(f => f.StartsWith("Job") || f.StartsWith("GuardFaction") || f.StartsWith("Services")));
            foreach (var p in n.Packages)
            {
                if (!packs.TryGetValue(p.FormKey, out var pk)) continue;
                var k = pk.rec;
                var tpl = k.PackageTemplate.IsNull ? null : packs.GetValueOrDefault(k.PackageTemplate.FormKey).rec;
                Console.WriteLine($"PACK\t{town}\t{n.EditorID}\t{job}\t{k.EditorID}\ttpl={tpl?.EditorID ?? "-"}\th={k.ScheduleHour}:{k.ScheduleMinute:00}\tdur={k.ScheduleDurationInMinutes}\tflags=0x{(uint)k.Flags:X}");
                foreach (var v in Enum.GetValues<Package.Flag>()) if (((uint)k.Flags & (uint)v) != 0) Add($"packflag\t{tpl?.EditorID ?? "-"}\t{v}");
                for (var bit = 0; bit < 32; bit++) if (((uint)k.Flags & (1u << bit)) != 0 && !Enum.GetValues<Package.Flag>().Any(v => (uint)v == (1u << bit))) Add($"packflag\t{tpl?.EditorID ?? "-"}\tbit0x{1u << bit:X}");
            }
            foreach (var it in n.Items ?? [])
                if (keys.ContainsKey(it.Item.Item.FormKey))
                    Console.WriteLine($"KEY\t{town}\t{n.EditorID}\t{job}\t{E(it.Item.Item.FormKey)}\topens={keyDoor.GetValueOrDefault(it.Item.Item.FormKey, "-")}");
        }
        foreach (var (k, v) in sum.OrderBy(k => k.Key)) Console.WriteLine($"SUM\t{k}\t{v}");
    }
}
