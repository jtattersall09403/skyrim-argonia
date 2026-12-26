// nwverify: the facts tools/newworld/verify.py judges, read back from ArgoniaNewWorld.esm as the game reads it (nw-02
// step 12). Judges nothing itself; every number is written for the Python side.
//   nwverify dump <ArgoniaNewWorld.esm> <Data dir> <out dir>
// Writes <out>/header.json (masters, load errors, links, worldspace, climate, regions, waters, textures, the coc cell),
// <out>/cells.tsv (one row per exterior cell) and <out>/refs.tsv.gz (one row per placed object, with the LAND's ground
// height and slope under it, bilinear on the cell's VHGT).
using System.IO.Compression;
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Noggog;

static class NewWorldVerify
{
    const SkyrimRelease Rel = SkyrimRelease.SkyrimSE;
    const int V = 33, CELL = 4096;
    static readonly string[] Masters = { "Skyrim.esm", "Update.esm", "Black Marsh.esm" };

    public static int Run(string[] a) => a[0] switch
    {
        "dump" => Dump(a[1], a[2], a[3]),
        _ => throw new ArgumentException("nwverify dump <esm> <Data> <out>"),
    };

    record Base(string Sig, string Edid, string Model, string From);

    static string Sig(IMajorRecordGetter r) => r.GetType().Name.Replace("BinaryOverlay", "");

