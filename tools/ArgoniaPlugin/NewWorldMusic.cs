using System.Text.Json;
using Noggog;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

// The new world's music (docs/design/music.md "In game"; data newworld/sources/music/records.json), made Bethesda's
// way (decision 0034), measured on Skyrim.esm 2026-11-12:
//   - a region carries its exploration music type in its sound data (REGN RDMO: WeatherFallForest -> MUSExploreForestPine);
//     a separate world names a fallback type on the worldspace (DLC2SolstheimWorld ZNAM DLC2MUSExploreSolstheimGeneral);
//   - an explore type cycles single tracks with silent spacers between (MUSExploreMarsh: flags CycleTracks, priority
//     49, fade 12 s; _MUSExploreSILENT30TypeSpacer); day tracks carry GetCurrentTime >= 6 AND <= 20, night tracks
//     GetCurrentTime >= 22 OR <= 5 (MUSExploreDay01, MUSExploreNight01); ours use 6..20 and 20..6, so no hour is silent;
//   - combat, death and level-up music are the default object types (DOBJ SMTB MUSCombat, SMTD MUSSpecialDeath,
//     SMCS/SMUL MUSSpecialSuccess) and discovery the four MUSDiscovery* types; none can be set per world, so our
//     tracks are added to them with GetInWorldspace == ours (run on PlayerRef, as Skyrim runs its tracks' actor
//     conditions), and each of Skyrim's tracks in them is overridden with
//     GetInWorldspace != ours put first (an AND ahead of its own conditions). No plugin of the NewWorld profile
//     (Update.esm, the DLCs, USSEP and the rest) overrides any of these records (measured 2026-11-12), so Skyrim.esm's
//     record is the load order's winner and the template.
// Ids by formula in the idspace row `music` (tools/newworld/idspace.py): track slot i day 0x090100 + i, night
// 0x090140 + i, explore type of class j 0x090180 + j.
static class NewWorldMusic
{
    public const uint IdTrack = 0x090100, IdNight = 0x090140, IdType = 0x090180, IdEnd = 0x0901FF;
    static readonly FormKey Spacer = FormKey.Factory("0C7027:Skyrim.esm");        // _MUSExploreSILENT30TypeSpacer
    public const uint IdDungeon = 0x0901E0, IdStart = 0x0901E1;
    // a room kind's type per place: (role in pieces.json, editor id prefix, Skyrim's type as the template, first id, last id)
    static readonly (string role, string prefix, FormKey template, uint first, uint last)[] RoomKinds =
    [
        ("hall music", "ANW_MUSHall_", FormKey.Factory("06D542:Skyrim.esm"), 0x0901E2, 0x0901F0),     // MUSCastle
        ("tavern music", "ANW_MUSTavern_", FormKey.Factory("017035:Skyrim.esm"), 0x0901F1, 0x0901FF), // MUSTavernB
    ];
    static readonly FormKey IntroTemplate = FormKey.Factory("08DC7C:Skyrim.esm");   // MUSSpecialIntro
    static readonly FormKey DungeonTemplate = FormKey.Factory("02D4C2:Skyrim.esm"); // MUSDungeon
    static readonly FormKey ExploreTemplate = FormKey.Factory("0C76D3:Skyrim.esm"); // MUSExploreMarsh
    // Skyrim's default music types our pieces join, by records.json key
    static readonly (string key, string type)[] Defaults =
    [
        ("combat", "03418E"), ("boss", "0D777A"), ("death", "013686"), ("levelup", "03B565"),
        ("discovery", "0AC13D"), ("discovery", "0ABDA3"), ("discovery", "0ABDA4"), ("discovery", "0ABDA5"),
    ];

