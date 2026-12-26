// Our own bases (tools/places/own_bases.py says what and why): per place, a furniture and weathered statics with materials of ours, a water type of ours (a copy of a vanilla
// water as the load order's winner has it, with the plan's values set) and a placed water of ours (an activator with a
// vanilla model and bounds, carrying that water type), and the Hist's state statics: copies of the mod's statics whose
// alternate textures (MODS) point at our texture sets (the clear set for a cut-away crown, the derived sick and dead looks). The plan's refs already name these records.
using System.Drawing;
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Noggog;

static class Own
{
    static ILinkCache? cache;
    static ILinkCache Cache => cache ??= C.Cache(Write.Masters);

    public static void Build(Write.Ctx ctx, JsonElement rows)
    {
        foreach (var r in rows.EnumerateArray())
        {
            var fk = C.Fk(r.GetProperty("fk").GetString()!);
            var kind = r.GetProperty("kind").GetString();
            if (kind == "txst")   // a texture set: a diffuse and, when given, a normal map (the Hist's states: our derived looks over the source's normals)
            {
                // Only a leading "textures\" is dropped: a folder such as "gv_textures\" inside the path keeps its name.
                static string Rel(string p)
                {
                    var q = p.Replace('/', '\\');
                    return q.StartsWith("textures\\", StringComparison.OrdinalIgnoreCase) ? q["textures\\".Length..] : q;
                }
                var ts = new TextureSet(fk, C.Rel)
                {
                    EditorID = r.GetProperty("edid").GetString(),
                    Diffuse = Rel(r.GetProperty("diffuse").GetString()!),
                };
                if (r.TryGetProperty("normal", out var nm)) ts.NormalOrGloss = Rel(nm.GetString()!);
                ctx.Mod.TextureSets.Add(ts);
                continue;
            }
            if (kind == "static")   // a copy of a static, a moveable static or a furniture: its alternate textures that resolve to nothing take `clear`, moved to their shapes' places (`reindex`), `swaps` set
            {
                var src = C.Fk(r.GetProperty("copy").GetString()!);   // a mod's record, read from its own plugin; a master's as the load order's winner has it
                var plug = ctx.Fc.Plugin(src.ModKey.FileName);
                var edid = r.GetProperty("edid").GetString();
                Model? Fix(Model? model)
                {
                    if (r.TryGetProperty("clear", out var cl))
                    {
                        var clear = C.Fk(cl.GetString()!);
                        // only a row naming no texture set, or one no plugin holds, takes the clear set: a set in the
                        // maker's own plugin (not a master of ours) is real and is copied in by Localize below (F031:
                        // every row of the 13 reindexed copies took the clear set and drew flat black)
                        bool Held(FormKey k)
                        {
                            if (Cache.TryResolve<ITextureSetGetter>(k, out _)) return true;
                            try { return ctx.Fc.Plugin(k.ModKey.FileName).TextureSets.Any(t => t.FormKey == k); }
                            catch (Exception) { return false; }
                        }
                        foreach (var a in model?.AlternateTextures ?? new())
                            if (a.NewTexture.IsNull || !Held(a.NewTexture.FormKey))
                                a.NewTexture.SetTo(clear);
                    }
                    if (r.TryGetProperty("reindex", out var ri))   // the maker's rows to their shapes' places in the mesh the game loads
                        foreach (var w in ri.EnumerateArray())
                        {
                            var (name, from, to) = (w[0].GetString()!, w[1].GetInt32(), w[2].GetInt32());
                            foreach (var a in model?.AlternateTextures ?? new())
                                if (a.Name == name && a.Index == from) a.Index = to;
                        }
                    return r.TryGetProperty("swaps", out var sw) ? Swap(model, sw) : model;
                }
                var mw = Cache.TryResolve<IMoveableStaticGetter>(src, out var m1) ? m1 : plug.MoveableStatics.FirstOrDefault(x => x.FormKey == src);
                if (mw != null)
                {
                    var ms = (MoveableStatic)mw.Duplicate(fk);
                    ms.EditorID = edid;
                    ms.Model = Fix(ms.Model);
                    ctx.Localize(ms);
                    ctx.Mod.MoveableStatics.Add(ms);
                    continue;
                }
                var fw = Cache.TryResolve<IFurnitureGetter>(src, out var f1) ? f1 : plug.Furniture.FirstOrDefault(x => x.FormKey == src);
                if (fw != null)
                {
                    var fu = (Furniture)fw.Duplicate(fk);
                    fu.EditorID = edid;
                    fu.Model = Fix(fu.Model);
                    ctx.Localize(fu);
                    ctx.Mod.Furniture.Add(fu);
                    continue;
                }
                var st = (Static)(Cache.TryResolve<IStaticGetter>(src, out var sw0) ? sw0 : plug.Statics.First(x => x.FormKey == src)).Duplicate(fk);
                st.EditorID = edid;
                st.Model = Fix(st.Model);
                if (r.TryGetProperty("material", out var mt))   // a weathered twin: the directional material, at its angle
                {
                    st.Material.SetTo(C.Fk(mt.GetString()!));
                    st.MaxAngle = r.GetProperty("angle").GetSingle();
                }
                ctx.Localize(st);   // links into the mod's plugin (its texture sets) come in as ours: the mod is no master
                ctx.Mod.Statics.Add(st);
                continue;
            }
            if (kind == "modelactivator")   // a sign or banner of ours: a named activator with no script, so the crosshair names what it stands for
            {
                var b = r.GetProperty("bounds").EnumerateArray().SelectMany(c => c.EnumerateArray()).Select(v => (short)Math.Round(v.GetDouble())).ToArray();
                var ma = new Mutagen.Bethesda.Skyrim.Activator(fk, C.Rel)
                {
                    EditorID = r.GetProperty("edid").GetString(),
                    Name = r.GetProperty("name").GetString(),
                    Model = new Model { File = MeshRel(r.GetProperty("model").GetString()!) },
                    ObjectBounds = new ObjectBounds { First = new P3Int16(b[0], b[1], b[2]), Second = new P3Int16(b[3], b[4], b[5]) },
                };
                if (r.TryGetProperty("swaps", out var asw)) ma.Model = Swap(ma.Model, asw);
                ctx.Mod.Activators.Add(ma);
                continue;
            }
            if (kind == "modelstatic")   // a plain static of a model-only resource pack's mesh (no record to copy)
            {
                var b = r.GetProperty("bounds").EnumerateArray().SelectMany(c => c.EnumerateArray()).Select(v => (short)Math.Round(v.GetDouble())).ToArray();
                var ms = new Static(fk, C.Rel)
                {
                    EditorID = r.GetProperty("edid").GetString(),
                    Model = new Model { File = MeshRel(r.GetProperty("model").GetString()!) },
                    ObjectBounds = new ObjectBounds { First = new P3Int16(b[0], b[1], b[2]), Second = new P3Int16(b[3], b[4], b[5]) },
                };
                if (r.TryGetProperty("swaps", out var msw)) ms.Model = Swap(ms.Model, msw);   // a faction's banner: the cloth shape's texture ours
                ctx.Mod.Statics.Add(ms);
                continue;
            }
            if (kind == "modeldoor")   // a door built by the owner's city kit: a copy of a door record (its sounds, flags, name) over the kit's own leaf model and bounds
            {
                var src = C.Fk(r.GetProperty("copy").GetString()!);
                var d = (Door)Cache.Resolve<IDoorGetter>(src).Duplicate(fk);
                var b = r.GetProperty("bounds").EnumerateArray().SelectMany(c => c.EnumerateArray()).Select(v => (short)Math.Round(v.GetDouble())).ToArray();
                d.EditorID = r.GetProperty("edid").GetString();
                d.Model = new Model { File = MeshRel(r.GetProperty("model").GetString()!) };
                d.ObjectBounds = new ObjectBounds { First = new P3Int16(b[0], b[1], b[2]), Second = new P3Int16(b[3], b[4], b[5]) };
                ctx.Localize(d);
                ctx.Mod.Doors.Add(d);
                continue;
            }
            if (kind == "furniture")   // a copy of a mod's furniture, every field kept (the hammock bed, a cloth bed: its pelt parts' alternate textures our cloth)
            {
                var src = C.Fk(r.GetProperty("copy").GetString()!);
                // the load order's winner of the record, so a fix a later plugin makes to it is kept
                var f = MakeFurniture(Cache.TryResolve<IFurnitureGetter>(src, out var fwin) ? fwin : ctx.Fc.Plugin(src.ModKey.FileName).Furniture.First(x => x.FormKey == src), fk,
                    r.GetProperty("edid").GetString()!, r.TryGetProperty("swaps", out var sw) ? sw : null,
                    r.TryGetProperty("model_file", out var mf) ? mf.GetString() : null);
                if (Box(r) is { } fbox) f.ObjectBounds = fbox;   // our model's own box, never the copied record's
                ctx.Localize(f);
                ctx.Mod.Furniture.Add(f);
                continue;
            }
            if (kind == "container")   // a held container with our model; what is in it is the place's stock's to say
            {
                var src = C.Fk(r.GetProperty("copy").GetString()!);
                var c = (Container)(Cache.TryResolve<IContainerGetter>(src, out var cw) ? cw : ctx.Fc.Plugin(src.ModKey.FileName).Containers.First(x => x.FormKey == src)).Duplicate(fk);
                c.EditorID = r.GetProperty("edid").GetString();
                c.Model = new Model { File = MeshRel(r.GetProperty("model_file").GetString()!) };
                if (Box(r) is { } cbox) c.ObjectBounds = cbox;
                c.Items?.Clear();
                ctx.Localize(c);
                ctx.Mod.Containers.Add(c);
                ctx.Fc.Copies[fk] = c;
                continue;
            }
            if (kind == "material")   // a copy of a mod's directional material (by editor id) with members set
            {
                var src = r.GetProperty("copy").GetString()!.Split(':', 2);
                var m = (MaterialObject)ctx.Fc.Find(src[0], src[1]).Duplicate(fk);
                m.EditorID = r.GetProperty("edid").GetString();
                foreach (var f in r.GetProperty("set").EnumerateObject()) SetMember(m, f.Name, f.Value);
                ctx.Mod.MaterialObjects.Add(m);
                continue;
            }
            if (kind == "potion")   // a copy of a vanilla potion with our name and our effects (Hist Sap)
            {
                var src = C.Fk(r.GetProperty("copy").GetString()!);
                var al = (Ingestible)Cache.Resolve<IIngestibleGetter>(src).Duplicate(fk);
                al.EditorID = r.GetProperty("edid").GetString();
                al.Name = r.GetProperty("name").GetString();
                if (r.TryGetProperty("model", out var pm)) al.Model = new Model { File = MeshRel(pm.GetString()!) };
                al.Effects.Clear();
                foreach (var e in r.GetProperty("effects").EnumerateArray())
                {
                    var mgef = Cache.Resolve<IMagicEffectGetter>(e[0].GetString()!);
                    al.Effects.Add(new Effect
                    {
                        BaseEffect = new FormLinkNullable<IMagicEffectGetter>(mgef.FormKey),
                        Data = new EffectData { Magnitude = e[1].GetSingle(), Area = 0, Duration = e[2].GetInt32() },
                    });
                }
                ctx.Mod.Ingestibles.Add(al);
                continue;
            }
            if (kind == "crop")   // a harvested plant of ours: a vanilla one's yield and sound, our name, model and crop
            {
                var fl = (Flora)Cache.Resolve<IFloraGetter>(C.Fk(r.GetProperty("copy").GetString()!)).Duplicate(fk);
                var fb = r.GetProperty("bounds").EnumerateArray().SelectMany(c => c.EnumerateArray()).Select(v => (short)Math.Round(v.GetDouble())).ToArray();
                fl.EditorID = r.GetProperty("edid").GetString();
                fl.Name = r.GetProperty("name").GetString();
                fl.Model = new Model { File = MeshRel(r.GetProperty("model").GetString()!) };
                if (r.TryGetProperty("swaps", out var fw) && fw.GetArrayLength() > 0) fl.Model = Swap(fl.Model, fw);
                fl.ObjectBounds = new ObjectBounds { First = new P3Int16(fb[0], fb[1], fb[2]), Second = new P3Int16(fb[3], fb[4], fb[5]) };
                fl.Ingredient.SetTo(C.Fk(r.GetProperty("potion").GetString()!));
                ctx.Mod.Florae.Add(fl);
                continue;
            }
            if (kind == "harvest")   // a copy of a fake-harvestable activator (a spigot) whose harvest is our potion
            {
                var src = C.Fk(r.GetProperty("copy").GetString()!);
                var ac = (Mutagen.Bethesda.Skyrim.Activator)Cache.Resolve<IActivatorGetter>(src).Duplicate(fk);
                ac.EditorID = r.GetProperty("edid").GetString();
                var prop = r.GetProperty("property").GetString()!;
                var set = false;
                foreach (var sc in ac.VirtualMachineAdapter?.Scripts ?? new())
                    foreach (var pr in sc.Properties.OfType<ScriptObjectProperty>().Where(x => x.Name == prop))
                    {
                        pr.Object.SetTo(C.Fk(r.GetProperty("potion").GetString()!));
                        set = true;
                    }
                if (!set) throw new InvalidDataException($"{C.Key(src)} has no script property {prop}");
                ctx.Mod.Activators.Add(ac);
                continue;
            }
            if (kind == "water")
            {
                var src = r.GetProperty("copy").GetString()!.Split(':', 2);
                var w = (Water)ctx.Fc.Find(src[0], src[1]).Duplicate(fk);
                w.EditorID = r.GetProperty("edid").GetString();
                foreach (var f in r.GetProperty("set").EnumerateObject()) Set(w, f.Name, f.Value);
                ctx.Mod.Waters.Add(w);
            }
            else
            {
                var from = C.Fk(r.GetProperty("model_from").GetString()!);
                var m = Cache.Resolve<IActivatorGetter>(from);
                var wa = new Mutagen.Bethesda.Skyrim.Activator(fk, C.Rel)
                {
                    EditorID = r.GetProperty("edid").GetString(),
                    Model = m.Model?.DeepCopy() ?? throw new InvalidDataException($"{C.Key(from)} has no model"),
                    ObjectBounds = m.ObjectBounds.DeepCopy(),
                    WaterType = new FormLinkNullable<IWaterGetter>(C.Fk(r.GetProperty("water").GetString()!)),
                };
                if (r.TryGetProperty("model", out var wm))   // a sheet of our own shape
                {
                    var b = r.GetProperty("bounds").EnumerateArray().SelectMany(c => c.EnumerateArray()).Select(v => (short)Math.Round(v.GetDouble())).ToArray();
                    wa.Model = new Model { File = MeshRel(wm.GetString()!) };
                    wa.ObjectBounds = new ObjectBounds { First = new P3Int16(b[0], b[1], b[2]), Second = new P3Int16(b[3], b[4], b[5]) };
                }
                ctx.Mod.Activators.Add(wa);
            }
        }
    }

