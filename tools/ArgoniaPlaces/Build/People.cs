// People: the plan's actor bases, placed actors, packages, factions and services (tools/places/people.py says how
// and why each is built the way Skyrim.esm's towns do it). Nothing levelled reaches the plugin: an actor base gets a
// fixed level, and every levelled list in its inventory, its outfit or a merchant chest is flattened to fixed items.
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Strings;
using Noggog;

static class People
{
    // A linked ref row {ref, keyword}: the keyword (a KYWD key) when it has one, as the Creation Kit's Linked Ref tab.
    static LinkedReferences Link(System.Text.Json.JsonElement l)
    {
        var lr = new LinkedReferences(); lr.Reference.SetTo(C.Fk(l.GetProperty("ref").GetString()!));
        if (l.TryGetProperty("keyword", out var kw) && kw.GetString() is { Length: > 0 } k) lr.KeywordOrReference.SetTo(C.Fk(k));
        return lr;
    }

    static ILinkCache? cache;
    public static ILinkCache Cache => cache ??= C.Cache(Write.Masters);

    static P3Float P(JsonElement e) => new((float)e[0].GetDouble(), (float)e[1].GetDouble(), (float)e[2].GetDouble());
    static string? S(JsonElement e, string k) => e.TryGetProperty(k, out var v) && v.ValueKind == JsonValueKind.String ? v.GetString() : null;

    static T Resolve<T>(Write.Ctx ctx, string key) where T : class, IMajorRecordGetter
    {
        var fk = C.Fk(key);
        if (fk.ModKey == ctx.Mod.ModKey) throw new InvalidDataException($"{key} is ours: not a source");
        if (Cache.TryResolve<T>(fk, out var r)) return r;
        return (T)ctx.Fc.Plugin(fk.ModKey.FileName).EnumerateMajorRecords<T>().First(x => x.FormKey == fk);
    }

    /// Native law's Owing in the guards' arrest dialogue: an INFO of ours in our "go to jail" topic (CrimeTalk's twin
    /// of vanilla's DGCrimeGoToJail), first in it and said only by a guard of this crime faction, whose prompt names the Owing and
    /// which runs vanilla's own compiled fragment of the line it stands for (Winterhold's: the guard's crime faction's
    /// SendPlayerToJail(false, true), the player keeping their belongings). Records only: no script of ours.
    static void OwingLine(Write.Ctx ctx, FormKey crime, JsonElement ow)
    {
        var mod = ctx.Mod;
        var topicKey = CrimeTalk.Topic(ctx, C.Fk(S(ow, "topic")!));
        if (!mod.DialogTopics.TryGetValue(topicKey, out var topic))
        {
            topic = Cache.Resolve<IDialogTopicGetter>(topicKey).DeepCopy();
            topic.Responses.Clear();   // the override carries our INFOs alone; vanilla's stay vanilla's
            mod.DialogTopics.Add(topic);
        }
        var line = Cache.Resolve<IDialogResponsesGetter>(C.Fk(S(ow, "line")!));
        var info = new DialogResponses(C.Fk(S(ow, "info")!), C.Rel)
        {
            Flags = new DialogResponseFlags(), Prompt = new TranslatedString(Language.English, S(ow, "prompt")),
            VirtualMachineAdapter = (line.VirtualMachineAdapter as IDialogResponsesAdapterGetter)?.DeepCopy(),
        };
        info.Responses.Add(new DialogResponse { Text = new TranslatedString(Language.English, S(ow, "reply")), ResponseNumber = 1, Emotion = Emotion.Neutral });
        var inFaction = new GetInFactionConditionData();
        inFaction.Faction.Link.SetTo(crime);
        info.Conditions.Add(new ConditionFloat { CompareOperator = CompareOperator.EqualTo, ComparisonValue = 1, Data = inFaction });
        topic.Responses.Insert(0, info);
    }

    /// Native law's resist: an INFO of ours first in our resist topic (CrimeTalk's twin of DGCrimeResistArrest), said only by a guard
    /// of this crime faction, Goodbye as vanilla's resist lines, running TIF_ARG_NoSurrender at its start (as vanilla's
    /// run theirs) with Guards the place's guard faction: the guard's SetPlayerResistingArrest(), and that faction made
    /// the player's enemy, so the guards take no surrender.
    static void ResistLine(Write.Ctx ctx, FormKey crime, JsonElement rs)
    {
        var mod = ctx.Mod;
        var topicKey = CrimeTalk.Topic(ctx, C.Fk(S(rs, "topic")!));
        if (!mod.DialogTopics.TryGetValue(topicKey, out var topic))
        {
            topic = Cache.Resolve<IDialogTopicGetter>(topicKey).DeepCopy();
            topic.Responses.Clear();   // the override carries our INFOs alone; vanilla's stay vanilla's
            mod.DialogTopics.Add(topic);
        }
        var script = S(rs, "script")!;
        var props = JsonSerializer.SerializeToElement(new[] { new Dictionary<string, object> { ["name"] = script, ["props"] = new object[]
        {
            new { name = "Guards", type = "object", value = S(rs, "guards")! },
        } } });
        var vm = C.Vmad(props);
        var ad = new DialogResponsesAdapter { Version = vm.Version, ObjectFormat = vm.ObjectFormat };
        ad.Scripts.AddRange(vm.Scripts);
        ad.ScriptFragments = new ScriptFragments { FileName = script, OnBegin = new ScriptFragment { ScriptName = script, FragmentName = "Fragment_0" } };
        var info = new DialogResponses(C.Fk(S(rs, "info")!), C.Rel)
        {
            Flags = new DialogResponseFlags { Flags = DialogResponses.Flag.Goodbye }, VirtualMachineAdapter = ad,
        };
        info.Responses.Add(new DialogResponse { Text = new TranslatedString(Language.English, S(rs, "reply")), ResponseNumber = 1, Emotion = Emotion.Anger, EmotionValue = 50 });
        var inFaction = new GetInFactionConditionData();
        inFaction.Faction.Link.SetTo(crime);
        info.Conditions.Add(new ConditionFloat { CompareOperator = CompareOperator.EqualTo, ComparisonValue = 1, Data = inFaction });
        topic.Responses.Insert(0, info);
    }

    /// A templated package's "Unlock On Arrival": its inputs carry no names (the template holds them), so the input is
    /// found by the template's name for its key and read in the package's own data. Null when it has no such input.
    public static bool? UnlockOnArrival(IPackageGetter p, Mutagen.Bethesda.Plugins.Cache.ILinkCache cache)
    {
        var names = p.Data.Where(kv => !string.IsNullOrEmpty(kv.Value.Name)).ToDictionary(kv => kv.Key, kv => kv.Value.Name!);
        if (!p.PackageTemplate.IsNull && cache.TryResolve<IPackageGetter>(p.PackageTemplate.FormKey, out var tpl))
            foreach (var (key, d) in tpl.Data) if (!string.IsNullOrEmpty(d.Name)) names.TryAdd(key, d.Name!);
        bool? got = null;
        foreach (var (key, d) in p.Data)
            if (d is IPackageDataBoolGetter b && names.TryGetValue(key, out var n) && n.Contains("Unlock", StringComparison.OrdinalIgnoreCase))
                got = (got ?? false) || b.Data;
        return got;
    }

