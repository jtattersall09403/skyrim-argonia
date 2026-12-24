// Shared helpers: the load order, base types, JSON rows of refs (one shape for source, world and read-back).
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Noggog;

static class C
{
    public const SkyrimRelease Rel = SkyrimRelease.SkyrimSE;
    public static readonly JsonSerializerOptions Js = new() { WriteIndented = false };

    /// Data dir: $ARGONIA_GAME_ROOT/Data or ~/games/skyrimse/Data; a plugin not there is found in the staged mods.
    public static string Data => Environment.GetEnvironmentVariable("ARGONIA_DATA")
        ?? Path.Combine(Environment.GetEnvironmentVariable("ARGONIA_GAME_ROOT") ?? Path.Combine(Environment.GetEnvironmentVariable("HOME")!, "games/skyrimse"), "Data");

    public static string PluginPath(string file)
    {
        if (File.Exists(file)) return file;
        var p = Path.Combine(Data, file);
        if (File.Exists(p)) return p;
        // the staged mods in name order: the same file every run when two mods carry a plugin of one name
        var mods = Path.Combine(Environment.GetEnvironmentVariable("HOME")!, ".argonia/stack/MO2/mods");
        // then the asset mods beside Data (newworld-assets), where the extractor also finds a source's plugin
        var assets = Path.Combine(Path.GetDirectoryName(Data)!, "newworld-assets");
        return (Directory.Exists(mods) ? Directory.EnumerateDirectories(mods).Order(StringComparer.Ordinal).Select(d => Path.Combine(d, file)).FirstOrDefault(File.Exists) : null)
            ?? (Directory.Exists(assets) ? Directory.EnumerateDirectories(assets).Order(StringComparer.Ordinal).Select(d => Path.Combine(d, file)).FirstOrDefault(File.Exists) : null)
            ?? (File.Exists(Path.Combine(Path.GetFullPath("out"), file)) ? Path.Combine(Path.GetFullPath("out"), file) : null)   // our own built plugins
            ?? throw new FileNotFoundException($"{file} not in {Data}, the staged mods, the asset mods nor out/");
    }

    static readonly Dictionary<string, ISkyrimModDisposableGetter> open = new(StringComparer.OrdinalIgnoreCase);
    public static ISkyrimModGetter Open(string fileOrPath)
    {
        var path = PluginPath(fileOrPath);
        if (!open.TryGetValue(path, out var m)) open[path] = m = SkyrimMod.CreateFromBinaryOverlay(path, Rel, Survey.Localized(path));  // a copy keeps its name
        return m;
    }

    /// The worldspace the place layer stands in, by editor id: the mainland of the worldspaces plan beside the world
    /// file (worldspaces.json, tools/newworld/worldspaces.py), the one the layer plugin writes (an isle place is
    /// refused by name at `tools.places build`); a world file with no plan is read only if it holds one worldspace.
    /// Never the first or only one of a split file.
    public static string WorldEdid(string worldEsmPath)
    {
        var plan = Path.Combine(Path.GetDirectoryName(Path.GetFullPath(PluginPath(worldEsmPath)))!, "worldspaces.json");
        if (!File.Exists(plan)) return "";
        using var d = JsonDocument.Parse(File.ReadAllText(plan));
        return d.RootElement.GetProperty("mainland").GetProperty("edid").GetString() ?? "";
    }

    public static TWs World<TWs>(IEnumerable<TWs> worldspaces, string edid, string file) where TWs : IWorldspaceGetter
    {
        var all = worldspaces.ToList();
        if (edid == "")
            return all.Count == 1 ? all[0] : throw new InvalidDataException(
                $"{file} holds {all.Count} worldspaces and no worldspaces.json beside the world file names the place's one");
        return all.FirstOrDefault(w => w.EditorID == edid) ?? throw new InvalidDataException(
            $"{file} holds no worldspace {edid} (it holds {string.Join(", ", all.Select(w => w.EditorID))})");
    }

    public static IWorldspaceGetter World(ISkyrimModGetter m, string worldEsmPath) =>
        World(m.Worldspaces, WorldEdid(worldEsmPath), m.ModKey.FileName);

    public static ILinkCache Cache(IEnumerable<string> files) => files.Select(Open).ToImmutableLinkCache();

    public static string Key(FormKey k) => k.IsNull ? "" : $"{k.ModKey.FileName}:{k.ID:X6}";
    public static FormKey Fk(string key)
    {
        var i = key.LastIndexOf(':');
        return new FormKey(ModKey.FromFileName(key[..i]), Convert.ToUInt32(key[(i + 1)..], 16));
    }