    // Slots in pieces.json order: a slot's index is its id's offset, so a slot keeps its ids for life.
    public static void Attach(SkyrimMod mod, Worldspace ws, string sourcesDir, ForeignCopy fc)
    {
        // the world's registry sits in newworld/sources; a test world's beside its ESM: then the repo's sources serve
        for (var d = new DirectoryInfo(Environment.CurrentDirectory); !File.Exists(Path.Combine(sourcesDir, "music", "records.json")) && d != null; d = d.Parent)
            sourcesDir = Path.Combine(d.FullName, "newworld", "sources");
        var musicDir = Path.Combine(sourcesDir, "music");
        var rec = JsonDocument.Parse(File.ReadAllText(Path.Combine(musicDir, "records.json"))).RootElement;
        var slots = JsonDocument.Parse(File.ReadAllText(Path.Combine(musicDir, "pieces.json"))).RootElement
            .GetProperty("pieces").EnumerateArray().Select(p => p.GetProperty("id").GetString()!).ToList();
        var regionClass = JsonDocument.Parse(File.ReadAllText(Path.Combine(sourcesDir, "atmosphere", "regions.json"))).RootElement
            .GetProperty("regions").EnumerateObject().ToDictionary(r => r.Name, r => r.Value[0].GetString()!);
        string Pattern = rec.GetProperty("files").GetString()!;
        List<string> L(JsonElement e) => e.EnumerateArray().Select(x => x.GetString()!).ToList();
        FormKey K(uint id) => new(mod.ModKey, id);
        // Skyrim.esm read as every stage reads a plugin it copies out of (ForeignCopy.Plugin: its own string tables, so a
        // record's localized text deep-copies without Mutagen's plugin listings, which Linux has not got)
        var sky = fc.Plugin("Skyrim.esm");
        // an override's template is the load order's winner among the world file's masters (Skyrim.esm, Update.esm)
        T Win<T>(FormKey fk) where T : class, IMajorRecordGetter =>
            (fc.InFile("Update.esm", fk) as T) ?? (fc.InFile("Skyrim.esm", fk) as T) ?? throw new InvalidDataException($"music: {fk} not in Skyrim.esm");

        var made = new Dictionary<(string, bool), FormKey>();
        FormKey Track(string slot, bool? night)
        {
            int i = slots.IndexOf(slot);
            if (i < 0) throw new InvalidDataException($"music: no slot {slot} in pieces.json");
            if (made.TryGetValue((slot, night == true), out var have)) return have;
            var t = new MusicTrack(K((night == true ? IdNight : IdTrack) + (uint)i), SkyrimRelease.SkyrimSE)
            {
                EditorID = "ANW_MUS_" + slot.Replace("-", "_") + (night == true ? "_Night" : ""),
                Type = MusicTrack.TypeEnum.SingleTrack,
                TrackFilename = Pattern.Replace("{slot}", slot),
                Conditions = new(),
            };
            if (night == false) { t.Conditions.Add(Hour(CompareOperator.GreaterThanOrEqualTo, 6)); t.Conditions.Add(Hour(CompareOperator.LessThan, 20)); }
            if (night == true) { t.Conditions.Add(Hour(CompareOperator.GreaterThanOrEqualTo, 20, or: true)); t.Conditions.Add(Hour(CompareOperator.LessThan, 6)); }
            if (night is null) t.Conditions.AddRange(Ours(ws.FormKey));
            mod.MusicTracks.Add(t);
            return made[(slot, night == true)] = t.FormKey;
        }

        // exploration: one type per class, Skyrim's explore type as the template
        var template = sky.MusicTypes.First(m => m.FormKey == ExploreTemplate);
        var night = L(rec.GetProperty("night"));
        var typeOf = new Dictionary<string, FormKey>();
        int j = 0;
        foreach (var cls in rec.GetProperty("day").EnumerateObject())
        {
            var mt = (MusicType)template.Duplicate(K(IdType + (uint)j++));
            mt.EditorID = "ANW_MUSExplore_" + cls.Name.Replace("-", "_");
            mt.Tracks = new();
            foreach (var s in L(cls.Value)) { mt.Tracks.Add(Track(s, false)); mt.Tracks.Add(Spacer); }
            foreach (var s in night) { mt.Tracks.Add(Track(s, true)); mt.Tracks.Add(Spacer); }
            mod.MusicTypes.Add(mt);
            typeOf[cls.Name] = mt.FormKey;
        }
        if (IdType + (uint)j - 1 > IdEnd) throw new InvalidDataException("music: types run out of their range");

        int regions = 0;
        foreach (var r in mod.Regions.Where(r => r.EditorID?.StartsWith("ANW_Region_") == true))
        {
            var name = r.EditorID!["ANW_Region_".Length..].Replace("_", "-");
            if (!regionClass.TryGetValue(name, out var cls) || !typeOf.TryGetValue(cls, out var mk))
                throw new InvalidDataException($"music: region {name} has no atmosphere class with music");
            r.Sounds ??= new RegionSounds { Flags = RegionData.RegionDataFlag.Override, Priority = (byte)NewWorldAtmosphere.RegionPriority };
            r.Sounds.Music.SetTo(mk);
            regions++;
        }
        ws.Music.SetTo(typeOf[rec.GetProperty("world").GetString()!]);
        var places = PlaceMusic(mod, ws, sourcesDir, rec, template, j, Track);
        var halls = RoomKinds.Sum(k => RoomMusic(mod, sky, musicDir, Track, k));
        // the dungeon type: a ruin's or cave's room plays it (the place build sets it on a room copied from a dungeon), as
        // Skyrim.esm's MUSDungeon (02D4C2: priority 50, no cycling, fade 4 s), with the dark pieces of our own score
        if (rec.TryGetProperty("dungeon", out var dun))
        {
            var dt = (MusicType)sky.MusicTypes.First(m => m.FormKey == DungeonTemplate).Duplicate(K(IdDungeon));
            dt.EditorID = "ANW_MUSDungeon";
            dt.Tracks = new();
            foreach (var s in L(dun)) { dt.Tracks.Add(Track(s, null)); dt.Tracks.Add(Spacer); }
            mod.MusicTypes.Add(dt);
        }
        // the start: a new game's opening plays the main theme once, as Skyrim's opening adds MUSSpecialIntro (priority 1,
        // plays one selection) in MQ101's first stage instead of waiting on the region's music; ANW_TravelGive adds it
        // when character creation closes, and the region's own music follows when the piece ends
        if (rec.TryGetProperty("start", out var st))
        {
            var it = (MusicType)sky.MusicTypes.First(m => m.FormKey == IntroTemplate).Duplicate(K(IdStart));
            it.EditorID = "ANW_MUSStart";
            it.Tracks = new() { Track(st.GetString()!, null) };
            mod.MusicTypes.Add(it);
        }


        // combat, death, level-up, discovery: ours joined to Skyrim's types, Skyrim's tracks kept out of our world
        var guarded = new HashSet<FormKey>();
        int joined = 0;
        foreach (var (key, id) in Defaults)
        {
            var fk = new FormKey(sky.ModKey, Convert.ToUInt32(id, 16));
            var src = Win<IMusicTypeGetter>(fk);
            var o = src.DeepCopy();
            foreach (var t in src.Tracks ?? []) if (guarded.Add(t.FormKey)) Guard(mod, sky, t.FormKey, ws.FormKey);
            o.Tracks ??= new();
            foreach (var s in L(rec.GetProperty(key))) { o.Tracks.Add(Track(s, null)); joined++; }
            mod.MusicTypes.Add(o);
        }
        // Skyrim's other stings (records.json `stings`: music type form id in Skyrim.esm -> our slots): MUSReward,
        // MUSDungeonCleared, MUSStinger, MUSSpecialWordOfPower, joined the same way
        if (rec.TryGetProperty("stings", out var stings))
            foreach (var sp in stings.EnumerateObject())
            {
                var fk = new FormKey(sky.ModKey, Convert.ToUInt32(sp.Name, 16));
                var src = Win<IMusicTypeGetter>(fk);
                var o = src.DeepCopy();
                foreach (var t in src.Tracks ?? []) if (guarded.Add(t.FormKey)) Guard(mod, sky, t.FormKey, ws.FormKey);
                o.Tracks ??= new();
                foreach (var s in L(sp.Value)) { o.Tracks.Add(Track(s, null)); joined++; }
                mod.MusicTypes.Add(o);
            }
        // the interface's musical sounds (records.json `ui_sounds`: sound descriptor form id in Skyrim.esm -> slot), each
        // playing our slot's copy under Data\Sound (ui_sound_file), every other field as Skyrim.esm's, as UILevelUp below
        if (rec.TryGetProperty("ui_sounds", out var uis))
            foreach (var u in uis.EnumerateObject())
            {
                var fk = new FormKey(sky.ModKey, Convert.ToUInt32(u.Name, 16));
                var d = Win<ISoundDescriptorGetter>(fk).DeepCopy();
                d.SoundFiles.Clear();
                d.SoundFiles.Add(new Mutagen.Bethesda.Plugins.Assets.AssetLink<Mutagen.Bethesda.Skyrim.Assets.SkyrimSoundAssetType>(rec.GetProperty("levelup_sound_file").GetString()!.Replace("{slot}", u.Value.GetString()!)));
                mod.SoundDescriptors.Add(d);
            }
        // the level-up sting the player hears is the UI sound UILevelUp (SOUN 057B45 -> SNDR 057B44), not the level-up
        // music type: the descriptor plays our slot's copy under Data\Sound (a SNDR names files under Sound\), every
        // other field as Skyrim.esm's (the load order's winner: no plugin of the NewWorld profile overrides it, measured
        // 2026-11-12). The world file loads on the New World card alone, so the override is that card's.
        if (rec.TryGetProperty("levelup_sound", out var lus))
        {
            var fk = FormKey.Factory("057B44:Skyrim.esm");
            var d = Win<ISoundDescriptorGetter>(fk).DeepCopy();
            d.SoundFiles.Clear();
            d.SoundFiles.Add(new Mutagen.Bethesda.Plugins.Assets.AssetLink<Mutagen.Bethesda.Skyrim.Assets.SkyrimSoundAssetType>(rec.GetProperty("levelup_sound_file").GetString()!.Replace("{slot}", lus.GetString()!)));
            mod.SoundDescriptors.Add(d);
        }
        Console.WriteLine($"  music: {mod.MusicTracks.Count(t => t.FormKey.ModKey == mod.ModKey)} tracks, {typeOf.Count} explore types, {regions} regions, {places} city and town footprints, {halls} hall and tavern types, {Defaults.Length} of Skyrim's types joined ({joined} tracks), {guarded.Count} of Skyrim's tracks kept out of the world");
    }