    /// unlockread <plugin> <key...>: each package's Unlock On Arrival as the read-back reads it (the tests read vanilla's).
    public static int UnlockRead(string plugin, string[] keys)
    {
        var mod = C.Open(plugin);
        foreach (var k in keys)
        {
            var p = mod.Packages.RecordCache.TryGetValue(C.Fk(k), out var own) ? own : Cache.Resolve<IPackageGetter>(C.Fk(k));
            Console.WriteLine($"{k} {p.EditorID} unlock_on_arrival={UnlockOnArrival(p, Cache)?.ToString().ToLowerInvariant() ?? "none"}");
        }
        return 0;
    }

    public static void Build(Write.Ctx ctx, string pid, JsonElement people, Dictionary<string, PlacedObject> refs, Dictionary<string, Cell> interiors)
    {
        var mod = ctx.Mod;
        var cf = people.GetProperty("crime_faction");
        var crime = new Faction(C.Fk(cf.GetProperty("fk").GetString()!), C.Rel)
        {
            EditorID = cf.GetProperty("edid").GetString(),
            Name = new TranslatedString(Language.English, cf.GetProperty("name").GetString()),
            // vanilla's hold crime factions (CrimeFactionRift, CrimeFactionWhiterun, CrimeFactionFalkreath): these flags and values
            Flags = Faction.FactionFlag.TrackCrime | Faction.FactionFlag.CrimeGoldUseDefaults | Faction.FactionFlag.CanBeOwner,
            CrimeValues = new CrimeValues { Arrest = true, AttackOnSight = true, Murder = 1000, Assault = 40, Trespass = 5, Pickpocket = 25, StealMult = 0.5f, Escape = 100, Werewolf = 1000 },
        };
        // a place with a sentence (the plan's `jail`, tools/places/people.py): JAIL the exterior prison marker (its teleport
        // leads to the one where the sentence is served: the jail's cell, or the Owing's work spot), WAIT the same
        // marker, STOL the stolen goods chest; a jail also PLCN the player's inventory chest and JOUT the jail outfit;
        // a place with neither fines only
        if (cf.TryGetProperty("jail", out var jail) && jail.ValueKind == JsonValueKind.Object)
        {
            crime.ExteriorJailMarker.SetTo(C.Fk(jail.GetProperty("exterior").GetString()!));
            crime.FollowerWaitMarker.SetTo(C.Fk(jail.GetProperty("wait").GetString()!));
            crime.StolenGoodsContainer.SetTo(C.Fk(jail.GetProperty("stolen").GetString()!));
            if (S(jail, "inventory") is { } inv) crime.PlayerInventoryContainer.SetTo(C.Fk(inv));
            if (S(jail, "outfit") is { } jo) crime.JailOutfit.SetTo(C.Fk(jo));
            if (jail.TryGetProperty("talk", out var tk) && tk.ValueKind == JsonValueKind.Object)
                CrimeTalk.Law(ctx, tk.GetProperty("law").GetString()!, tk.GetProperty("words"));
            if (jail.TryGetProperty("owing", out var ow) && ow.ValueKind == JsonValueKind.Object) OwingLine(ctx, crime.FormKey, ow);
            if (jail.TryGetProperty("resist", out var rs) && rs.ValueKind == JsonValueKind.Object) ResistLine(ctx, crime.FormKey, rs);
        }
        // our traders' and trainers' own service lines (ServiceTalk), once per plugin when a place has either
        var talkFactions = new[] { ServiceTalk.BarterFaction, ServiceTalk.TrainFaction }.Select(id => $"{mod.ModKey.FileName}:{id:X6}").ToHashSet();
        if (people.TryGetProperty("npcs", out var allNpcs) && allNpcs.EnumerateArray().Any(n => n.TryGetProperty("factions", out var fs)
                && fs.EnumerateArray().Any(f => talkFactions.Contains(f.GetProperty("faction").GetString()!))))
            ServiceTalk.Frame(ctx, Cache, people.GetProperty("service_talk"));
        mod.Factions.Add(crime);

        // the merchant chests' cell: an interior no door reaches (vanilla keeps them in such cells or under floors)
        Cell? chests = null;
        if (people.TryGetProperty("chest_cell", out var cc) && cc.ValueKind == JsonValueKind.Object)
        {
            chests = new Cell(C.Fk(cc.GetProperty("fk").GetString()!), C.Rel) { EditorID = cc.GetProperty("edid").GetString(), Flags = Cell.Flag.IsInteriorCell };
            chests.LightingTemplate.SetTo(C.Fk(cc.GetProperty("light").GetString()!));
            Write.AddInterior(mod, chests);
        }
        foreach (var c in people.GetProperty("containers").EnumerateArray())
        {
            var src = Resolve<IContainerGetter>(ctx, c.GetProperty("from").GetString()!);
            var o = (Container)src.Duplicate(C.Fk(c.GetProperty("fk").GetString()!));
            o.EditorID = c.GetProperty("edid").GetString();
            o.VirtualMachineAdapter = null;
            o.Flags |= Container.Flag.Respawns;  // a merchant's stock restocks, as vanilla merchant chests do
            if (c.TryGetProperty("items", out var list) && list.ValueKind == JsonValueKind.Array)  // a stocked place: its trader row
                o.Items = new ExtendedList<ContainerEntry>(list.EnumerateArray().Select(e => Stock.Entry(ctx, e)));
            else Flatten(o.Items);
            // stock a hearing changes for good: a one-entry list at level 1 whose chance of none is a global the hearing
            // sets, as Skyrim gates Eorlund's Skyforge steel (VendorEorlundSkyforgeSteelSet, CompanionsGearChanceNone)
            if (c.TryGetProperty("gated", out var gated))
                foreach (var g in gated.EnumerateArray())
                {
                    var gl = g.GetProperty("global");
                    var glob = new GlobalShort(C.Fk(gl.GetProperty("fk").GetString()!), C.Rel) { EditorID = gl.GetProperty("edid").GetString(), Data = (short)gl.GetProperty("value").GetDouble() };
                    mod.Globals.Add(glob);
                    var li = new LeveledItem(C.Fk(g.GetProperty("fk").GetString()!), C.Rel) { EditorID = g.GetProperty("edid").GetString(), Entries = new() };
                    li.Global.SetTo(glob.FormKey);
                    li.Entries.Add(new LeveledItemEntry { Data = new LeveledItemEntryData { Level = 1, Count = (short)g.GetProperty("count").GetInt32(), Reference = new FormLink<IItemGetter>(ctx.Link(g.GetProperty("item").GetString()!)) } });
                    mod.LeveledItems.Add(li);
                    o.Items ??= new ExtendedList<ContainerEntry>();
                    o.Items.Add(new ContainerEntry { Item = new ContainerItem { Item = new FormLink<IItemGetter>(li.FormKey), Count = 1 } });
                }
            ctx.Localize(o);
            mod.Containers.Add(o);
        }
        // markers: XMarkerHeadings at routine stops, patrol chains, merchant chests
        foreach (var m in people.GetProperty("markers").EnumerateArray())
        {
            var o = new PlacedObject(C.Fk(m.GetProperty("fk").GetString()!), C.Rel) { MajorRecordFlagsRaw = 0x400 };
            o.Base.SetTo(ctx.Link(m.GetProperty("base").GetString()!));
            o.Placement = new Placement { Position = P(m.GetProperty("pos")), Rotation = P(m.GetProperty("rot")) };
            if (m.TryGetProperty("linked", out var ln))
                foreach (var l in ln.EnumerateArray()) o.LinkedReferences.Add(Link(l));
            refs[C.Key(o.FormKey)] = o;
            var space = m.GetProperty("space").GetString()!;
            if (space == "__chests__") chests!.Persistent.Add(o);
            else if (space == "exterior") C.World(mod.Worldspaces, WorldEdid, mod.ModKey.FileName).TopCell!.Persistent.Add(o);
            else interiors[space].Persistent.Add(o);
        }
        foreach (var f in people.GetProperty("factions").EnumerateArray())
        {
            var fa = new Faction(C.Fk(f.GetProperty("fk").GetString()!), C.Rel)
            {
                EditorID = f.GetProperty("edid").GetString(),
                Name = new TranslatedString(Language.English, f.GetProperty("name").GetString()),
            };
            // a faction's relations (a hostile place's town faction: Ally to itself, as BanditFaction is)
            if (f.TryGetProperty("relations", out var rels))
                foreach (var r in rels.EnumerateArray())
                    fa.Relations.Add(new Relation { Target = new FormLink<IRelatableGetter>(C.Fk(r.GetProperty("faction").GetString()!)),
                        Reaction = Enum.Parse<CombatReaction>(r.GetProperty("reaction").GetString()!) });
            if (f.TryGetProperty("vendor", out var v))
            {
                fa.Flags |= Faction.FactionFlag.Vendor;
                fa.VendorValues = new VendorValues
                {
                    StartHour = (ushort)v.GetProperty("start").GetInt32(), EndHour = (ushort)v.GetProperty("end").GetInt32(), Radius = 0,
                    OnlyBuysStolenItems = v.GetProperty("stolen_only").GetBoolean(),
                    // the list is what it does NOT trade (VendorItemsMisc on a general-goods vendor, as Belethor's)
                    NotSellBuy = v.TryGetProperty("not_sell_buy", out var nsb) && nsb.GetBoolean(),
                };
                fa.VendorBuySellList.SetTo(C.Fk(v.GetProperty("list").GetString()!));
                fa.MerchantContainer.SetTo(C.Fk(v.GetProperty("chest").GetString()!));
                // where it trades (PLVD), as all 145 of Skyrim.esm's vendor factions name it: a shop's room
                // (ServicesWhiterunBelethorsGoods: LocationCell), a stall's work marker within VENV's radius
                // (ServicesRiverwoodAlvor: LocationTarget, 256), else near the trader (NearSelf); none, and the
                // trader is never at his trade, so never trades
                if (v.TryGetProperty("where", out var w))
                {
                    if (w.TryGetProperty("cell", out var cell))
                        fa.VendorLocation = new LocationTargetRadius { Target = new LocationCell { Link = new FormLink<ICellGetter>(interiors[cell.GetString()!].FormKey) } };
                    else if (w.TryGetProperty("ref", out var at))
                    {
                        var t = new LocationTarget(); t.Link.SetTo(C.Fk(at.GetString()!));
                        fa.VendorLocation = new LocationTargetRadius { Target = t };
                        fa.VendorValues.Radius = (ushort)w.GetProperty("radius").GetInt32();
                    }
                    else
                    {
                        var near = new LocationFallback();
                        var tp = typeof(LocationFallback).GetProperty("Type")!;
                        tp.SetValue(near, Enum.Parse(tp.PropertyType, "NearSelf"));
                        fa.VendorLocation = new LocationTargetRadius { Target = near };
                        fa.VendorValues.Radius = (ushort)w.GetProperty("near_self").GetInt32();
                    }
                }
            }
            // a faction that owns a room (a household's, a shop's vendor faction) can be an owner, as Skyrim.esm's
            // RiverwoodAlvorsHouseFaction (DATA 0x8000) and our crime factions
            if (fa.Flags.HasFlag(Faction.FactionFlag.Vendor) || (fa.EditorID ?? "").Contains("_Household_"))
            {
                fa.Flags |= Faction.FactionFlag.CanBeOwner;
                // and carries crime values and vendor values as all 66 of Skyrim.esm's house factions do
                // (RiverwoodAlvorsHouseFaction: CRVA arrest 1, attack on sight 1, the rest 0; VENV all 0)
                fa.CrimeValues ??= new CrimeValues { Arrest = true, AttackOnSight = true };
                fa.VendorValues ??= new VendorValues();
            }
            mod.Factions.Add(fa);
        }
        // packages: copies of the vanilla templated package of each kind, our schedule and place
        foreach (var p in people.GetProperty("packages").EnumerateArray())
        {
            var src = Resolve<IPackageGetter>(ctx, p.GetProperty("from").GetString()!);
            var k = (Package)src.Duplicate(C.Fk(p.GetProperty("fk").GetString()!));
            k.EditorID = p.GetProperty("edid").GetString();
            k.OwnerQuest.Clear(); k.Conditions.Clear();
            k.ScheduleHour = (sbyte)p.GetProperty("hour").GetInt32();
            k.ScheduleDurationInMinutes = p.GetProperty("minutes").GetInt32();
            var kind = p.GetProperty("kind").GetString();
            // a keeper or worker opens their own door when they arrive, as 91% of Skyrim's eat packages and every
            // shop-service package do (town-life.md rule 32): the template's "Unlock On Arrival" input set true
            // every shop's open door rests on it, so a template without the input stops the build
            if (kind is "work" or "wander" or "eat" or "sandbox")
            {
                if (!Cache.TryResolve<IPackageGetter>(k.PackageTemplate.FormKey, out var tpl))
                    throw new InvalidDataException($"package {k.EditorID} ({p.GetProperty("from").GetString()}): its template {C.Key(k.PackageTemplate.FormKey)} does not resolve, so its Unlock On Arrival cannot be set");
                var set = 0;
                foreach (var (key, d) in tpl.Data)
                    if ((d.Name ?? "").Contains("Unlock", StringComparison.OrdinalIgnoreCase) && k.Data.TryGetValue(key, out var mine) && mine is PackageDataBool ub)
                    { ub.Data = true; set++; }
                if (set == 0)
                    throw new InvalidDataException($"package {k.EditorID} ({p.GetProperty("from").GetString()}): its template {tpl.EditorID ?? C.Key(tpl.FormKey)} has no Unlock On Arrival input, so the keeper's door would never open");
            }
            // a shop's keeper who lives elsewhere opens it at the hour whether or not the room is loaded (the flag
            // Lucan's trading package carries): the arrival step alone runs only for a keeper the engine processes
            if (p.TryGetProperty("unlock_at_start", out var uas) && uas.ValueKind == JsonValueKind.True)
                k.Flags |= Package.Flag.UnlockDoorsAtPackageStart;
            if (p.TryGetProperty("location", out var loc))
            {
                var at = C.Fk(loc.GetProperty("ref").GetString()!);
                var target = new LocationTarget(); target.Link.SetTo(at);
                foreach (var d in k.Data.Values.OfType<PackageDataLocation>().Take(1))
                    d.Location = new LocationTargetRadius { Target = target, Radius = (uint)loc.GetProperty("radius").GetInt32() };
                if (kind == "sleep")  // the bed: the Sleep template's specific-reference target
                    foreach (var d in k.Data.Values.OfType<PackageDataTarget>())
                        if (d.Target is PackageTargetSpecificReference sr) sr.Reference.SetTo(at);
            }
            if (p.TryGetProperty("target_linked", out var tl) && tl.GetBoolean())  // vanilla patrols: the actor's own linked ref, no keyword
                foreach (var d in k.Data.Values.OfType<PackageDataTarget>().Take(1))
                {
                    var t = new PackageTargetLinkedReference();
                    // a drawn way's leg: the actor's linked ref under that leg's keyword (LinkCustomNN) starts its chain
                    if (S(p, "link_keyword") is { } kw) t.Keyword.SetTo(C.Fk(kw));
                    d.Target = t;
                }
            else if (S(p, "target") is { } tgt)
                foreach (var d in k.Data.Values.OfType<PackageDataTarget>().Take(1))
                {
                    var sr = new PackageTargetSpecificReference(); sr.Reference.SetTo(C.Fk(tgt));
                    d.Target = sr;
                }
            // nothing of the vanilla town may remain: no link to a vanilla placed ref or cell
            var stale = k.EnumerateFormLinks().Where(l => l.FormKey.ModKey != mod.ModKey && (l.Type == typeof(IPlacedGetter) || l.Type == typeof(ICellGetter) || l.Type == typeof(IPlacedObjectGetter))).ToList();
            if (stale.Count > 0) throw new InvalidDataException($"package {k.EditorID} still links {string.Join(", ", stale.Select(l => C.Key(l.FormKey)))}");
            mod.Packages.Add(k);
        }
        var classes = new Dictionary<string, JsonElement>();
        foreach (var c in people.GetProperty("classes").EnumerateArray()) classes[c.GetProperty("fk").GetString()!] = c;
        // actor bases
        foreach (var n in people.GetProperty("npcs").EnumerateArray())
        {
            var src = Resolve<INpcGetter>(ctx, n.GetProperty("from").GetString()!);
            // a base templated straight on a levelled list cannot be built; one that scales further up its template chain is
            // built and listed by the read-back (Dump.cs), so `check` names it
            if (!src.Template.IsNull && Cache.TryResolve<ILeveledNpcGetter>(src.Template.FormKey, out _))
                throw new InvalidDataException($"{n.GetProperty("id")}: base_from {C.Key(src.FormKey)} is templated on a levelled list (decision 0035)");
            var o = (Npc)src.Duplicate(C.Fk(n.GetProperty("fk").GetString()!));
            o.EditorID = n.GetProperty("edid").GetString();
            o.Name = new TranslatedString(Language.English, n.GetProperty("name").GetString());
            // the short name the game shows in subtitles and talk: the source's only where it is the end of our name (a
            // title before it: Dockmaster Mexhira, Mexhira), else none, so the game shows our name (a source's "Neebu"
            // spoke under Heem-Jasa's lines at Teel-Fen Weir)
            var shown = n.GetProperty("name").GetString()!;
            if (o.ShortName?.String is { } sh && !(sh.Length > 0 && shown.EndsWith(" " + sh, StringComparison.Ordinal))) o.ShortName = null;
            o.VirtualMachineAdapter = n.TryGetProperty("scripts", out var scs) && scs.GetArrayLength() > 0 ? C.Vmad(scs) : null;
            if (S(n, "voice") is { } vk) o.Voice.SetTo(C.Fk(vk));
            else if (S(n, "voice_list") is { } vl) o.Voice.SetTo(RentVoice(src, C.Fk(vl)));
            else o.Voice.SetTo(OwnVoice(src, n.GetProperty("id").GetString()!, S(n, "voice_type")));
            o.Configuration.Flags |= NpcConfiguration.Flag.Unique;
            // a person, never a character-creation preset: the Creation Kit bakes no face for a preset (the source's
            // presets, copied as people, came out with none)
            o.Configuration.Flags &= ~NpcConfiguration.Flag.IsCharGenFacePreset;
            // nobody is essential or protected (decision 0035, Mortality in the quest builder): a source base's flags are
            // not ours (King of the Murkmire's base made Helstrom's Nesh-Deeka unkillable, so MN05's death ending never came)
            o.Configuration.Flags &= ~(NpcConfiguration.Flag.Essential | NpcConfiguration.Flag.Protected);
            o.Configuration.Level = new NpcLevel { Level = (short)n.GetProperty("level").GetInt32() };
            o.Packages.Clear();
            foreach (var pk in n.GetProperty("packages").EnumerateArray()) o.Packages.Add(new FormLink<IPackageGetter>(C.Fk(pk.GetString()!)));
            o.Factions.Clear();
            foreach (var f in n.GetProperty("factions").EnumerateArray())
                o.Factions.Add(new RankPlacement { Faction = new FormLink<IFactionGetter>(ctx.Link(f.GetProperty("faction").GetString()!)), Rank = (sbyte)f.GetProperty("rank").GetInt32() });
            // a hostile place's fighters keep no crime faction, as Skyrim's bandits (EncBandit00Template: none)
            if (n.TryGetProperty("crime", out var cr) && cr.ValueKind == JsonValueKind.False) o.CrimeFaction.Clear();
            else o.CrimeFaction.SetTo(crime.FormKey);
            // a hostile place's fighters (the person row's aggression "aggressive"): VeryAggressive and Foolhardy, as
            // Skyrim's bandits (EncBandit00Template), whose BanditFaction has no relation to the player: Aggressive alone
            // attacks only enemies, so a stranger the faction is neutral to walks among them unharmed
            // the source base gives only looks and voice: its factions, packages and scripts are ours above, and its
            // AI data and faction template are ours here, never a template's (a monster mod's soldier base came VeryAggressive)
            // and its name and base flags (Unique, Essential) are ours too: a template's Base Data would show the template's
            // name in the game (a person of ours came out as the shared stand-in base's "Darilik")
            o.Configuration.TemplateFlags &= ~(NpcConfiguration.TemplateFlag.AIData | NpcConfiguration.TemplateFlag.Factions
                | NpcConfiguration.TemplateFlag.AIPackages | NpcConfiguration.TemplateFlag.Script | NpcConfiguration.TemplateFlag.BaseData);
            if (S(n, "aggression") == "aggressive")
            {
                o.AIData.Aggression = Aggression.VeryAggressive;
                o.AIData.Confidence = Confidence.Foolhardy;
                // a camp's watch challenges a stranger at range (warn, warn or attack, attack), as Mistwatch's outdoor
                // guards; the row's aggro_radius [warn, warn or attack, attack], else none (a bandit falls on sight)
                if (n.TryGetProperty("aggro_radius", out var ar) && ar.ValueKind == JsonValueKind.Array)
                {
                    o.AIData.AggroRadiusBehavior = true;
                    o.AIData.Warn = (uint)ar[0].GetInt32(); o.AIData.WarnOrAttack = (uint)ar[1].GetInt32(); o.AIData.Attack = (uint)ar[2].GetInt32();
                }
            }
            else if (n.TryGetProperty("fights", out var fi) && fi.ValueKind == JsonValueKind.False)
            {
                // a hostile place's people who do not fight (paid workers of the camp): Skyrim's captive's settings,
                // Unaggressive, Cowardly (they flee a fight), helping nobody; no crime faction, so they report nothing
                o.AIData.Aggression = Aggression.Unaggressive;
                o.AIData.Confidence = Confidence.Cowardly;
                o.AIData.Assistance = Assistance.HelpsNobody;
                o.AIData.AggroRadiusBehavior = false;
            }
            else
            {
                // everyone else Unaggressive, as every one of Skyrim.esm's guards and its residents (measured from
                // the source bundles' Skyrim.esm town folk: Unaggressive, Average, NoCrime); confidence stays the base's
                o.AIData.Aggression = Aggression.Unaggressive;
                o.AIData.AggroRadiusBehavior = false;   // no warn-then-attack ring, which the game counts as hostile
            }
            if (S(n, "class") is { } ck)
            {
                var c = classes[ck];
                var baseClass = Resolve<IClassGetter>(ctx, C.Key(src.Class.FormKey));
                var cl = (Class)baseClass.Duplicate(C.Fk(ck));
                cl.EditorID = c.GetProperty("edid").GetString();
                cl.Teaches = ServiceTalk.Teaches(c.GetProperty("teaches").GetString()!);   // the game's skill order
                cl.MaxTrainingLevel = (byte)c.GetProperty("max_level").GetInt32();
                mod.Classes.Add(cl);
                o.Class.SetTo(cl.FormKey);
            }
            // a stocked place: the person carries exactly their stock rows and the base's set dressing, and wears an
            // outfit of ours (Stock.cs); their own inventory, never the template's
            if (n.TryGetProperty("inventory", out var inv) && inv.ValueKind == JsonValueKind.Array)
            {
                o.Items = new ExtendedList<ContainerEntry>(inv.EnumerateArray().Select(e => Stock.Entry(ctx, e)));
                o.Configuration.TemplateFlags &= ~NpcConfiguration.TemplateFlag.Inventory;
            }
            if (S(n, "outfit") is { } of) o.DefaultOutfit.SetTo(C.Fk(of));
            if (n.TryGetProperty("clear_death_item", out var cd) && cd.ValueKind == JsonValueKind.True) o.DeathItem.Clear();
            if (o.Items != null) Flatten(o.Items);
            FixOutfit(ctx, o.DefaultOutfit, $"{o.EditorID}_Outfit");
            FixOutfit(ctx, o.SleepingOutfit, $"{o.EditorID}_SleepOutfit");
            FixDeathItem(mod, ctx.TakeFixed, o);
            // a levelled spell list among the actor's spells: the spells it gives at level 1
            for (var i = (o.ActorEffect?.Count ?? 0) - 1; i >= 0; i--)
                if (Cache.TryResolve<ILeveledSpellGetter>(o.ActorEffect![i].FormKey, out var ls) && Levelled(ls))
                {
                    o.ActorEffect.RemoveAt(i);
                    o.ActorEffect.InsertRange(i, Fixed(ls).Select(k => (IFormLinkGetter<ISpellRecordGetter>)new FormLink<ISpellRecordGetter>(k)));
                }
            // the person's own look (tools/places/looks.py person_look): head parts, face morphs and parts, tint layers,
            // skin tone and weight, their face then baked by the Creation Kit (tools/places/faces.py); with no look the
            // person wears the source person's baked face, so nothing here may change what that face is made from
            if (n.TryGetProperty("look", out var look) && look.ValueKind == JsonValueKind.Object) ApplyLook(o, look);
            else if (FaceSig(o) != FaceSig(src))
                throw new InvalidDataException($"{n.GetProperty("id")}: the copy of {C.Key(src.FormKey)} changed its face (race, sex, head parts, weight, morphs or tints), so the source's baked face no longer fits");
            ctx.Localize(o);
            mod.Npcs.Add(o);
        }
        // placed actors: persistent, as vanilla files town people
        foreach (var a in people.GetProperty("actors").EnumerateArray())
        {
            var o = new PlacedNpc(C.Fk(a.GetProperty("fk").GetString()!), C.Rel) { MajorRecordFlagsRaw = 0x400 };
            o.Base.SetTo(C.Fk(a.GetProperty("base").GetString()!));
            o.Placement = new Placement { Position = P(a.GetProperty("pos")), Rotation = P(a.GetProperty("rot")) };
            if (a.TryGetProperty("linked", out var aln))
                foreach (var l in aln.EnumerateArray()) o.LinkedReferences.Add(Link(l));
            var space = a.GetProperty("space").GetString()!;
            if (space == "exterior") C.World(mod.Worldspaces, WorldEdid, mod.ModKey.FileName).TopCell!.Persistent.Add(o);
            else interiors[space].Persistent.Add(o);
        }
    }

