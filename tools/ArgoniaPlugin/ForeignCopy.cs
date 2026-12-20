// ForeignCopy: copy a record from an asset-only plugin (King of the Murkmire, Tropical Skyrim, Depths of Skyrim,
// Black Marsh North, Valenwood...: their assets are installed, their plugins are not active) as a NEW record of ours,
// so the written plugin never masters them nor links into them. Owner ruling 2026-11-08.
// Use (any writer, e.g. the new world's textures, water, and the placement step's TREE/STAT/FLOR bases):
//   var fc = new ForeignCopy(ourMod, allowedMasters, dataDir, ids);      // ids: the plugin's registry (FormIds.cs):
//                                    // a copy's id is its source's for life ("copy:<source form key>"), in fc.Kind's block
//   var fc = new ForeignCopy(ourMod, allowedMasters, dataDir, nextId);   // a plugin with no registry: ids count up from nextId
//   FormKey ours = fc.Get("King of the Murkmire.esp", "LALPAMarshGrass");  // by plugin + editor id
//   FormKey ours = fc.Get(someForeignFormKey, "Tropical Skyrim.esp");     // by form key, read from that plugin
// A record found in an allowed master (Skyrim.esm, Update.esm, Black Marsh.esm and its masters) is linked, not
// copied, unless Get(..., forceCopy: true); one named from a non-allowed plugin is always copied as that plugin has it. A copy keeps every field (model and texture paths point at the mod's
// installed assets), gets EditorID "ANW_<plugin initials>_" + the source's (BM&V North and Valenwood share editor ids;
// the plugin it was read from keeps them apart, the same every build), and each of its own links into a non-allowed plugin is
// copied the same way first (recursively, once each: `Map` holds source -> ours), so the copy is self-contained.
// A copy's link into an allowed master that names no record there (King of the Murkmire's alternate textures pointing
// at 000028:Skyrim.esm) is dropped: the alternate-texture entry is removed, any other such link is nulled; each logged.
// AltTextures(ours, [(shape, 3D index, 8 nif slot paths)]) puts a texture repair on a copy's model: a new TXST of
// ours with the corrected paths, listed in the model's MODS (Skyrim's alternate textures; the mesh is untouched).
// Plugins are read from the Data folder, else from ~/.argonia/stack/MO2/mods/*/ (asset-only mods are staged there).
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

sealed class ForeignCopy : IDisposable
{
    readonly SkyrimMod mod;
    readonly HashSet<ModKey> allowed;
    readonly string data;
    readonly Dictionary<string, ISkyrimModDisposableGetter> plugins = new(StringComparer.OrdinalIgnoreCase);
    public readonly Dictionary<FormKey, FormKey> Map = new();
    readonly FormIds? ids;
    readonly Dictionary<FormKey, FormKey> sourceOf = new();  // ours -> the record it copies
    uint next;
    public uint NextId => next;
    public uint NextIdTake() => ids is null ? next++ : throw new InvalidOperationException("this plugin's ids are registered: Take(kind, name)");
    /// The kind whose block a copy first asked for now takes its id from (a registered plugin).
    public string Kind = "";
    /// An id for a record the caller builds itself, by its registered name; counted up where the plugin has no registry.
    public uint Take(string kind, string name) => ids is null ? next++ : ids.Take(kind, name);

    public ForeignCopy(SkyrimMod mod, IEnumerable<ModKey> allowed, string data, uint firstId)
    {
        this.mod = mod; this.allowed = allowed.ToHashSet(); this.data = data; next = firstId;
        this.allowed.Add(mod.ModKey);
    }

    public ForeignCopy(SkyrimMod mod, IEnumerable<ModKey> allowed, string data, FormIds ids) : this(mod, allowed, data, 0) { this.ids = ids; }

    public bool IsAllowed(ModKey m) => allowed.Contains(m);

    public ISkyrimModGetter? PluginOrNull(string file)
    {
        try { return Plugin(file); } catch (FileNotFoundException) { return null; }
    }

