using Mutagen.Bethesda.Plugins.Aspects;
using System.Text.Json;
using System.Text.Json.Nodes;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Noggog;

// questform-read <Argonia.esp> <out dir> <plugins in load order...>: every quest of ours built from a quest form (its
// fragment script is ARG_QuestStages) turned back into its quest form, <out dir>/<quest id>.json, from the built plugin
// alone: the quest record, its aliases and their scripts, the stage rows, the lines' responses and their scripts, the
// force-greet package and the mortal watch; positions and text as built (docs/design/quest-form.md, "How a form becomes
// records"). The load order gives only where an existing reference stands and what a base is. A record of a form-built
// quest that the form cannot say (an unknown script, a property it does not know, a package other than the one
// force-greet, a condition outside the vocabulary, a scene, a trigger box) fails the read with one line naming it.
static class QuestFormRead
{
    /// Why a held stay package would let a captive leave her cage: it must ignore combat and carry Bethesda's caged
    /// prisoner's interrupts (dunFellglow_CagedPrisonerStandStill), else a fight, a hello or a corpse nearby replaces it.
    public static string? HeldStayFault(IPackageGetter held, IPackageGetter? caged)
    {
        if (!held.Flags.HasFlag(Package.Flag.IgnoreCombat)) return "has no Ignore Combat: a fight nearby would take her out of her cage to watch";
        if (caged is null) return "cannot be compared: the caged prisoner's package is not in the load order";
        if (held.InterruptOverride != caged.InterruptOverride || held.InterruptFlags != caged.InterruptFlags)
            return $"has interrupts {held.InterruptOverride}/{held.InterruptFlags}, not the caged prisoner's {caged.InterruptOverride}/{caged.InterruptFlags}: a fight nearby would replace her stay";
        return null;
    }

    sealed class Bad(string q, string what) : Exception($"questform-read {q}: {what}");
    static readonly Dictionary<int, string> ResultOf = QuestForm.Op.OfResult.ToDictionary(kv => kv.Value, kv => kv.Key);
    static readonly HashSet<string> StageProps = ["Op", "What", "Num", "Stages", "StageFrom", "StageTo", "QuestId", "Kind", "Labels"];
    static readonly HashSet<string> LineProps = ["Op", "What", "Num", "Owner", "Line", "Written"];
    sealed record Rw(int Op, FormKey What, float Num);

    public static int Run(string esp, string outDir, string[] paths)
    {
        var mods = Survey.Load(paths);
        var mod = Survey.One(esp);
        var all = mods.Append(mod).ToList();
        Directory.CreateDirectory(outDir);
        var formed = mod.Quests.Where(q => q.FormKey.ModKey == mod.ModKey && q.VirtualMachineAdapter?.FileName == QuestForm.StagesScript).ToList();
        // a form's fight quests (QuestForm.FightQuest) are read with the form that starts them
        Survey.Lap("load");
        var ctx = new Ctx(mod, all, formed, mods);
        Survey.Lap("context");
        var bad = 0;
        // QUESTFORM_READ_ONLY: a file of form ids, one a line; only those are read back, the rest being held as read
        // from the same inputs (tools/questform/scenes_key.py)
        var only = Environment.GetEnvironmentVariable("QUESTFORM_READ_ONLY") is { Length: > 0 } list ? File.ReadAllLines(list).Where(l => l.Length > 0).ToHashSet() : null;
        var read = formed.Where(q => only is null || !ctx.Rows.TryGetValue(q.FormKey, out var r) || only.Contains(r.qid)).ToList();
        foreach (var q in read)
        {
            try
            {
                var f = Read(ctx, q);
                var p = Path.Combine(outDir, f["quest"]!["id"]!.GetValue<string>() + ".json");
                File.WriteAllText(p, f.ToJsonString(new JsonSerializerOptions { WriteIndented = true, Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping }) + "\n");
                Console.WriteLine($"questform-read: {q.EditorID} -> {p}");
            }
            catch (Bad e) { bad++; Console.WriteLine("FAIL " + e.Message); }
        }
        // every trigger box of ours reaches as far as the form means (QuestForm.Box: Mutagen's Bounds are full sizes)
        foreach (var o in mod.EnumerateMajorRecords<IPlacedObjectGetter>().Where(o => o.FormKey.ModKey == mod.ModKey && o.Base.FormKey == QuestForm.ZoneBase && o.Primitive != null))
            if (o.Primitive!.Bounds != QuestForm.Box()) { bad++; Console.WriteLine($"FAIL questform-read {o.EditorID}: a trigger box of {o.Primitive.Bounds}, not {QuestForm.Box()}"); }
        // a quest of ours that runs our generic scripts but not as a form-built quest is a record the form cannot say
        foreach (var q in mod.Quests.Where(q => q.FormKey.ModKey == mod.ModKey && !formed.Contains(q) && q.EditorID != QuestForm.WatchId && !formed.Any(f => q.EditorID?.StartsWith(f.EditorID + "_Fight_") == true)))
            if (q.VirtualMachineAdapter?.Scripts.Any(s => s.Name.StartsWith("ARG_") && s.Name is QuestForm.StagesScript or QuestForm.AliasScript) == true)
            { bad++; Console.WriteLine($"FAIL questform-read {q.EditorID}: runs a generic script without being a form-built quest"); }
        Survey.Lap("read");
        Console.WriteLine($"questform-read: {read.Count - bad} of {read.Count} form-built quests read back{(read.Count < formed.Count ? $"; {formed.Count - read.Count} held from the same inputs" : "")}");
        return bad == 0 ? 0 : 1;
    }

    sealed class Ctx
    {
        public readonly ISkyrimModGetter Mod; public readonly List<ISkyrimModGetter> All; public readonly List<IQuestGetter> Formed;
        public readonly PlacedTable Placed;
        readonly List<ISkyrimModGetter> loaded;
        /// The load order's winner of a reference without our plugin: the same as Placed's unless we override it, then
        /// looked up in the load order alone (a second table of the refs' winners, kept as plain values, made only
        /// when a form uses a ref our plugin overrides).
        public IPlacedGetter? OrigOf(FormKey k)
        {
            if (k.ModKey == Mod.ModKey) return null;   // a reference of ours has no winner without us
            if (Placed.TryGetValue(k, out var p) && p.from != Mod.ModKey) return p.rec;
            return (without ??= Survey.Placed(loaded)).TryGetValue(k, out var o) ? o.rec : null;
        }
        PlacedTable? without;
        public readonly Dictionary<FormKey, (FormKey cell, FormKey world, bool interior)> Where = [];
        public readonly Dictionary<(FormKey, int, int), FormKey> Grid = [];
        public readonly Dictionary<FormKey, (List<Rw> rows, Dictionary<int, (int from, int to)> stages, string qid)> Rows = [];
        public readonly IQuestGetter? Watch;
        public readonly RecordTable Recs;
        public readonly List<string> Labels = [];   // every form-built quest's labels, in the plugin's order
        public Ctx(ISkyrimModGetter mod, List<ISkyrimModGetter> all, List<IQuestGetter> formed, List<ISkyrimModGetter> loaded)
        {
            Mod = mod; All = all; Formed = formed;
            Placed = Survey.Placed(all);
            this.loaded = loaded;
            foreach (var m in all)
            {
                foreach (var w in m.Worldspaces)
                {
                    foreach (var r in w.TopCell?.Persistent ?? []) Where[r.FormKey] = (FormKey.Null, w.FormKey, false);
                    foreach (var c in w.SubCells.SelectMany(b => b.Items).SelectMany(s => s.Items))
                    {
                        if (c.Grid != null) Grid[(w.FormKey, c.Grid.Point.X, c.Grid.Point.Y)] = c.FormKey;
                        foreach (var r in c.Persistent.Concat(c.Temporary)) Where[r.FormKey] = (c.FormKey, w.FormKey, false);
                    }
                }
                foreach (var c in m.Cells.Records.SelectMany(b => b.SubBlocks).SelectMany(s => s.Cells))
                    foreach (var r in c.Persistent.Concat(c.Temporary)) Where[r.FormKey] = (c.FormKey, FormKey.Null, true);
            }
            Watch = mod.Quests.FirstOrDefault(q => q.EditorID == QuestForm.WatchId);
            Recs = Survey.Records(all);
            foreach (var q in formed)
            {
                var s = q.VirtualMachineAdapter!.Scripts.Single(x => x.Name == QuestForm.StagesScript);
                var rows = Arrays(s.Properties, q.EditorID ?? "");
                var st = Ints(s, "Stages"); var fr = Ints(s, "StageFrom"); var to = Ints(s, "StageTo");
                var map = new Dictionary<int, (int, int)>();
                for (var i = 0; i < st.Count; i++) map[st[i]] = (fr[i], to[i]);
                Rows[q.FormKey] = (rows, map, Str(s, "QuestId"));
                Labels.AddRange(s.Properties.OfType<IScriptStringListPropertyGetter>().FirstOrDefault(p => p.Name == "Labels")?.Data ?? []);
            }
        }
    }

    static List<int> Ints(IScriptEntryGetter s, string n) => s.Properties.OfType<IScriptIntListPropertyGetter>().FirstOrDefault(p => p.Name == n)?.Data.ToList() ?? [];
    static string Str(IScriptEntryGetter s, string n) => s.Properties.OfType<IScriptStringPropertyGetter>().FirstOrDefault(p => p.Name == n)?.Data ?? "";
    static List<Rw> Arrays(IEnumerable<IScriptPropertyGetter> props, string where)
    {
        var ps = props.ToList();
        var op = ps.OfType<IScriptIntListPropertyGetter>().FirstOrDefault(p => p.Name == "Op")?.Data.ToList() ?? [];
        var what = ps.OfType<IScriptObjectListPropertyGetter>().FirstOrDefault(p => p.Name == "What")?.Objects.Select(o => o.Object.FormKey).ToList() ?? [];
        var num = ps.OfType<IScriptFloatListPropertyGetter>().FirstOrDefault(p => p.Name == "Num")?.Data.ToList() ?? [];
        if (op.Count != what.Count || op.Count != num.Count) throw new Bad(where, $"the row arrays differ in length ({op.Count}, {what.Count}, {num.Count})");
        return [.. op.Select((o, i) => new Rw(o, what[i], num[i]))];
    }

    static HashSet<FormKey>? heard;   // the ARG_Heard_<person> globals of the load order and the plugin read

