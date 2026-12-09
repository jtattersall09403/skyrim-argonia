using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Plugins.Records;

/// shopday <Data dir> <plugin...>: how each vendor faction's day is made in a load order, one line a vendor faction,
/// for every vendor faction of the plugins named (each record as the load order's winner): its hours (VENV), where it trades (PLVD and its radius), its
/// chest; each member's packages by hour with their flags and Unlock On Arrival; the room it owns, that room's public
/// flag, and the outer door into it with its lock as the ref's own record holds it. The evidence for a shop's day
/// (docs/research/skyrim/town-life.md rule 34).
public static class ShopDay
{
    public static int Run(string data, string[] plugins)
    {
        var mods = plugins.Select(f => SkyrimMod.CreateFromBinaryOverlay(Path.IsPathRooted(f) ? f : Path.Combine(data, f), SkyrimRelease.SkyrimSE, Survey.NoStrings)).ToList();
        var cache = mods.ToImmutableLinkCache();
        string Name(FormKey k) => k.IsNull ? "none" : cache.TryResolve<IMajorRecordGetter>(k, out var r) ? $"{r.EditorID ?? ""}[{k.ID:X6}]" : $"?{k.ID:X6}";
        // every interior's refs, and which cell holds a ref
        var cellOf = new Dictionary<FormKey, ICellGetter>();
        var cells = new List<ICellGetter>();
        foreach (var m in mods)
        {
            foreach (var c in C.Interiors(m)) { cells.Add(c); foreach (var r in c.Persistent.Concat(c.Temporary)) cellOf[r.FormKey] = c; }
            foreach (var ws in m.Worldspaces)
            {
                if (ws.TopCell is { } tc) foreach (var r in tc.Persistent.Concat(tc.Temporary)) cellOf[r.FormKey] = tc;
                foreach (var c in C.Cells(ws)) foreach (var r in c.Persistent.Concat(c.Temporary)) cellOf[r.FormKey] = c;
            }
        }
        var members = new Dictionary<FormKey, List<INpcGetter>>();
        foreach (var m in mods)
            foreach (var n in m.Npcs)
                foreach (var f in n.Factions) (members.TryGetValue(f.Faction.FormKey, out var l) ? l : members[f.Faction.FormKey] = new()).Add(n);
        string Loc(ILocationTargetRadiusGetter? l)
        {
            if (l == null) return "none";
            var t = l.Target;
            var kind = t.GetType().Name.Replace("BinaryOverlay", "");
            var what = t switch
            {
                ILocationTargetGetter lt => Name(lt.Link.FormKey) + (cellOf.TryGetValue(lt.Link.FormKey, out var c) ? $" in {c.EditorID}" : ""),
                ILocationCellGetter lc => Name(lc.Link.FormKey),
                ILocationFallbackGetter fb => fb.Type.ToString(),
                _ => "",
            };
            return $"{kind}:{what} r{l.Radius}";
        }
        var keys = mods.SelectMany(m => m.Factions.Select(x => x.FormKey)).Distinct();
        foreach (var f in keys.Select(k => cache.Resolve<IFactionGetter>(k)).Where(x => x.Flags.HasFlag(Faction.FactionFlag.Vendor)))
        {
            var v = f.VendorValues;
            Console.WriteLine($"faction {f.EditorID}[{f.FormKey.ID:X6}] hours {v?.StartHour}-{v?.EndHour} venv_radius {v?.Radius} stolen_only {v?.OnlyBuysStolenItems} not_sell_buy {v?.NotSellBuy} plvd {Loc(f.VendorLocation)} chest {Name(f.MerchantContainer.FormKey)}{(cellOf.TryGetValue(f.MerchantContainer.FormKey, out var cc) ? " in " + cc.EditorID : "")}");
            var owners = new HashSet<FormKey> { f.FormKey };
            foreach (var n in members.GetValueOrDefault(f.FormKey) ?? []) owners.Add(n.FormKey);
            string Side(IPlacedObjectGetter d) => $"{d.FormKey.ID:X6} lock {(d.Lock is { } lk ? $"{lk.Level} key {Name(lk.Key.FormKey)} flags {lk.Flags}" : "none")} owner {Name(d.Owner.FormKey)}";
            var shown = new HashSet<FormKey>();
            foreach (var room in cells.Where(c => owners.Contains(c.Owner.FormKey) || cellOf.TryGetValue(f.MerchantContainer.FormKey, out var mc) && mc.FormKey == c.FormKey))
            {
                if (!shown.Add(room.FormKey)) continue;
                var pairs = room.Persistent.Concat(room.Temporary).OfType<IPlacedObjectGetter>()
                    .Where(d => d.TeleportDestination is { } t && cellOf.TryGetValue(t.Door.FormKey, out var oc) && oc.FormKey != room.FormKey)
                    .Select(d => cache.TryResolve<IPlacedObjectGetter>(d.TeleportDestination!.Door.FormKey, out var od) ? $"inside {Side(d)} | outside {Side(od)} in {cellOf[od.FormKey].EditorID}" : $"inside {Side(d)} | outside ?");
                var lockList = cache.TryResolve<IFormListGetter>(room.LockList.FormKey, out var ll) ? $"{ll.EditorID}[{string.Join(",", ll.Items.Select(i => Name(i.FormKey)))}]" : Name(room.LockList.FormKey);
                Console.WriteLine($"  room {room.EditorID} owner {Name(room.Owner.FormKey)} public {room.Flags.HasFlag(Cell.Flag.PublicArea)} lock_list {lockList} doors [{string.Join("; ", pairs)}]");
            }
            foreach (var n in members.GetValueOrDefault(f.FormKey) ?? [])
            {
                Console.WriteLine($"  member {n.EditorID}[{n.FormKey.ID:X6}] ranks [{string.Join(", ", n.Factions.Select(x => $"{Name(x.Faction.FormKey)} {x.Rank}"))}]");
                foreach (var pk in n.Packages)
                {
                    if (!cache.TryResolve<IPackageGetter>(pk.FormKey, out var p)) continue;
                    var loc = p.Data.Values.OfType<IPackageDataLocationGetter>().FirstOrDefault()?.Location;
                    Console.WriteLine($"    package {p.EditorID} at {p.ScheduleHour}:{p.ScheduleMinute:00} for {p.ScheduleDurationInMinutes} min template {Name(p.PackageTemplate.FormKey)} flags [{p.Flags}] unlock_on_arrival {People.UnlockOnArrival(p, cache)} loc {Loc(loc)}");
                }
            }
        }
        return 0;
    }
}