    /// A person's voice: the voice type the plan deals them (`voice_type`, tools/places/voices.py: by age and standing,
    /// spread over the place so neighbours and households differ); a person with none dealt (no people-source row) one
    /// of their race and sex's vanilla voices by a stable hash of their id. The source's own voice is never kept.
    static readonly Dictionary<string, string[]> VoicePool = new()
    {
        ["MaleArgonian"] = new[] { "MaleArgonian", "MaleEvenToned" },
        ["FemaleArgonian"] = new[] { "FemaleArgonian", "FemaleEvenToned" },
        ["MaleKhajiit"] = new[] { "MaleKhajiit" }, ["FemaleKhajiit"] = new[] { "FemaleKhajiit" },
        ["MaleDarkElf"] = new[] { "MaleDarkElf", "DLC2MaleDarkElfCommoner", "DLC2MaleDarkElfCynical", "MaleEvenToned" },
        ["FemaleDarkElf"] = new[] { "FemaleDarkElf", "DLC2FemaleDarkElfCommoner", "FemaleEvenToned" },
        ["MaleOrc"] = new[] { "MaleOrc" }, ["FemaleOrc"] = new[] { "FemaleOrc" },
        ["MaleHighElf"] = new[] { "MaleElfHaughty", "MaleEvenToned" }, ["FemaleHighElf"] = new[] { "FemaleElfHaughty", "FemaleEvenToned" },
        ["MaleWoodElf"] = new[] { "MaleElfHaughty", "MaleYoungEager", "MaleEvenToned" },
        ["FemaleWoodElf"] = new[] { "FemaleElfHaughty", "FemaleYoungEager", "FemaleEvenToned" },
        ["Male"] = new[] { "MaleEvenToned", "MaleCommoner", "MaleYoungEager", "MaleCondescending", "MaleCommonerAccented" },
        ["Female"] = new[] { "FemaleEvenToned", "FemaleCommoner", "FemaleYoungEager", "FemaleCondescending", "FemaleSultry" },
    };