    // Hall and tavern music, Bethesda's way (docs/research/skyrim/hall-music.md): a jarl's hall sets its own type on its
    // interior cell, MUSCastle (06D542: priority 47, one under the town's 48, cycling, no fade, no spacer, no hour
    // conditions), and an inn its tavern type, MUSTavernB in a walled city (017035: priority 55, cycling, no fade), while
    // the city's other rooms play the town's type. Ours: one type per place and kind with made pieces (pieces.json role
    // `hall music` or `tavern music`, `place`), Skyrim's type as the template, holding that place's pieces of the kind;
    // the place build sets it on each room whose space says `"music": "hall"` or `"tavern"` (ArgoniaPlaces
    // Write.RoomMusic). Id first + h, h the place's order among the places with pieces of the kind in pieces.json
    // (pieces are only ever appended, so a place keeps its id).
    static int RoomMusic(SkyrimMod mod, ISkyrimModGetter sky, string musicDir, Func<string, bool?, FormKey> track,
                         (string role, string prefix, FormKey template, uint first, uint last) kind)
    {
        var pieces = JsonDocument.Parse(File.ReadAllText(Path.Combine(musicDir, "pieces.json"))).RootElement.GetProperty("pieces")
            .EnumerateArray().Where(p => p.GetProperty("role").GetString() == kind.role).ToList();
        var order = pieces.Select(p => p.GetProperty("place").GetString()!).Distinct().ToList();
        var template = sky.MusicTypes.First(m => m.FormKey == kind.template);
        int n = 0;
        foreach (var place in order)
        {
            var made = pieces.Where(p => p.GetProperty("place").GetString() == place && !(p.TryGetProperty("pending", out var pe) && pe.GetBoolean()))
                .Select(p => p.GetProperty("id").GetString()!).ToList();
            if (made.Count == 0) continue;   // still to be made: the rooms keep the place's own type
            var id = kind.first + (uint)order.IndexOf(place);
            if (id > kind.last) throw new InvalidDataException($"music: {kind.role} types run out of their range");
            var mt = (MusicType)template.Duplicate(new FormKey(mod.ModKey, id));
            mt.EditorID = kind.prefix + place.Replace("-", "_");
            mt.Tracks = new();
            foreach (var slot in made) mt.Tracks.Add(track(slot, null));
            mod.MusicTypes.Add(mt);
            n++;
        }
        return n;
    }