    /// A VMAD from plan rows [{"name": "Script", "props": [{"name": "P", "type": "object|int|float|bool|string", "value": ...}]}]:
    /// vanilla's shape (version 5, object format 2, local script, edited properties, no alias). Object values are form keys.
    public static VirtualMachineAdapter Vmad(JsonElement scripts)
    {
        var vm = new VirtualMachineAdapter { Version = 5, ObjectFormat = 2 };
        foreach (var sc in scripts.EnumerateArray())
        {
            var e = new ScriptEntry { Name = sc.GetProperty("name").GetString()!, Flags = ScriptEntry.Flag.Local };
            if (sc.TryGetProperty("props", out var props))
                foreach (var p in props.EnumerateArray())
                {
                    var name = p.GetProperty("name").GetString()!;
                    var v = p.GetProperty("value");
                    ScriptProperty sp = p.GetProperty("type").GetString() switch
                    {
                        "object" => new ScriptObjectProperty { Object = new FormLink<ISkyrimMajorRecordGetter>(Fk(v.GetString()!)), Alias = -1 },
                        "int" => new ScriptIntProperty { Data = v.GetInt32() },
                        "float" => new ScriptFloatProperty { Data = (float)v.GetDouble() },
                        "bool" => new ScriptBoolProperty { Data = v.GetBoolean() },
                        "string" => new ScriptStringProperty { Data = v.GetString()! },
                        var t => throw new InvalidDataException($"script {e.Name}.{name}: property type {t} (object, int, float, bool, string)"),
                    };
                    sp.Name = name; sp.Flags = ScriptProperty.Flag.Edited;
                    e.Properties.Add(sp);
                }
            vm.Scripts.Add(e);
        }
        return vm;
    }

    public static string Sig(IMajorRecordGetter? r) => r switch
    {
        null => "",
        IStaticGetter => "STAT", IDoorGetter => "DOOR", IFurnitureGetter => "FURN", IContainerGetter => "CONT",
        ILightGetter => "LIGH", IActivatorGetter => "ACTI", IFloraGetter => "FLOR", ITreeGetter => "TREE",
        IMoveableStaticGetter => "MSTT", INpcGetter => "NPC_", ILeveledNpcGetter => "LVLN", IMiscItemGetter => "MISC",
        IGrassGetter => "GRAS", IIdleMarkerGetter => "IDLM", ISoundMarkerGetter => "SOUN",
        ITextureSetGetter => "TXST", IBookGetter => "BOOK", IIngestibleGetter => "ALCH", IIngredientGetter => "INGR",
        IWeaponGetter => "WEAP", IArmorGetter => "ARMO", ILeveledItemGetter => "LVLI", IKeyGetter => "KEYM",
        IHazardGetter => "HAZD", IAddonNodeGetter => "ADDN", IScrollGetter => "SCRL", ISoulGemGetter => "SLGM",
        IAmmunitionGetter => "AMMO", ITalkingActivatorGetter => "TACT",
        _ => r.GetType().Name.Replace("BinaryOverlay", ""),
    };

    public static string? Model(IMajorRecordGetter r) => (r as IModeledGetter)?.Model?.File.DataRelativePath.Path.ToLowerInvariant();

    public static float[] V(P3Float p) => new[] { p.X, p.Y, p.Z };