    public static FormKey OwnVoice(INpcGetter src, string personId, string? dealt)
    {
        if (_voices == null)
        {
            _voices = new();
            foreach (var v in Cache.PriorityOrder.WinningOverrides<IVoiceTypeGetter>())
                if (v.EditorID is { } e) _voices.TryAdd(e, v.FormKey);
        }
        if (dealt != null)
            return _voices.TryGetValue(dealt, out var dk) ? dk : throw new InvalidDataException($"{personId}: no voice type {dealt} in the load order");
        var sex = src.Configuration.Flags.HasFlag(NpcConfiguration.Flag.Female) ? "Female" : "Male";
        var race = Cache.TryResolve<IRaceGetter>(src.Race.FormKey, out var r) ? (r.EditorID ?? "") : "";
        var word = race.Replace("RaceVampire", "").Replace("Race", "");
        var pool = (VoicePool.GetValueOrDefault(sex + word) ?? VoicePool[sex]).Where(_voices.ContainsKey).ToArray();
        if (pool.Length == 0) throw new InvalidDataException($"{personId}: no voice for {sex} {race}");
        return _voices[pool[StableHash(personId) % (uint)pool.Length]];
    }

    static uint StableHash(string s)
    {
        uint h = 2166136261;
        foreach (var ch in s) { h ^= ch; h *= 16777619; }
        return h;
    }
    static Dictionary<string, FormKey>? _voices;

