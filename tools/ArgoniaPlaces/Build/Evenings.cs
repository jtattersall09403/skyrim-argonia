// evenings <Data dir> <out.json> <plugin...>: where a settlement's named adults are in the late evening on an ordinary day
// (docs/research/skyrim/town-life.md, section 10). Reads the plugins as one load order (later wins), finds each
// settlement from its location's keywords, each named adult placed in it (a Unique NPC with a name, not a child, a
// guard or an animal, its placed reference not initially disabled), takes the first package of the person's list whose
// schedule covers each hour 18 to 22 on a day with no day of the week named, and puts where that package stands into one
// of: inn, own home, another's home, shop or work building, temple or hall, outdoors, travelling. Package conditions
// are not evaluated; the schedule is by day of week only as a count of the packages that name a day.
using System.Text.Json;
using System.Text.RegularExpressions;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

static class Evenings
{
    static readonly string[] Hours = { "18", "19", "20", "21", "22", "23" };
    static readonly string[] KindKeys = { "LocTypeCity", "LocTypeTown", "LocTypeOrcStronghold", "LocTypeFarm", "LocTypeLumberMill", "LocTypeSettlement" };

    public static int Run(string data, string outPath, string[] plugins)
    {
        var mods = plugins.Select(f => SkyrimMod.CreateFromBinaryOverlay(Path.Combine(data, f), SkyrimRelease.SkyrimSE, Survey.NoStrings)).ToList();
        var cache = mods.ToImmutableLinkCache();
        var winners = new Dictionary<FormKey, ICellGetter>();
        // every plugin's version of an interior: an override (Update.esm, a DLC) carries only the refs it changes, so a
        // cell's refs are the union of its versions, the latest version of each ref winning
        var versions = new Dictionary<FormKey, List<ICellGetter>>();
        IEnumerable<IPlacedGetter> RefsOf(ICellGetter w) => versions[w.FormKey].AsEnumerable().Reverse()
            .SelectMany(v => v.Persistent.Concat(v.Temporary)).DistinctBy(r => r.FormKey);
        var cellOfRef = new Dictionary<FormKey, ICellGetter>();
        var gridLoc = new Dictionary<(FormKey, int, int), FormKey>();     // exterior cell -> its location
        var wsOfPersistent = new Dictionary<FormKey, FormKey>();
        var worldCells = new List<(FormKey ws, ICellGetter cell)>();
        foreach (var m in mods)
        {
            foreach (var c in C.Interiors(m))
            {
                winners[c.FormKey] = c;
                if (!versions.TryGetValue(c.FormKey, out var vl)) versions[c.FormKey] = vl = new();
                vl.Add(c);
            }
            foreach (var ws in m.Worldspaces)
            {
                if (ws.TopCell is { } tc) worldCells.Add((ws.FormKey, tc));
                foreach (var c in C.Cells(ws)) worldCells.Add((ws.FormKey, c));
            }
        }
        foreach (var (ws, c) in worldCells)
        {
            if (c.Grid is { } g && !c.Location.IsNull) gridLoc[(ws, g.Point.X, g.Point.Y)] = c.Location.FormKey;
        }
        foreach (var c in winners.Values) foreach (var r in RefsOf(c)) cellOfRef[r.FormKey] = c;
        foreach (var (ws, c) in worldCells) foreach (var r in c.Persistent.Concat(c.Temporary)) { cellOfRef[r.FormKey] = c; wsOfPersistent[r.FormKey] = ws; }

        ILocationGetter? Loc(FormKey k) => k.IsNull ? null : cache.TryResolve<ILocationGetter>(k, out var l) ? l : null;
        HashSet<string> Keys(ILocationGetter l) => (l.Keywords ?? []).Select(k => cache.TryResolve<IKeywordGetter>(k.FormKey, out var kw) ? kw.EditorID ?? "" : "").ToHashSet();
        var parentChain = new Dictionary<FormKey, List<ILocationGetter>>();
        List<ILocationGetter> Chain(FormKey k)
        {
            if (parentChain.TryGetValue(k, out var c)) return c;
            var l = new List<ILocationGetter>();
            var cur = Loc(k);
            for (var i = 0; cur != null && i < 12; i++) { l.Add(cur); cur = Loc(cur.ParentLocation.FormKey); }
            return parentChain[k] = l;
        }
        // the settlement a location belongs to, and its kind
        (ILocationGetter? loc, string kind) Settlement(FormKey k)
        {
            var chain = Chain(k);
            foreach (var want in KindKeys)
                foreach (var l in chain) if (Keys(l).Contains(want)) return (l, want);
            return (null, "");
        }
        static string KindName(string key) => key switch
        {
            "LocTypeCity" => "city", "LocTypeTown" => "town", "LocTypeOrcStronghold" => "stronghold", "LocTypeFarm" or "LocTypeLumberMill" => "farm",
            "LocTypeSettlement" => "village", _ => key
        };
        var innRe = new Regex(@"Inn\b|Tavern|BanneredMare|BeeAndBarb|Candlehearth|WinkingSkeever|SleepingGiant|Cornerclub|FrozenHearth|SilverBlood|Vilemyr|DragonBridgeFourShields|MixedMug|RetchingNetch|OldHroldan|Nightgate|Braidwood|RaggedFlagon|Bannered|Drunken|DeadMansDrink|ThirstyTavern|Moorside", RegexOptions.IgnoreCase);
        string CellKind(ICellGetter c, string? homeCell)
        {
            if (c.Flags.HasFlag(Cell.Flag.IsInteriorCell) == false) return "outdoors";
            var edid = c.EditorID ?? "";
            var chain = Chain(c.Location.FormKey);
            var keys = chain.SelectMany(Keys).ToHashSet();
            if (Regex.IsMatch(edid, @"Bunkhouse|Lodging|Sleeper|DrainingHouse|Windmill", RegexOptions.IgnoreCase)) return homeCell == edid ? "home" : "otherhome";
            if (keys.Contains("LocTypeInn") || innRe.IsMatch(edid)) return "inn";
            if (homeCell != null && homeCell == edid) return "home";
            if (keys.Contains("LocTypeTemple") || keys.Contains("LocTypeGuild") || keys.Contains("LocTypeJail") || keys.Contains("LocTypePalace")
                || keys.Contains("LocTypeMilitaryFort") || keys.Contains("LocTypeBarracks") || Regex.IsMatch(edid, @"Temple|Hall|Barracks|Keep|Palace|Castle|Dragonsreach|Jail|Prison|College|Guild|Shrine|Longhouse|Jorrvaskr|Cidhna|Skyforge|Citadel|Cloud ?District", RegexOptions.IgnoreCase)) return "hall";
            if (keys.Contains("LocTypeStore") || keys.Contains("LocTypeBlacksmith") || keys.Contains("LocTypeShop") || keys.Contains("LocTypeBarracks")
                || Regex.IsMatch(edid, @"Shop|Store|Smithy|Smith|Forge|Mill|Mine|Trader|Goods|Apothec|Cauldron|Alchemy|Stable|Warehouse|Dock|Tannery|Market|Blacksmith|Armory|Smelter|Hold|Office|Workshop|Bloodworks|Farm|Fishery|Cannery", RegexOptions.IgnoreCase)) return "work";
            if (keys.Contains("LocTypeDwelling") || keys.Contains("LocTypeHouse") || keys.Contains("LocTypePlayerHouse") || Regex.IsMatch(edid, @"House|Home|Cabin|Hut|Shack|Cellar|Farmhouse|Tent|Residence", RegexOptions.IgnoreCase)) return "otherhome";
            return "otherinterior";
        }
        FormKey ExteriorLoc(FormKey refKey, ICellGetter c)
        {
            if (c.Grid is { } g)
            {
                var ws = worldCells.FirstOrDefault(w => ReferenceEquals(w.cell, c)).ws;
                if (gridLoc.TryGetValue((ws, g.Point.X, g.Point.Y), out var lk)) return lk;
            }
            return default;
        }
        // an actor's placement: its cell (interior) or its exterior location by position
        var races = new Dictionary<FormKey, bool>();
        bool Skip(INpcGetter n)
        {
            if (!cache.TryResolve<IRaceGetter>(n.Race.FormKey, out var race)) return true;
            var rid = race.EditorID ?? "";
            if (rid.Contains("Child", StringComparison.OrdinalIgnoreCase)) return true;
            var keys = (race.Keywords ?? []).Select(k => cache.TryResolve<IKeywordGetter>(k.FormKey, out var kw) ? kw.EditorID ?? "" : "").ToList();
            if (keys.Contains("ActorTypeAnimal") || keys.Contains("ActorTypeCreature") || keys.Contains("ActorTypeDaedra") || keys.Contains("ActorTypeUndead")) return true;
            var cls = n.Class.TryResolve(cache)?.EditorID ?? "";
            if (Regex.IsMatch(cls, @"^(Guard|Soldier|Jailor|Bandit|Warlock|Necro|Draugr|Vampire|Forsworn)", RegexOptions.IgnoreCase)) return true;
            foreach (var f in n.Factions) { var fe = f.Faction.TryResolve(cache)?.EditorID ?? ""; if (Regex.IsMatch(fe, @"^(IsGuardFaction|Guard.*Faction|Bandit|Forsworn|Vampire|Necromancer|Warlock|Draugr)", RegexOptions.IgnoreCase)) return true; }
            return false;
        }

        var rows = new List<Dictionary<string, object?>>();
        var seen = new HashSet<FormKey>();
        int dowPackages = 0, packagesRead = 0;
        // each placed NPC of a plugin, last plugin's version of a base first; a base placed twice counts once
        foreach (var m in mods.AsEnumerable().Reverse())
        {
            var placed = new List<(IPlacedNpcGetter r, ICellGetter cell, FormKey ws)>();
            foreach (var c in winners.Values)
                foreach (var r in RefsOf(c).OfType<IPlacedNpcGetter>()) placed.Add((r, c, default));
            foreach (var (ws, c) in worldCells) foreach (var r in c.Persistent.Concat(c.Temporary).OfType<IPlacedNpcGetter>()) placed.Add((r, c, ws));
            foreach (var (r, cell, ws) in placed.DistinctBy(p => p.r.FormKey))
            {
                if (r.MajorFlags.HasFlag(PlacedNpc.MajorFlag.InitiallyDisabled)) continue;
                if (!cache.TryResolve<INpcGetter>(r.Base.FormKey, out var npc)) continue;
                if (npc.Name == null || !npc.Configuration.Flags.HasFlag(NpcConfiguration.Flag.Unique)) continue;
                if (npc.Configuration.Flags.HasFlag(NpcConfiguration.Flag.IsGhost)) continue;
                if (!seen.Add(npc.FormKey)) continue;
                if (Skip(npc)) continue;
                // where it stands
                FormKey locKey; var interior = cell.Flags.HasFlag(Cell.Flag.IsInteriorCell);
                if (interior) locKey = cell.Location.FormKey;
                else
                {
                    var pos = r.Placement?.Position ?? default;
                    var gx = (int)Math.Floor(pos.X / 4096f); var gy = (int)Math.Floor(pos.Y / 4096f);
                    var wsk = ws;
                    if (!gridLoc.TryGetValue((wsk, cell.Grid?.Point.X ?? gx, cell.Grid?.Point.Y ?? gy), out locKey) && cell.Grid == null) gridLoc.TryGetValue((wsk, gx, gy), out locKey);
                }
                var (sl, sk) = Settlement(locKey);
                if (sl != null && Keys(sl).Contains("LocTypeInn")) sk = "inn";
                if (sl != null && (sl.EditorID ?? "").Contains("Sanctuary")) continue;
                if (sl == null)
                {   // a roadside inn: the location itself keyed as an inn
                    var self = Chain(locKey).FirstOrDefault(l => Keys(l).Contains("LocTypeInn"));
                    if (self == null) continue;
                    sl = self; sk = "inn";
                }
                // the person's packages (through an AI package template)
                var cur = npc; var guard = 0;
                while (cur.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.AIPackages) && cache.TryResolve<INpcGetter>(cur.Template.FormKey, out var t) && guard++ < 8) cur = t;
                var packs = cur.Packages.Select(p => p.TryResolve(cache)).Where(p => p != null).Select(p => p!).ToList();
                // the home cell: where its Sleep package stands, else its placement when that is an interior
                string? home = null;
                foreach (var p in packs)
                    if ((p.PackageTemplate.TryResolve(cache)?.EditorID ?? "").Contains("Sleep") && TargetCell(p, r, cache, cellOfRef) is { } hc && hc.Flags.HasFlag(Cell.Flag.IsInteriorCell)) { home = hc.EditorID; break; }
                if (home == null && interior) home = cell.EditorID;
                var hourCats = new List<string>();
                var hourCells = new List<string?>();
                var hourConds = new List<bool>();
                foreach (var hs in Hours)
                {
                    var h = int.Parse(hs); var t = h * 60 + 30;
                    IPackageGetter? hit = null;
                    foreach (var p in packs)
                    {
                        packagesRead++;
                        if (p.ScheduleDayOfWeek != Package.DayOfWeek.Any) { dowPackages++; continue; }
                        if (p.ScheduleDurationInMinutes <= 0) { hit ??= null; continue; }
                        if (p.ScheduleHour < 0) continue;
                        var start = p.ScheduleHour * 60 + p.ScheduleMinute; var d = ((t - start) % 1440 + 1440) % 1440;
                        if (d < p.ScheduleDurationInMinutes) { hit = p; break; }
                    }
                    hit ??= packs.FirstOrDefault(p => p.ScheduleDurationInMinutes <= 0 && p.ScheduleDayOfWeek == Package.DayOfWeek.Any);
                    if (hit == null) { hourCats.Add("none"); hourCells.Add(null); hourConds.Add(false); continue; }
                    hourConds.Add(hit.Conditions.Count > 0);
                    var tmpl = hit.PackageTemplate.TryResolve(cache)?.EditorID ?? "";
                    if (tmpl.StartsWith("Travel")) { hourCats.Add("travelling"); hourCells.Add(null); continue; }
                    var tc = TargetCell(hit, r, cache, cellOfRef);
                    hourCells.Add(tc?.EditorID ?? (interior ? cell.EditorID : null));
                    string cat;
                    if (tc == null) cat = tmpl.Contains("Sleep") ? "home" : interior ? CellKind(cell, home) : "outdoors";
                    else cat = tmpl.Contains("Sleep") ? "home" : CellKind(tc, home);
                    hourCats.Add(cat == "otherinterior" ? "work" : cat);
                }
                rows.Add(new()
                {
                    ["npc"] = npc.EditorID, ["settlement"] = sl.EditorID, ["kind"] = KindName(sk), ["mod"] = npc.FormKey.ModKey.FileName.String,
                    ["hours"] = hourCats, ["cells"] = hourCells, ["conditioned"] = hourConds,
                    ["home"] = home, ["placed"] = interior ? cell.EditorID : null,
                });
            }
        }
        // the inns of a settlement: interior cells whose location chain reaches it and keys an inn
        var innsOf = new Dictionary<string, HashSet<string>>();
        foreach (var c in winners.Values)
        {
            if (c.Location.IsNull) continue;
            var (sl, _) = Settlement(c.Location.FormKey);
            var self = Chain(c.Location.FormKey).Any(l => Keys(l).Contains("LocTypeInn")) || innRe.IsMatch(c.EditorID ?? "");
            if (sl == null || !self) continue;
            if (!innsOf.TryGetValue(sl.EditorID ?? "", out var s)) innsOf[sl.EditorID ?? ""] = s = new();
            s.Add(c.EditorID ?? "");
        }
        // each inn cell's room: sitting furniture (chairs, benches, stools, bar leans), idle markers, beds, navmesh area
        var innRooms = new Dictionary<string, object?>();
        foreach (var c in winners.Values)
        {
            var e = c.EditorID ?? "";
            if (!innsOf.Values.Any(v => v.Contains(e))) continue;
            int seats = 0, idles = 0, beds = 0; var seatKinds = new Dictionary<string, int>();
            foreach (var r in RefsOf(c).OfType<IPlacedObjectGetter>())
            {
                if ((r.MajorRecordFlagsRaw & 0x800) != 0) continue;     // initially disabled
                if (cache.TryResolve<IFurnitureGetter>(r.Base.FormKey, out var f))
                {
                    var fe = f.EditorID ?? "";
                    if (Regex.IsMatch(fe, "Bed", RegexOptions.IgnoreCase)) { beds++; continue; }
                    if (Regex.IsMatch(fe, "Chair|Bench|Stool|Throne|Sit|Lean|Counter|Wall", RegexOptions.IgnoreCase))
                    {
                        seats += Regex.IsMatch(fe, "Bench", RegexOptions.IgnoreCase) ? 2 : 1;
                        seatKinds[fe] = seatKinds.GetValueOrDefault(fe) + 1;
                    }
                }
                else if (cache.TryResolve<IIdleMarkerGetter>(r.Base.FormKey, out _)) idles++;
            }
            double area = 0;
            foreach (var nm in versions[c.FormKey].AsEnumerable().Reverse().SelectMany(v => v.NavigationMeshes).DistinctBy(n => n.FormKey))
            {
                var d = nm.Data; if (d == null) continue;
                var v = d.Vertices;
                foreach (var t in d.Triangles)
                {
                    var a = v[t.Vertices.X]; var b = v[t.Vertices.Y]; var q = v[t.Vertices.Z];
                    area += Math.Abs((b.X - a.X) * (q.Y - a.Y) - (q.X - a.X) * (b.Y - a.Y)) / 2.0;
                }
            }
            innRooms[e] = new Dictionary<string, object?> { ["seats"] = seats, ["idle_markers"] = idles, ["beds"] = beds, ["navmesh_m2"] = Math.Round(area / (70.0 * 70.0)), ["seat_bases"] = seatKinds };
        }
        Console.WriteLine("location types " + string.Join(", ", TypeCounts.Select(x => x.Key + "=" + x.Value)));
        Console.WriteLine($"{rows.Count} adults, {packagesRead} package looks, {dowPackages} packages name a day of the week");
        C.WriteJson(outPath, new Dictionary<string, object?> { ["people"] = rows, ["inns"] = innsOf.ToDictionary(k => k.Key, k => k.Value.ToList()), ["day_packages"] = dowPackages, ["rooms"] = innRooms });
        return 0;
    }

    public static readonly Dictionary<string, int> TypeCounts = new();
    /// The cell a package stands in, when it names one by a reference, a cell, or the person's linked reference.
    static ICellGetter? TargetCell(IPackageGetter p, IPlacedNpcGetter npcRef, ILinkCache cache, Dictionary<FormKey, ICellGetter> cellOfRef)
    {
        var loc = p.Data.Values.OfType<IPackageDataLocationGetter>().FirstOrDefault()?.Location.Target;
        if (loc == null) return null;
        var tn = loc.GetType().Name.Replace("BinaryOverlay", "") + (loc is ILocationFallbackGetter fb ? ":" + fb.Type : "");
        TypeCounts[tn] = TypeCounts.GetValueOrDefault(tn) + 1;
        FormKey k = default;
        switch (loc)
        {
            case ILocationTargetGetter rf: k = rf.Link.FormKey; break;
            case ILocationCellGetter cl: return cache.TryResolve<ICellGetter>(cl.Link.FormKey, out var cc) ? cc : null;
            default:
                if (tn.Contains("Linked", StringComparison.OrdinalIgnoreCase))
                {
                    var lr = npcRef.LinkedReferences.FirstOrDefault(x => x.KeywordOrReference.IsNull) ?? npcRef.LinkedReferences.FirstOrDefault();
                    if (lr != null) k = lr.Reference.FormKey;
                }
                break;
        }
        return !k.IsNull && cellOfRef.TryGetValue(k, out var c) ? c : null;
    }
}