    static int Dump(string esmPath, string data, string outDir)
    {
        Directory.CreateDirectory(outDir);
        var errors = new List<string>();
        void Err(string s) { if (errors.Count < 50) errors.Add(s); }
        using var mod = SkyrimMod.CreateFromBinaryOverlay(esmPath, Rel, Survey.NoStrings);
        var mods = new List<ISkyrimModGetter>();
        foreach (var m in Masters)
        {
            var p = Path.Combine(data, m);
            if (File.Exists(p)) mods.Add(SkyrimMod.CreateFromBinaryOverlay(p, Rel, Survey.NoStrings));
            else Err($"master file {p} not found");
        }
        mods.Add(mod);
        // every record of the masters and ours: what a link resolves to (later wins)
        // PlayerRef (000014) is the engine's own reference, named by Skyrim's conditions (a music track's run-on
        // reference in NewWorldMusic's overrides); it is no record of the masters' record groups
        var PlayerRef = FormKey.Factory("000014:Skyrim.esm");
        var recs = new Dictionary<FormKey, Base>();
        foreach (var m in mods)
            foreach (var r in m.EnumerateMajorRecords())
            {
                try { recs[r.FormKey] = new Base(Sig(r), r.EditorID ?? "", (r as IModeledGetter)?.Model?.File.ToString() ?? "", m.ModKey.FileName); }
                catch (Exception e) { Err($"{m.ModKey}: {e.GetType().Name} {e.Message}"); }
            }
        var allowed = Masters.Append("HearthFires.esm").Select(m => ModKey.FromFileName(m)).Append(mod.ModKey).ToHashSet();
        var masterList = mod.ModHeader.MasterReferences.Select(m => m.Master.FileName.String).ToList();
        long links = 0, foreignLinks = 0, unresolved = 0, records = 0;
        var foreignEx = new List<string>(); var unresEx = new List<string>();
        var counts = new Dictionary<string, int>();
        foreach (var r in mod.EnumerateMajorRecords())
        {
            try
            {
                records++;
                var s = Sig(r); counts[s] = counts.GetValueOrDefault(s) + 1;
                foreach (var l in r.EnumerateFormLinks())
                {
                    if (l.IsNull) continue;
                    links++;
                    if (!allowed.Contains(l.FormKey.ModKey)) { foreignLinks++; if (foreignEx.Count < 10) foreignEx.Add($"{r.FormKey} -> {l.FormKey}"); }
                    else if (!recs.ContainsKey(l.FormKey) && l.FormKey != PlayerRef) { unresolved++; if (unresEx.Count < 10) unresEx.Add($"{r.FormKey} -> {l.FormKey}"); }
                }
            }
            catch (Exception e) { Err($"{r.FormKey}: {e.GetType().Name} {e.Message}"); }
        }
        string Ed(FormKey k) => recs.TryGetValue(k, out var b) ? b.Edid : k.ToString();
        var ltex = mod.LandscapeTextures.ToDictionary(t => t.FormKey);
        var txst = mod.TextureSets.ToDictionary(t => t.FormKey);
        foreach (var m in mods.Take(mods.Count - 1)) foreach (var t in m.TextureSets) txst.TryAdd(t.FormKey, t);
        var grassy = ltex.Values.Where(t => t.Grasses?.Count > 0).Select(t => t.FormKey).ToHashSet();
        var wss = mod.Worldspaces.ToList();
        var header = new Dictionary<string, object?>
        {
            ["esm"] = esmPath, ["bytes"] = new FileInfo(esmPath).Length,
            ["esm_flag"] = mod.ModHeader.Flags.HasFlag(SkyrimModHeader.HeaderFlag.Master),
            ["masters"] = masterList, ["records"] = records, ["record_counts"] = counts,
            ["links"] = links, ["foreign_links"] = foreignLinks, ["foreign_examples"] = foreignEx,
            ["unresolved_links"] = unresolved, ["unresolved_examples"] = unresEx,
            ["worldspaces"] = wss.Select(w => w.EditorID).ToList(),
            ["ltex"] = ltex.Values.Select(t => new
            {
                edid = t.EditorID, grasses = t.Grasses?.Count ?? 0,
                diffuse = txst.TryGetValue(t.TextureSet.FormKey, out var ts) ? ts.Diffuse?.ToString() : null,
            }).ToList(),
            ["grass_density"] = mod.Grasses.GroupBy(g => g.EditorID ?? g.FormKey.ToString()).ToDictionary(g => g.Key, g => (int)g.Max(x => x.Density)),
            ["regions"] = mod.Regions.Select(r => new
            {
                edid = r.EditorID, weathers = r.Weather?.Weathers?.Select(w => Ed(w.Weather.FormKey)).ToList(),
                map_name = r.Map?.Name?.ToString(),
                music = r.Sounds is { } rs && !rs.Music.IsNull ? Ed(rs.Music.FormKey) : null,
                sound_priority = r.Sounds is { } rp ? (int?)rp.Priority : null,
                sounds = r.Sounds?.Sounds?.Count ?? 0,
                areas = r.RegionAreas.Count,
                // an isle's copy of a region and each worldspace's border region name their worldspace (verify.py atmosphere)
                worldspace = r.Worldspace.IsNull ? null : Ed(r.Worldspace.FormKey),
                border = r.MajorFlags.HasFlag(Region.MajorFlag.BorderRegion),
            }).ToList(),
            // every music type of the load (later wins) with its tracks as the game reads them: the file and each
            // condition's function, run-on and reference (verify.py: a cell's music plays; combat plays in the world)
            ["music_types"] = MusicTypes(mods),
            // the alarm calls (NewWorldAlarm.cs): the quest's player alias and its ability, the call effects, the predators marked
            ["alarm"] = new
            {
                quest = mod.Quests.Where(q => q.EditorID == "ANW_AlarmQuest").Select(q => new
                {
                    start_enabled = q.Flags.HasFlag(Quest.Flag.StartGameEnabled),
                    alias_spells = q.Aliases.SelectMany(x => x.Spells ?? []).Select(x => Ed(x.FormKey)).ToList(),
                    forced = q.Aliases.Select(x => x.ForcedReference.IsNull ? null : x.ForcedReference.FormKey.ToString()).ToList(),
                }).FirstOrDefault(),
                cloak = mod.MagicEffects.Where(e => e.EditorID == "ANW_AlarmCloak").Select(e => e.Archetype.Type.ToString()).FirstOrDefault(),
                call_effects = mod.Spells.Where(x => x.EditorID == "ANW_AlarmCall").SelectMany(x => x.Effects)
                    .Select(x => mod.MagicEffects.FirstOrDefault(e => e.FormKey == x.BaseEffect.FormKey)?.EditorID).ToList(),
                hit_sounds = mod.MagicEffects.Where(e => e.EditorID?.StartsWith("ANW_AlarmCall_") == true && !e.EditorID.EndsWith("_Script"))
                    .Count(e => (e.Sounds ?? []).Count == 1),
                predators = mod.Npcs.Count(n => n.Keywords?.Any(k => Ed(k.FormKey) == "ANW_AlarmPredator") == true),
                air_predators = mod.Npcs.Count(n => n.Keywords?.Any(k => Ed(k.FormKey) == "ANW_AlarmPredatorAir") == true),
                // the hushed soundscape layers: our sound copies gated on the global ANW_AlarmHush
                hushed = mod.SoundDescriptors.Count(d => d.EditorID?.EndsWith("_hush") == true
                    && d.Conditions.Any(c => c.Data is IGetGlobalValueConditionDataGetter g && Ed(g.Global.Link.FormKey) == "ANW_AlarmHush")),
            },
            ["locations"] = mod.Locations.Select(l => new
            {
                edid = l.EditorID, name = l.Name?.String, parent = l.ParentLocation.IsNull ? null : Ed(l.ParentLocation.FormKey),
                keywords = (l.Keywords ?? []).Select(k => NewWorldMap.LocKeyword.FirstOrDefault(kv => kv.Value == k.FormKey).Key ?? k.FormKey.ToString()).ToList(),
            }).ToList(),
            // every power and lesser power of ours with its equip slot (verify.py start: the voice slot, as Skyrim's)
            ["powers"] = mod.Spells.Where(x => x.Type is SpellType.Power or SpellType.LesserPower).Select(x => new
            {
                edid = x.EditorID, formkey = x.FormKey.ToString(), type = x.Type.ToString(),
                equip = x.EquipmentType.IsNull ? null : x.EquipmentType.FormKey.ToString(),
            }).ToList(),
            ["waters"] = mod.Waters.Select(w => new { edid = w.EditorID }).ToList(),
            ["navi"] = mod.NavigationMeshInfoMaps.Sum(n => n.MapInfos.Count),
            ["errors"] = errors,
        };
        if (wss.Count == 0) { File.WriteAllText(Path.Combine(outDir, "header.json"), JsonSerializer.Serialize(header)); Console.WriteLine("nwverify: no worldspace"); return 0; }
        var ws = wss[0];
        var clim = ws.Climate.IsNull ? null : mods.SelectMany(m => m.Climates).LastOrDefault(c => c.FormKey == ws.Climate.FormKey);
        header["world"] = new
        {
            edid = ws.EditorID, name = ws.Name?.String, climate = ws.Climate.IsNull ? null : Ed(ws.Climate.FormKey),
            climate_weathers = clim?.WeatherTypes.Select(w => new { weather = Ed(w.Weather.FormKey), chance = w.Chance }).ToList(),
            water = ws.Water.IsNull ? null : Ed(ws.Water.FormKey), default_water = ws.LandDefaults?.DefaultWaterHeight,
            map_usable = ws.MapData is { } md ? new[] { md.UsableDimensions.X, md.UsableDimensions.Y } : null,
            map_nw = ws.MapData is { } m1 ? new[] { m1.NorthwestCellCoords.X, m1.NorthwestCellCoords.Y } : null,
            map_se = ws.MapData is { } m2 ? new[] { m2.SoutheastCellCoords.X, m2.SoutheastCellCoords.Y } : null,
            // map markers live in the world's persistent cell (NewWorldMap.cs), which the cell walk below never reads
            map_markers = ws.TopCell?.Persistent.OfType<IPlacedObjectGetter>().Count(r => r.MapMarker is not null) ?? 0,
            music = ws.Music.IsNull ? null : Ed(ws.Music.FormKey),
            form_key = ws.FormKey.ToString(),
        };
        object? marker = null; int startCells = 0;
        // the start marker: persistent in the world's persistent cell (a new game's MQ101 reaches it with no cell loaded)
        var smk = ws.TopCell?.Persistent.OfType<IPlacedObjectGetter>().FirstOrDefault(r => r.EditorID == "ArgoniaNWStartMarker")
            ?? ws.SubCells.SelectMany(b => b.Items).SelectMany(sb => sb.Items).SelectMany(c => c.Temporary.Concat(c.Persistent))
                .OfType<IPlacedObjectGetter>().FirstOrDefault(r => r.EditorID == "ArgoniaNWStartMarker");
        bool smkPersistent = smk is not null && (smk.MajorRecordFlagsRaw & 0x400) != 0
            && ws.TopCell?.Persistent.Any(r => r.FormKey == smk.FormKey) == true;
        var smkCell = smk?.Placement is { } sp ? ((int)Math.Floor(sp.Position.X / CELL), (int)Math.Floor(sp.Position.Y / CELL)) : (int.MinValue, int.MinValue);
        using var cw = new StreamWriter(Path.Combine(outDir, "cells.tsv"));
        cw.WriteLine("x\ty\tedid\tland\twater\twater_h\tregion\trefs\tnavm\tnavm_tris\tland_quads\tgrass_quads\th_min\th_max\th_mean\tlocation\tregions\tworldspace\tmusic");
        using var gz = new GZipStream(File.Create(Path.Combine(outDir, "refs.tsv.gz")), CompressionLevel.Fastest);
        using var rw = new StreamWriter(gz);
        // placed actors (ecology): one row each, and every NPC_ record of our file with the level it carries
        using var ew = new StreamWriter(Path.Combine(outDir, "ecology.tsv"));
        ew.WriteLine("cx\tcy\tfid\tx\ty\tz\trz\tbase\tbase_edid\tsig");
        using (var nw = new StreamWriter(Path.Combine(outDir, "eco_npcs.tsv")))
        {
            nw.WriteLine("edid\tkey\tlevel_kind\tlevel\tstats_template\tautocalc\taggression\taggro_radius\tai_template\tconfidence\trace\tassistance\twarn\twarn_or_attack\tattack");
            foreach (var n in mod.Npcs)
            {
                var lv = n.Configuration.Level;
                var (kind, val) = lv switch { INpcLevelGetter l when l is NpcLevel nl => ("fixed", (double)nl.Level), PcLevelMult pm => ("pc_mult", (double)pm.LevelMult), _ => ("other", 0d) };
                nw.WriteLine($"{n.EditorID}\t{n.FormKey}\t{kind}\t{val}\t{n.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.Stats)}\t{n.Configuration.Flags.HasFlag(NpcConfiguration.Flag.AutoCalcStats)}\t{n.AIData.Aggression}\t{n.AIData.AggroRadiusBehavior}\t{!n.Template.IsNull && n.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.AIData)}\t{n.AIData.Confidence}\t{n.Race.FormKey}\t{n.AIData.Assistance}\t{n.AIData.Warn}\t{n.AIData.WarnOrAttack}\t{n.AIData.Attack}");
            }
        }
        rw.WriteLine("cx\tcy\tbase\tsig\tedid\tmodel\tfrom\tx\ty\tz\trx\try\trz\tscale\tground\tgx\tgy\tfid");
        float water = ws.LandDefaults?.DefaultWaterHeight ?? 0;
        // A file split into worldspaces (NewWorldWorldspaces.cs; the plan worldspaces.json beside it) is read in the
        // mainland's frame: each isle's own cells moved back by its offset, every scenery copy left out, a region copy
        // named as its source. Every row below is then the one world the shards and the database describe.
        var walk = new List<(ICellGetter c, int dx, int dy, string ws)>();
        var isleOf = new Dictionary<string, (int, int, string)>();
        var planPath = Path.Combine(Path.GetDirectoryName(Path.GetFullPath(esmPath))!, "worldspaces.json");
        if (wss.Count > 1 && File.Exists(planPath))
            foreach (var s in JsonDocument.Parse(File.ReadAllText(planPath)).RootElement.GetProperty("isles").EnumerateArray())
                isleOf[s.GetProperty("edid").GetString()!] = (s.GetProperty("offset")[0].GetInt32(), s.GetProperty("offset")[1].GetInt32(), "_" + s.GetProperty("id").GetString());
        foreach (var w in wss)
        {
            if (w.FormKey != ws.FormKey && !isleOf.ContainsKey(w.EditorID ?? "")) continue;
            var (odx, ody, _) = isleOf.GetValueOrDefault(w.EditorID ?? "", (0, 0, ""));
            foreach (var b in w.SubCells) foreach (var sb in b.Items) foreach (var c in sb.Items)
                if (wss.Count == 1 || c.FormKey.ID is < 0xE00000 or > 0xEFFFFF) walk.Add((c, odx, ody, w.EditorID ?? ""));
        }
        var suffixes = isleOf.Values.Select(v => v.Item3).ToList();
        string Rg(FormKey k) { var e = Ed(k); foreach (var s in suffixes) if (e.EndsWith(s)) return e[..^s.Length]; return e; }
        foreach (var (c, cdx, cdy, cws) in walk)
        {
            try
            {
                if (c.Grid is null) continue;
                var (x, y) = (c.Grid.Point.X - cdx, c.Grid.Point.Y - cdy);
                float ux = cdx * CELL, uy = cdy * CELL;
                if (c.EditorID == "ArgoniaNWStart") startCells++;
                float[]? dec = null;
                var l = c.Landscape;
                if (l?.VertexHeightMap is { } vh)
                {
                    dec = new float[V * V]; var hm = vh.HeightMap; double row = vh.Offset;
                    for (var j = 0; j < V; j++) { row += hm[0, j]; double v = row; dec[j * V] = (float)(v * 8); for (var i = 1; i < V; i++) { v += hm[i, j]; dec[j * V + i] = (float)(v * 8); } }
                }
                (float g, float gx, float gy) Ground(float px, float py)
                {
                    if (dec is null) return (float.NaN, 0, 0);
                    double u = Math.Clamp((px - x * CELL) / 128.0, 0, 32), w = Math.Clamp((py - y * CELL) / 128.0, 0, 32);
                    int i = Math.Min((int)u, 31), j = Math.Min((int)w, 31); double fu = u - i, fw = w - j;
                    float h00 = dec[j * V + i], h10 = dec[j * V + i + 1], h01 = dec[(j + 1) * V + i], h11 = dec[(j + 1) * V + i + 1];
                    var h = (h00 * (1 - fu) + h10 * fu) * (1 - fw) + (h01 * (1 - fu) + h11 * fu) * fw;
                    var dx = ((h10 - h00) * (1 - fw) + (h11 - h01) * fw) / 128.0; var dy = ((h01 - h00) * (1 - fu) + (h11 - h10) * fu) / 128.0;
                    return ((float)h, (float)dx, (float)dy);
                }
                int landQ = 0, grassQ = 0;
                if (dec is not null && l?.Layers is { } layers)
                    foreach (var g in layers.GroupBy(q => q.Header!.Quadrant))
                    {
                        int qi = g.Key switch { Quadrant.BottomLeft => 0, Quadrant.BottomRight => 1, Quadrant.TopLeft => 2, _ => 3 };
                        int i0 = (qi % 2) * 16, j0 = (qi / 2) * 16; double sum = 0;
                        for (var j = j0; j <= j0 + 16; j++) for (var i = i0; i <= i0 + 16; i++) sum += dec[j * V + i];
                        if (sum / 289 <= water) continue;
                        landQ++;
                        if (g.Any(q => grassy.Contains(q.Header!.Texture.FormKey))) grassQ++;
                    }
                if ((x, y) == smkCell && smk!.Placement is { } smp)
                {
                    var gm = Ground(smp.Position.X, smp.Position.Y);
                    marker = new { cell = new[] { x, y }, cell_edid = c.EditorID, pos = new[] { smp.Position.X, smp.Position.Y, smp.Position.Z }, ground = gm.g, water, persistent = smkPersistent };
                }
                int nref = 0;
                foreach (var r in c.Temporary.Concat(c.Persistent))
                {
                    if (r is IPlacedNpcGetter pn && pn.Placement is { } pp)
                    {
                        recs.TryGetValue(pn.Base.FormKey, out var nb);
                        ew.WriteLine($"{x}\t{y}\t{pn.FormKey.ID:X6}\t{pp.Position.X - ux:F2}\t{pp.Position.Y - uy:F2}\t{pp.Position.Z:F2}\t{pp.Rotation.Z:F5}\t{pn.Base.FormKey}\t{nb?.Edid}\t{nb?.Sig}");
                        continue;
                    }
                    if (r is not IPlacedObjectGetter po || po.Placement is null) continue;
                    var pos = new P3Float(po.Placement.Position.X - ux, po.Placement.Position.Y - uy, po.Placement.Position.Z); var rot = po.Placement.Rotation;
                    if (po.EditorID == "ArgoniaNWStartMarker") continue;
                    if (po.FormKey.ID is >= 0xF00000 and <= 0xFDFFFF)    // an ecology critter: with the actors, not the placed refs
                    {
                        recs.TryGetValue(po.Base.FormKey, out var cb);
                        ew.WriteLine($"{x}\t{y}\t{po.FormKey.ID:X6}\t{pos.X:F2}\t{pos.Y:F2}\t{pos.Z:F2}\t{rot.Z:F5}\t{po.Base.FormKey}\t{cb?.Edid}\t{cb?.Sig}");
                        continue;
                    }
                    nref++;
                    var bk = po.Base.FormKey; recs.TryGetValue(bk, out var bs);
                    var (gh, gx, gy) = Ground(pos.X, pos.Y);
                    rw.WriteLine($"{x}\t{y}\t{bk}\t{bs?.Sig}\t{bs?.Edid}\t{bs?.Model}\t{bs?.From}\t{pos.X:F1}\t{pos.Y:F1}\t{pos.Z:F1}\t{rot.X:F5}\t{rot.Y:F5}\t{rot.Z:F5}\t{po.Scale ?? 1f:F4}\t{gh:F1}\t{gx:F4}\t{gy:F4}\t{po.FormKey.ID:X6}");
                }
                var navs = c.NavigationMeshes.ToList();
                long tris = 0;
                foreach (var n in navs) try { tris += n.Data?.Triangles.Count ?? 0; } catch (Exception e) { Err($"navm {x},{y}: {e.Message}"); }
                var wn = c.Water.IsNull ? "" : Ed(c.Water.FormKey);
                var reg = c.Regions?.FirstOrDefault(); var rn = reg is null ? "" : Rg(reg.FormKey);
                string hs = dec is null ? "\t\t" : $"{dec.Min():F0}\t{dec.Max():F0}\t{dec.Average():F0}";
                cw.WriteLine($"{x}\t{y}\t{c.EditorID}\t{(dec is null ? 0 : 1)}\t{wn}\t{(c.Flags.HasFlag(Cell.Flag.HasWater) ? c.WaterHeight : null)}\t{rn}\t{nref}\t{navs.Count}\t{tris}\t{landQ}\t{grassQ}\t{hs}\t{(c.Location.IsNull ? "" : Ed(c.Location.FormKey))}\t{string.Join(";", (c.Regions ?? []).Select(x => Rg(x.FormKey)))}\t{cws}\t{(c.Music.IsNull ? "" : Ed(c.Music.FormKey))}");
            }
            catch (Exception e) { Err($"cell {c.FormKey}: {e.GetType().Name} {e.Message}"); }
        }
        // each worldspace as written (docs/design/worldspaces.md): its border, its own and scenery cells, its named cells
        var bordersBy = mod.Regions.Where(r => r.MajorFlags.HasFlag(Region.MajorFlag.BorderRegion))
            .GroupBy(r => r.Worldspace.FormKey).ToDictionary(g => g.Key, g => g.Select(r => r.RegionAreas.Sum(a => a.RegionPointListData.Count)).ToList());
        header["worlds"] = wss.Select(w =>
        {
            var cs = w.SubCells.SelectMany(b => b.Items).SelectMany(sb => sb.Items).ToList();
            return new
            {
                edid = w.EditorID, form_key = w.FormKey.ToString(),
                borders = bordersBy.GetValueOrDefault(w.FormKey, []),
                own_cells = cs.Count(c => c.FormKey.ID is < 0xE00000 or > 0xEFFFFF),
                scenery_cells = cs.Count(c => c.FormKey.ID is >= 0xE00000 and <= 0xEFFFFF),
                // a scenery copy (form ids 0xE00000-0xEFFFFF) is looked at, never played: no walking mesh, actor, door or marker
                scenery_dirty = cs.Where(c => c.FormKey.ID is >= 0xE00000 and <= 0xEFFFFF).Select(c => new
                {
                    navm = c.NavigationMeshes.Count,
                    actors = c.Temporary.Concat(c.Persistent).Count(r => r is IPlacedNpcGetter || r is IPlacedObjectGetter { FormKey.ID: >= 0xF00000 and <= 0xFDFFFF }),
                    doors = c.Temporary.Concat(c.Persistent).OfType<IPlacedObjectGetter>().Count(r => r.TeleportDestination is not null),
                    markers = c.Temporary.Concat(c.Persistent).OfType<IPlacedObjectGetter>().Count(r => r.MapMarker is not null),
                    persistent = c.Persistent.Count,
                }).Aggregate(new Dictionary<string, int> { ["navm"] = 0, ["actors"] = 0, ["doors"] = 0, ["markers"] = 0, ["persistent"] = 0 },
                    (a, d) => { a["navm"] += d.navm; a["actors"] += d.actors; a["doors"] += d.doors; a["markers"] += d.markers; a["persistent"] += d.persistent; return a; }),
                named = cs.Where(c => c.EditorID != null).Select(c => c.EditorID!).OrderBy(e => e, StringComparer.Ordinal).ToList(),
                map_markers = w.TopCell?.Persistent.OfType<IPlacedObjectGetter>().Count(r => r.MapMarker is not null) ?? 0,
                map_nw = w.MapData is { } a ? new[] { a.NorthwestCellCoords.X, a.NorthwestCellCoords.Y } : null,
                map_se = w.MapData is { } z ? new[] { z.SoutheastCellCoords.X, z.SoutheastCellCoords.Y } : null,
            };
        }).ToList();
        header["start_cells"] = startCells;
        header["marker"] = marker;
        header["errors"] = errors;
        File.WriteAllText(Path.Combine(outDir, "header.json"), JsonSerializer.Serialize(header, new JsonSerializerOptions { WriteIndented = true }));
        Console.WriteLine($"nwverify dump: {records} records, {links} links, {errors.Count} errors -> {outDir}");
        return 0;
    }