    static FormKey RentVoice(INpcGetter src, FormKey list)
    {
        var members = Cache.Resolve<IFormListGetter>(list).Items.Select(i => i.FormKey).ToList();
        if (members.Contains(src.Voice.FormKey)) return src.Voice.FormKey;
        var female = src.Configuration.Flags.HasFlag(NpcConfiguration.Flag.Female);
        var argonian = Cache.TryResolve<IRaceGetter>(src.Race.FormKey, out var race) && (race.EditorID ?? "").StartsWith("Argonian");
        var want = (female ? "Female" : "Male") + (argonian ? "Argonian" : "Commoner");
        foreach (var m in members)
            if (Cache.TryResolve<IVoiceTypeGetter>(m, out var v) && v.EditorID == want) return m;
        throw new InvalidDataException($"{src.EditorID}: no voice {want} in {C.Key(list)}");
    }

    /// What the body holds when it dies, when its list is levelled (a master's, or one a copied creature brought with
    /// it): one list of ours in its place, every entry at level 1 (decision 0035). Run for our people as they are made
    /// and for every actor base in the plugin before it is written, so a carried creature's loot is fixed too.
    /// `lvli` finds a list by key (Lvli: a master's, a copy's, a source plugin's).
    public static void FixDeathItem(SkyrimMod mod, Func<string, FormKey> take, Npc o, Func<FormKey, ILeveledItemGetter?>? lvli = null)
    {
        lvli ??= Lvli;
        if (o.DeathItem.IsNull || lvli(o.DeathItem.FormKey) is not { } di || !LevelledAny(di, lvli)) return;
        var own = new LeveledItem(take($"{o.EditorID}_DeathItem"), C.Rel) { EditorID = $"{o.EditorID}_DeathItem", Flags = LeveledItem.Flag.UseAll, Entries = new() };
        foreach (var (k, c) in Fixed(di, 0, lvli))
            own.Entries.Add(new LeveledItemEntry { Data = new LeveledItemEntryData { Level = 1, Count = (short)c, Reference = new FormLink<IItemGetter>(k) } });
        mod.LeveledItems.Add(own);
        o.DeathItem.SetTo(own.FormKey);
    }