    /// A ref's row. With the world's tables (PlacedTable, RecordTable) its partner door and its base are looked up in
    /// them, as the link cache would find them, without the link cache's table of every record of the world.
    public static Dictionary<string, object?> Ref(IPlacedGetter r, ILinkCache? cache, PlacedTable? placed = null, RecordTable? recs = null)
    {
        var d = new Dictionary<string, object?> { ["fk"] = Key(r.FormKey), ["flags"] = r.MajorRecordFlagsRaw, ["deleted"] = r.IsDeleted };
        switch (r)
        {
            case IPlacedObjectGetter o:
                d["base"] = Key(o.Base.FormKey);
                if (o.Placement is { } p) { d["pos"] = V(p.Position); d["rot"] = V(p.Rotation); }
                d["scale"] = o.Scale ?? 1f;
                if (o.TeleportDestination is { } t)
                {
                    var dd = new Dictionary<string, object?> { ["to_ref"] = Key(t.Door.FormKey), ["to_pos"] = V(t.Position), ["to_rot"] = V(t.Rotation) };
                    // the partner door's placement and its own marker: where a copy's pair stands and lands
                    if ((placed != null ? (placed.TryGetValue(t.Door.FormKey, out var pw) ? pw.rec as IPlacedObjectGetter : null)
                         : cache != null && cache.TryResolve<IPlacedObjectGetter>(t.Door.FormKey, out var pc) ? pc : null) is { } pd && pd.Placement is { } pp)
                    {
                        dd["partner_pos"] = V(pp.Position); dd["partner_rot"] = V(pp.Rotation);
                        if (pd.TeleportDestination is { } pt) { dd["partner_to_pos"] = V(pt.Position); dd["partner_to_rot"] = V(pt.Rotation); }
                    }
                    // its navmesh door link (XNDP): the mesh and triangle on its own side where the partner's arrival lies
                    if (o.NavigationDoorLink is { } nl && !nl.NavMesh.IsNull) dd["navlink"] = new object[] { Key(nl.NavMesh.FormKey), nl.TeleportMarkerTriangle };
                    d["door"] = dd;
                }
                if (!o.Owner.IsNull) d["owner"] = Key(o.Owner.FormKey);
                if (o.LinkedReferences.Count > 0) d["linked"] = o.LinkedReferences.Select(l => new Dictionary<string, object?> { ["ref"] = Key(l.Reference.FormKey), ["keyword"] = Key(l.KeywordOrReference.FormKey) }).ToList();
                if (o.EnableParent is { } ep) d["enable_parent"] = Key(ep.Reference.FormKey);
                if (o.Lock is { } lk) { d["lock"] = (int)lk.Level; if (!lk.Key.IsNull) d["lock_key"] = Key(lk.Key.FormKey); }
                if (o.Radius is { } rad) d["radius"] = rad;
                if (o.LightData is { } ld) d["light_data"] = new Dictionary<string, object?>
                {
                    ["fov"] = ld.FovOffset, ["fade"] = ld.FadeOffset, ["end_cap"] = ld.EndDistanceCap,
                    ["shadow_bias"] = ld.ShadowDepthBias,
                };
                if (!o.Emittance.IsNull) d["emittance"] = Key(o.Emittance.FormKey);
                if (o.ItemCount is { } cnt) d["count"] = cnt;
                if (o.IsOpenByDefault) d["open_by_default"] = true;
                if (o.IsIgnoredBySandbox) d["ignored_by_sandbox"] = true;
                if (o.LocationRefTypes is { Count: > 0 } lrt) d["loc_ref_types"] = lrt.Select(x => Key(x.FormKey)).ToList();
                if (o.Primitive is { } pr) d["primitive"] = Primitive(pr);
                if (o.VirtualMachineAdapter is { Scripts.Count: > 0 } vm) d["scripts"] = vm.Scripts.Select(x => x.Name).ToList();
                if (o.ActivateParents is { Parents.Count: > 0 } ap) d["activate_parents"] = ap.Parents.Select(x => Key(x.Reference.FormKey)).ToList();
                break;
            case IPlacedNpcGetter n:
                d["base"] = Key(n.Base.FormKey);
                if (n.Placement is { } q) { d["pos"] = V(q.Position); d["rot"] = V(q.Rotation); }
                d["scale"] = n.Scale ?? 1f;
                if (n.LinkedReferences.Count > 0) d["linked"] = n.LinkedReferences.Select(l => new Dictionary<string, object?> { ["ref"] = Key(l.Reference.FormKey), ["keyword"] = Key(l.KeywordOrReference.FormKey) }).ToList();
                if (n.EnableParent is { } ep2) d["enable_parent"] = Key(ep2.Reference.FormKey);
                break;
            default:
                d["base"] = ""; break;
        }
        if (d["base"] is string bk && bk != "" && Any(Fk(bk), cache, placed, recs) is { } b)
        {
            d["base_type"] = Sig(b); d["base_edid"] = b.EditorID; d["model"] = Model(b);
            // the base's own name as its plugin carries it inline (a localized plugin read without its strings gives none):
            // the place check `takeable` reads it for a base of ours
            d["base_name"] = b is Mutagen.Bethesda.Plugins.Aspects.INamedGetter nb ? nb.Name : null;
            if (b is IObjectBoundedGetter ob && ob.ObjectBounds is { } bb) d["bounds"] = new[] { bb.First.X, bb.First.Y, bb.First.Z, bb.Second.X, bb.Second.Y, bb.Second.Z };
        }
        return d;
    }