    /// A model's alternate textures with `swaps` ([shape, 3D index, texture set]) set: the row for that shape set, or added.
    static Model Swap(Model? model, JsonElement swaps)
    {
        model ??= new Model();
        model.AlternateTextures ??= new();
        foreach (var w in swaps.EnumerateArray())
        {
            var (name, index, set) = (w[0].GetString()!, w[1].GetInt32(), C.Fk(w[2].GetString()!));
            var a = model.AlternateTextures.FirstOrDefault(x => x.Name == name && x.Index == index);
            if (a == null) model.AlternateTextures.Add(a = new AlternateTexture { Name = name, Index = index });
            a.NewTexture.SetTo(set);
        }
        return model;
    }

    /// A model path as a record names it: only a leading "meshes\" is dropped, so a folder such as "gv_meshes\" inside
    /// the path (the woven disc's still copy, argonia\still\gv_meshes\...) keeps its name.
    public static string MeshRel(string p)
    {
        var q = p.Replace('/', '\\');
        return q.StartsWith("meshes\\", StringComparison.OrdinalIgnoreCase) ? q["meshes\\".Length..] : q;
    }

    /// <summary>The row's `bounds` as a record's box; none when the row gives none.</summary>
    static ObjectBounds? Box(System.Text.Json.JsonElement r)
    {
        if (!r.TryGetProperty("bounds", out var bs)) return null;
        var b = bs.EnumerateArray().SelectMany(c => c.EnumerateArray()).Select(v => (short)Math.Round(v.GetDouble())).ToArray();
        return new ObjectBounds { First = new P3Int16(b[0], b[1], b[2]), Second = new P3Int16(b[3], b[4], b[5]) };
    }