    public ISkyrimModGetter Plugin(string file)
    {
        if (plugins.TryGetValue(file, out var p)) return p;
        var path = PluginPath(data, file);
        return plugins[file] = SkyrimMod.CreateFromBinaryOverlay(path, SkyrimRelease.SkyrimSE, Survey.Localized(path));  // a copy keeps its name
    }

    /// Where a plugin a record names lies: Data, the staged mods, the asset mods, the catalogue's unpacked plugins, out/;
    /// by its name as written, then in any case. `newworld pluginpath <data> <file>` prints it.
    public static string PluginPath(string data, string file)
    {
        var path = Path.Combine(data, file);
        if (!File.Exists(path))
        {
            var mods = Path.Combine(Environment.GetEnvironmentVariable("HOME")!, ".argonia/stack/MO2/mods");
            path = Directory.Exists(mods) ? Directory.EnumerateDirectories(mods).Select(d => Path.Combine(d, file)).FirstOrDefault(File.Exists) ?? "" : "";
            // then the asset mods beside Data (newworld-assets), where the place extractor also finds a source's plugin
            var assets = Path.Combine(Path.GetDirectoryName(Path.GetFullPath(data))!, "newworld-assets");
            if (path == "" && Directory.Exists(assets))
                path = Directory.EnumerateDirectories(assets).Order(StringComparer.Ordinal).Select(d => Path.Combine(d, file)).FirstOrDefault(File.Exists) ?? "";
            // then a newworld row's plugin the catalogue unpacked from its archive (out/places/catalogue/plugins/<mod>/)
            var unpacked = Path.GetFullPath("out/places/catalogue/plugins");
            if (path == "" && Directory.Exists(unpacked))
                path = Directory.EnumerateDirectories(unpacked).Order(StringComparer.Ordinal).Select(d => Path.Combine(d, file)).FirstOrDefault(File.Exists) ?? "";
            // then our own built plugins (out/: Argonia.esp's spell tomes on a court mage's list), as extract.search_dirs
            var ours = Path.Combine(Path.GetFullPath("out"), file);
            if (path == "" && File.Exists(ours))
                path = ours;
            // a record names its plugin in any case ("journey to baan malur.esp"); the disk's file is in its own
            if (path == "")
                path = new[] { data, mods, assets, unpacked }.Where(Directory.Exists)
                    .SelectMany(d => d == data ? (IEnumerable<string>)new[] { d } : Directory.EnumerateDirectories(d).Order(StringComparer.Ordinal))
                    .SelectMany(d => Directory.EnumerateFiles(d)).FirstOrDefault(f => string.Equals(Path.GetFileName(f), file, StringComparison.OrdinalIgnoreCase)) ?? "";
            if (path == "") throw new FileNotFoundException($"{file} not in {data}, the staged mods, the asset mods, out/ nor the catalogue's unpacked plugins ({unpacked}; a worktree needs the main tree's out/places/catalogue linked into its own out/places/)");
        }
        return path;
    }

    readonly Dictionary<string, FileIndex> index = new(StringComparer.OrdinalIgnoreCase);
    FileIndex Index(string file) => index.TryGetValue(file, out var ix) ? ix : index[file] = new FileIndex(Plugin(file));

    /// The plugin's record of this form key (its first, as the plugin lists them), or null: the plugin's keys indexed
    /// once (each key's record type, never the record), the record read from its type's group when asked for.
    public IMajorRecordGetter? InFile(string file, FormKey fk) => Index(file).Get(fk);

    public IMajorRecordGetter Find(string file, string edid) =>
        Index(file).ByEditorId(edid) ?? throw new InvalidDataException($"{edid} not in {file}");