    static bool LevelledAny(ILeveledItemGetter li, Func<FormKey, ILeveledItemGetter?> lvli, int depth = 0) =>
        li.Entries?.Any(e => (e.Data?.Level ?? 1) > 1
            || depth < 8 && e.Data is { } d && lvli(d.Reference.FormKey) is { } inner && LevelledAny(inner, lvli, depth + 1)) == true;

    /// A levelled death item replaced by fixed loot, on a creature whose list is its own copy: {"fixed", "items"}.
    public static int DeathTest()
    {
        var m = new SkyrimMod(ModKey.FromFileName("Places.esp"), C.Rel);
        var pelt = new FormKey(m.ModKey, 0x900); var tooth = new FormKey(m.ModKey, 0x901);
        var li = new LeveledItem(new FormKey(m.ModKey, 0x800), C.Rel) { EditorID = "ANW_KotM_DeathItemBogBlight", Entries = new() };
        li.Entries.Add(new LeveledItemEntry { Data = new LeveledItemEntryData { Level = 1, Count = 2, Reference = new FormLink<IItemGetter>(pelt) } });
        li.Entries.Add(new LeveledItemEntry { Data = new LeveledItemEntryData { Level = 12, Count = 1, Reference = new FormLink<IItemGetter>(tooth) } });
        m.LeveledItems.Add(li);
        var n = new Npc(new FormKey(m.ModKey, 0x801), C.Rel) { EditorID = "ANW_KotM_BogBlight01" };
        n.DeathItem.SetTo(li.FormKey);
        m.Npcs.Add(n);
        uint next = 0xA00;
        ILeveledItemGetter? Find(FormKey k) => m.LeveledItems.FirstOrDefault(x => x.FormKey == k);
        FixDeathItem(m, _ => new FormKey(m.ModKey, next++), n, Find);
        var got = Find(n.DeathItem.FormKey)!;
        Console.WriteLine(JsonSerializer.Serialize(new { @fixed = got.Entries!.All(e => e.Data!.Level == 1) && !LevelledAny(got, Find),
            items = got.Entries!.Select(e => $"{C.Key(e.Data!.Reference.FormKey)}x{e.Data.Count}").ToList() }));
        return 0;
    }