    /// The record types a place's rows resolve a base from, each looked up by its type: the untyped lookup indexes every
    /// record of every master (placed refs, navmeshes and cells included) on its first call and held 1.6 GB of a write
    /// (2026-12-08, measured by phase). A form key has one type, so the first type that holds it is its record, the load
    /// order's winner as the untyped lookup gives it. Never a type that holds cells.
    static readonly Type[] BaseTypes =
    {
        typeof(IStaticGetter), typeof(IMoveableStaticGetter), typeof(IActivatorGetter), typeof(IContainerGetter),
        typeof(IDoorGetter), typeof(IFurnitureGetter), typeof(ILightGetter), typeof(IFloraGetter), typeof(ITreeGetter),
        typeof(IMiscItemGetter), typeof(IIdleMarkerGetter), typeof(ISoundMarkerGetter), typeof(ITalkingActivatorGetter),
        typeof(IArmorGetter), typeof(IWeaponGetter), typeof(IAmmunitionGetter), typeof(IBookGetter), typeof(IIngredientGetter),
        typeof(IIngestibleGetter), typeof(IKeyGetter), typeof(ISoulGemGetter), typeof(IScrollGetter), typeof(IGrassGetter),
        typeof(IAddonNodeGetter), typeof(IHazardGetter), typeof(IArtObjectGetter), typeof(INpcGetter),
    };
    public static IMajorRecordGetter? Typed(ILinkCache cache, FormKey k)
    {
        foreach (var t in BaseTypes)
            if (cache.TryResolveSimpleContext(k, t, out var c)) return c.Record;
        return cache.TryResolve<IMajorRecordGetter>(k, out var b) ? b : null;   // a type not listed: the untyped lookup
    }

    /// The record of a key whatever its type, as an untyped link-cache lookup finds it: from the world's tables when given.
    public static IMajorRecordGetter? Any(FormKey k, ILinkCache? cache, PlacedTable? placed, RecordTable? recs)
    {
        if (recs != null) return recs.Get(k) ?? (placed != null && placed.TryGetValue(k, out var p) ? p.rec : null);
        return cache != null && cache.TryResolve<IMajorRecordGetter>(k, out var b) ? b : null;
    }

    /// XPRM's fourth shape: 354 occlusion planes of Skyrim.esm (base 000017) carry 3, which Mutagen's enum calls PortalBox.
    const int Plane = 3;

    /// A ref's primitive (XPRM: the shape a collision marker, a trigger or a room marker has) as the ref shape writes it:
    /// {type: Box | Sphere | Plane | Line | Ellipsoid, bounds: [x, y, z] half extents round the ref's origin in its own
    /// frame (xEdit shows them doubled), color: [r, g, b], unknown}.
    public static Dictionary<string, object?> Primitive(IPlacedPrimitiveGetter p) => new()
    {
        ["type"] = (int)p.Type == Plane ? "Plane" : p.Type.ToString(), ["bounds"] = V(p.Bounds), ["color"] = new[] { (int)p.Color.R, p.Color.G, p.Color.B }, ["unknown"] = p.Unknown,
    };

    /// The same shape back into a record's primitive.
    public static PlacedPrimitive Primitive(JsonElement e)
    {
        var b = e.GetProperty("bounds");
        var c = e.TryGetProperty("color", out var cv) && cv.ValueKind == JsonValueKind.Array ? cv : default;
        return new PlacedPrimitive
        {
            Type = e.GetProperty("type").GetString() is "Plane" ? (PlacedPrimitive.TypeEnum)Plane : Enum.Parse<PlacedPrimitive.TypeEnum>(e.GetProperty("type").GetString()!),
            Bounds = new P3Float((float)b[0].GetDouble(), (float)b[1].GetDouble(), (float)b[2].GetDouble()),
            Color = c.ValueKind == JsonValueKind.Array ? System.Drawing.Color.FromArgb(c[0].GetInt32(), c[1].GetInt32(), c[2].GetInt32()) : System.Drawing.Color.Black,
            Unknown = e.TryGetProperty("unknown", out var u) && u.ValueKind == JsonValueKind.Number ? (float)u.GetDouble() : 0f,
        };
    }

    public static void WriteJson(string path, object o)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(path))!);
        File.WriteAllText(path, JsonSerializer.Serialize(o, Js));
    }

    /// A plugin's interior cells (its CELL group only: never a walk over its worldspaces).
    public static IEnumerable<ICellGetter> Interiors(ISkyrimModGetter m)
    {
        foreach (var b in m.Cells.Records) foreach (var sb in b.SubBlocks) foreach (var c in sb.Cells) yield return c;
    }

    public static IEnumerable<ICellGetter> Cells(IWorldspaceGetter ws)
    {
        foreach (var b in ws.SubCells) foreach (var sb in b.Items) foreach (var c in sb.Items) yield return c;
    }
}