    /// One plugin's records by form key and by editor id (each the first the plugin lists), holding only the key and
    /// record type of each: a whole plugin's record objects (Skyrim.esm's, with its refs) cost gigabytes.
    sealed class FileIndex
    {
        readonly ISkyrimModGetter mod;
        readonly List<Type> getters = [];
        readonly Dictionary<FormKey, int> type = [];
        readonly Dictionary<string, FormKey> edid = new(StringComparer.OrdinalIgnoreCase);
        readonly Dictionary<Type, Dictionary<FormKey, IMajorRecordGetter>> byType = [];
        public FileIndex(ISkyrimModGetter mod)
        {
            this.mod = mod;
            foreach (var r in mod.EnumerateMajorRecords())
            {
                if (type.ContainsKey(r.FormKey)) continue;
                var g = r.Registration.GetterType; var ti = getters.IndexOf(g); if (ti < 0) { ti = getters.Count; getters.Add(g); }
                type[r.FormKey] = ti;
                if (r.EditorID is { } e) edid.TryAdd(e, r.FormKey);
            }
        }
        public IMajorRecordGetter? Get(FormKey k)
        {
            if (!type.TryGetValue(k, out var ti)) return null;
            var g = getters[ti];
            if (!byType.TryGetValue(g, out var d))
            {
                byType[g] = d = [];
                foreach (var r in mod.EnumerateMajorRecords(g)) d.TryAdd(r.FormKey, r);
            }
            return d.GetValueOrDefault(k);
        }
        public IMajorRecordGetter? ByEditorId(string e) => edid.TryGetValue(e, out var k) ? Get(k) : null;
    }

    // A record named from a non-allowed plugin is always copied (that plugin's version, even of a vanilla form).
    public FormKey Get(string file, string edid, bool forceCopy = false) =>
        Get(Find(file, edid), file, forceCopy || !allowed.Contains(ModKey.FromFileName(file)));

    public FormKey Get(FormKey fk, string file, bool forceCopy = false)
    {
        if (Map.TryGetValue(fk, out var m)) return m;
        if (Linked.TryGetValue(fk, out var l)) return l;
        if (!forceCopy && allowed.Contains(fk.ModKey)) return fk;
        var r = InFile(file, fk) ?? (PluginOrNull(fk.ModKey.FileName) is null ? null : InFile(fk.ModKey.FileName, fk));
        // a link into a record no plugin we can read holds (Heavy Armory's keywords of a patch it does not ship) is
        // nulled in every copy that names it, and said so
        if (r is null)
        {
            Console.WriteLine($"foreign copy: {fk} is in no plugin we read; links to it are nulled");
            return Map[fk] = FormKey.Null;
        }
        return Get(r, file, forceCopy);
    }

    /// Records another plugin of ours already holds as its copy (the world file's ladder items, smithing/copies.json):
    /// a source named here is linked to that copy, never copied again, so a place's stock and the world's recipes
    /// name one record.
    public readonly Dictionary<FormKey, FormKey> Linked = new();

    public FormKey Get(IMajorRecordGetter src, string file, bool forceCopy = false)
    {
        if (Map.TryGetValue(src.FormKey, out var m)) return m;
        if (Linked.TryGetValue(src.FormKey, out var l)) return l;
        if (!forceCopy && allowed.Contains(src.FormKey.ModKey)) return src.FormKey;
        var ours = new FormKey(mod.ModKey, Take(Kind, $"copy:{src.FormKey}"));
        Map[src.FormKey] = ours;
        return Copy(src, file, ours);
    }

    /// A copy of `src` at an id the caller holds, made as Get makes one but not the source's one copy: a second copy
    /// of one source (a land texture per material) is its own record, and nothing that links to the source is led to it.
    public FormKey CopyAs(IMajorRecordGetter src, string file, uint id) => Copy(src, file, new FormKey(mod.ModKey, id));