    static void FixOutfit(Write.Ctx ctx,IFormLinkNullable<IOutfitGetter> link, string edid)
    {
        if (link.IsNull || !Cache.TryResolve<IOutfitGetter>(link.FormKey, out var outfit)
            || outfit.Items?.Any(i => Cache.TryResolve<ILeveledItemGetter>(i.FormKey, out var li) && Levelled(li, Cache)) != true) return;
        var ot = (Outfit)outfit.Duplicate(ctx.TakeFixed(edid));
        ot.EditorID = edid;
        var items = new ExtendedList<IFormLinkGetter<IOutfitTargetGetter>>();
        foreach (var i in outfit.Items!)
            if (Cache.TryResolve<ILeveledItemGetter>(i.FormKey, out var li)) foreach (var (f, _) in Fixed(li)) items.Add(new FormLink<IOutfitTargetGetter>(f));
            else items.Add(i);
        ot.Items = items;
        ctx.Mod.Outfits.Add(ot);
        link.SetTo(ot.FormKey);
    }

    /// An LVLI is levelled against the player when any entry, its own or a nested list's, needs a level above 1 to drop.
    public static bool Levelled(ILeveledItemGetter li, ILinkCache cache, int depth = 0) =>
        li.Entries?.Any(e => (e.Data?.Level ?? 1) > 1
            || depth < 8 && e.Data is { } d && cache.TryResolve<ILeveledItemGetter>(d.Reference.FormKey, out var inner) && Levelled(inner, cache, depth + 1)) == true;

    /// The same for a levelled spell list.
    public static bool Levelled(ILeveledSpellGetter ls, ILinkCache? cache = null, int depth = 0) =>
        ls.Entries?.Any(e => (e.Data?.Level ?? 1) > 1
            || depth < 8 && e.Data is { } d && (cache ?? Cache).TryResolve<ILeveledSpellGetter>(d.Reference.FormKey, out var inner) && Levelled(inner, cache, depth + 1)) == true;

    /// True when an actor base's inventory or either outfit holds a levelled list.
    public static bool LevelledInventory(INpcGetter n, ILinkCache cache)
    {
        bool Item(FormKey k) => cache.TryResolve<ILeveledItemGetter>(k, out var li) && Levelled(li, cache);
        bool Outfit(FormKey k) => !k.IsNull && cache.TryResolve<IOutfitGetter>(k, out var o) && o.Items?.Any(i => Item(i.FormKey)) == true;
        return n.Items?.Any(i => Item(i.Item.Item.FormKey)) == true || Outfit(n.DefaultOutfit.FormKey) || Outfit(n.SleepingOutfit.FormKey);
    }

    /// Why an actor base is levelled through its template chain (decision 0035), or null: a levelled actor list on the
    /// chain, or stats or an inventory taken from a template that scales (the engine reads those from the template the
    /// flags name, whatever our own record says).
    /// Write a resolved look into the person's record. The person draws their own face from then on (Use Traits off).
    public static void ApplyLook(Npc o, JsonElement look)
    {
        o.HeadParts.Clear();
        foreach (var h in look.GetProperty("head_parts").EnumerateArray()) o.HeadParts.Add(new FormLink<IHeadPartGetter>(C.Fk(h.GetString()!)));
        var m = look.GetProperty("morphs").EnumerateArray().Select(v => (float)v.GetDouble()).ToArray();
        o.FaceMorph = new NpcFaceMorph
        {
            NoseLongVsShort = m[0], NoseUpVsDown = m[1], JawUpVsDown = m[2], JawNarrowVsWide = m[3], JawForwardVsBack = m[4], CheeksUpVsDown = m[5],
            CheeksForwardVsBack = m[6], EyesUpVsDown = m[7], EyesInVsOut = m[8], BrowsUpVsDown = m[9], BrowsInVsOut = m[10], BrowsForwardVsBack = m[11],
            LipsUpVsDown = m[12], LipsInVsOut = m[13], ChinNarrowVsWide = m[14], ChinUpVsDown = m[15], ChinUnderbiteVsOverbite = m[16], EyesForwardVsBack = m[17],
        };
        var fp = look.GetProperty("face_parts").EnumerateArray().Select(v => v.GetUInt32()).ToArray();
        o.FaceParts = new NpcFaceParts { Nose = fp[0], Eyes = fp[1], Mouth = fp[2] };
        o.TintLayers.Clear();
        foreach (var t in look.GetProperty("tints").EnumerateArray())
        {
            var rgb = t.GetProperty("rgb").EnumerateArray().Select(v => (byte)v.GetInt32()).ToArray();
            o.TintLayers.Add(new TintLayer
            {
                Index = (ushort)t.GetProperty("index").GetInt32(), Color = System.Drawing.Color.FromArgb(0, rgb[0], rgb[1], rgb[2]),
                InterpolationValue = (float)t.GetProperty("value").GetDouble(), Preset = (short)t.GetProperty("preset").GetInt32(),
            });
        }
        var skin = look.GetProperty("skin_rgb").EnumerateArray().Select(v => (byte)v.GetInt32()).ToArray();
        o.TextureLighting = System.Drawing.Color.FromArgb(0, skin[0], skin[1], skin[2]);
        o.Weight = (float)look.GetProperty("weight").GetDouble();
        if (look.TryGetProperty("height", out var ht)) o.Height = (float)ht.GetDouble();
        o.Configuration.TemplateFlags &= ~NpcConfiguration.TemplateFlag.Traits;
    }

    /// What the baked face pair is made from: race, sex, head parts, weight, morphs, face parts, tint layers, skin tone,
    /// head texture and template link. A copy whose signature equals its source's may wear the source's baked pair.
    public static string FaceSig(INpcGetter n)
    {
        var parts = new List<string>
        {
            C.Key(n.Race.FormKey), n.Configuration.Flags.HasFlag(NpcConfiguration.Flag.Female) ? "F" : "M",
            string.Join(",", n.HeadParts.Select(h => C.Key(h.FormKey))), n.Weight.ToString("R"),
            n.FaceMorph is { } fm ? string.Join(",", new[] { fm.NoseLongVsShort, fm.NoseUpVsDown, fm.JawUpVsDown, fm.JawNarrowVsWide, fm.JawForwardVsBack, fm.CheeksUpVsDown, fm.CheeksForwardVsBack, fm.EyesUpVsDown, fm.EyesInVsOut, fm.BrowsUpVsDown, fm.BrowsInVsOut, fm.BrowsForwardVsBack, fm.LipsUpVsDown, fm.LipsInVsOut, fm.ChinNarrowVsWide, fm.ChinUpVsDown, fm.ChinUnderbiteVsOverbite, fm.EyesForwardVsBack }.Select(v => v.ToString("R"))) : "",
            n.FaceParts is { } fp ? $"{fp.Nose},{fp.Eyes},{fp.Mouth}" : "",
            string.Join(";", n.TintLayers.Select(t => $"{t.Index}:{t.Color}:{t.InterpolationValue}:{t.Preset}")),
            n.TextureLighting?.ToString() ?? "", C.Key(n.HeadTexture.FormKey), C.Key(n.FarAwayModel.FormKey),
            C.Key(n.Template.FormKey), ((int)n.Configuration.TemplateFlags & (int)NpcConfiguration.TemplateFlag.Traits).ToString(),
        };
        return Convert.ToHexString(System.Security.Cryptography.SHA256.HashData(System.Text.Encoding.UTF8.GetBytes(string.Join("|", parts))))[..16];
    }