    // Music types and tracks as the load resolves them (the last plugin's record wins), keyed by editor id.
    static Dictionary<string, object> MusicTypes(List<ISkyrimModGetter> mods)
    {
        var tracks = new Dictionary<FormKey, IMusicTrackGetter>();
        var types = new Dictionary<FormKey, IMusicTypeGetter>();
        foreach (var m in mods) { foreach (var t in m.MusicTracks) tracks[t.FormKey] = t; foreach (var t in m.MusicTypes) types[t.FormKey] = t; }
        object Track(FormKey k) => tracks.TryGetValue(k, out var t) ? new
        {
            edid = t.EditorID, type = t.Type.ToString(), file = t.TrackFilename?.ToString(),
            conds = (t.Conditions ?? []).Select(c => new
            {
                fn = c.Data.GetType().Name.Replace("BinaryOverlay", "").Replace("ConditionData", ""), runon = c.Data.RunOnType.ToString(),
                reference = c.Data.RunOnType == Condition.RunOnType.Reference ? c.Data.Reference.FormKey.ToString() : null,
                world = c.Data is IGetInWorldspaceConditionDataGetter gw ? gw.WorldspaceOrList.Link.FormKey.ToString() : null,
                quest = c.Data is IGetQuestRunningConditionDataGetter gq ? gq.Quest.Link.FormKey.ToString() : null,
                op = c.CompareOperator.ToString(), or = c.Flags.HasFlag(Condition.Flag.OR),
                value = c is IConditionFloatGetter f ? f.ComparisonValue : (float?)null,
            }).ToList(),
        } : new { edid = (string?)k.ToString(), type = "missing" };
        return types.Values.Where(t => t.EditorID != null).GroupBy(t => t.EditorID!).ToDictionary(g => g.Key, g => (object)new
        {
            priority = g.Last().Data?.Priority, tracks = (g.Last().Tracks ?? []).Select(k => Track(k.FormKey)).ToList(),
        });
    }
}