    /// Our furniture: the source's record under our key and editor id, its model's alternate textures swapped, or its
    /// model another with the same markers (the hammock bed: vanilla's invisible lie-down marker).
    public static Furniture MakeFurniture(IFurnitureGetter src, FormKey fk, string edid, JsonElement? swaps, string? modelFile = null)
    {
        var f = (Furniture)src.Duplicate(fk);
        f.EditorID = edid;
        if (modelFile != null) f.Model = new Model { File = MeshRel(modelFile) };
        if (swaps is { } sw) f.Model = Swap(f.Model, sw);
        return f;
    }

    /// `ownfurn <rows.json> <out.json>`: each furniture of ours (rows: {edid, copy, swaps}, keys of a scratch plugin)
    /// made as the writer makes it and compared with its source field by field: every field but the form key, the
    /// editor id and the model's alternate textures equal, the model's file and data equal, and its alternate
    /// textures the source's with only the swapped shapes changed.
    public static int Check(string rowsPath, string outPath)
    {
        var rows = JsonDocument.Parse(File.ReadAllText(rowsPath)).RootElement;
        var mk = ModKey.FromFileName("ArgoniaOwnCheck.esp");
        uint next = 0x800;
        var res = new List<Dictionary<string, object?>>();
        var mask = new Furniture.TranslationMask(defaultOn: true) { FormKey = false, EditorID = false, Model = false };
        foreach (var r in rows.EnumerateArray())
        {
            var key = C.Fk(r.GetProperty("copy").GetString()!);
            var src = C.Open(key.ModKey.FileName).Furniture.First(x => x.FormKey == key);
            var sw = r.TryGetProperty("swaps", out var s) ? s : (JsonElement?)null;
            var f = MakeFurniture(src, new FormKey(mk, next++), r.GetProperty("edid").GetString()!, sw,
                r.TryGetProperty("model_file", out var mf) ? mf.GetString() : null);
            var swapped = sw is { } w ? w.EnumerateArray().Select(x => (x[0].GetString()!, x[1].GetInt32())).ToHashSet() : new();
            var srcAlt = (src.Model?.AlternateTextures ?? (IReadOnlyList<IAlternateTextureGetter>)Array.Empty<IAlternateTextureGetter>())
                .Where(a => !swapped.Contains((a.Name, a.Index))).Select(a => $"{a.Name}|{a.Index}|{a.NewTexture.FormKey}").OrderBy(x => x);
            var ourAlt = (f.Model?.AlternateTextures ?? new()).Where(a => !swapped.Contains((a.Name, a.Index)))
                .Select(a => $"{a.Name}|{a.Index}|{a.NewTexture.FormKey}").OrderBy(x => x);
            var ourSwaps = (f.Model?.AlternateTextures ?? new()).Where(a => swapped.Contains((a.Name, a.Index)))
                .Select(a => new object[] { a.Name, a.Index, C.Key(a.NewTexture.FormKey) }).ToList();
            res.Add(new()
            {
                ["edid"] = f.EditorID, ["copy"] = C.Key(key),
                ["fields_equal"] = f.Equals(src, mask),
                ["unmasked_equal"] = f.Equals(src),   // false: the key and editor id differ (the comparison is not blind)
                ["model_file_equal"] = f.Model?.File.DataRelativePath == src.Model?.File.DataRelativePath,
                ["model_data_equal"] = (f.Model?.Data ?? Array.Empty<byte>()).SequenceEqual(src.Model?.Data?.ToArray() ?? Array.Empty<byte>()),
                ["other_alt_equal"] = srcAlt.SequenceEqual(ourAlt),
                ["swaps"] = ourSwaps, ["model_file"] = f.Model?.File.DataRelativePath.ToString(),
                ["markers"] = src.Markers?.Count ?? 0, ["keywords"] = src.Keywords?.Count ?? 0,
                ["flags"] = src.Flags?.ToString(), ["interaction_keyword"] = C.Key(src.InteractionKeyword.FormKey),
            });
        }
        File.WriteAllText(outPath, JsonSerializer.Serialize(res, new JsonSerializerOptions { WriteIndented = true }));
        return 0;
    }