    FormKey Copy(IMajorRecordGetter src, string file, FormKey ours)
    {
        sourceOf[ours] = src.FormKey;
        var dup = (IMajorRecord)src.Duplicate(ours);
        dup.EditorID = $"ANW_{Initials(file)}_{src.EditorID ?? src.FormKey.IDString()}";
        var placed = new Dictionary<FormKey, FormKey>();
        foreach (var l in src.EnumerateFormLinks().Select(l => l.FormKey).Distinct().ToList())
            if (!l.IsNull && !allowed.Contains(l.ModKey) && !Map.ContainsKey(l))
            {
                if (WorldBound(Find(l, file))) { placed[l] = FormKey.Null; continue; }
                Get(l, file);
            }
        dup.RemapLinks(Map);
        if (placed.Count > 0)
        {
            dup.RemapLinks(placed);
            Console.WriteLine($"foreign copy: {dup.EditorID}: {placed.Count} link(s) into the source's world (placed refs, cells, quests, dialogue) nulled");
        }
        DropDangling(dup);
        if (dup is Armor armour) BeastAddonFirst(armour, file);
        // nothing in our file is levelled against the player (decision 0035): a copied actor keeps a fixed level, the
        // lowest its multiplier allowed (a band copy sets its own; a template copy is never placed)
        if (dup is Npc npc)
        {
            if (npc.Configuration.Level is PcLevelMult)
                npc.Configuration.Level = new NpcLevel { Level = (short)Math.Max(1, (int)npc.Configuration.CalcMinLevel) };
            npc.Configuration.TemplateFlags &= ~NpcConfiguration.TemplateFlag.Stats;   // its own fixed level, not a template's
        }
        mod.GetTopLevelGroup(dup.GetType()).AddUntyped(dup);
        Copies[ours] = dup;
        return ours;
    }

    public readonly Dictionary<FormKey, IMajorRecord> Copies = new();

    /// An armour's Armature list, the beast addons (one that lists ArgonianRace or KhajiitRace) before the others, the
    /// order within each kept: the game dresses a wearer from the first addon that fits its race, and an Argonian
    /// must never be given the human mesh of a hood whose beast addon comes second.
    static readonly FormKey ArgonianRace = FormKey.Factory("013740:Skyrim.esm"), KhajiitRace = FormKey.Factory("013745:Skyrim.esm");

    /// An armour addon a copied armour lists, wherever it lies: a copy made this run, a record our own file already
    /// holds (a Linked copy such as the world's ladder items, never read from a plugin on disk: ours is being
    /// written), or the source's plugin.
    internal IArmorAddonGetter? Addon(FormKey fk, string file)
    {
        if (Copies.TryGetValue(fk, out var c)) return c as IArmorAddonGetter;
        if (fk.ModKey == mod.ModKey) return mod.ArmorAddons.TryGetValue(fk);
        return Find(fk, file) as IArmorAddonGetter;
    }

    /// `newworld addon-selftest`: an addon our own file already holds (a Linked copy) is read from the file being
    /// written, never looked for as a plugin on disk (ArgoniaNewWorld.esm is not there while it is written).
    public static int AddonSelfTest()
    {
        var mod = new SkyrimMod(ModKey.FromNameAndExtension("ArgoniaNewWorld.esm"), SkyrimRelease.SkyrimSE);
        var addon = mod.ArmorAddons.AddNew("ANW_TestAddon");
        addon.Race.SetTo(ArgonianRace);
        var empty = Directory.CreateTempSubdirectory("addon-selftest").FullName;
        var fc = new ForeignCopy(mod, [], empty, 0x800);
        var ok = fc.Addon(addon.FormKey, "Skyrim.esm")?.Race.FormKey == ArgonianRace
                 && fc.Addon(new FormKey(mod.ModKey, 0xFFF), "Skyrim.esm") is null;
        Directory.Delete(empty);
        Console.WriteLine($"addon selftest: {(ok ? "PASS" : "FAIL")}");
        return ok ? 0 : 1;
    }