    // City and town music, Bethesda's way for a place inside a world (Skyrim.esm: WeatherFalkreath, AudioExtTundraCity,
    // AudioExtForestPineTownRegion are regions laid over the cells of a town, each with its own sound data): one region
    // per place, its sound data Override at a priority over the region's (so the cell plays the place's music type),
    // carrying the region's own ambient list so the place keeps its soundscape, added to every cell its footprint
    // touches. A city (place kind `city`) has its own track; every town of a region shares the region's town track
    // (records.json `cities`, `towns`). Ids: the place's type 0x090180 + j after the explore types, its region
    // 0x0901C0 + k (the idspace row `music`).
    public const uint IdPlaceRegion = 0x0901C0, IdPlaceRegionEnd = 0x0901DF;
    public const int PlacePriority = NewWorldAtmosphere.RegionPriority + 10;
    public const float PlaceFade = 6;
    static int PlaceMusic(SkyrimMod mod, Worldspace ws, string sourcesDir, JsonElement rec, IMusicTypeGetter template, int j,
                          Func<string, bool?, FormKey> track)
    {
        if (!rec.TryGetProperty("cities", out var cities) || !rec.TryGetProperty("towns", out var towns)) return 0;
        var db = Path.Combine(Path.GetDirectoryName(Path.GetFullPath(sourcesDir))!, "story", "data", "db", "place.jsonl");
        var regionOf = mod.Regions.Where(r => r.EditorID?.StartsWith("ANW_Region_") == true)
            .ToDictionary(r => r.EditorID!["ANW_Region_".Length..].Replace("_", "-"), r => r);
        var cells = ws.SubCells.SelectMany(b => b.Items).SelectMany(sb => sb.Items).Where(c => c.Grid is not null)
            .ToDictionary(c => (c.Grid!.Point.X, c.Grid.Point.Y));
        // a piece still to be made (pieces.json `pending`) has no file yet: its places keep their region's music
        var pending = JsonDocument.Parse(File.ReadAllText(Path.Combine(sourcesDir, "music", "pieces.json"))).RootElement.GetProperty("pieces")
            .EnumerateArray().Where(x => x.TryGetProperty("pending", out var pe) && pe.GetBoolean()).Select(x => x.GetProperty("id").GetString()!).ToHashSet();
        var typeOfSlot = new Dictionary<string, FormKey>();
        FormKey TypeOf(string slot)
        {
            if (typeOfSlot.TryGetValue(slot, out var have)) return have;
            var mt = (MusicType)template.Duplicate(new FormKey(mod.ModKey, IdType + (uint)j++));
            if (mt.FormKey.ID >= IdPlaceRegion) throw new InvalidDataException("music: place types run into the place regions' ids");
            mt.EditorID = "ANW_MUSPlace_" + slot.Replace("-", "_");
            mt.Tracks = new() { track(slot, null), Spacer };
            // a town's type sits one step over the land's (Skyrim.esm MUSTownTest: priority 48 against the explore types'
            // 49, fade 6 s), so the place's piece takes over as the player walks in instead of waiting out the land's track
            mt.Data!.Priority = (ushort)(template.Data!.Priority - 1); mt.FadeDuration = PlaceFade;
            mod.MusicTypes.Add(mt);
            return typeOfSlot[slot] = mt.FormKey;
        }
        const float CellUnits = 4096, UnitsPerMetre = 70;
        // a drafted place's music region is drawn to its thresholds (music/place_cells.json, tools/places/music_cells.py):
        // Skyrim changes a town's music at its gate, so ours starts within one cell of each way's threshold
        var drawn = new Dictionary<string, List<(int, int)>>();
        var cellsFile = Path.Combine(sourcesDir, "music", "place_cells.json");
        if (File.Exists(cellsFile))
            foreach (var pr in JsonDocument.Parse(File.ReadAllText(cellsFile)).RootElement.GetProperty("places").EnumerateObject())
                drawn[pr.Name] = pr.Value.GetProperty("cells").EnumerateArray().Select(c => (c[0].GetInt32(), c[1].GetInt32())).ToList();
        int k = 0;
        foreach (var line in File.ReadLines(db))
        {
            var p = JsonDocument.Parse(line).RootElement;
            var kind = p.GetProperty("place_kind_id").GetString();
            var id = p.GetProperty("id").GetString()!;
            var region = p.GetProperty("region_id").GetString()!;
            string? slot = kind == "city" && cities.TryGetProperty(id, out var cs) ? cs.GetString()
                : kind == "town" && towns.TryGetProperty(region, out var ts) ? ts.GetString() : null;
            if (slot is null || pending.Contains(slot)) continue;
            if (!regionOf.TryGetValue(region, out var parent)) throw new InvalidDataException($"music: {id}'s region {region} is not built");
            float wx = (float)p.GetProperty("world_x").GetDouble(), wy = (float)p.GetProperty("world_y").GetDouble();
            float r = (float)p.GetProperty("footprint_radius_m").GetDouble() * UnitsPerMetre;
            var touched = new List<Cell>();
            if (drawn.TryGetValue(id, out var own))
                foreach (var g in own) { if (cells.TryGetValue(g, out var oc)) touched.Add(oc); }
            else
            for (int cx = (int)Math.Floor((wx - r) / CellUnits); cx <= (int)Math.Floor((wx + r) / CellUnits); cx++)
                for (int cy = (int)Math.Floor((wy - r) / CellUnits); cy <= (int)Math.Floor((wy + r) / CellUnits); cy++)
                {
                    // the cell's square meets the footprint's circle: the nearest point of the square within r
                    float nx = Math.Clamp(wx, cx * CellUnits, (cx + 1) * CellUnits), ny = Math.Clamp(wy, cy * CellUnits, (cy + 1) * CellUnits);
                    if ((nx - wx) * (nx - wx) + (ny - wy) * (ny - wy) <= r * r && cells.TryGetValue((cx, cy), out var c)) touched.Add(c);
                }
            if (touched.Count == 0) continue;   // a test world that does not hold the place
            if (IdPlaceRegion + (uint)k > IdPlaceRegionEnd) throw new InvalidDataException("music: place regions run out of their range");
            var reg = new Region(new FormKey(mod.ModKey, IdPlaceRegion + (uint)k++), SkyrimRelease.SkyrimSE)
            {
                EditorID = "ANW_RegionMus_" + id.Replace("-", "_"),
                Worldspace = new FormLinkNullable<IWorldspaceGetter>(ws.FormKey),
                MapColor = System.Drawing.Color.FromArgb(200, 170, 90),
                Sounds = new RegionSounds
                {
                    Flags = RegionData.RegionDataFlag.Override, Priority = (byte)PlacePriority,
                    Sounds = parent.Sounds?.Sounds is { } ps ? new ExtendedList<RegionSound>(ps.Select(s => s.DeepCopy())) : new(),
                },
            };
            reg.Sounds.Music.SetTo(TypeOf(slot));   // the map and the read-back name the place's type by its region
            mod.Regions.Add(reg);
            // the cell's own music (XCMO) is what the engine plays outdoors: a region's music never wins over the world's
            // in our world (Helstrom, measured in game 2026-12-03: the world's ZNAM played in cells listing the place's
            // region and Murkwood's), and Skyrim.esm sets an exterior cell's music itself where it must hold
            // (FalkreathExterior01 and Tamriel 4,-13 MUSExploreForestPine, 14,-11 MUSExploreSnow)
            var placeType = TypeOf(slot);
            foreach (var c in touched)
            {
                c.Regions ??= new();
                c.Regions.Add(new FormLink<IRegionGetter>(reg.FormKey));
                c.Music.SetTo(placeType);
            }
        }
        return k;
    }