    /// The record whose baked face files the game draws for this person: the end of the template chain that passes
    /// Traits (Use Traits), else the person itself; "levelled:<list>" when the chain reaches a levelled list (its member
    /// is picked at run time), "unresolved:<key>" when a template is missing.
    public static string FaceFrom(INpcGetter n, ILinkCache cache)
    {
        var cur = n;
        for (var depth = 0; depth < 16; depth++)
        {
            if (cur.Template.IsNull || !cur.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.Traits)) return C.Key(cur.FormKey);
            if (cache.TryResolve<ILeveledNpcGetter>(cur.Template.FormKey, out var list)) return $"levelled:{C.Key(list.FormKey)}";
            if (!cache.TryResolve<INpcGetter>(cur.Template.FormKey, out var t)) return $"unresolved:{C.Key(cur.Template.FormKey)}";
            cur = t;
        }
        return C.Key(cur.FormKey);
    }

    public static string? LevelledByTemplate(INpcGetter n, ILinkCache cache)
    {
        bool stats = true, inv = true;
        var cur = n;
        for (var depth = 0; depth < 16 && !cur.Template.IsNull; depth++)
        {
            if (cache.TryResolve<ILeveledNpcGetter>(cur.Template.FormKey, out var list))
                return $"is templated on the levelled list {list.EditorID ?? C.Key(list.FormKey)}" + (cur == n ? "" : $" (through {cur.EditorID})");
            var tf = cur.Configuration.TemplateFlags;
            if (tf == 0 || !cache.TryResolve<INpcGetter>(cur.Template.FormKey, out var t)) return null;
            stats &= tf.HasFlag(NpcConfiguration.TemplateFlag.Stats);
            inv &= tf.HasFlag(NpcConfiguration.TemplateFlag.Inventory);
            var passes = t.Template.IsNull ? 0 : t.Configuration.TemplateFlags;
            if (stats && !passes.HasFlag(NpcConfiguration.TemplateFlag.Stats) && t.Configuration.Level is IPcLevelMultGetter)
                return $"takes its stats from the template {t.EditorID}, which scales with the player's level";
            if (inv && !passes.HasFlag(NpcConfiguration.TemplateFlag.Inventory) && LevelledInventory(t, cache))
                return $"takes its inventory from the template {t.EditorID}, which holds a levelled list";
            cur = t;
        }
        return null;
    }

    /// The fixed items an LVLI stands for, each with how many: every level-1 entry when it gives all, else its first
    /// level-1 entry (its lowest entry when none is level 1); nested lists the same way.
    public static List<(FormKey Item, int Count)> Fixed(ILeveledItemGetter li, int depth = 0, Func<FormKey, ILeveledItemGetter?>? lvli = null)
    {
        var res = new List<(FormKey, int)>();
        if (depth > 8 || li.Entries == null) return res;
        var low = li.Entries.Where(e => (e.Data?.Level ?? 1) <= 1 && e.Data != null).ToList();
        if (low.Count == 0) low = li.Entries.Where(e => e.Data != null).OrderBy(e => e.Data!.Level).Take(1).ToList();
        if (!li.Flags.HasFlag(LeveledItem.Flag.UseAll)) low = low.Take(1).ToList();
        foreach (var e in low)
        {
            var k = e.Data!.Reference.FormKey;
            var n = Math.Max(1, (int)e.Data.Count);
            if ((lvli ?? Lvli)(k) is { } inner) res.AddRange(Fixed(inner, depth + 1, lvli).Select(x => (x.Item, x.Count * n)));
            else res.Add((k, n));
        }
        return res;
    }

    /// The fixed spells a levelled spell list stands for, by the same rule.
    static List<FormKey> Fixed(ILeveledSpellGetter ls, int depth = 0)
    {
        var res = new List<FormKey>();
        if (depth > 8 || ls.Entries == null) return res;
        var low = ls.Entries.Where(e => (e.Data?.Level ?? 1) <= 1 && e.Data != null).ToList();
        if (low.Count == 0) low = ls.Entries.Where(e => e.Data != null).OrderBy(e => e.Data!.Level).Take(1).ToList();
        if (!ls.Flags.HasFlag(LeveledSpell.Flag.UseAllSpells)) low = low.Take(1).ToList();
        foreach (var e in low)
        {
            var k = e.Data!.Reference.FormKey;
            if (Cache.TryResolve<ILeveledSpellGetter>(k, out var inner)) res.AddRange(Fixed(inner, depth + 1));
            else res.Add(k);
        }
        return res;
    }

    /// True when a container's items hold a levelled list, a master's or one copied in with the container (Lvli): the
    /// masters' cache alone passed a container copied from an asset-only plugin as holding nothing levelled.
    public static bool HoldsLevelled(IReadOnlyList<IContainerEntryGetter>? items) =>
        items?.Any(i => Lvli(i.Item.Item.FormKey) is { } li && Scales(li)) == true;

    static bool Scales(ILeveledItemGetter li, int depth = 0) =>
        li.Entries?.Any(e => (e.Data?.Level ?? 1) > 1
            || depth < 8 && e.Data is { } d && Lvli(d.Reference.FormKey) is { } inner && Scales(inner, depth + 1)) == true;

    /// The plugins the write copies from (Write.Ctx.Fc), set by the write: a base copied from a plugin that is no master
    /// names that plugin's levelled lists, which the masters' cache does not hold.
    public static ForeignCopy? Fc;
    /// The worldspace the layer writes (Write.Run sets it from the world file's plan): exterior people go in its persistent cell.
    public static string WorldEdid = "";
    static readonly Dictionary<FormKey, ILeveledItemGetter?> foreignLvli = new();

    /// A levelled item list by key: a master's, one we copied in, or a list of a plugin we copy from.
    static ILeveledItemGetter? Lvli(FormKey k)
    {
        if (Cache.TryResolve<ILeveledItemGetter>(k, out var li)) return li;
        if (Fc == null || k.IsNull) return null;
        if (Fc.Copies.TryGetValue(k, out var own)) return own as ILeveledItemGetter;
        if (!foreignLvli.TryGetValue(k, out var f))
        {
            try { f = Fc.Plugin(k.ModKey.FileName).LeveledItems.FirstOrDefault(x => x.FormKey == k); }
            catch (Exception e) when (e is FileNotFoundException or InvalidDataException) { f = null; }
            foreignLvli[k] = f;
        }
        return f;
    }

    public static void Flatten(ExtendedList<ContainerEntry>? items)
    {
        if (items == null) return;
        var outList = new List<ContainerEntry>();
        foreach (var e in items)
        {
            var k = e.Item.Item.FormKey;
            if (Lvli(k) is { } li)
                foreach (var (f, n) in Fixed(li))
                    outList.Add(new ContainerEntry { Item = new ContainerItem { Item = new FormLink<IItemGetter>(f), Count = e.Item.Count * n } });
            else outList.Add(e);
        }
        items.Clear();
        items.AddRange(outList);
    }
}