    /// `newworld copyname-selftest <data> <plugin> <edid>...`: each record, copied out of a localized plugin as the
    /// world and place writers copy, written to a plugin of ours and read back, carries its name (owner, #128 item 33:
    /// copies read without their string tables showed as <missing name> and chests gave no prompt).
    public static int CopyNameSelfTest(string data, string file, string[] edids)
    {
        var mod = new SkyrimMod(ModKey.FromNameAndExtension("ArgoniaCopyNameTest.esp"), SkyrimRelease.SkyrimSE);
        var fc = new ForeignCopy(mod, [], data, 0x800);
        var made = edids.Select(e => (e, fk: fc.Get(file, e, forceCopy: true))).ToList();
        var dir = Directory.CreateTempSubdirectory("copyname-selftest").FullName;
        var path = Path.Combine(dir, mod.ModKey.FileName);
        mod.WriteToBinary(path);
        using var back = SkyrimMod.CreateFromBinaryOverlay(path, SkyrimRelease.SkyrimSE, Survey.NoStrings);
        var bad = 0;
        foreach (var (e, fk) in made)
        {
            var name = back.EnumerateMajorRecords().FirstOrDefault(r => r.FormKey == fk) is Mutagen.Bethesda.Plugins.Aspects.ITranslatedNamedGetter n ? n.Name?.String : null;
            if (string.IsNullOrEmpty(name)) bad++;
            Console.WriteLine($"copyname: {e} -> \"{name}\"");
        }
        Directory.Delete(dir, true);
        Console.WriteLine($"copyname selftest: {(bad == 0 ? "PASS" : $"FAIL ({bad} with no name)")}");
        return bad == 0 ? 0 : 1;
    }

    void BeastAddonFirst(Armor armour, string file)
    {
        bool Beast(FormKey fk)
        {
            var a = Addon(fk, file);
            if (a is null) return false;
            bool Is(FormKey k) => k == ArgonianRace || k == KhajiitRace;
            return Is(a.Race.FormKey) || a.AdditionalRaces.Any(r => Is(r.FormKey));
        }
        var all = armour.Armature.ToList();
        var ordered = all.Where(l => Beast(l.FormKey)).Concat(all.Where(l => !Beast(l.FormKey))).ToList();
        if (ordered.Select(l => l.FormKey).SequenceEqual(all.Select(l => l.FormKey))) return;
        armour.Armature.Clear();
        foreach (var l in ordered) armour.Armature.Add(l);
    }

    // A record that belongs to its plugin's world or story (a placed reference, a cell, a worldspace, a quest, its
    // dialogue, a navmesh, a story-manager node): a copy never carries one over; its link to it is nulled.
    static bool WorldBound(IMajorRecordGetter? r) => r is IPlacedGetter or ICellGetter or IWorldspaceGetter or IQuestGetter
        or IDialogTopicGetter or IDialogResponsesGetter or INavigationMeshGetter or ILandscapeGetter or IAStoryManagerNodeGetter;

    IMajorRecordGetter? Find(FormKey fk, string file) =>
        InFile(file, fk) ?? (Exists(fk) ? InFile(fk.ModKey.FileName, fk) : null);

    // "Black Marsh North.esp" -> BMN, "King of the Murkmire.esp" -> KotM, "DepthsOfSkyrim.esp" -> DOS
    public static string Initials(string file) =>
        string.Concat(System.Text.RegularExpressions.Regex.Matches(Path.GetFileNameWithoutExtension(file), "[A-Z][a-z]*|[a-z]+|[0-9]+").Select(m => m.Value[0]));

    readonly Dictionary<ModKey, HashSet<FormKey>> masterKeys = new();
    bool Exists(FormKey fk)
    {
        if (fk.ModKey == mod.ModKey) return true;
        if (!masterKeys.TryGetValue(fk.ModKey, out var ks))
        {
            try { ks = Plugin(fk.ModKey.FileName).EnumerateMajorRecords().Select(r => r.FormKey).ToHashSet(); }
            catch (FileNotFoundException e)
            {   // refused with the record and why, never a crash deep in a copy
                throw new InvalidDataException($"foreign copy refused: {fk} names {fk.ModKey.FileName}, a master of this "
                    + $"plugin that cannot be read ({e.Message}); a record of our own plugins is linked by mastering it, never copied");
            }
            masterKeys[fk.ModKey] = ks;
        }
        return ks.Contains(fk);
    }