    /// one member of a MATO from JSON: a colour or vector [x, y, z] (single-pass colour is three floats), or a number
    static void SetMember(MaterialObject m, string name, JsonElement val)
    {
        var p = typeof(MaterialObject).GetProperty(name) ?? throw new InvalidDataException($"MATO has no member {name}");
        var ty = Nullable.GetUnderlyingType(p.PropertyType) ?? p.PropertyType;
        static int B(JsonElement v) => (int)Math.Round(v.GetSingle() * 255f);   // the record's colour is three floats 0..1, Mutagen's is a byte colour
        object o = ty == typeof(Color) ? Color.FromArgb(0, B(val[0]), B(val[1]), B(val[2]))
            : ty == typeof(P3Float) ? new P3Float(val[0].GetSingle(), val[1].GetSingle(), val[2].GetSingle())
            : ty == typeof(float) ? (object)val.GetSingle()
            : throw new InvalidDataException($"MATO member {name} is {ty.Name}");
        p.SetValue(m, o);
    }

    /// one member of a WATR from JSON: a colour [r, g, b], a vector [x, y, z], or a number
    static void Set(Water w, string name, JsonElement val)
    {
        var p = typeof(Water).GetProperty(name) ?? throw new InvalidDataException($"WATR has no member {name}");
        var t = Nullable.GetUnderlyingType(p.PropertyType) ?? p.PropertyType;
        static int I(JsonElement v) => (int)Math.Round(v.GetDouble());   // a whole-number member written as 0.0 still reads
        object o = t == typeof(Color) ? Color.FromArgb(0, I(val[0]), I(val[1]), I(val[2]))
            : t == typeof(P3Float) ? new P3Float(val[0].GetSingle(), val[1].GetSingle(), val[2].GetSingle())
            : t == typeof(byte) ? (object)(byte)I(val)
            : t == typeof(float) ? (object)val.GetSingle()
            : t == typeof(ushort) ? (object)(ushort)I(val)
            : t == typeof(uint) ? (object)(uint)I(val)
            : t == typeof(int) ? (object)I(val)
            : throw new InvalidDataException($"WATR member {name} is {t.Name}");
        p.SetValue(w, o);
    }
}