    // A vanilla track of a default type (and a palette's sub-tracks) gets GetInWorldspace(ours) == 0 first.
    static void Guard(SkyrimMod mod, ISkyrimModGetter sky, FormKey fk, FormKey world)
    {
        if (mod.MusicTracks.Any(t => t.FormKey == fk)) return;
        var src = sky.MusicTracks.FirstOrDefault(t => t.FormKey == fk) ?? throw new InvalidDataException($"music: {fk} not in Skyrim.esm");
        var t = src.DeepCopy();
        t.Conditions ??= new();
        t.Conditions.InsertRange(0, Theirs(world));
        mod.MusicTracks.Add(t);
        foreach (var s in src.Tracks ?? []) Guard(mod, sky, s.FormKey, world);
    }

    // Ours: in our world, or in an interior of a game our world file runs. A track's GetInWorldspace never holds in an
    // interior (owner, #128: Skyrim's combat music in the Karsh-Naal long house and Skyrim's level-up music on the opening
    // barge, both interior cells of ours, while ours played outdoors), so an interior is told by IsInInterior on the player
    // and the game by our start-enabled quest ANW_TravelGive (NewWorldTravel.GiveId, never stopped) running. A condition
    // list is ANDed groups of OR'd conditions, so (W or (I and Q)) is written (W or I) and (W or Q); Skyrim's tracks get
    // its negation, not W and (not I or not Q), ahead of their own conditions.
    static ConditionFloat[] Ours(FormKey world) =>
        [Or(InWorld(world, true)), Interior(true), Or(InWorld(world, true)), Running(world.ModKey, true)];
    static ConditionFloat[] Theirs(FormKey world) => [InWorld(world, false), Or(Interior(false)), Running(world.ModKey, false)];
    static ConditionFloat Or(ConditionFloat c) { c.Flags |= Condition.Flag.OR; return c; }
    static ConditionFloat Interior(bool inside)
    {
        var d = new IsInInteriorConditionData { RunOnType = Condition.RunOnType.Reference };
        d.Reference.SetTo(PlayerRef);
        return new() { Data = d, CompareOperator = CompareOperator.EqualTo, ComparisonValue = inside ? 1 : 0 };
    }
    static ConditionFloat Running(ModKey mod, bool on)
    {
        var d = new GetQuestRunningConditionData();
        d.Quest.Link.SetTo(new FormKey(mod, NewWorldTravel.GiveId));
        return new() { Data = d, CompareOperator = CompareOperator.EqualTo, ComparisonValue = on ? 1 : 0 };
    }

    static ConditionFloat Hour(CompareOperator op, float h, bool or = false) =>
        new() { Data = new GetCurrentTimeConditionData(), CompareOperator = op, ComparisonValue = h, Flags = or ? Condition.Flag.OR : 0 };

    // A music track has no subject: an actor condition on it is run on the player reference, as Skyrim's own combat
    // tracks run theirs (MUSCombat01..06 CTDA 707 ActorTypeDragon, run on Reference PlayerRef 000014; measured
    // 2026-11-13: every actor condition on a MUST of Skyrim.esm, Dawnguard and Dragonborn is so). Run on the subject
    // it never holds, and a track it gates never plays.
    static readonly FormKey PlayerRef = FormKey.Factory("000014:Skyrim.esm");
    static ConditionFloat InWorld(FormKey world, bool inside)
    {
        var d = new GetInWorldspaceConditionData { RunOnType = Condition.RunOnType.Reference };
        d.Reference.SetTo(PlayerRef);
        d.WorldspaceOrList.Link.SetTo(world);
        return new() { Data = d, CompareOperator = CompareOperator.EqualTo, ComparisonValue = inside ? 1 : 0 };
    }
}