    /// `newworld ownplugin-selftest <dir holding Argonia.esp> <form key>`: a record of our own plugin, its plugin an
    /// allowed master, is linked as it is (never copied); the same key with its plugin missing is refused with why.
    public static int OwnPluginSelfTest(string data, string key)
    {
        var fk = FormKey.Factory(key);
        var mod = new SkyrimMod(ModKey.FromNameAndExtension("ArgoniaOwnTest.esp"), SkyrimRelease.SkyrimSE);
        using var fc = new ForeignCopy(mod, [fk.ModKey], data, 0x800);
        var linked = fc.Get(fk, fk.ModKey.FileName) == fk && !mod.EnumerateMajorRecords().Any();
        var gone = FormKey.Factory($"{fk.IDString()}:ArgoniaMissing.esp");
        var empty = Directory.CreateTempSubdirectory("ownplugin-selftest").FullName;
        using var fc2 = new ForeignCopy(mod, [gone.ModKey], empty, 0x800);
        string refused = "";
        try { fc2.Exists(gone); } catch (InvalidDataException e) { refused = e.Message; }
        Directory.Delete(empty);
        Console.WriteLine($"linked: {linked}; refused: {refused}");
        var ok = linked && refused.Contains("foreign copy refused");
        Console.WriteLine($"ownplugin selftest: {(ok ? "PASS" : "FAIL")}");
        return ok ? 0 : 1;
    }

    void DropDangling(IMajorRecord dup)
    {
        var bad = dup.EnumerateFormLinks().Select(l => l.FormKey).Where(k => !k.IsNull && allowed.Contains(k.ModKey) && !Exists(k)).ToHashSet();
        if (bad.Count == 0) return;
        if (dup is IModeled { Model.AlternateTextures: { } alts })
        {
            var n = alts.RemoveAll(a => bad.Contains(a.NewTexture.FormKey));
            if (n > 0) Console.WriteLine($"foreign copy: {dup.EditorID}: {n} alternate texture(s) into a missing record dropped ({string.Join(", ", bad)})");
        }
        var left = dup.EnumerateFormLinks().Select(l => l.FormKey).Where(bad.Contains).ToHashSet();
        if (left.Count == 0) return;
        dup.RemapLinks(left.ToDictionary(k => k, _ => FormKey.Null));
        Console.WriteLine($"foreign copy: {dup.EditorID}: links into missing records nulled ({string.Join(", ", left)})");
    }

    public void AltTextures(FormKey ours, IEnumerable<(string Shape, int Index, string[] Slots)> alts)
    {
        if (!Copies.TryGetValue(ours, out var rec) || rec is not IModeled { Model: { } model })
            throw new InvalidDataException($"{ours}: not a copied record with a model; alternate textures need our copy");
        model.AlternateTextures ??= new();
        foreach (var (shape, index, s) in alts)
        {
            var ts = new TextureSet(new FormKey(mod.ModKey, Take(Kind, $"alttex:{sourceOf[ours]}:{index}")), SkyrimRelease.SkyrimSE)
            {
                EditorID = $"{rec.EditorID}_Tex{index}",
                ObjectBounds = new ObjectBounds(),
            };
            string? P(int i) => i < s.Length && s[i] != "" ? s[i] : null;
            // nif slots -> TXST: 0 diffuse, 1 normal, 2 glow, 3 height, 4 environment, 5 environment mask, 6 multilayer, 7 backlight
            if (P(0) is { } d) ts.Diffuse = d;
            if (P(1) is { } nrm) ts.NormalOrGloss = nrm;
            if (P(2) is { } g) ts.GlowOrDetailMap = g;
            if (P(3) is { } h) ts.Height = h;
            if (P(4) is { } e) ts.Environment = e;
            if (P(5) is { } em) ts.EnvironmentMaskOrSubsurfaceTint = em;
            if (P(6) is { } ml) ts.Multilayer = ml;
            if (P(7) is { } bl) ts.BacklightMaskOrSpecular = bl;
            mod.TextureSets.Add(ts);
            model.AlternateTextures.RemoveAll(a => a.Name == shape);
            model.AlternateTextures.Add(new AlternateTexture { Name = shape, Index = index, NewTexture = ts.ToLink<ITextureSetGetter>() });
            Console.WriteLine($"alt texture: {rec.EditorID} shape '{shape}' #{index} -> {ts.EditorID} ({P(0)})");
        }
    }

    public void Dispose() { foreach (var p in plugins.Values) p.Dispose(); }
}