    static JsonObject Read(Ctx c, IQuestGetter q)
    {
        var e = q.EditorID ?? q.FormKey.ToString();
        Bad No(string what) => new(e, what);
        var vm = q.VirtualMachineAdapter!;
        if (vm.Scripts.Count != 1) throw No($"scripts {string.Join(", ", vm.Scripts.Select(s => s.Name))}: only {QuestForm.StagesScript}");
        var script = vm.Scripts[0];
        foreach (var p in script.Properties) if (!StageProps.Contains(p.Name)) throw No($"{QuestForm.StagesScript} property {p.Name} is unknown");
        foreach (var f in vm.Fragments)
            if (f.ScriptName != QuestForm.StagesScript || f.FragmentName != $"Fragment_{f.Stage}") throw No($"stage {f.Stage}'s fragment {f.ScriptName}.{f.FragmentName}");
        var labels = script.Properties.OfType<IScriptStringListPropertyGetter>().FirstOrDefault(p => p.Name == "Labels")?.Data.ToList() ?? [];
        var names = labels.Where(l => l.StartsWith("name=")).Select(l => l[5..].Split('|', 3)).ToDictionary(p => (p[0], p[1]), p => p[2]);
        var (rows, stageRows, qid) = c.Rows[q.FormKey];
        var kind = Str(script, "Kind");
        if ((kind == "main") != (q.Type == Quest.TypeEnum.MainQuest)) throw No($"kind {kind} on a quest of type {q.Type}");
        // a ref shared by quests is built once, so its base's name may be labelled on the quest that built it
        var shared = c.Mod.Quests.SelectMany(o => o.VirtualMachineAdapter?.Scripts.SelectMany(s => s.Properties).OfType<IScriptStringListPropertyGetter>()
            .Where(p => p.Name == "Labels").SelectMany(p => p.Data) ?? []).Where(l => l.StartsWith("name=base|")).Select(l => l[5..].Split('|', 3))
            .GroupBy(p => (p[0], p[1])).ToDictionary(g => g.Key, g => g.First()[2]);
        string Name(string k, FormKey key) => names.TryGetValue((k, key.ToString()), out var n) || shared.TryGetValue((k, key.ToString()), out n) ? n : key.ToString();
        // an item base: a new item of ours copied from a template (template_item, its template's word), else the item's word
        JsonObject ItemBase(FormKey key)
        {
            var o = names.TryGetValue(("template", key.ToString()), out var tw)
                ? new JsonObject { ["kind"] = "template_item", ["id"] = tw } : new JsonObject { ["kind"] = "item", ["id"] = Name("item", key) };
            // a made model of ours on the copy (QuestForm.OwnItem `model`): read back as the form says it
            var m = c.Mod.MiscItems.FirstOrDefault(x => x.FormKey == key)?.Model?.File.DataRelativePath.Path?.Replace('/', '\\');
            // the path as the plugin holds it, with or without the data folder's "meshes\\", in either separator (Mutagen's
            // data-relative path)
            if (m != null && m.StartsWith("meshes\\", StringComparison.OrdinalIgnoreCase)) m = m["meshes\\".Length..];
            if (tw != null && m != null && m.StartsWith("argonia\\", StringComparison.OrdinalIgnoreCase) && !TemplateDraws(tw, m)) o["model"] = m.Replace('\\', '/');
            // an enchantment of ours on a weapon copy (QuestForm.OwnItem `enchantment`), where its template bears none or another
            if (tw != null && c.Mod.Weapons.FirstOrDefault(x => x.FormKey == key) is { } we && !we.ObjectEffect.IsNull
                && !(FormKey.TryFactory(tw, out var tk) && c.All.SelectMany(x => x.Weapons).Any(x => x.FormKey == tk && x.ObjectEffect.FormKey == we.ObjectEffect.FormKey)))
                o["enchantment"] = we.ObjectEffect.FormKey.ToString();
            return o;
        }
        // the template's own model already lies under argonia/ (a mod's model), so the form says nothing of it
        bool TemplateDraws(string word, string path) => FormKey.TryFactory(word, out var t) && c.All.SelectMany(x => x.MiscItems)
            .Any(x => x.FormKey == t && (x.Model?.File.DataRelativePath.Path ?? "").Replace('/', '\\').EndsWith(path, StringComparison.OrdinalIgnoreCase));
        string QuestName(FormKey key) => c.Rows.TryGetValue(key, out var r) ? r.qid : Name("quest", key);

        // ---- refs: one per alias, the alias's name is the ref id
        var aliases = q.Aliases.OrderBy(a => a.ID).ToList();
        var refOf = new Dictionary<FormKey, string>();
        var freedOf = new Dictionary<JsonObject, (int stage, FormKey to)>();
        var waitsOf = new Dictionary<JsonObject, (int from, int to, FormKey at)>();
        var picked = new HashSet<string>();   // refs picked from a plant: their take is the plant's activation (QuestForm.Triggers)
        var refs = new JsonArray();
        var aliasName = aliases.ToDictionary(a => a.ID, a => a.Name ?? throw No($"alias {a.ID} has no name"));
        var persons = aliases.Where(x => !x.ForcedReference.IsNull && Placed(c, x.ForcedReference.FormKey) is IPlacedNpcGetter).ToList();
        var personIds = persons.Select(x => x.ID).ToHashSet();
        var personOfBase = persons.GroupBy(x => ((IPlacedNpcGetter)Placed(c, x.ForcedReference.FormKey)!).Base.FormKey).Where(g => g.Count() == 1)
            .ToDictionary(g => g.Key, g => g.First().Name!);
        var refTakes = new List<(string an, int pre, int sets)>();
        var zones = new List<(string an, int pre, int sets)>();
        var autolocked = labels.Where(l => l.StartsWith("autolock=")).Select(l => l[9..]).ToHashSet();
        var playerAliases = aliases.Where(a => a.ForcedReference.FormKey == QuestForm.Player).ToList();
        // a town scene's two aliases filled from the Actor Dialogue event: read into its start below
        var eventAliases = aliases.Where(a => a.FindMatchingRefFromEvent != null).ToList();
        foreach (var a in aliases.Except(playerAliases).Except(eventAliases))
        {
            if (a.Type != QuestAlias.TypeEnum.Reference) throw No($"alias {a.Name} is not a reference alias");
            var flags = a.Flags ?? 0;
            // AllowDead is a person's (the builder sets it on every person's alias), never a thing's
            var isPerson = !a.ForcedReference.IsNull && Placed(c, a.ForcedReference.FormKey) is IPlacedNpcGetter;
            // QuestObject is a thing's the quest takes back (the builder's handed-in rule), never a person's
            if ((flags & ~(QuestAlias.Flag.AllowDisabled | (isPerson ? QuestAlias.Flag.AllowDead : QuestAlias.Flag.QuestObject))) != 0) throw No($"alias {a.Name} flags {flags}");
            if (isPerson && !flags.HasFlag(QuestAlias.Flag.AllowDead)) throw No($"alias {a.Name}: a person's alias without AllowDead");
            var j = new JsonObject { ["id"] = a.Name };
            if (a.CreateReferenceToObject is { } cr)
            {
                if (cr.Create != CreateReferenceToObject.CreateEnum.In || !a.ForcedReference.IsNull) throw No($"alias {a.Name}: a created reference not in a container");
                j["kind"] = "thing";
                j["placement"] = new JsonObject { ["base"] = ItemBase(cr.Object.FormKey),
                    [personIds.Contains((uint)cr.AliasID) ? "carried_by" : "container"] = aliasName.TryGetValue((uint)cr.AliasID, out var cn) ? cn : throw No($"alias {a.Name}'s container alias {cr.AliasID}") };
                j["enabled"] = true;
                if (ItemName(c, cr.Object.FormKey) is { } cnm) j["name"] = cnm;
                if (c.Recs.GetValueOrDefault(cr.Object.FormKey) is IBookGetter cbk && cbk.BookText?.String is { Length: > 0 } cbt) j["text"] = cbt;
                refs.Add(j);
                continue;
            }
            if (a.ForcedReference.IsNull) throw No($"alias {a.Name} is not a forced reference");
            var k = a.ForcedReference.FormKey;
            refOf[k] = a.Name!;
            var rec = Placed(c, k) ?? throw No($"alias {a.Name}'s reference {k} is in no plugin");
            if ((rec.MajorRecordFlagsRaw & 0x400) == 0) throw No($"alias {a.Name}'s reference {k} is not persistent");
            var npc = rec is IPlacedNpcGetter;
            var baseKey = rec switch { IPlacedNpcGetter n => n.Base.FormKey, IPlacedObjectGetter o => o.Base.FormKey, _ => FormKey.Null };
            var isNew = k.ModKey == c.Mod.ModKey && k.ID >= 0x800000 && k.ID <= 0x8FFFFF;
            var isDoor = c.All.Any(m => m.Doors.Any(d => d.FormKey == baseKey));
            j["kind"] = npc ? "person" : isDoor ? "door" : baseKey == QuestForm.XMarker || baseKey == QuestForm.XMarkerHeading || baseKey == QuestForm.MapMarker || baseKey == QuestForm.ZoneBase ? "marker" : "thing";
            if (!isNew) j["placement"] = new JsonObject { ["existing"] = k.ToString() };
            else
            {
                var w = c.Where.TryGetValue(k, out var ww) ? ww : throw No($"{k} stands nowhere");
                var anchor = new JsonObject { ["place"] = CellOf(c, k, rec).ToString(), ["rule"] = OnNavmesh(c, k, rec) ? "navmesh" : "surface" };
                JsonObject bas;
                if (npc)
                {
                    var b = c.Mod.Npcs.FirstOrDefault(n => n.FormKey == baseKey) ?? throw No($"{a.Name}'s base {baseKey} is not ours");
                    if (b.Template.IsNull) throw No($"{a.Name}'s base has no template");
                    // a person stays where it is placed: no package from its template (a vanilla home elsewhere carries
                    // it there), only its own sandbox at its editor location
                    if (b.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.AIPackages)
                        || b.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.DefPackList))
                        throw No($"{a.Name} takes its template's packages: it would walk to the template's home");
                    var pks = b.Packages.Select(p => (c.Recs.GetValueOrDefault(p.FormKey) as IPackageGetter)?.EditorID).ToList();
                    // a held person freed: her walk out and away first, on a stage of this quest (QuestForm.Freed)
                    if (pks.Count == 2 && pks[1] == QuestForm.HeldStayId && c.Mod.Packages.FirstOrDefault(x => x.FormKey == b.Packages[0].FormKey) is { } fp)
                    {
                        if (fp.OwnerQuest.FormKey != q.FormKey || fp.Conditions.Count != 1 || fp.Conditions[0].Data is not IGetStageConditionDataGetter gs
                            || gs.Quest.Link.FormKey != q.FormKey || fp.Conditions[0].CompareOperator != CompareOperator.GreaterThanOrEqualTo
                            || ((IPackageDataLocationGetter)fp.Data[0]).Location.Target is not ILocationTargetGetter ft)
                            throw No($"{a.Name}'s package {fp.EditorID} is not a freed walk on one stage of this quest");
                        freedOf[j] = ((int)((IConditionFloatGetter)fp.Conditions[0]).ComparisonValue, ft.Link.FormKey);
                        pks.RemoveAt(0);
                    }
                    if (pks.Count != 1 || pks[0] is not (QuestForm.StayPackage or QuestForm.HeldStayId))
                        throw No($"{a.Name} has packages {string.Join(", ", pks)}, not {QuestForm.StayPackage} or {QuestForm.HeldStayId}: it would leave the place it stands in");
                    // a free person of ours answers a crime it sees, as Bethesda's townsfolk (QuestForm.WitnessAI)
                    if (pks[0] == QuestForm.StayPackage && (b.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.AIData)
                        || b.AIData.Responsibility != Responsibility.NoCrime))
                        throw No($"{a.Name} keeps Morality {b.AIData.Responsibility}: a theft it sees goes unanswered (MN05, #128)");
                    if (pks[0] == QuestForm.HeldStayId)
                    {
                        // a held person ignores a fight nearby (Bethesda's caged prisoner's flag), else she walks out to watch it
                        var why = c.Recs.GetValueOrDefault(b.Packages[^1].FormKey) is IPackageGetter hp
                            ? HeldStayFault(hp, c.Recs.GetValueOrDefault(QuestForm.CagedStand) as IPackageGetter) : "is missing";
                        if (why is not null) throw No($"{a.Name}'s held stay package {why}");
                        // and never joins a fight: Bethesda's captives' AI data (QuestForm.HeldAI)
                        if (b.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.AIData)
                            || b.AIData.Aggression != Aggression.Unaggressive || b.AIData.Assistance != Assistance.HelpsNobody)
                            throw No($"{a.Name} is held but would join a fight (aggression {b.AIData.Aggression}, assistance {b.AIData.Assistance}): her captors' fight would keep her in combat, unable to talk");
                        // and speaks first from where she stands: each force-greet of her alias greets from its trigger's
                        // reach (the template's Forcegreet Distance, input 75, at least input 62's radius), never walking
                        // up to the player and out of a cage
                        foreach (var fg in a.PackageData.Select(x => c.Recs.GetValueOrDefault(x.FormKey) as IPackageGetter).OfType<IPackageGetter>())
                            if (fg.Data.TryGetValue(75, out var gd) && gd is IPackageDataLocationGetter gl && fg.Data.TryGetValue(62, out var trd) && trd is IPackageDataLocationGetter tl
                                && gl.Location.Radius < tl.Location.Radius)
                                throw No($"{a.Name} is held but her force-greet {fg.EditorID} walks her to within {gl.Location.Radius} of the player, out of her cage (Forcegreet Distance below its trigger's {tl.Location.Radius})");
                        // and her force-greet is her package only while the player is within its reach (else it stays
                        // pending, and the game refuses every save and opens her talk from afar)
                        foreach (var fg in a.PackageData.Select(x => c.Recs.GetValueOrDefault(x.FormKey) as IPackageGetter).OfType<IPackageGetter>().Where(x => x.Data.ContainsKey(75)))
                            if (!fg.Conditions.Any(cd => cd.Data is IGetDistanceConditionDataGetter gd2 && gd2.Target.Link.FormKey == QuestForm.Player
                                && cd.CompareOperator == CompareOperator.LessThanOrEqualTo && ((IConditionFloatGetter)cd).ComparisonValue <= QuestForm.HeldReach))
                                throw No($"{a.Name} is held but her force-greet {fg.EditorID} is not held to the player within {QuestForm.HeldReach}: it stays pending, and no save can be made");
                        j["held"] = true;
                    }
                    bas = new JsonObject { ["kind"] = "template_person", ["id"] = b.Template.FormKey.ToString() };
                    // its own kit: an outfit of its own in place of the template's inventory, and the weapons it carries
                    if (!b.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.Inventory))
                    {
                        // the template's kit copied whole (weapons alone) reads back as the weapons past it
                        var kit = c.Recs.GetValueOrDefault(b.Template.FormKey) is INpcGetter tn0
                            ? QuestForm.TemplateKit(x => c.Recs.GetValueOrDefault(x) as INpcGetter, tn0) : null;
                        var own = (b.Items ?? []).Select(x => x.Item.Item.FormKey).ToList();
                        if (kit is { } k0 && (b.DefaultOutfit.IsNull ? k0.outfit == null : k0.outfit == b.DefaultOutfit.FormKey)
                            && k0.items.Count <= own.Count && k0.items.Select(x => x.item).SequenceEqual(own.Take(k0.items.Count)))
                            j["weapons"] = new JsonArray([.. own.Skip(k0.items.Count).Select(x => (JsonNode)x.ToString())]);
                        else
                        {
                            j["outfit"] = b.DefaultOutfit.IsNull ? "none" : b.DefaultOutfit.FormKey.ToString();
                            j["weapons"] = new JsonArray([.. own.Select(x => (JsonNode)x.ToString())]);
                        }
                    }
                    // whom it fights as, held to that person's class, combat style, spells and perks
                    if (names.TryGetValue(("fights", b.FormKey.ToString()), out var fw))
                    {
                        var f = FormKey.TryFactory(fw, out var fwk) ? QuestForm.SpellSource(x => c.Recs.GetValueOrDefault(x) as INpcGetter, fwk) : null;
                        if (f == null || b.Class.FormKey != f.Class.FormKey || b.CombatStyle.FormKey != f.CombatStyle.FormKey
                            || b.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.SpellList)
                            || !(b.ActorEffect ?? []).Select(x => x.FormKey).SequenceEqual((f.ActorEffect ?? []).Select(x => x.FormKey))
                            || (b.Perks?.Count ?? 0) != (f.Perks?.Count ?? 0))
                            throw No($"{a.Name} does not fight as {fw}: its class, combat style, spells or perks are not that person's");
                        j["fights_as"] = fw;
                    }
                    var hostile = !b.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.AIData) && b.AIData.Aggression >= Aggression.Aggressive;
                    if (hostile) j["hostile"] = true;
                    // the place's law a person keeps (its crime faction), and the place's people a fighter stands with:
                    // the base's factions past the template's own (the template's written on the base, less any
                    // foreign crime faction) and past its crime faction
                    if (!b.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.Factions))
                    {
                        var tf = c.Recs.GetValueOrDefault(b.Template.FormKey) is INpcGetter tn
                            ? QuestForm.TemplateFactions(k2 => c.Recs.GetValueOrDefault(k2) as INpcGetter, tn).Select(x => x.faction).ToHashSet() : [];
                        if (!b.CrimeFaction.IsNull) j["crime_faction"] = Name("faction", b.CrimeFaction.FormKey);
                        // a band's law of ours is Skyrim's caravans' (QuestForm.BandLaw): a seen theft sets the band on the thief
                        if (c.Recs.GetValueOrDefault(b.CrimeFaction.FormKey) is IFactionGetter cf && cf.FormKey.ModKey == b.FormKey.ModKey
                            && (!cf.Flags.HasFlag(Faction.FactionFlag.TrackCrime) || cf.CrimeValues is not { AttackOnSight: true, Arrest: false }))
                            throw No($"{a.Name}'s band law {cf.EditorID} is not {QuestForm.BandLawModel}'s (flags {cf.Flags}): a theft it sees would not set the band on the thief");
                        var al = b.Factions.Select(x => x.Faction.FormKey).Where(f => !tf.Contains(f) && f != b.CrimeFaction.FormKey).ToList();
                        var allyWords = al.Select(f => Name("faction", f)).ToList();
                        if (al.Count > 0 && !labels.Contains($"allies={a.Name}|{string.Join(",", allyWords)}")) throw No($"{a.Name}: factions of its own that are no group it stands with");
                        if (al.Count > 0) j["allies"] = new JsonArray([.. allyWords.Select(f => (JsonNode)f)]);
                    }
                }
                else if ((names.TryGetValue(("picked", baseKey.ToString()), out var plant) || shared.TryGetValue(("picked", baseKey.ToString()), out plant))
                         && c.Recs.GetValueOrDefault(baseKey) is { } pr)
                {
                    // a thing picked from a plant: our copy of the plant, its harvest the thing (QuestForm.Picked)
                    var gives = pr switch { ITreeGetter t => t.Ingredient.FormKey, IFloraGetter f => f.Ingredient.FormKey, _ => FormKey.Null };
                    if (gives.IsNull) throw No($"{a.Name}: its plant {baseKey} gives no thing");
                    bas = ItemBase(gives);
                    j["picked"] = plant; picked.Add(a.Name);
                }
                else
                {
                    var item = c.All.Any(m => m.EnumerateMajorRecords<IItemGetter>().Any(x => x.FormKey == baseKey));
                    bas = item ? ItemBase(baseKey) : new JsonObject { ["kind"] = "existing_base", ["id"] = Name("base", baseKey) };
                    if (c.Mod.Activators.FirstOrDefault(x => x.FormKey == baseKey) is { ActivationSound.IsNull: false } na) bas["sound"] = na.ActivationSound.FormKey.ToString();
                }
                j["placement"] = new JsonObject { ["base"] = bas, ["anchor"] = anchor };
            }
            j["enabled"] = (rec.MajorRecordFlagsRaw & 0x800) == 0;
            // a loose thing of ours stays where it is seated (Don't Havok Settle) unless its form says it falls
            if (isNew && !npc && c.Recs.GetValueOrDefault(baseKey) is IItemGetter && (rec.MajorRecordFlagsRaw & QuestForm.DontHavokSettle) == 0)
                j["falls"] = true;
            if (rec is IPlacedObjectGetter pc && pc.ItemCount is int cnt) j["count"] = cnt;
            // a second take of a placed thing rides on the reference (QuestForm.Triggers)
            foreach (var s in (rec as IPlacedObjectGetter)?.VirtualMachineAdapter?.Scripts ?? [])
            {
                if (s.Name == QuestForm.ZoneScript)
                {
                    // an arrival: vanilla's set-stage trigger script on the form's box (QuestForm.Triggers)
                    var zi = s.Properties.OfType<IScriptIntPropertyGetter>().ToDictionary(p => p.Name, p => p.Data);
                    var zq = s.Properties.OfType<IScriptObjectPropertyGetter>().FirstOrDefault(p => p.Name == "myQuest")?.Object.FormKey;
                    if (zq != q.FormKey || s.Properties.Count != 3 || !zi.ContainsKey("stage") || !zi.ContainsKey("prereqStageOPT")) throw No($"{a.Name}: a set-stage box that is not this quest's arrival");
                    if (baseKey != QuestForm.ZoneBase || (rec as IPlacedObjectGetter)?.Primitive is not { Type: PlacedPrimitive.TypeEnum.Box }) throw No($"{a.Name}: an arrival that is no trigger box");
                    zones.Add((a.Name!, zi["prereqStageOPT"], zi["stage"]));
                    continue;
                }
                if (s.Name != QuestForm.TakeRefScript) continue;
                var si = s.Properties.OfType<IScriptIntPropertyGetter>().ToDictionary(p => p.Name, p => p.Data);
                refTakes.Add((a.Name!, si["preReqStage"], si["StageToSet"]));
            }
            if (npc && labels.Contains($"level={a.Name}") && c.Mod.Npcs.FirstOrDefault(n => n.FormKey == baseKey)?.Configuration.Level is INpcLevelGetter lvl) j["level"] = (int)lvl.Level;
            // what the player sees: a person's or thing's name, a marker's place, a door's name and where it leads, a book's text
            var shown = npc ? PersonName(c, baseKey) : j["kind"]!.GetValue<string>() == "marker" ? Full(c, CellOf(c, k, rec)) : ItemName(c, baseKey);
            if (shown != null && !DefaultContainerName(c, baseKey, shown)) j["name"] = shown;
            if (rec is IPlacedObjectGetter po && po.TeleportDestination is { } td && !td.Door.IsNull && c.Where.TryGetValue(td.Door.FormKey, out var dw))
            {
                var dest = dw.interior ? Full(c, dw.cell) : Full(c, CellOf(c, td.Door.FormKey, Placed(c, td.Door.FormKey)!)) ?? Full(c, dw.world);
                if (dest != null) j["destination"] = dest;
            }
            if (c.Recs.GetValueOrDefault(baseKey) is IBookGetter bk && bk.BookText?.String is { Length: > 0 } bt) j["text"] = bt;
            // a lock, an owner and a new container's contents: what our record says that the load order's winner does not
            if (rec is IPlacedObjectGetter plo)
            {
                var orig = c.OrigOf(k) as IPlacedObjectGetter;
                if (plo.Lock is { } lk && !(orig?.Lock is { } ol && ol.Level == lk.Level && ol.Key.FormKey == lk.Key.FormKey)
                    && !(autolocked.Contains(a.Name!) && RequiresKey(lk.Level) && lk.Key.IsNull))
                {
                    var lj = new JsonObject { ["level"] = LevelWord(lk.Level, w => No($"{a.Name}: {w}")) };
                    if (!lk.Key.IsNull) lj["key"] = ItemWord(Name, lk.Key.FormKey);
                    j["lock"] = lj;
                }
                if (!plo.Owner.IsNull && plo.Owner.FormKey != (orig?.Owner.FormKey ?? default))
                {
                    var ok = plo.Owner.FormKey;
                    j["owner"] = personOfBase.TryGetValue(ok, out var pn) ? pn : c.Recs.GetValueOrDefault(ok) is IFactionGetter ? Name("faction", ok)
                        : throw No($"{a.Name}'s owner {ok} is neither a faction nor one person of the form");
                }
                if (isNew && c.Mod.Containers.FirstOrDefault(x => x.FormKey == baseKey) is { } cont && cont.Items?.Count > 0)
                    j["contents"] = new JsonArray([.. cont.Items?.Select(e => (JsonNode)new JsonObject { ["item"] = ItemWord(Name, e.Item.Item.FormKey), ["count"] = e.Item.Count }) ?? []]);
            }
            var pos = rec switch { IPlacedNpcGetter n => n.Placement!.Position, IPlacedObjectGetter o => o.Placement!.Position, _ => default };
            var cell = CellOf(c, k, rec);
            j["at"] = new JsonObject { ["cell"] = cell.ToString(), ["interior"] = c.Where[k].interior, ["x"] = pos.X, ["y"] = pos.Y, ["z"] = pos.Z };
            // a reference's packages: the speaks-first force-greet (read with the lines), then a wait at her post on a
            // window of this quest's stages (QuestForm.Waits)
            var greets = a.PackageData.Count;
            if (greets > 0 && c.Mod.Packages.FirstOrDefault(x => x.FormKey == a.PackageData[^1].FormKey) is { } wp && wp.EditorID?.Contains("_Waits_") == true)
            {
                if (wp.OwnerQuest.FormKey != q.FormKey || wp.Conditions.Count != 2
                    || wp.Conditions.Any(x => x.Data is not IGetStageConditionDataGetter g || g.Quest.Link.FormKey != q.FormKey)
                    || wp.Conditions[0].CompareOperator != CompareOperator.GreaterThanOrEqualTo || wp.Conditions[1].CompareOperator != CompareOperator.LessThanOrEqualTo
                    || wp.Data.Values.OfType<IPackageDataLocationGetter>().FirstOrDefault()?.Location.Target is not ILocationTargetGetter wt)
                    throw No($"alias {a.Name}'s package {wp.EditorID} is not a wait at a post on a window of this quest's stages");
                waitsOf[j] = ((int)((IConditionFloatGetter)wp.Conditions[0]).ComparisonValue, (int)((IConditionFloatGetter)wp.Conditions[1]).ComparisonValue, wt.Link.FormKey);
                greets--;
            }
            foreach (var p in a.PackageData.Take(greets))
            {
                var pk = c.Mod.Packages.FirstOrDefault(x => x.FormKey == p.FormKey) ?? throw No($"alias {a.Name}'s package {p.FormKey} is not ours");
                if (pk.PackageTemplate.FormKey != QuestForm.ForceGreetTemplate || greets > 1) throw No($"alias {a.Name}'s package {pk.EditorID} is not the one force-greet");
                if (pk.Conditions.Any(x => x.Data is IGetDetectedConditionDataGetter or IGetLineOfSightConditionDataGetter))
                    throw No($"alias {a.Name}'s package {pk.EditorID} waits on sight, which a cage's bars block: a speaks-first opening opens on nearness alone");
            }
            refs.Add(j);
        }
        string RefName(FormKey k, string what) => refOf.TryGetValue(k, out var n) ? n : throw No($"{what} names {k}, which no alias holds");
        // where a waiting person waits: a ref of the form by its id, else a place's own ref by its form key
        foreach (var (wj, (wf, wt2, wa)) in waitsOf)
            wj["waits"] = new JsonObject { ["from"] = wf, ["to"] = wt2, ["at"] = refOf.TryGetValue(wa, out var wn) ? wn : wa.ToString() };
        foreach (var (fj, (fs, ft)) in freedOf)
        {
            var to = RefName(ft, $"{fj["id"]}'s freed walk");
            // a travel package to a ref the game holds disabled finds nowhere to go: the freed person keeps no package
            // and stands in her open cage (Bethesda's freed captives walk to an enabled marker, dunFellglow 0CA34B)
            if (refs.Cast<JsonObject>().FirstOrDefault(x => (string?)x["id"] == to) is { } tj && tj["enabled"]?.GetValue<bool>() == false)
                throw No($"{fj["id"]}'s freed walk goes to {to}, which is disabled: she would find nowhere to go");
            fj["freed"] = new JsonObject { ["stage"] = fs, ["to"] = to };
        }
        // a place that changes: a ref of ours hanging on a marker of the form (its enable parent)
        foreach (var j in refs.Cast<JsonObject>())
        {
            var k = aliases.First(a => a.Name == (string)j["id"]!).ForcedReference.FormKey;
            if (k.ModKey != c.Mod.ModKey) continue;
            var ep = Placed(c, k) switch { IPlacedNpcGetter n => n.EnableParent, IPlacedObjectGetter o => o.EnableParent, _ => null };
            if (ep == null || ep.Reference.IsNull) continue;
            j["parent"] = RefName(ep.Reference.FormKey, $"{j["id"]}'s enable parent");
            if (ep.Flags.HasFlag(EnableParent.Flag.SetEnableStateToOppositeOfParent)) j["parent_opposite"] = true;
        }

        // ---- stages and their rows
        var start = 0; var byGame = q.Flags.HasFlag(Quest.Flag.StartGameEnabled);
        var byEvent = q.Event is { } qe && qe.Type == "ADIA";
        var endings = q.Stages.Where(s => s.LogEntries.Any(l => l.Flags is { } f && f != 0)).Select(s => (int)s.Index).ToHashSet();
        var objs = q.Objectives.OrderBy(o => o.Index).ToList();
        var shownAt = objs.ToDictionary(o => (int)o.Index, _ => new List<int>());
        var doneAt = objs.ToDictionary(o => (int)o.Index, _ => new List<int>());
        var mustLive = new JsonArray();
        var stages = new JsonArray();
        var timerStarts = new List<(uint alias, int stage)>();
        foreach (var s in q.Stages.OrderBy(s => s.Index))
        {
            int n = s.Index;
            if (s.LogEntries.Count != 1) throw No($"stage {n} has {s.LogEntries.Count} log entries");
            var le = s.LogEntries[0];
            if ((byGame || byEvent) && s.Flags.HasFlag(QuestStage.Flag.StartUpStage)) start = n;
            var ending = le.Flags is { } lf && lf.HasFlag(QuestLogEntry.Flag.CompleteQuest) ? "completed" : le.Flags is { } lf2 && lf2.HasFlag(QuestLogEntry.Flag.FailQuest) ? "failed" : "none";
            var mine = stageRows.TryGetValue(n, out var range) ? rows.GetRange(range.from, range.to - range.from) : [];
            if (ending != "none")
            {
                // the closing rows: Stop last; before it the side-quest count, before that every objective closed
                if (mine.Count == 0 || mine[^1].Op != QuestForm.Op.StopQuest) throw No($"ending {n} does not stop the quest last");
                mine = mine[..^1];
                if (ending == "completed" && kind != "main") { if (mine.Count == 0 || mine[^1].Op != QuestForm.Op.IncSideQuests) throw No($"ending {n} does not count the side quest"); mine = mine[..^1]; }
                var close = ending == "completed" ? QuestForm.Op.CompleteAll : QuestForm.Op.FailAll;
                if (objs.Count > 0)
                {
                    if (mine.Count == 0 || mine[^1].Op != close || (int)mine[^1].Num != objs.Max(o => (int)o.Index)) throw No($"ending {n} does not close every objective");
                    mine = mine[..^1];
                }
            }
            var results = new JsonArray();
            for (var i = 0; i < mine.Count; i++)
            {
                var r = mine[i];
                switch (r.Op)
                {
                    case QuestForm.Op.FailIfDead: mustLive.Add(new JsonObject { ["ref"] = RefName(r.What, $"stage {n}'s start check"), ["fail_stage"] = (int)r.Num }); break;
                    case QuestForm.Op.ShowObjective: Obj(shownAt, (int)r.Num, n); break;
                    case QuestForm.Op.CompleteObjective: Obj(doneAt, (int)r.Num, n); break;
                    case QuestForm.Op.SetActive: break;
                    case QuestForm.Op.Into when i + 1 < mine.Count && mine[i + 1].Op == QuestForm.Op.MoveTo:   // move_to: the mark, then the person
                        results.Add(new JsonObject { ["do"] = "move_to", ["ref"] = RefName(mine[i + 1].What, $"stage {n}'s moved person"),
                            ["to"] = RefName(r.What, $"stage {n}'s mark"), ["side"] = (int)mine[i + 1].Num });
                        i++; break;
                    case QuestForm.Op.Into:                                                 // put_item / take_from: the container, then the item
                        if (i + 1 >= mine.Count || mine[i + 1].Op is not (QuestForm.Op.PutItem or QuestForm.Op.TakeFromIt)) throw No($"stage {n}: a container named for no item");
                        var put = mine[i + 1].Op == QuestForm.Op.PutItem;
                        results.Add(new JsonObject { ["do"] = put ? "put_item" : "take_from", ["item"] = ItemWord(Name, mine[i + 1].What),
                            ["count"] = (int)mine[i + 1].Num, [put ? "into" : "from"] = RefName(r.What, $"stage {n}'s container") });
                        i++; break;
                    case QuestForm.Op.EvaluatePackage: break;                               // a freed or waiting person's: read with that placement
                    case QuestForm.Op.StartOnStage: break;                                  // another quest's start: read there
                    case QuestForm.Op.IfStageDone: i++; break;                              // another quest's trigger: read there
                    case QuestForm.Op.IfHolds:                                              // set_stage if_held
                        if (i + 1 >= mine.Count || mine[i + 1].Op != QuestForm.Op.SetStage) throw No($"stage {n}: a held check guards no set_stage");
                        results.Add(new JsonObject { ["do"] = "set_stage", ["stage"] = (int)mine[i + 1].Num, ["if_held"] = ItemWord(Name, r.What) });
                        i++; break;
                    case QuestForm.Op.PlayShader:                                           // learn_power: the look, the sound, the power
                        if (r.What != QuestForm.WordShader || i + 2 >= mine.Count || mine[i + 1].Op != QuestForm.Op.PlaySound || mine[i + 1].What != QuestForm.WordSound || mine[i + 2].Op != QuestForm.Op.TeachSpell)
                            throw No($"stage {n}: a word-giving look that is not a power's learning moment");
                        results.Add(new JsonObject { ["do"] = "learn_power", ["spell"] = Result(c, mine[i + 2], No, Name, QuestName, RefName, $"stage {n}")["spell"]!.DeepClone() });
                        i += 2; break;
                    case QuestForm.Op.StopOther: break;                                     // a fight quest stopped: read with its yield
                    case QuestForm.Op.StartTimer:                                           // a timer's clock: read with its trigger
                        if (r.What != q.FormKey || !playerAliases.Any(a => a.ID == (uint)r.Num)) throw No($"stage {n}: a timer started on alias {r.Num}, no timer of this quest");
                        timerStarts.Add(((uint)r.Num, n)); break;
                    case QuestForm.Op.IfMadePotion:                                         // take_made_potion: the guard and its stage
                        results.Add(MadePotion(c, mine, i, No, $"stage {n}")); i++; break;
                    case QuestForm.Op.TeachSpell when Ally(c, r.What) != null:              // give_ally: the call, then the sending away
                        results.Add(GiveAlly(c, mine, i, No, RefName, $"stage {n}")); i++; break;
                    case QuestForm.Op.ShowChoice:                                           // a choice: the box, then per button its guard and stage
                        var box = c.Mod.Messages.FirstOrDefault(m => m.FormKey == r.What) ?? throw No($"stage {n}: choice {r.What} is not ours");
                        var nb = (int)r.Num;
                        if (box.MenuButtons.Count != nb || i + 2 * nb >= mine.Count) throw No($"stage {n}: a choice of {box.MenuButtons.Count} buttons whose rows say {nb}");
                        var bs = new JsonArray();
                        for (var k = 0; k < nb; k++)
                        {
                            var g = mine[i + 1 + 2 * k]; var st = mine[i + 2 + 2 * k];
                            if (g.Op != QuestForm.Op.IfChoice || (int)g.Num != k || st.Op != QuestForm.Op.SetStage) throw No($"stage {n}: choice button {k} has no guard and stage");
                            bs.Add(new JsonObject { ["label"] = box.MenuButtons[k].Text?.String, ["stage"] = (int)st.Num,
                                ["conditions"] = new JsonArray([.. box.MenuButtons[k].Conditions.Select(cd => (JsonNode)Condition(c, cd, No, Name, QuestName, RefName, $"stage {n} choice"))]) });
                        }
                        results.Add(new JsonObject { ["do"] = "choice", ["text"] = box.Description?.String, ["buttons"] = bs });
                        i += 2 * nb; break;
                    case QuestForm.Op.FailObjective or QuestForm.Op.StopQuest or QuestForm.Op.IncSideQuests or QuestForm.Op.SetStageIfRunning or QuestForm.Op.IfQuestOpen:
                        throw No($"stage {n}: op {r.Op} out of its place");
                    default: results.Add(Result(c, r, No, Name, QuestName, RefName, $"stage {n}")); break;
                }
            }
            stages.Add(new JsonObject { ["number"] = n, ["shown"] = le.Entry?.String != null, ["journal"] = le.Entry?.String, ["ending"] = ending, ["results"] = results });
        }
        void Obj(Dictionary<int, List<int>> d, int o, int stage) { if (!d.TryGetValue(o, out var l)) throw No($"a row names objective {o}, which the quest has not"); l.Add(stage); }
        JsonObject startJ;
        // the game's opening: the plugin's MQ101 override names this quest as its Opening, and the ref a new game wakes at
        var mqs = c.Mod.Quests.FirstOrDefault(x => x.FormKey == QuestForm.MQ101)?.VirtualMachineAdapter?.Scripts.FirstOrDefault(x => x.Name == "ARG_QF_MQ101");
        var opens = mqs?.Properties.OfType<IScriptObjectPropertyGetter>().FirstOrDefault(p => p.Name == "Opening")?.Object.FormKey == q.FormKey;
        if (opens)
        {
            byGame = true;
            if (start == 0) start = q.Stages.Where(s => s.Flags.HasFlag(QuestStage.Flag.StartUpStage)).Select(s => (int)s.Index).FirstOrDefault();
        }
        if (byGame) startJ = new JsonObject { ["by"] = "game", ["stage"] = start };

        else if (byEvent)
        {
            startJ = ActorDialogueStart(c, q, eventAliases, start, RefName, QuestName, No);
            if (q.Flags.HasFlag(Quest.Flag.RunOnce)) startJ["once"] = true;
        }
        else
        {
            var by = c.Rows.SelectMany(kv => kv.Value.stages.SelectMany(st => kv.Value.rows.GetRange(st.Value.from, st.Value.to - st.Value.from)
                .Where(r => r.Op == QuestForm.Op.StartOnStage && r.What == q.FormKey).Select(r => (kv.Value.qid, st.Key, (int)r.Num)))).ToList();
            // started by another quest's start_quest result: every such row starts it at one stage
            var res = c.Rows.SelectMany(kv => kv.Value.rows.Where(r => r.Op == QuestForm.Op.StartQuest && r.What == q.FormKey).Select(r => (int)r.Num)).Distinct().ToList();
            if (by.Count == 0 && res.Count == 1) startJ = new JsonObject { ["by"] = "start_quest", ["stage"] = res[0] };
            else if (by.Count != 1) throw No($"started by {by.Count} other quests' stages, and not from a new game");
            else startJ = new JsonObject { ["by"] = "quest_stage", ["quest"] = by[0].qid, ["quest_stage"] = by[0].Key, ["stage"] = by[0].Item3 };
        }
        if (opens) startJ["opening"] = mqs!.Properties.OfType<IScriptObjectPropertyGetter>().First(p => p.Name == "StartMarker").Object.FormKey.ToString();
        start = startJ["stage"]!.GetValue<int>();   // the start stage, however the quest starts
        var questJ = new JsonObject { ["id"] = qid, ["editor_id"] = q.EditorID, ["name"] = q.Name?.String, ["kind"] = kind, ["start"] = startJ };
        if (labels.FirstOrDefault(l => l.StartsWith("waits_for_place=")) is { } waitLabel) questJ["waits_for_place"] = waitLabel[16..];
        var objectives = new JsonArray();
        foreach (var o in objs)
            objectives.Add(new JsonObject
            {
                ["number"] = (int)o.Index, ["text"] = o.DisplayText?.String,
                ["shown_at"] = new JsonArray([.. shownAt[o.Index].Select(x => (JsonNode)x)]), ["completed_at"] = new JsonArray([.. doneAt[o.Index].Select(x => (JsonNode)x)]),
                ["targets"] = new JsonArray([.. o.Targets.Select(t => (JsonNode)(aliasName.TryGetValue((uint)t.AliasID, out var an) ? an : throw No($"objective {o.Index} targets alias {t.AliasID}")))]),
            });

        // ---- triggers: vanilla's alias scripts, and rows in other form quests; the labels give their ids
        var trigLabels = labels.Where(l => l.StartsWith("trigger=")).Select(l => l[8..].Split('|')).ToList();
        string TrigId(string kindT, string subject, int pre, int sets, out bool choice, int? stage = null)
        {
            // a quest_stage trigger's label carries the other quest's stage (p[3]): two endings that set the same stage are two triggers
            var hit = trigLabels.FirstOrDefault(p => p[1] == kindT && p[2] == subject && p[^3] == pre.ToString() && p[^2] == sets.ToString()
                                                     && (stage is null || p[3] == stage.ToString()))
                ?? throw No($"a {kindT} trigger on {subject} ({pre} to {sets}) has no label");
            choice = hit[^1] == "choice";
            return hit[0];
        }
        var triggers = new JsonArray();
        var minorDeaths = new Dictionary<string, (int fail, int? from, int? to)>();
        var seqSeen = new HashSet<string>();
        foreach (var fa in vm.Aliases.Where(fa => !playerAliases.Any(p => p.ID == (uint)fa.Property.Alias)))   // the player's: read below
        {
            var an = aliasName.TryGetValue((uint)fa.Property.Alias, out var x) ? x : throw No($"alias scripts on alias {fa.Property.Alias}");
            foreach (var s in fa.Scripts)
            {
                var ints = s.Properties.OfType<IScriptIntPropertyGetter>().ToDictionary(p => p.Name, p => p.Data);
                var objsP = s.Properties.OfType<IScriptObjectPropertyGetter>().ToDictionary(p => p.Name, p => p.Object.FormKey);
                void Only(params string[] ok) { foreach (var p in s.Properties) if (!ok.Contains(p.Name)) throw No($"{s.Name} on {an}: property {p.Name} is unknown"); }
                void Mine(string p) { if (objsP.GetValueOrDefault(p) != q.FormKey) throw No($"{s.Name} on {an}: {p} is not this quest"); }
                string kindT; int pre, sets;
                switch (s.Name)
                {
                    case QuestForm.TakeScript: Only("myQST", "preReqStage", "StageToSet"); Mine("myQST"); (kindT, pre, sets) = ("take", ints["preReqStage"], ints["StageToSet"]); break;
                    case QuestForm.UseScript: Only("stage", "prereqStageOPT", "TriggerType"); if (ints["TriggerType"] != 0) throw No($"{an}: TriggerType {ints["TriggerType"]}"); (kindT, pre, sets) = (picked.Contains(an) ? "take" : "use", ints["prereqStageOPT"], ints["stage"]); break;
                    case QuestForm.ReadScript: Only("preReqStage", "StageToSet"); (kindT, pre, sets) = ("use", ints["preReqStage"], ints["StageToSet"]); break;
                    case QuestForm.DeathScript:
                        Only("myQST", "preReqStage", "StageToSet"); Mine("myQST");
                        if (ints["preReqStage"] == -1) { minorDeaths[an] = (ints["StageToSet"], null, null); continue; }
                        (kindT, pre, sets) = ("death", ints["preReqStage"], ints["StageToSet"]); break;
                    case QuestForm.AliasScript or QuestForm.CastScript or QuestForm.EntryScript:
                        Only("Op", "What", "Num", "On", "School", "Effect");
                        if ((s.Name == QuestForm.CastScript) != (ints.GetValueOrDefault("On", 0) == QuestForm.AliasOnCast))
                            throw No($"{an}: {s.Name} with On {ints.GetValueOrDefault("On", 0)}: a cast is heard by {QuestForm.CastScript} alone");
                        if ((s.Name == QuestForm.EntryScript) != (ints.GetValueOrDefault("On", 0) == QuestForm.AliasOnEnter))
                            throw No($"{an}: {s.Name} with On {ints.GetValueOrDefault("On", 0)}: an entry is heard by {QuestForm.EntryScript} alone");
                        if (s.Name == QuestForm.EntryScript)
                        {
                            // an entry (QuestForm.Triggers): its prerequisite twice (done, and at most), its hours' mask, the stage
                            var er = Arrays(s.Properties, e);
                            if (er.Count != 4 || er[0].Op != QuestForm.Op.IfStageDone || er[1].Op != QuestForm.Op.IfStageAtMost || er[2].Op != QuestForm.Op.IfHourIn
                                || er[3].Op != QuestForm.Op.SetStageIfRunning || er[0].What != q.FormKey || er[1].What != q.FormKey || er[3].What != q.FormKey || er[0].Num != er[1].Num)
                                throw No($"{an}: an entry whose rows are not its prerequisite, its hours and its stage");
                            var mask = (int)er[2].Num;
                            var hrs = new JsonArray();
                            for (var h0 = 0; h0 < 24; h0++)
                                if ((mask >> h0 & 1) == 1 && (h0 == 0 || (mask >> (h0 - 1) & 1) == 0))
                                {
                                    var h1 = h0;
                                    while (h1 < 24 && (mask >> h1 & 1) == 1) h1++;
                                    hrs.Add(h0); hrs.Add(h1);
                                }
                            var el = trigLabels.FirstOrDefault(p => p[1] == "enter" && p[2] == an) ?? throw No($"an entry trigger on {an} has no label");
                            triggers.Add(new JsonObject { ["id"] = el[0], ["kind"] = "enter", ["ref"] = an, ["prerequisite"] = (int)er[0].Num,
                                ["sets"] = (int)er[3].Num, ["hours"] = hrs });
                            continue;
                        }
                        var on = ints.GetValueOrDefault("On", 0);
                        if (on == QuestForm.AliasOnCast)
                        {
                            // a cast trigger (QuestForm.Triggers): its school, then a number set or the stage set from its prerequisite
                            var school = s.Properties.OfType<IScriptStringPropertyGetter>().FirstOrDefault(p => p.Name == "School")?.Data ?? throw No($"{an}: a cast with no school");
                            var cr = Arrays(s.Properties, e);
                            var ct = new JsonObject { ["kind"] = "cast", ["ref"] = an, ["school"] = school };
                            var hasEffect = s.Properties.Any(p => p.Name == "Effect");
                            bool Sch(string l) => hasEffect ? l.StartsWith(school + "~") : l == school;
                            string[]? cl;
                            if (cr.Count == 1 && cr[0].Op == QuestForm.Op.SetNumber && cr[0].Num == 1)
                            {
                                var num = Name("number", cr[0].What);
                                cl = trigLabels.FirstOrDefault(p => p[1] == "cast" && p[2] == an && Sch(p[3]) && p[4] == $"number={num}");
                                ct["number"] = num;
                            }
                            else if (cr.Count == 2 && cr[0].Op == QuestForm.Op.IfStageDone && cr[0].What == q.FormKey && cr[1].Op == QuestForm.Op.SetStageIfRunning && cr[1].What == q.FormKey)
                            {
                                cl = trigLabels.FirstOrDefault(p => p[1] == "cast" && p[2] == an && Sch(p[3]) && p[4] == ((int)cr[0].Num).ToString() && p[5] == ((int)cr[1].Num).ToString());
                                ct["prerequisite"] = (int)cr[0].Num; ct["sets"] = (int)cr[1].Num;
                            }
                            else throw No($"{an}: a cast whose rows are neither a number nor a stage");
                            var cf = new JsonObject { ["id"] = (cl ?? throw No($"a cast trigger on {an} has no label"))[0] };
                            foreach (var kv in ct) cf[kv.Key] = kv.Value?.DeepClone();
                            if (hasEffect) cf["effect"] = cl[3][(school.Length + 1)..];
                            triggers.Add(cf);
                            continue;
                        }
                        if (on == QuestForm.AliasOnOpen)
                        {
                            // a door opened (QuestForm.Triggers): IfStageDone its prerequisite, an until's IfStageAtMost, the stage
                            var orow = Arrays(s.Properties, e);
                            if (orow.Count is < 2 or > 3 || orow[0].Op != QuestForm.Op.IfStageDone || orow[^1].Op != QuestForm.Op.SetStageIfRunning
                                || orow.Any(x => x.What != q.FormKey) || (orow.Count == 3 && orow[1].Op != QuestForm.Op.IfStageAtMost))
                                throw No($"{an}: an open whose rows are not a prerequisite, an until and a stage");
                            int opre = (int)orow[0].Num, osets = (int)orow[^1].Num;
                            int? ountil = orow.Count == 3 ? (int)orow[1].Num + 1 : null;
                            var ol = trigLabels.FirstOrDefault(p => p[1] == "open" && p[2] == an && p[^3] == opre.ToString() && p[^2] == osets.ToString()
                                && (ountil is null ? p.Length == 6 : p[3] == $"until={ountil}")) ?? throw No($"an open trigger on {an} has no label");
                            var ot = new JsonObject { ["id"] = ol[0], ["kind"] = "open", ["ref"] = an, ["prerequisite"] = opre, ["sets"] = osets };
                            if (ountil is { } ou2) ot["until"] = ou2;
                            if (ol[^1] == "choice") ot["choice"] = true;
                            triggers.Add(ot);
                            continue;
                        }
                        var sr = Arrays(s.Properties, e);
                        if (on == QuestForm.AliasOnActivate && sr.Any(x => x.Op is QuestForm.Op.IfNumberIs or QuestForm.Op.IfNumberNot))
                        {
                            // a piece of a sequence (QuestForm.Triggers): its place in the seqOrder is the count it moves on from
                            var sl = trigLabels.FirstOrDefault(p => p[1] == "sequence" && p[2].Split(',').Contains(an)) ?? throw No($"a sequence piece {an} has no label");
                            var seqOrder = sl[2].Split(',');
                            int k = Array.IndexOf(seqOrder, an) + 1, spre = int.Parse(sl[^3]), ssets = int.Parse(sl[^2]), swrong = int.Parse(sl[3]);
                            var g = sr[2].What;
                            bool Open(int i) => sr[i].Op == QuestForm.Op.IfStageDone && (int)sr[i].Num == spre && sr[i + 1].Op == QuestForm.Op.IfStageAtMost && (int)sr[i + 1].Num == ssets - 1;
                            var jar = sr.Where(x => x.Op == QuestForm.Op.ShowMessage).Select(x => c.Mod.Messages.FirstOrDefault(m => m.FormKey == x.What)?.Description?.String).FirstOrDefault();
                            int at = jar != null ? 8 : 4;     // where the wrong stage's rows begin
                            if (k == 1)
                            {
                                if (sr.Count != 4 || !Open(0) || sr[2].Op != QuestForm.Op.IfNumberNot || (int)sr[2].Num != 1 || sr[3].Op != QuestForm.Op.SetNumber || sr[3].What != g || (int)sr[3].Num != 1)
                                    throw No($"{an}: a sequence's first piece whose rows do not begin the order");
                                continue;       // the trigger is said by its second piece, which shows the message too
                            }
                            var want = at + (swrong >= 0 ? 4 : 0) + 4 + (k == seqOrder.Length ? 3 : 0);
                            if (sr.Count != want || !Open(0) || sr[2].Op != QuestForm.Op.IfNumberIs || (int)sr[2].Num != k - 1 || sr[3].Op != QuestForm.Op.AddNumber || sr[3].What != g
                                || (swrong >= 0 && (!Open(at) || sr[at + 2].Op != QuestForm.Op.IfNumberNot || (int)sr[at + 2].Num != k || sr[at + 3].Op != QuestForm.Op.SetStageIfRunning || (int)sr[at + 3].Num != swrong))
                                || sr.Count(x => x.Op == QuestForm.Op.SetNumber && x.What == g && x.Num == 0) != 1
                                || (k == seqOrder.Length && (sr[^1].Op != QuestForm.Op.SetStageIfRunning || (int)sr[^1].Num != ssets || sr[^2].Op != QuestForm.Op.IfNumberIs || (int)sr[^2].Num != k)))
                                throw No($"{an}: a sequence piece whose rows do not count it on at {k} of {seqOrder.Length}, reset a wrong strike and open the way");
                            if (seqSeen.Add(sl[0]) )
                            {
                                var st = new JsonObject { ["id"] = sl[0], ["kind"] = "sequence", ["refs"] = new JsonArray([.. seqOrder.Select(o => (JsonNode)o)]), ["prerequisite"] = spre, ["sets"] = ssets };
                                if (swrong >= 0) st["wrong"] = swrong;
                                if (jar != null) st["message"] = jar;
                                triggers.Add(st);
                            }
                            continue;
                        }
                        var uk = on switch { 0 => "death", QuestForm.AliasOnTake => "take", QuestForm.AliasOnActivate when picked.Contains(an) => "take", QuestForm.AliasOnActivate or QuestForm.AliasOnRead => "use", _ => throw No($"{QuestForm.AliasScript} on {an}: On {on}") };
                        var arows = Arrays(s.Properties, e);
                        // a taking in someone's sight: its four rows before the plain take's (QuestForm.Triggers)
                        List<Rw>? sight = null;
                        if (arows.Any(x => x.Op == QuestForm.Op.IfSeenBy))
                        {
                            sight = arows.Take(4).ToList(); arows = arows.Skip(4).ToList();
                            if (uk != "take" || arows.Count != 3 || sight[0].Op != QuestForm.Op.IfStageDone || sight[1].Op != QuestForm.Op.IfStageAtMost || sight[2].Op != QuestForm.Op.IfSeenBy
                                || sight[3].Op != QuestForm.Op.SetStageIfRunning || sight[0].What != q.FormKey || sight[1].What != q.FormKey || sight[3].What != q.FormKey || sight[0].Num != arows[0].Num)
                                throw No($"{an}: a taking in sight whose rows are not its prerequisite, its until, who sees it and its stage");
                        }
                        var dr = Death(arows, q.FormKey) ?? throw No($"{QuestForm.AliasScript} on {an} is no who-must-live death nor a trigger's rows");
                        // a trigger with an `until` (QuestForm.Triggers): its label names it
                        if (dr.from is { } uf && dr.to is { } ut2 && trigLabels.FirstOrDefault(p => p[1] == uk && p[2] == an && p.Length > 6 && p[3] == $"until={ut2 + 1}"
                                && p[^3] == uf.ToString() && p[^2] == dr.fail.ToString()) is { } ul)
                        {
                            var tu = new JsonObject { ["id"] = ul[0], ["kind"] = uk, ["ref"] = an, ["prerequisite"] = uf, ["sets"] = dr.fail, ["until"] = ut2 + 1 };
                            if (ul[^1] == "choice") tu["choice"] = true;
                            var sl2 = ul.FirstOrDefault(x => x.StartsWith("seen="))?[5..].Split('~');
                            if ((sl2 == null) != (sight == null)) throw No($"{an}: its taking in sight and its label disagree");
                            if (sl2 != null)
                            {
                                if (RefName(sight![2].What, an) != sl2[0] || (int)sight[3].Num != int.Parse(sl2[1]) || (int)sight[1].Num != int.Parse(sl2[2]) - 1)
                                    throw No($"{an}: its taking in sight is not the one its label tells");
                                tu["seen"] = new JsonObject { ["by"] = sl2[0], ["sets"] = (int)sight[3].Num, ["until"] = (int)sight[1].Num + 1 };
                            }
                            triggers.Add(tu);
                        }
                        else if (on == 0) minorDeaths[an] = dr;
                        else throw No($"{QuestForm.AliasScript} on {an} runs on a {uk} and no {uk} trigger with an until names it");
                        continue;
                    default: throw No($"alias {an} carries {s.Name}, which no form says");
                }
                // a take or death script stands for every take of its thing, or death of its person, to its stage from its
                // prerequisite on (QuestForm.Triggers)
                if (kindT is "take" or "death")
                    foreach (var p in trigLabels.Where(p => p[1] == kindT && p[2] == an && p[^2] == sets.ToString() && int.Parse(p[^3]) > pre))
                    {
                        var tl = new JsonObject { ["id"] = p[0], ["kind"] = kindT, ["ref"] = an, ["prerequisite"] = int.Parse(p[^3]), ["sets"] = sets };
                        if (p.Length > 6 && p[3].StartsWith("until=")) tl["until"] = int.Parse(p[3][6..]);
                        if (p[^1] == "choice") tl["choice"] = true;
                        triggers.Add(tl);
                    }
                var id = TrigId(kindT, an, pre, sets, out var choice);
                var t = new JsonObject { ["id"] = id, ["kind"] = kindT, ["ref"] = an, ["prerequisite"] = pre, ["sets"] = sets };
                if (choice) t["choice"] = true;
                triggers.Add(t);
            }
        }
        foreach (var pa in playerAliases)
        {
            // the player's sleep, theft or a timer: ARG_AliasEffects on an alias of the player, its rows the stage from its prerequisite
            var fa = vm.Aliases.FirstOrDefault(x => x.Property.Alias == pa.ID) ?? throw No($"{pa.Name}: an alias of the player with no trigger");
            if (fa.Scripts.Count == 1 && fa.Scripts[0].Name == QuestForm.CastBesideScript)
            {
                // a cast beside a person (QuestForm.Triggers): its school, the person, and the number it sets
                var bp = fa.Scripts[0].Properties;
                foreach (var p in bp) if (p.Name is not ("Op" or "What" or "Num" or "On" or "School" or "Beside" or "Reach")) throw No($"{pa.Name}: property {p.Name}");
                var br = Arrays(bp, e);
                if (br.Count != 1 || br[0].Op != QuestForm.Op.SetNumber || br[0].Num != 1
                    || bp.OfType<IScriptIntPropertyGetter>().FirstOrDefault(p => p.Name == "On")?.Data != QuestForm.AliasOnCastBeside
                    || bp.OfType<IScriptFloatPropertyGetter>().FirstOrDefault(p => p.Name == "Reach")?.Data != QuestForm.CastBesideReach)
                    throw No($"{pa.Name}: a cast beside a person whose row is not a number set, or whose reach is not {QuestForm.CastBesideReach}");
                var bs = bp.OfType<IScriptStringPropertyGetter>().FirstOrDefault(p => p.Name == "School")?.Data ?? throw No($"{pa.Name}: a cast with no school");
                var bw = RefName(bp.OfType<IScriptObjectPropertyGetter>().FirstOrDefault(p => p.Name == "Beside")?.Object.FormKey ?? throw No($"{pa.Name}: a cast beside nobody"), pa.Name!);
                var bnum = Name("number", br[0].What);
                var bl = trigLabels.FirstOrDefault(p => p[1] == "castbeside" && p[2] == bw && p[3] == bs && p[4] == $"number={bnum}") ?? throw No($"a cast beside {bw} has no label");
                if (pa.Name != $"player:{bl[0]}") throw No($"{pa.Name}: not the alias of trigger {bl[0]}");
                triggers.Add(new JsonObject { ["id"] = bl[0], ["kind"] = "cast", ["ref"] = bw, ["school"] = bs, ["number"] = bnum, ["beside"] = true });
                continue;
            }
            if (fa.Scripts.Count != 1 || fa.Scripts[0].Name != QuestForm.AliasScript) throw No($"{pa.Name}: an alias of the player whose scripts are not one trigger");
            var ps = fa.Scripts[0];
            var on = ps.Properties.OfType<IScriptIntPropertyGetter>().FirstOrDefault(p => p.Name == "On")?.Data ?? 0;
            var pk = QuestForm.PlayerTriggers.FirstOrDefault(x => x.Value == on).Key ?? throw No($"{pa.Name}: On {on} is no trigger on the player");
            var pr = Arrays(ps.Properties, e);
            if (pr.Count != 2 || pr[0].Op != QuestForm.Op.IfStageDone || pr[0].What != q.FormKey || pr[1].Op != QuestForm.Op.SetStageIfRunning || pr[1].What != q.FormKey)
                throw No($"{pa.Name}: rows that are not this quest's stage from its prerequisite");
            foreach (var p in ps.Properties) if (p.Name is not ("Op" or "What" or "Num" or "On" or "Hours") || (p.Name == "Hours" && pk != "timer")) throw No($"{pa.Name}: property {p.Name}");
            int pre = (int)pr[0].Num, sets = (int)pr[1].Num;
            var tj = new JsonObject { ["kind"] = pk, ["prerequisite"] = pre, ["sets"] = sets };
            string? hl = null;
            if (pk == "timer")
            {
                var h = ps.Properties.OfType<IScriptFloatPropertyGetter>().FirstOrDefault(p => p.Name == "Hours")?.Data ?? throw No($"{pa.Name}: a timer of no hours");
                if (timerStarts.Count(x => x.alias == pa.ID) != 1 || timerStarts.First(x => x.alias == pa.ID).stage != pre) throw No($"{pa.Name}: a timer not started by its prerequisite stage alone");
                tj["hours"] = h == MathF.Round(h) ? (int)h : h;
                hl = $"hours={h}";
            }
            var lab = trigLabels.FirstOrDefault(p => p[1] == pk && p[2] == "player" && (hl == null || p[3] == hl) && p[^3] == pre.ToString() && p[^2] == sets.ToString())
                ?? throw No($"a {pk} trigger ({pre} to {sets}) has no label");
            if (pa.Name != $"player:{lab[0]}") throw No($"{pa.Name}: not the alias of trigger {lab[0]}");
            var tf = new JsonObject { ["id"] = lab[0] };
            foreach (var kv in tj) tf[kv.Key] = kv.Value?.DeepClone();
            triggers.Add(tf);
        }
        if (timerStarts.Any(x => !playerAliases.Any(a => a.ID == x.alias))) throw No("a timer started with no trigger");
        foreach (var fq in c.Mod.Quests.Where(x => x.EditorID?.StartsWith(q.EditorID + "_Fight_") == true))
        {
            var fa = fq.VirtualMachineAdapter?.Aliases.SingleOrDefault() ?? throw No($"{fq.EditorID}: a fight quest with no yield");
            var fs = fa.Scripts.Single(x => x.Name == QuestForm.AliasScript);
            var yr = Arrays(fs.Properties, e);
            if (fs.Properties.OfType<IScriptIntPropertyGetter>().FirstOrDefault(p => p.Name == "On")?.Data != QuestForm.AliasOnYield || yr.Count != 4
                || yr[0].Op != QuestForm.Op.IfStageDone || yr[0].What != q.FormKey || yr[1].Op != QuestForm.Op.SetStageIfRunning || yr[1].What != q.FormKey
                || yr[2].Op != QuestForm.Op.EndFight || yr[3].Op != QuestForm.Op.StopQuest)
                throw No($"{fq.EditorID}: a yield whose rows are not this quest's stage, the fight's end and the fight quest stopped");
            var who = RefName(fq.Aliases[0].ForcedReference.FormKey, fq.EditorID!);
            var stops = stageRows.Keys.Where(n => !rows.GetRange(stageRows[n].from, stageRows[n].to - stageRows[n].from).Any(r => r.Op == QuestForm.Op.StopOther && r.What == fq.FormKey)).ToList();
            if (stops.Count != 1 || stops[0] != (int)yr[0].Num) throw No($"{fq.EditorID}: not every stage but the fight's stops the fight quest");
            triggers.Add(new JsonObject { ["id"] = TrigId("yield", who, (int)yr[0].Num, (int)yr[1].Num, out _), ["kind"] = "yield", ["ref"] = who, ["prerequisite"] = (int)yr[0].Num, ["sets"] = (int)yr[1].Num });
        }
        foreach (var (an3, pre3, sets3) in zones)
            triggers.Add(new JsonObject { ["id"] = TrigId("arrive", an3, pre3, sets3, out _), ["kind"] = "arrive", ["ref"] = an3, ["prerequisite"] = pre3, ["sets"] = sets3 });
        foreach (var (an2, pre2, sets2) in refTakes)
            triggers.Add(new JsonObject { ["id"] = TrigId("take", an2, pre2, sets2, out _), ["kind"] = "take", ["ref"] = an2, ["prerequisite"] = pre2, ["sets"] = sets2 });
        foreach (var (other, (orows, ost, oqid)) in c.Rows)
            foreach (var (st, (from, to)) in ost)
                for (var i = from; i < to; i++)
                    if (orows[i].Op == QuestForm.Op.IfStageDone && orows[i].What == q.FormKey)
                    {
                        if (i + 1 >= to || orows[i + 1].Op != QuestForm.Op.SetStageIfRunning || orows[i + 1].What != q.FormKey) throw No($"{oqid} stage {st}: a guard without its stage");
                        int pre = (int)orows[i].Num, sets = (int)orows[i + 1].Num;
                        triggers.Add(new JsonObject { ["id"] = TrigId("quest_stage", oqid, pre, sets, out _, st), ["kind"] = "quest_stage", ["quest"] = oqid, ["quest_stage"] = st, ["prerequisite"] = pre, ["sets"] = sets });
                    }
        // order the triggers as the labels list them (the form's order)
        var order = trigLabels.Select(p => p[0]).ToList();
        triggers = new JsonArray([.. triggers.OrderBy(t => order.IndexOf(t!["id"]!.GetValue<string>())).Select(t => t!.DeepClone())]);

        // ---- who must live: the start check, then the mortal watch (main_message) or the quest's own death script
        // a start check is a death trigger's (one open from the start) or a who-must-live row's
        var starts = mustLive.Cast<JsonObject>().Select(m => (who: m["ref"]!.GetValue<string>(), at: m["fail_stage"]!.GetValue<int>()))
            .Where(x => !triggers.Any(t => t!["kind"]!.GetValue<string>() == "death" && t["ref"]!.GetValue<string>() == x.who && t["sets"]!.GetValue<int>() == x.at && t["prerequisite"]!.GetValue<int>() == start)).ToList();
        var deaths = c.Watch?.Aliases.Where(a => a.Name?.StartsWith(qid + "|") == true).Select(a => (who: a.Name![(qid.Length + 1)..], main: true, d: WatchRows(c, q.FormKey, a.Name![(qid.Length + 1)..])))
            .Select(x => (x.who, x.main, d: x.d ?? throw No($"the mortal watch's rows for {x.who} are not a who-must-live death"))).ToList() ?? [];
        deaths.AddRange(minorDeaths.Select(kv => (kv.Key, false, kv.Value)));
        mustLive = [];
        foreach (var (who, main, d) in deaths)
        {
            var m = new JsonObject { ["ref"] = who, ["fail_stage"] = d.fail, ["main_message"] = main };
            if (d.from is { } f) m["from"] = f;
            if (d.to is { } t) m["to"] = t;
            // a message is the kind's own words: the form gives it only when it is not (which the builder refuses)
            if (main && WatchMessage(c, q.FormKey, who) is { } mt && mt is not (QuestForm.MainMessage or QuestForm.FactionMessage)) m["message"] = mt;
            var within = (d.from is not { } f2 || start >= f2) && (d.to is not { } t2 || start <= t2);
            var checkedAt = starts.Where(x => x.who == who).ToList();
            if (within != (checkedAt.Count == 1 && checkedAt[0].at == d.fail)) throw No($"{who}: the start check does not match the death's window");
            starts.RemoveAll(x => x.who == who);
            mustLive.Add(m);
        }
        if (starts.Count > 0) throw No($"a start check on {string.Join(", ", starts.Select(x => x.who))} that nothing else explains");

        // ---- lines: every response of ours whose ARG_LineEffects names this quest as its owner
        var lines = new JsonArray();
        var speaksFirst = new Dictionary<string, (string text, string conds, string rows)>();
        var helloCopies = new List<(string id, string text, string conds, string rows)>();
        var lineOfInfo = new Dictionary<FormKey, string>();
        var answersOf = new List<(JsonObject line, IDialogResponsesGetter info)>();
        // a speaks-first line's answers are top-level topics its opening links to (Bethesda's continuation, MQ103FarengarIntroA0)
        bool BlockingStart(IDialogTopicGetter t) => c.Mod.DialogBranches.FirstOrDefault(b => b.FormKey == t.Branch.FormKey) is { } b
            && ((b.Flags ?? 0) & DialogBranch.Flag.Blocking) != 0 && b.StartingTopic.FormKey == t.FormKey;
        var openingLinks = c.Mod.DialogTopics.Where(BlockingStart).SelectMany(t => t.Responses).SelectMany(i => i.LinkTo).Select(x => x.FormKey).ToHashSet();
        // an earlier plugin's topic overridden here carries only the core-exchange holds (CoreHolds.cs), no line of ours
        foreach (var t in c.Mod.DialogTopics.Where(t => t.FormKey.ModKey == c.Mod.ModKey))
        {
            var br = c.Mod.DialogBranches.FirstOrDefault(b => b.FormKey == t.Branch.FormKey);
            foreach (var info in Ordered(t.Responses, No))
            {
                var ad = info.VirtualMachineAdapter;
                var ls = ad?.Scripts.FirstOrDefault(s => s.Name == QuestForm.LineScript);
                if (ls == null) continue;
                if (ls.Properties.OfType<IScriptObjectPropertyGetter>().FirstOrDefault(p => p.Name == "Owner")?.Object.FormKey != q.FormKey) continue;
                var id = ls.Properties.OfType<IScriptStringPropertyGetter>().First(p => p.Name == "Line").Data;
                if (ad!.Scripts.Count != 1) throw No($"line {id}: scripts {string.Join(", ", ad.Scripts.Select(s => s.Name))}");
                foreach (var p in ls.Properties) if (!LineProps.Contains(p.Name)) throw No($"line {id}: property {p.Name} is unknown");
                var lrows = Arrays(ls.Properties, e);
                var frag = ad.ScriptFragments;
                var begin = frag?.OnBegin != null;
                if (lrows.Count > 0 && (frag == null || (frag.OnBegin == null) == (frag.OnEnd == null) || frag.FileName != QuestForm.LineScript)) throw No($"line {id}: its rows run from no fragment");
                if (lrows.Count == 0 && frag != null) throw No($"line {id}: a fragment with no rows");
                // the builder's own rows that record a name said to the player (QuestForm.HeardRows) are no result of the form
                heard ??= [.. c.All.SelectMany(m => m.Globals).Where(g => g.EditorID?.StartsWith("ARG_Heard_") == true).Select(g => g.FormKey)];
                lrows = [.. lrows.Where(r => !(r.Op == 24 && heard.Contains(r.What)))];
                var text = string.Join(" ", info.Responses.Select(r => r.Text.String));
                var conds = info.Conditions.ToList();
                // another quest's core-exchange holds (CoreHolds.Hold) stand in front of the line's own conditions:
                // GetStage(that quest) != n, and for a pool's answer a GetIsReference == 0 OR before it; read after them
                var lead = 0;
                while (lead < conds.Count && ((conds[lead].Data is IGetStageConditionDataGetter hs && hs.Quest.Link.FormKey != q.FormKey && conds[lead].CompareOperator == CompareOperator.NotEqualTo)
                    || (conds[lead].Data is IGetIsReferenceConditionDataGetter && (conds[lead].Flags & Mutagen.Bethesda.Skyrim.Condition.Flag.OR) != 0 && conds[lead].CompareOperator == CompareOperator.EqualTo
                        && lead + 1 < conds.Count && conds[lead + 1].Data is IGetStageConditionDataGetter hs2 && hs2.Quest.Link.FormKey != q.FormKey)))
                    lead++;
                conds = [.. conds.Skip(lead), .. conds.Take(lead)];
                if (conds.Count < 3 || conds[0].Data is not IGetIsReferenceConditionDataGetter sp || conds[1].Data is not IGetStageConditionDataGetter g1 || conds[2].Data is not IGetStageConditionDataGetter g2
                    || g1.Quest.Link.FormKey != q.FormKey || g2.Quest.Link.FormKey != q.FormKey || conds[1].CompareOperator != CompareOperator.GreaterThanOrEqualTo || conds[2].CompareOperator != CompareOperator.LessThanOrEqualTo)
                    throw No($"line {id}: its first conditions are not the speaker and the stage window");
                var speaker = RefName(sp.Target.Link.FormKey, $"line {id}'s speaker");
                // the opening of a speaks-first line holds while its force-greet is current: read with the package, not the form
                if (BlockingStart(t)) conds.RemoveAll(cd => cd.Data is IGetIsCurrentPackageConditionDataGetter cp && c.Mod.Packages.Any(p => p.FormKey == cp.Package.Link.FormKey && p.OwnerQuest.FormKey == q.FormKey));
                var cj = new JsonArray([.. conds.Skip(3).Select(cd => (JsonNode)Condition(c, cd, No, Name, QuestName, RefName, $"line {id}"))]);
                var rj = new JsonArray();
                for (var li = 0; li < lrows.Count; li++)
                    if (lrows[li].Op == QuestForm.Op.IfMadePotion) { rj.Add(MadePotion(c, lrows, li, No, $"line {id}")); li++; }
                    else rj.Add(Result(c, lrows[li], No, Name, QuestName, RefName, $"line {id}"));
                string lkind; string? prompt = null;
                string? sceneId = null;
                if (t.Subtype == DialogTopic.SubtypeEnum.Scene)
                {
                    // a scene's line: the scene whose action says this topic, by the actor the line's speaker is
                    lkind = "scene";
                    var sc = c.Mod.Scenes.Where(x => x.Quest.FormKey == q.FormKey).FirstOrDefault(x => x.Actions.Any(ac => ac.Topic.FormKey == t.FormKey)) ?? throw No($"line {id}: a scene topic in no scene of the quest");
                    var act = sc.Actions.Single(ac => ac.Topic.FormKey == t.FormKey);
                    var spAlias = aliases.First(a => a.Name == speaker).ID;
                    if (act.Type != SceneAction.TypeEnum.Dialog || act.ActorID != (int)spAlias || act.Name != id) throw No($"line {id}: its scene action is not a dialogue by its speaker's alias");
                    sceneId = Name("scene", sc.FormKey);
                }
                else if (t.Subtype == DialogTopic.SubtypeEnum.Hello) lkind = "greeting";
                // a speaks-first line starts its Blocking branch; its answers are the branch's other topics
                else if (br != null && ((br.Flags ?? 0) & DialogBranch.Flag.Blocking) != 0 && br.StartingTopic.FormKey == t.FormKey) lkind = "speaks_first";
                else if (br != null && br.StartingTopic.FormKey == t.FormKey && ((br.Flags ?? 0) & DialogBranch.Flag.TopLevel) != 0) { lkind = openingLinks.Contains(t.FormKey) ? "answer" : "topic"; prompt = t.Name?.String; }
                else if (br != null && br.StartingTopic.FormKey != t.FormKey) { lkind = "answer"; prompt = t.Name?.String; }
                else throw No($"line {id}: topic {t.EditorID} is neither a greeting, a topic, an answer nor a force-greet");
                if (info.Prompt?.String is { } ip && ip != prompt) throw No($"line {id}: its response's own prompt '{ip}'");
                var condsKey = cj.ToJsonString(); var rowsKey = rj.ToJsonString();
                if (lkind == "speaks_first") speaksFirst[id] = (text, condsKey, rowsKey);
                if (lkind == "greeting" && begin) { helloCopies.Add((id, text, condsKey, rowsKey)); continue; }
                // a line whose only rows are its chain's step numbers runs them as it begins (QuestForm.ChainOnly)
                var chainOnly = rj.Count > 0 && rj.All(r => r?["do"]?.ToString() == "set_number" && (r?["number"]?.ToString() ?? "").StartsWith("chain."));
                if (begin != (lkind == "speaks_first" || chainOnly) && lrows.Count > 0) throw No($"line {id}: a {lkind} runs its rows as it {(begin ? "begins" : "ends")}");
                var j = new JsonObject
                {
                    ["id"] = id, ["speaker"] = speaker, ["kind"] = lkind, ["prompt"] = prompt, ["text"] = text,
                    ["written"] = ls.Properties.OfType<IScriptBoolPropertyGetter>().FirstOrDefault(p => p.Name == "Written")?.Data ?? false,
                    ["conditions"] = cj, ["results"] = rj,
                    ["first_stage"] = (int)((IConditionFloatGetter)conds[1]).ComparisonValue, ["last_stage"] = (int)((IConditionFloatGetter)conds[2]).ComparisonValue,
                    ["answers"] = new JsonArray(),
                };
                // a speaks-first line that links nowhere is said in passing: the form marks it so
                if (lkind == "speaks_first" && info.LinkTo.Count == 0) j["passing"] = true;
                if (sceneId != null) j["scene"] = sceneId;
                lineOfInfo[info.FormKey] = id;
                answersOf.Add((j, info));
                lines.Add(j);
            }
        }
        foreach (var sc in c.Mod.Scenes.Where(x => x.Quest.FormKey == q.FormKey))
        {
            var sid = Name("scene", sc.FormKey);
            // a town scene begins with its Actor Dialogue quest and stops it; its start stage's play_scene is that flag
            const Scene.Flag townFlags = Scene.Flag.BeginOnQuestStart | Scene.Flag.StopQuestOnEnd;
            var town = byEvent && sc.Flags == townFlags;
            var stops = !town && sc.Flags == Scene.Flag.StopQuestOnEnd;
            if (sid == sc.FormKey.ToString() || !town && !stops && sc.Flags is { } sf && sf != 0) throw No($"scene {sc.EditorID}: no form's scene, or flags {sc.Flags}");
            // a scene whose end stops its quest: every play_scene of it says so (stops)
            if (stops)
                foreach (var rr in stages.OfType<JsonObject>().SelectMany(x => ((JsonArray)x["results"]!).OfType<JsonObject>())
                             .Concat(lines.OfType<JsonObject>().SelectMany(x => ((JsonArray)x["results"]!).OfType<JsonObject>()))
                             .Where(x => (string?)x["do"] == "play_scene" && (string?)x["scene"] == sid))
                    rr["stops"] = true;
            if (town)
            {
                if (stages.OfType<JsonObject>().FirstOrDefault(x => (int)x["number"]! == start) is not { } ss) throw No($"scene {sid}: the start stage {start} is not a stage");
                ((JsonArray)ss["results"]!).Insert(0, new JsonObject { ["do"] = "play_scene", ["scene"] = sid });
                if (sc.Actors.Any(x => x.BehaviorFlags != (SceneActor.BehaviorFlag.DeathEnd | SceneActor.BehaviorFlag.CombatEnd | SceneActor.BehaviorFlag.DialoguePause)))
                    throw No($"scene {sid}: a town scene's actor does not end on a death or a fight");
            }
            // no phase skips on a start condition, and none but a first, silent hold phase has completion conditions
            // (Skyrim's 264 of 271 Dialogue scenes): each line's phase ends when its line is said
            if (sc.Phases.Any(ph => ph.StartConditions.Count > 0)) throw No($"scene {sid}: a phase with start conditions, skipped when they are false");
            var held = sc.Phases.Count > 0 && sc.Phases[0].CompletionConditions.Count > 0 && !sc.Actions.Any(a => a.StartPhase == 0) ? 1 : 0;
            if (sc.Phases.Skip(held).Any(ph => ph.CompletionConditions.Count > 0)) throw No($"scene {sid}: a line's phase with completion conditions");
            var acts = sc.Actions.OrderBy(a => a.StartPhase).ToList();
            if (sc.Phases.Count != acts.Count + held || acts.Select((a, i) => a.StartPhase == i + held && a.EndPhase == i + held).Any(x => !x)) throw No($"scene {sid}: not one dialogue per phase in order");
            var mine = lines.Where(l => (string?)l!["scene"] == sid).ToList();
            if (mine.Count != acts.Count) throw No($"scene {sid}: {acts.Count} actions, {mine.Count} lines");
            // the form's order is the scene's: each line where its action's phase puts it
            var first = lines.IndexOf(mine[0]);
            foreach (var l in mine) lines.Remove(l);
            foreach (var (a, k) in acts.Select((a, k) => (a, k))) lines.Insert(Math.Min(first + k, lines.Count), mine.Single(l => (string?)l!["id"] == a.Name).DeepClone());
            // an overheard scene, or a hearing heard once: its silent first phase completes when the player is near the
            // first speaker (QuestForm.Scene)
            if (held == 1 && sc.Phases[0].CompletionConditions is { } sw)
            {
                if (sw.Count != 1 || sw[0].Data is not IGetDistanceConditionDataGetter gd || gd.Target.Link.FormKey != QuestForm.Player
                    || sw[0].CompareOperator != CompareOperator.LessThanOrEqualTo || gd.RunOnType != Mutagen.Bethesda.Skyrim.Condition.RunOnType.QuestAlias
                    || gd.RunOnTypeIndex != acts[0].ActorID)
                    throw No($"scene {sid}: its first phase waits on something other than the player near its first speaker");
                if (sc.Actors.Any(x => x.BehaviorFlags != (SceneActor.BehaviorFlag.DeathEnd | SceneActor.BehaviorFlag.CombatEnd | SceneActor.BehaviorFlag.DialoguePause)))
                    throw No($"scene {sid}: an overheard scene's actor does not end on a death or a fight");
                var fl = (JsonObject)lines.Single(l => (string?)l!["id"] == acts[0].Name)!;
                fl["player_within"] = (int)((IConditionFloatGetter)sw[0]).ComparisonValue;
            }
        }
        // a greeting under a speaks-first line's id is a copy of it, which the form no longer makes
        foreach (var g in lines.Where(l => (string?)l!["kind"] == "greeting" && speaksFirst.ContainsKey((string)l!["id"]!)).ToList())
        {
            helloCopies.Add(((string)g!["id"]!, (string)g["text"]!, g["conditions"]!.ToJsonString(), g["results"]!.ToJsonString()));
            lines.Remove(g);
            answersOf.RemoveAll(x => x.line == g);
        }
        // a speaks-first line is its Blocking branch's start topic alone, as Skyrim's force-greets are: never copied under the greeting
        foreach (var (id, _, _, _) in helloCopies) throw No($"greeting {id} copies a speaks-first line: the Blocking branch alone carries it");
        foreach (var (j, info) in answersOf)
            foreach (var link in info.LinkTo)
            {
                var at = c.Mod.DialogTopics.FirstOrDefault(t => t.FormKey == link.FormKey) ?? throw No($"line {j["id"]} links to {link.FormKey}");
                foreach (var ai in Ordered(at.Responses, No)) ((JsonArray)j["answers"]!).Add(lineOfInfo.TryGetValue(ai.FormKey, out var aid) ? aid : throw No($"line {j["id"]}'s answer {ai.FormKey} is no line"));
            }
        // the force-greet: its topic is the speaks-first line's
        bool Greets(IQuestAliasGetter a) => a.PackageData.Any(p => c.Mod.Packages.FirstOrDefault(x => x.FormKey == p.FormKey)?.PackageTemplate.FormKey == QuestForm.ForceGreetTemplate);
        foreach (var a in aliases.Where(Greets))
        {
            var pk = c.Mod.Packages.First(x => x.FormKey == a.PackageData[0].FormKey);
            var topic = pk.Data.Values.OfType<IPackageDataTopicGetter>().SelectMany(t => t.Topics).OfType<ITopicReferenceGetter>().Select(t => t.Reference.FormKey).FirstOrDefault();
            var sfTopic = c.Mod.DialogTopics.FirstOrDefault(t => t.FormKey == topic);
            if (sfTopic == null || !sfTopic.Responses.Any(r => lineOfInfo.TryGetValue(r.FormKey, out var lid) && speaksFirst.ContainsKey(lid))) throw No($"{a.Name}'s force-greet opens no speaks-first line");
        }
        if (speaksFirst.Count != aliases.Count(Greets)) throw No("a speaks-first line without its force-greet");

        // the names of the items the form names that are not its refs (a result's, a condition's, a stock thing's base, a
        // lock's key), as the player sees them: each word's record by its label (this quest's, else the quest that built it)
        var keyOf = names.Where(n => n.Key.Item1 is "item" or "thing").GroupBy(n => n.Value).ToDictionary(g => g.Key, g => FormKey.Factory(g.First().Key.Item2));
        foreach (var l in c.Labels.Where(l => l.StartsWith("name=item|") || l.StartsWith("name=thing|") || l.StartsWith("name=spell|") || l.StartsWith("name=perk|")).Select(l => l[5..].Split('|', 3)))
            keyOf.TryAdd(l[2], FormKey.Factory(l[1]));
        foreach (var n in names.Where(n => n.Key.Item1 is "spell" or "perk")) keyOf.TryAdd(n.Value, FormKey.Factory(n.Key.Item2));
        var words = new SortedSet<string>(StringComparer.Ordinal);
        void Words(JsonNode? rows) { foreach (var r in rows?.AsArray() ?? []) { foreach (var f in new[] { "item", "if_held", "spell", "perk" }) if (r?[f] is JsonValue v) words.Add(v.GetValue<string>());
            foreach (var n in r?["needs"]?.AsArray() ?? []) if (n?["item"] is JsonValue nv) words.Add(nv.GetValue<string>()); } }
        foreach (var s in stages) Words(s?["results"]);
        foreach (var l in lines) { Words(l?["results"]); Words(l?["conditions"]); }
        foreach (var r in refs)
        {
            if (r?["placement"]?["base"] is JsonObject b && (string?)b["kind"] == "item") words.Add((string)b["id"]!);
            if (r?["lock"]?["key"] is JsonValue kv) words.Add(kv.GetValue<string>());
        }
        words.ExceptWith(refs.Select(r => (string)r!["id"]!));
        var itemNames = new JsonObject();
        foreach (var wd in words)
        {
            var key = keyOf.TryGetValue(wd, out var kk) ? kk : wd.Contains(':') ? FormKey.Factory(wd) : FormKey.Null;
            if (!key.IsNull && ItemName(c, key) is { } inm) itemNames[wd] = inm;
        }
        return new JsonObject
        {
            ["version"] = 1,
            ["names"] = itemNames,
            ["quest"] = questJ,
            ["stages"] = stages, ["objectives"] = objectives, ["refs"] = refs, ["lines"] = lines, ["triggers"] = triggers, ["must_live"] = mustLive,
        };
    }

    // A record's name as the plugins hold it (none for a localized master's: its strings are never read, decision 0003).
    // A key's own name first: the shared name interfaces give a key's as empty.
    static string? Full(Ctx c, FormKey k) => c.Recs.GetValueOrDefault(k) switch
    {
        IKeyGetter x => string.IsNullOrEmpty(x.Name?.String) ? null : x.Name!.String,
        ITranslatedNamedGetter t => string.IsNullOrEmpty(t.Name?.String) ? null : t.Name!.String,
        INamedGetter n => string.IsNullOrEmpty(n.Name) ? null : n.Name,
        _ => null,
    };
    // a container copy the form left unnamed carries the builder's default, the kind its source's editor id says
    // (QuestForm.Contents): the form has no name there, so neither does the read-back
    static bool DefaultContainerName(Ctx c, FormKey baseKey, string shown)
    {
        if (c.Mod.Containers.FirstOrDefault(x => x.FormKey == baseKey) is not { } cont) return false;
        var src = c.All.SelectMany(m => m.Containers).FirstOrDefault(x => x.FormKey.ModKey != c.Mod.ModKey && x.Model?.File.DataRelativePath == cont.Model?.File.DataRelativePath);
        return src != null && shown == QuestForm.ContainerWord(src.EditorID);
    }
    // An item's name as the player sees it: its record's own, else, for a stock item of a localized master (whose strings
    // are never read), the story database's name for the item whose Skyrim record (item_asset_record) is that base.
    static string? ItemName(Ctx c, FormKey k) => Full(c, k) ?? (c.Recs.GetValueOrDefault(k)?.EditorID is { } e && StockNames.TryGetValue(e, out var n) ? n : null);
    static Dictionary<string, string>? stockNames;
    static Dictionary<string, string> StockNames => stockNames ??= Stock();
    static Dictionary<string, string> Stock()
    {
        var name = QuestKit.Rows("item").Where(r => r.TryGetProperty("name", out var n) && n.ValueKind == JsonValueKind.String)
            .GroupBy(r => r.GetProperty("id").GetString()!).ToDictionary(g => g.Key, g => g.First().GetProperty("name").GetString()!);
        var out_ = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        foreach (var r in QuestKit.Rows("item_asset_record").Where(x => x.GetProperty("ord").GetInt32() == 0).OrderBy(x => x.GetProperty("item_id").GetString(), StringComparer.Ordinal))
            if (r.GetProperty("value").GetString() is { } edid && name.TryGetValue(r.GetProperty("item_id").GetString()!, out var nm)) out_.TryAdd(edid, nm);
        return out_;
    }
    // A person's name: our base's own, or its template's when it takes the base data from it.
    static string? PersonName(Ctx c, FormKey k)
    {
        for (var i = 0; i < 16 && c.Recs.GetValueOrDefault(k) is INpcGetter n; i++)
        {
            if (n.Template.IsNull || !n.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.BaseData)) return Full(c, k);
            k = n.Template.FormKey;
        }
        return Full(c, k);
    }
    static string? WatchMessage(Ctx c, FormKey q, string who)
    {
        if (c.Watch?.VirtualMachineAdapter is not { } vm) return null;
        var a = c.Watch.Aliases.FirstOrDefault(x => x.Name == $"{c.Rows[q].qid}|{who}");
        var s = a == null ? null : vm.Aliases.FirstOrDefault(x => x.Property.Alias == a.ID)?.Scripts.SingleOrDefault(x => x.Name == QuestForm.AliasScript);
        var rows = s == null ? [] : Arrays(s.Properties, QuestForm.WatchId);
        return rows.Where(r => r.Op == QuestForm.Op.ShowMessage).Select(r => c.Mod.Messages.FirstOrDefault(m => m.FormKey == r.What)?.Description?.String).FirstOrDefault();
    }
    static string LevelWord(LockLevel l, Func<string, Bad> no) => l switch
    {
        LockLevel.Novice => "novice", LockLevel.Apprentice => "apprentice", LockLevel.Adept => "adept", LockLevel.Expert => "expert",
        LockLevel.Master => "master", _ when RequiresKey(l) => "key", _ => throw no($"lock level {l} is none of the form's"),
    };
    // Requires Key is the byte 255; a record read from the plugin file gives it as 255, the enum's member is -1
    static bool RequiresKey(LockLevel l) => ((int)l & 0xFF) == 0xFF;
    // an item a result or condition names: a thing of the form's by its ref id, else the item's own word
    static string ItemWord(Func<string, FormKey, string> name, FormKey k) => name("thing", k) is var t && t != k.ToString() ? t : name("item", k);
    static IPlacedGetter? Placed(Ctx c, FormKey k) =>
        (IPlacedGetter?)c.Mod.EnumerateMajorRecords<IPlacedGetter>().FirstOrDefault(r => r.FormKey == k) ?? (c.Placed.TryGetValue(k, out var w) ? w.rec : null);
    static FormKey CellOf(Ctx c, FormKey k, IPlacedGetter rec)
    {
        var w = c.Where[k];
        if (w.interior || !w.cell.IsNull) return w.cell;
        var p = rec switch { IPlacedNpcGetter n => n.Placement!.Position, IPlacedObjectGetter o => o.Placement!.Position, _ => default };
        return c.Grid.TryGetValue((w.world, (int)MathF.Floor(p.X / 4096), (int)MathF.Floor(p.Y / 4096)), out var cell) ? cell : FormKey.Null;
    }
    // A position stands "on the navmesh" when it is a triangle centre (rounded) of a navmesh of its cell: the Snap rule's spot.
    static bool OnNavmesh(Ctx c, FormKey k, IPlacedGetter rec)
    {
        var cell = CellOf(c, k, rec);
        var p = rec switch { IPlacedNpcGetter n => n.Placement!.Position, IPlacedObjectGetter o => o.Placement!.Position, _ => default };
        var near = QuestForm.Neighbours(c.Grid, cell, c.Where[k].world, c.Where[k].interior, p).ToHashSet();
        var meshes = c.Placed.Copies(near).SelectMany(x => x.NavigationMeshes.Select(n => n.FormKey)).ToHashSet();
        // whether any plugin's copy of those navmeshes has the triangle (the plugins' order cannot change the answer)
        foreach (var nav in Survey.Navs(c.All).Copies(meshes).Where(n => n.Data != null))
            {
                var v = nav.Data!.Vertices;
                foreach (var t in nav.Data.Triangles)
                {
                    var a = v[t.Vertices.X]; var b = v[t.Vertices.Y]; var d = v[t.Vertices.Z];
                    if (MathF.Abs(MathF.Round((a.X + b.X + d.X) / 3) - p.X) < 1 && MathF.Abs(MathF.Round((a.Y + b.Y + d.Y) / 3) - p.Y) < 1) return true;
                }
            }
        return false;
    }
    // The mortal watch's rows for a person: [IfQuestOpen, window, ShowMessage, window, SetStageIfRunning].
    static (int fail, int? from, int? to)? WatchRows(Ctx c, FormKey q, string who)
    {
        if (c.Watch?.VirtualMachineAdapter is not { } vm) return null;
        var a = c.Watch.Aliases.FirstOrDefault(x => x.Name == $"{c.Rows[q].qid}|{who}");
        var s = a == null ? null : vm.Aliases.FirstOrDefault(x => x.Property.Alias == a.ID)?.Scripts.SingleOrDefault(x => x.Name == QuestForm.AliasScript);
        var rows = s == null ? [] : Arrays(s.Properties, QuestForm.WatchId);
        var show = rows.FindIndex(r => r.Op == QuestForm.Op.ShowMessage);
        if (rows.Count == 0 || rows[0].Op != QuestForm.Op.IfQuestOpen || rows[0].What != q || show < 0) return null;
        var before = Death([.. rows.GetRange(1, show - 1), new Rw(QuestForm.Op.SetStageIfRunning, q, rows[^1].Num)], q);
        var after = Death(rows.GetRange(show + 1, rows.Count - show - 1), q);
        return before == after ? after : null;
    }
    /// A topic's responses in the order they are tried: the chain of each one's Previous INFO (Generate.InfoOrder), the
    /// first naming none; a topic whose chain is broken fails the read.
    static List<IDialogResponsesGetter> Ordered(IReadOnlyList<IDialogResponsesGetter> rs, Func<string, Bad> no)
    {
        var next = new Dictionary<FormKey, IDialogResponsesGetter>(); IDialogResponsesGetter? first = null;
        foreach (var r in rs)
        {
            var p = r.PreviousDialog.FormKeyNullable;
            if (p is not { } pk || pk.IsNull || !rs.Any(x => x.FormKey == pk)) { if (first != null) throw no($"responses {first.FormKey} and {r.FormKey} both come first"); first = r; }
            else if (!next.TryAdd(pk, r)) throw no($"two responses follow {pk}");
        }
        var l = new List<IDialogResponsesGetter>();
        for (var r = first; r != null; r = next.GetValueOrDefault(r.FormKey)) l.Add(r);
        if (l.Count != rs.Count) throw no($"the responses of a topic ({rs.Count}) are not one chain of Previous INFO");
        return l;
    }
    // A who-must-live death's rows: the window's guards, then the failed ending set while the quest runs.
    static (int fail, int? from, int? to)? Death(List<Rw> rows, FormKey q)
    {
        if (rows.Count == 0 || rows[^1].Op != QuestForm.Op.SetStageIfRunning || rows[^1].What != q) return null;
        int? from = null, to = null;
        foreach (var r in rows[..^1])
        {
            if (r.What != q) return null;
            if (r.Op == QuestForm.Op.IfStageDone && from == null) from = (int)r.Num;
            else if (r.Op == QuestForm.Op.IfStageAtMost && to == null) to = (int)r.Num;
            else return null;
        }
        return ((int)rows[^1].Num, from, to);
    }

    // take_made_potion: IfMadePotion on the effect (Num: 1 a poison), then the stage it sets
    static JsonObject MadePotion(Ctx c, List<Rw> rows, int i, Func<string, Bad> no, string where)
    {
        var r = rows[i];
        if (i + 1 >= rows.Count || rows[i + 1].Op != QuestForm.Op.SetStage) throw no($"{where}: a made-potion guard with no stage");
        if (c.Recs.GetValueOrDefault(r.What) is not IMagicEffectGetter) throw no($"{where}: {r.What} is no magic effect");
        var j = new JsonObject { ["do"] = "take_made_potion", ["effect"] = r.What.ToString(), ["stage"] = (int)rows[i + 1].Num };
        if (r.Num == 1) j["poison"] = true;
        return j;
    }
    // A power of ours that runs ARG_PowerEffects (an ally's call or sending away): its effect's rows and owner, else null
    static (List<Rw> rows, ISpellGetter sp)? Ally(Ctx c, FormKey k)
    {
        var sp = c.Mod.Spells.FirstOrDefault(x => x.FormKey == k);
        var fx = sp?.Effects.Count == 1 && sp.Effects[0].BaseEffect.FormKey is { } fk ? c.Mod.MagicEffects.FirstOrDefault(x => x.FormKey == fk) : null;
        var s = fx?.VirtualMachineAdapter?.Scripts.FirstOrDefault(x => x.Name == QuestForm.PowerScript);
        return s == null ? null : (Arrays(s.Properties, sp!.EditorID ?? ""), sp!);
    }
    // give_ally: the call [IfAlive dead, the line, IfAlive, BringToPlayer, IfAlive, StartOther], then the sending away
    // [StopOther, IfAlive, SendHome], on one person and one ally quest whose one alias follows the player
    static JsonObject GiveAlly(Ctx c, List<Rw> rows, int i, Func<string, Bad> no, Func<FormKey, string, string> refName, string where)
    {
        if (i + 1 >= rows.Count || rows[i + 1].Op != QuestForm.Op.TeachSpell || Ally(c, rows[i].What) is not { } call || Ally(c, rows[i + 1].What) is not { } send)
            throw no($"{where}: an ally's call with no sending away");
        var cr = call.rows; var sr = send.rows;
        var who = cr.Count == 6 ? cr[0].What : FormKey.Null; var aq = cr.Count == 6 ? cr[5].What : FormKey.Null;
        bool ok = cr.Count == 6 && cr[0].Op == QuestForm.Op.IfAlive && cr[0].Num == 0 && cr[1].Op == QuestForm.Op.ShowMessage
            && cr[2] == new Rw(QuestForm.Op.IfAlive, who, 1) && cr[3] == new Rw(QuestForm.Op.BringToPlayer, who, 0) && cr[4] == new Rw(QuestForm.Op.IfAlive, who, 1)
            && cr[5].Op == QuestForm.Op.StartOther && sr.Count == 3 && sr[0] == new Rw(QuestForm.Op.StopOther, aq, 0)
            && sr[1] == new Rw(QuestForm.Op.IfAlive, who, 1) && sr[2] == new Rw(QuestForm.Op.SendHome, who, 0);
        var q = c.Mod.Quests.FirstOrDefault(x => x.FormKey == aq);
        if (!ok || q == null || q.Aliases.Count != 1 || q.Aliases[0].Name != QuestForm.AllyAlias || q.Aliases[0].ForcedReference.FormKey != who
            || q.Aliases[0].PackageData.Count != 1 || q.Aliases[0].Flags?.HasFlag(QuestAlias.Flag.Essential) == true)
            throw no($"{where}: an ally's powers that are not the call, the sending away and the ally's follow quest");
        return new JsonObject { ["do"] = "give_ally", ["ref"] = refName(who, where), ["call"] = call.sp.Name?.String, ["dismiss"] = send.sp.Name?.String };
    }

    static JsonObject Result(Ctx c, Rw r, Func<string, Bad> no, Func<string, FormKey, string> name, Func<FormKey, string> quest, Func<FormKey, string, string> refName, string where)
    {
        if (!ResultOf.TryGetValue(r.Op, out var w)) throw no($"{where}: op {r.Op} is no result");
        var j = new JsonObject { ["do"] = w };
        switch (w)
        {
            case "set_stage": j["stage"] = (int)r.Num; break;
            case "give_item" or "take_item": j["item"] = ItemWord(name, r.What); j["count"] = (int)r.Num; break;
            case "give_gold" or "take_gold": if (r.What != QuestForm.Gold) throw no($"{where}: gold that is not Gold001"); j["amount"] = (int)r.Num; break;
            case "set_number" or "add_number": j["number"] = name("number", r.What); j["value"] = r.Num == MathF.Round(r.Num) ? (int)r.Num : r.Num; break;
            case "join_faction" or "leave_faction" or "make_enemy" or "make_peace": j["faction"] = name("faction", r.What); break;
            case "teach_spell" or "forget_spell":
                if (!c.Mod.Spells.Any(x => x.FormKey == r.What) && c.Recs.GetValueOrDefault(r.What) is not ISpellGetter)
                    throw no($"{where}: spell {r.What} is neither ours nor of the load order");
                j["spell"] = name("spell", r.What); break;
            case "add_perk" or "remove_perk":
                if (!c.Mod.Perks.Any(x => x.FormKey == r.What)) throw no($"{where}: perk {r.What} is not ours");
                j["perk"] = name("perk", r.What); break;
            case "mark_on_map": j["ref"] = refName(r.What, where); break;
            case "set_bounty": j["faction"] = name("faction", r.What); j["amount"] = (int)r.Num; break;
            case "own_room": j["cell"] = r.What.ToString(); break;
            case "raise_skill":
                var si = (int)r.Num / 100;
                if (si >= QuestForm.SkillOrder.Length) throw no($"{where}: skill {si} is none of the form's");
                j["skill"] = QuestForm.SkillOrder[si]; j["by"] = (int)r.Num % 100; break;
            case "open_recipe":
                var co = c.Mod.ConstructibleObjects.FirstOrDefault(x => x.FormKey == r.What) ?? throw no($"{where}: recipe {r.What} is not ours");
                j["item"] = ItemWord(name, co.CreatedObject.FormKeyNullable ?? throw no($"{where}: a recipe that makes nothing"));
                j["at"] = QuestForm.BenchOf(co.WorkbenchKeyword.FormKeyNullable ?? FormKey.Null) ?? throw no($"{where}: a recipe at a bench that is none of the form's");
                j["needs"] = new JsonArray([.. (co.Items ?? []).Select(n => (JsonNode)new JsonObject
                    { ["item"] = ItemWord(name, n.Item.Item.FormKey), ["count"] = n.Item.Count })]);
                break;
            case "learn_ingredient": j["item"] = ItemWord(name, r.What); break;
            case "set_rank": j["faction"] = name("faction", r.What); j["rank"] = (int)r.Num; break;
            case "change_regard": j["ref"] = refName(r.What, where); j["by"] = (int)r.Num; break;
            case "switch_on" or "switch_off" or "lock_door" or "unlock_door" or "give_ownership": j["ref"] = refName(r.What, where); break;
            case "show_message":
                j["text"] = c.Mod.Messages.FirstOrDefault(m => m.FormKey == r.What)?.Description?.String ?? throw no($"{where}: message {r.What} is not ours"); break;
            case "speaker_hostile" or "character_menu": break;
            case "kill" or "bring_to_player": j["ref"] = refName(r.What, where); break;
            case "play_scene":
                j["scene"] = name("scene", r.What) is var sn && sn != r.What.ToString() ? sn : throw no($"{where}: scene {r.What} is no form's scene"); break;
            case "take_made_potion": throw no($"{where}: a made-potion guard out of its place");
            case "fight_to_yield":
                var fq = c.Mod.Quests.FirstOrDefault(x => x.FormKey == r.What) ?? throw no($"{where}: fight quest {r.What} is not ours");
                if (fq.Aliases.Count != 1 || fq.Aliases[0].Name != QuestForm.FightAlias || fq.Aliases[0].Flags?.HasFlag(QuestAlias.Flag.Essential) != true || fq.Priority != 90)
                    throw no($"{where}: {fq.EditorID} is no fight quest (one Essential alias, priority 90)");
                j["ref"] = refName(fq.Aliases[0].ForcedReference.FormKey, where); break;
            case "fade": j["to"] = r.Num switch { 1 => "black", 0 => "clear", _ => throw no($"{where}: a fade to {r.Num}") }; break;
            case "choice": throw no($"{where}: a choice out of a stage's rows");
            case "start_quest": j["quest"] = quest(r.What); j["stage"] = (int)r.Num; break;
        }
        return j;
    }

    /// A town scene's start (QuestForm.EventAliases, ActorDialogueNodes): the speakers, spot and reach from its two event
    /// aliases, the hours and reset hours from its Story Manager quest node.
    static JsonObject ActorDialogueStart(Ctx c, IQuestGetter q, List<IQuestAliasGetter> ev, int start, Func<FormKey, string, string> refName, Func<FormKey, string> questName, Func<string, Bad> no)
    {
        if (ev.Count != 2) throw no($"an Actor Dialogue quest with {ev.Count} event aliases");
        string Sig(IQuestAliasGetter a) => string.Join(";", a.Conditions.Select(x => $"{x.Data.GetType().Name}|{x.CompareOperator}|{((IConditionFloatGetter)x).ComparisonValue}|{x.Flags}|{x.Data.RunOnType}|{(x.Data as IGetIsReferenceConditionDataGetter)?.Target.Link.FormKey}{(x.Data as IGetDistanceConditionDataGetter)?.Target.Link.FormKey}"));
        if (Sig(ev[0]) != Sig(ev[1])) throw no("its two event aliases ask different things");
        var want = new[] { "R1", "R2" };
        for (var i = 0; i < 2; i++)
        {
            var f = ev[i].FindMatchingRefFromEvent!;
            var data = System.Text.Encoding.ASCII.GetString(BitConverter.GetBytes((ushort)(f.EventData ?? 0)));
            if (f.FromEvent?.Type != "ADIA" || data != want[i]) throw no($"event alias {ev[i].Name} is not the Actor Dialogue event's {want[i]}");
        }
        var cs = ev[0].Conditions;
        var shape = cs.Select(x => x.Data.GetType().Name.Replace("ConditionData", "").Replace("Binary", "").Replace("Overlay", "")).ToList();
        string[] expect = ["GetIsReference", "GetIsReference", "GetDistance", "GetSleeping", "IsInScene", "HasLoaded3D"];
        if (!shape.SequenceEqual(expect)) throw no($"event alias conditions {string.Join(",", shape)}, not a town scene's");
        var speakers = new JsonArray([.. cs.Take(2).Select(x => (JsonNode)refName(((IGetIsReferenceConditionDataGetter)x.Data).Target.Link.FormKey, "a town scene's speaker"))]);
        var spot = refName(((IGetDistanceConditionDataGetter)cs[2].Data).Target.Link.FormKey, "a town scene's spot");
        var reach = (int)((IConditionFloatGetter)cs[2]).ComparisonValue;
        var node = c.Mod.StoryManagerQuestNodes.SingleOrDefault(n => n.Quests.Any(x => x.Quest.FormKey == q.FormKey)) ?? throw no("no Story Manager quest node starts it");
        if (node.Quests.Count != 1) throw no($"its node {node.EditorID} holds {node.Quests.Count} quests");
        var hours = new JsonArray(0, 24);
        var times = node.Conditions.Where(x => x.Data is IGetCurrentTimeConditionDataGetter).Select(x => (int)((IConditionFloatGetter)x).ComparisonValue).ToList();
        var stages = node.Conditions.Where(x => x.Data is IGetStageConditionDataGetter).ToList();
        if (node.Conditions.Count != times.Count + stages.Count || times.Count == 1 || times.Count % 2 != 0) throw no($"its node {node.EditorID}'s conditions are not a scene's hours and another quest's stage");
        // one run [from, to), or several in a day: from the first's start, each gap as (t < its end OR t >= the next's start), to the last's end
        if (times.Count >= 2) hours = new JsonArray([.. times.Select(t => (JsonNode)t)]);
        var j = new JsonObject { ["by"] = "actor_dialogue", ["stage"] = start, ["speakers"] = speakers, ["spot"] = spot, ["reach"] = reach,
            ["hours"] = hours, ["reset_hours"] = (int)(node.Quests[0].HoursUntilReset ?? 0) };
        if (stages.Count > 0)
            j["when"] = new JsonArray([.. stages.Select(x =>
            {
                var g = (IGetStageConditionDataGetter)x.Data; var v = (int)((IConditionFloatGetter)x).ComparisonValue;
                var (isw, not) = x.CompareOperator switch
                {
                    CompareOperator.EqualTo => ("stage_is", false), CompareOperator.NotEqualTo => ("stage_is", true),
                    CompareOperator.GreaterThanOrEqualTo => ("stage_at_least", false), CompareOperator.LessThan => ("stage_at_least", true),
                    var o => throw no($"its node {node.EditorID}: GetStage {o}"),
                };
                var w = new JsonObject { ["is"] = isw, ["quest"] = questName(g.Quest.Link.FormKey), ["stage"] = v };
                if (not) w["not"] = true;
                return (JsonNode)w;
            })]);
        return j;
    }

    static JsonObject Condition(Ctx c, IConditionGetter cd, Func<string, Bad> no, Func<string, FormKey, string> name, Func<FormKey, string> quest, Func<FormKey, string, string> refName, string where)
    {
        if (cd is not IConditionFloatGetter f || (cd.Flags & Mutagen.Bethesda.Skyrim.Condition.Flag.OR) != 0) throw no($"{where}: a condition that is not one plain test");
        var op = f.CompareOperator; var v = f.ComparisonValue; var d = cd.Data;
        bool onPlayer = d.RunOnType == Mutagen.Bethesda.Skyrim.Condition.RunOnType.Reference && d.Reference.FormKey == QuestForm.Player;
        FormKey OnRef() => d.RunOnType == Mutagen.Bethesda.Skyrim.Condition.RunOnType.Reference ? d.Reference.FormKey : throw no($"{where}: {d.GetType().Name} not on a reference");
        // (the word, whether it is negated) from the operator against the positive one and its negation
        bool Neg(CompareOperator pos) => op == pos ? false : op == QuestForm.Negate(pos) ? true : throw no($"{where}: {d.GetType().Name} {op} {v}");
        JsonObject J(string w, bool not, params (string k, JsonNode? v)[] kv)
        {
            var j = new JsonObject { ["is"] = w };
            foreach (var (k, x) in kv) j[k] = x;
            if (not) j["not"] = true;
            return j;
        }
        void Player() { if (!onPlayer) throw no($"{where}: {d.GetType().Name} not on the player"); }
        switch (d)
        {
            case IGetStageConditionDataGetter g:
                if (op is CompareOperator.EqualTo or CompareOperator.NotEqualTo) return J("stage_is", op != CompareOperator.EqualTo, ("quest", quest(g.Quest.Link.FormKey)), ("stage", (int)v));
                return J("stage_at_least", Neg(CompareOperator.GreaterThanOrEqualTo), ("quest", quest(g.Quest.Link.FormKey)), ("stage", (int)v));
            case IGetStageDoneConditionDataGetter g:
                if (v != 1) throw no($"{where}: GetStageDone against {v}");
                return J("stage_done", Neg(CompareOperator.EqualTo), ("quest", quest(g.Quest.Link.FormKey)), ("stage", g.Stage));
            case IGetGlobalValueConditionDataGetter g:
                var ops = new Dictionary<CompareOperator, string> { [CompareOperator.EqualTo] = "=", [CompareOperator.NotEqualTo] = "!=", [CompareOperator.LessThan] = "<",
                    [CompareOperator.LessThanOrEqualTo] = "<=", [CompareOperator.GreaterThan] = ">", [CompareOperator.GreaterThanOrEqualTo] = ">=" };
                return J("number_compare", false, ("number", name("number", g.Global.Link.FormKey)), ("op", ops[op]), ("value", v == MathF.Round(v) ? (int)v : v));
            case IGetInFactionConditionDataGetter g:
                Player(); if (v != 1) throw no($"{where}: GetInFaction against {v}");
                return J("in_faction", Neg(CompareOperator.EqualTo), ("faction", name("faction", g.Faction.Link.FormKey)));
            case IGetFactionRankConditionDataGetter g:
                Player(); return J("rank_at_least", Neg(CompareOperator.GreaterThanOrEqualTo), ("faction", name("faction", g.Faction.Link.FormKey)), ("rank", (int)v));
            case IGetItemCountConditionDataGetter g:
                Player();
                if (g.ItemOrList.Link.FormKey == QuestForm.Gold) return J("gold_at_least", Neg(CompareOperator.GreaterThanOrEqualTo), ("gold", (int)v));
                return J("item_count_at_least", Neg(CompareOperator.GreaterThanOrEqualTo), ("item", ItemWord(name, g.ItemOrList.Link.FormKey)), ("count", (int)v));
            case IGetActorValueConditionDataGetter g:
                Player();
                var sk = QuestForm.SkillName(g.ActorValue);
                if (QuestForm.Skill(sk) != g.ActorValue) throw no($"{where}: actor value {g.ActorValue} is no skill");
                return J("skill_at_least", Neg(CompareOperator.GreaterThanOrEqualTo), ("skill", sk), ("value", (int)v));
            case IGetDeadConditionDataGetter:
                var who = refName(OnRef(), where);
                if (v == 0) return J("alive", Neg(CompareOperator.EqualTo), ("ref", who));
                if (v == 1) return J("dead", Neg(CompareOperator.EqualTo), ("ref", who));
                throw no($"{where}: GetDead against {v}");
            case IGetIsReferenceConditionDataGetter g:
                if (v != 1) throw no($"{where}: GetIsReference against {v}");
                return J("speaker_is", Neg(CompareOperator.EqualTo), ("ref", refName(g.Target.Link.FormKey, where)));
            case IGetRelationshipRankConditionDataGetter g:
                if (g.TargetNpc.Link.FormKey != QuestForm.Player) throw no($"{where}: a regard not toward the player");
                return J("regard_at_least", Neg(CompareOperator.GreaterThanOrEqualTo), ("ref", refName(OnRef(), where)), ("value", (int)v));
            case IGetIsRaceConditionDataGetter g:
                Player(); if (v != 1) throw no($"{where}: GetIsRace against {v}");
                return J("race_is", Neg(CompareOperator.EqualTo), ("value", name("race", g.Race.Link.FormKey)));
            case IGetIsSexConditionDataGetter g:
                Player(); if (v != 1) throw no($"{where}: GetIsSex against {v}");
                return J("sex_is", Neg(CompareOperator.EqualTo), ("value", g.MaleFemaleGender == MaleFemaleGender.Female ? "female" : "male"));
            case IGetTalkedToPCConditionDataGetter:
                if (v == 1) return J("spoken_before", Neg(CompareOperator.EqualTo));
                if (v == 0) return J("not_spoken_before", Neg(CompareOperator.EqualTo));
                throw no($"{where}: GetTalkedToPC against {v}");
            default: throw no($"{where}: condition {d.GetType().Name} is outside the form's vocabulary");
        }
    }
}
