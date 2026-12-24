using System.Reflection;
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

// vanillatalk <plugins in load order...> [--all]: which of Skyrim's own lines (every INFO of a quest of a master or a mod
// that still starts with the game) can reach one of our people (an NPC base of an Argonia* plugin with a placed ref there).
// Each line's conditions (its quest's dialogue conditions, then its own) are read against each person: race, sex, voice,
// class, factions and ranks, keywords, the base itself, and the cell, location (with its parents and their keywords) and
// worldspace their placed ref stands in. A condition the person decides (on the subject) is true or false; any other (the
// player, quest stages, globals, chance) may be either. A line reaches a person when no group of its conditions is false.
// It is a leak (decision 0012) when one of those conditions is true because of who the person is or where they stand
// (a faction, race, class, the base, a cell, a location or its keyword, a worldspace): a line written for Skyrim's people
// of that kind or place. Lines that reach by voice type alone are Skyrim's generic barks, kept. --all prints those too.
// QuestCheck runs Faults over the full load order: a leak fails it, save one of a kind listed in vanilla_talk_accepted.json.
static class VanillaTalk
{
    enum Tri { F, T, U }

    sealed record Person(FormKey Base, string Name, FormKey Race, bool Female, FormKey Voice, FormKey Class, HashSet<FormKey> Keywords,
        Dictionary<FormKey, int> Ranks, bool FactionsKnown, FormKey Cell, bool Interior, List<FormKey> Locations, HashSet<FormKey> LocKeywords, FormKey World)
    {
        public string? ForeignVoice;   // the race word of a voice made for another race than the person's ("Orc" on an Argonian)
    }

    static readonly string[] RaceVoices = ["Orc", "Argonian", "Khajiit", "DarkElf", "Nord"];

    /// The race a voice type was made for, when it is not the person's: Skyrim gives such a voice that race's own talk
    /// (RelationshipOrcs, DialogueCrimeOrcs and DialogueOrcs ask for VoicesOrc).
    static string? Foreign(string voice, string race) =>
        RaceVoices.FirstOrDefault(w => voice.Contains(w, StringComparison.Ordinal) && !race.Contains(w, StringComparison.Ordinal));

    public record Leak(string Quest, string Topic, string Info, string Text, string Person, string Why);

    public static int Run(string[] a)
    {
        var all = a.Contains("--all");
        var mods = Survey.Load(a.Where(x => !x.StartsWith("--")));
        var (leaks, barks) = Find(mods, all, out var people);
        foreach (var p in people.Where(p => p.ForeignVoice != null)) Console.WriteLine($"voice {p.Name} {p.Base}: a {p.ForeignVoice} voice");
        foreach (var l in leaks) Console.WriteLine(JsonSerializer.Serialize(l));
        if (all) foreach (var l in barks) Console.WriteLine("bark " + JsonSerializer.Serialize(l));
        Console.WriteLine($"vanillatalk: {leaks.Select(l => l.Info).Distinct().Count()} vanilla line(s) written for Skyrim's people or places reach {leaks.Select(l => l.Person).Distinct().Count()} of ours; {barks.Select(l => l.Info).Distinct().Count()} generic line(s) reach by voice");
        return 0;
    }

    /// The leaks the questcheck fails on: every one not of a kind kept in vanilla_talk_accepted.json (beside the tool).
    public static List<string> Faults(IReadOnlyList<ISkyrimModGetter> mods)
    {
        // the kinds of Skyrim's talk kept by kind: a leak is kept when every reason it reaches a person is one of them
        var kinds = new List<string>();
        var path = Path.Combine(AppContext.BaseDirectory, "vanilla_talk_accepted.json");
        if (File.Exists(path))
            foreach (var e in JsonDocument.Parse(File.ReadAllText(path)).RootElement.GetProperty("kinds").EnumerateArray())
                kinds.Add(e.GetProperty("reason").GetString()!);
        bool Kept(Leak l) => l.Why.Split("; ").All(w => kinds.Any(k => w.StartsWith(k, StringComparison.Ordinal)));
        var (leaks, _) = Find(mods, false, out var people);
        var voices = people.Where(p => p.ForeignVoice != null).Select(p => $"FAIL vanilla talk: {p.Name} ({p.Base}) speaks with a {p.ForeignVoice} voice, so Skyrim's {p.ForeignVoice} talk reaches them: deal a voice of their own race (tools/places/voices.py)").ToList();
        var bad = leaks.Where(l => !Kept(l)).GroupBy(l => l.Info).ToList();
        var outp = bad.Select(g => $"FAIL vanilla talk: {g.First().Quest} {g.Key} \"{Cut(g.First().Text)}\" reaches {string.Join(", ", g.Select(l => l.Person).Distinct().Take(4))}{(g.Select(l => l.Person).Distinct().Count() > 4 ? " and more" : "")} ({g.First().Why}): hold its quest off (shutdown.json) or take the person out of what it asks for").ToList();
        foreach (var f in voices.Concat(outp)) Console.WriteLine(f);
        Console.WriteLine($"vanillatalk: {bad.Count} vanilla line(s) reach our people by who they are or where they stand ({leaks.Count(Kept)} kept by kind), {voices.Count} people speak with another race's voice");
        return [.. voices, .. outp];
    }

    // a localised master's text is read only where its string tables are loaded; the line is still named by its form
    static string Str(Func<string> f) { try { return f(); } catch { return ""; } }

    static string Cut(string s) => s.Length > 90 ? s[..90] + "..." : s;

    static (List<Leak>, List<Leak>) Find(IReadOnlyList<ISkyrimModGetter> mods, bool keepBarks, out List<Person> people)
    {
        var cache = mods.ToImmutableLinkCache();
        bool Ours(ModKey k) => k.FileName.String.StartsWith("Argonia", StringComparison.OrdinalIgnoreCase);
        // an editor id is read by the record table, one table per type asked for: the link cache's untyped lookup indexes every record of the load order
        var table = Survey.Records(mods.ToList());
        string Ed(FormKey k) => table.GetValueOrDefault(k) is { } r ? (r.EditorID ?? k.ToString()) : k.ToString();

        // our people: each NPC base of ours with a placed ref in one of our plugins, where that ref stands
        people = [];
        var seen = new HashSet<FormKey>();
        // the winning copy of each cell of ours, and its worldspace, from our plugins' own groups: the link cache would index every
        // cell of the load order to answer (our plugins come last, so our last copy of a cell wins)
        var ourCell = new Dictionary<FormKey, (ICellGetter rec, FormKey world)>();
        foreach (var m in mods.Where(m => Ours(m.ModKey)))
        {
            foreach (var b in m.Cells.Records) foreach (var sb in b.SubBlocks) foreach (var c in sb.Cells) ourCell[c.FormKey] = (c, FormKey.Null);
            foreach (var w in m.Worldspaces)
            {
                if (w.TopCell is { } tc) ourCell[tc.FormKey] = (tc, w.FormKey);
                foreach (var b in w.SubCells) foreach (var sb in b.Items) foreach (var c in sb.Items) ourCell[c.FormKey] = (c, w.FormKey);
            }
        }
        var cn = 0;
        foreach (var m in mods.Where(m => Ours(m.ModKey)))
            foreach (var cell in m.EnumerateMajorRecords<ICellGetter>())
            {
                if (++cn % 3000 == 1) Survey.Lap($"vt: cell {cn} of {m.ModKey}");
                // a cell with no person of ours still to describe is never resolved: each resolve reads the winning cell with its refs
                if (!cell.Temporary.Concat(cell.Persistent).OfType<IPlacedNpcGetter>().Any(r => Ours(r.FormKey.ModKey) && !seen.Contains(r.Base.FormKey))) continue;
                if (!ourCell.TryGetValue(cell.FormKey, out var won)) continue;
                var wc = won.rec; var world = won.world;
                var interior = wc.Flags.HasFlag(Cell.Flag.IsInteriorCell);
                var loc = wc.Location.FormKey;
                if (loc.IsNull && !world.IsNull && cache.TryResolve<IWorldspaceGetter>(world, out var w0)) loc = w0.Location.FormKey;
                var locs = new List<FormKey>(); var kws = new HashSet<FormKey>();
                for (var l = loc; !l.IsNull && cache.TryResolve<ILocationGetter>(l, out var lr) && !locs.Contains(l); l = lr.ParentLocation.FormKey)
                { locs.Add(l); foreach (var k in lr.Keywords ?? []) kws.Add(k.FormKey); }
                foreach (var r in cell.Temporary.Concat(cell.Persistent).OfType<IPlacedNpcGetter>())
                {
                    if (!Ours(r.FormKey.ModKey) || !seen.Add(r.Base.FormKey)) continue;
                    if (!cache.TryResolve<INpcGetter>(r.Base.FormKey, out var npc)) continue;
                    var person = Describe(npc, cache, wc.FormKey, interior, locs, kws, world);
                    person.ForeignVoice = Foreign(Ed(person.Voice), Ed(person.Race));
                    people.Add(person);
                }
            }

        Survey.Lap("vt: people");
        // the quests that still run: a master's or a mod's quest whose winning record starts with the game
        var running = new Dictionary<FormKey, IQuestGetter>();
        foreach (var q in mods.SelectMany(m => m.Quests).Select(q => q.FormKey).Distinct())
            if (!Ours(q.ModKey) && cache.TryResolve<IQuestGetter>(q, out var w) && w.Flags.HasFlag(Quest.Flag.StartGameEnabled)) running[q] = w;

        Survey.Lap("vt: running quests");
        if (Environment.GetEnvironmentVariable("VT_WHO") is { } who)
        {
            foreach (var p in people.Where(p => p.Name.Contains(who)))
                Console.Error.WriteLine($"who {p.Name} {p.Base} race={Ed(p.Race)} voice={Ed(p.Voice)} class={Ed(p.Class)} female={p.Female} cell={Ed(p.Cell)} locs=[{string.Join(",", p.Locations.Select(Ed))}] lockw=[{string.Join(",", p.LocKeywords.Select(Ed))}] facs=[{string.Join(",", p.Ranks.Select(r => Ed(r.Key) + ":" + r.Value))}] known={p.FactionsKnown}");
            foreach (var q in mods.SelectMany(m => m.Quests).Where(q => (q.EditorID ?? "").Contains(Environment.GetEnvironmentVariable("VT_QUEST") ?? "Orc")).Select(q => q.FormKey).Distinct())
                if (cache.TryResolve<IQuestGetter>(q, out var w)) Console.Error.WriteLine($"quest {w.EditorID} sge={w.Flags.HasFlag(Quest.Flag.StartGameEnabled)} running={running.ContainsKey(q)} dialogconds={w.DialogConditions.Count}: {string.Join(" ", w.DialogConditions.Select(c => c.Data.Function + "(" + Ed(Link(c.Data)) + ")" + c.CompareOperator + (c is IConditionFloatGetter f ? f.ComparisonValue : 0) + (c.Flags.HasFlag(Condition.Flag.OR) ? " OR" : "")))}");
        }
        // each topic's winner is read from the plugin that holds it (the last plugin of the load order to carry its key) and
        // judged there, never resolved through the link cache, which would hold every topic of the load order at once;
        // the rows come out in the order the topics first appear, as they always have
        var order = mods.Where(m => !Ours(m.ModKey)).SelectMany(m => m.DialogTopics).Select(t => t.FormKey).Distinct().ToList();
        Survey.Lap("vt: topic keys");
        var wanted = order.ToHashSet();
        var done = new Dictionary<FormKey, (List<Leak> leaks, List<Leak> barks)>();
        foreach (var m in mods.Reverse())
            foreach (var t in m.DialogTopics)
            {
                if (!wanted.Remove(t.FormKey)) continue;   // another plugin's copy won, or no plugin of the game's holds it
                if (done.Count % 4000 == 0) Survey.Lap($"vt: topics {done.Count}");
                var tl = new List<Leak>(); var tb = new List<Leak>();
                done[t.FormKey] = (tl, tb);
                if (!running.TryGetValue(t.Quest.FormKey, out var quest)) continue;
                var ofQuest = quest.DialogConditions.ToList();
                foreach (var info in t.Responses)
                {
                    var text = Str(() => string.Join(" ", info.Responses.Select(r => r.Text?.String ?? "")).Trim());
                    var prompt = Str(() => info.Prompt?.String ?? "");
                    // two lists, each judged whole: an OR flag on a list's last condition joins nothing of the other list
                    var own = info.Conditions.ToList();
                    foreach (var p in people)
                    {
                        var why = new List<string>();
                        if (Eval(ofQuest, p, cache, Ed, why, quest) == Tri.F || Eval(own, p, cache, Ed, why, quest) == Tri.F) continue;
                        var row = new Leak(quest.EditorID ?? quest.FormKey.ToString(), t.EditorID ?? (t.Name?.String ?? t.FormKey.ToString()), info.FormKey.ToString(),
                            (prompt.Length > 0 ? $"[{prompt}] " : "") + text, p.Name, string.Join("; ", why));
                        if (why.Count > 0) tl.Add(row); else if (keepBarks) tb.Add(row);
                    }
                }
            }
        var leaks = new List<Leak>(); var barks = new List<Leak>();
        foreach (var k in order) if (done.TryGetValue(k, out var d)) { leaks.AddRange(d.leaks); barks.AddRange(d.barks); }
        return (leaks, barks);
    }

    static Person Describe(INpcGetter npc, ILinkCache cache, FormKey cell, bool interior, List<FormKey> locs, HashSet<FormKey> lkw, FormKey world)
    {
        INpcGetter Via(NpcConfiguration.TemplateFlag f)
        {
            var n = npc;
            for (var i = 0; i < 8 && !n.Template.IsNull && n.Configuration.TemplateFlags.HasFlag(f) && cache.TryResolve<INpcGetter>(n.Template.FormKey, out var t); i++) n = t;
            return n;
        }
        var traits = Via(NpcConfiguration.TemplateFlag.Traits);
        var facs = Via(NpcConfiguration.TemplateFlag.Factions);
        var known = facs.Template.IsNull || !facs.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.Factions);
        var ranks = new Dictionary<FormKey, int>();
        foreach (var f in facs.Factions) ranks[f.Faction.FormKey] = f.Rank;
        var kws = new HashSet<FormKey>((Via(NpcConfiguration.TemplateFlag.Keywords).Keywords ?? []).Select(k => k.FormKey));
        if (cache.TryResolve<IRaceGetter>(traits.Race.FormKey, out var race)) foreach (var k in race.Keywords ?? []) kws.Add(k.FormKey);
        return new Person(npc.FormKey, npc.Name?.String ?? npc.EditorID ?? npc.FormKey.ToString(), traits.Race.FormKey,
            traits.Configuration.Flags.HasFlag(NpcConfiguration.Flag.Female), traits.Voice.FormKey, traits.Class.FormKey, kws, ranks, known,
            cell, interior, locs, lkw, world);
    }

    // Skyrim's order: an OR condition joins the next one; the OR groups are then joined by AND.
    static Tri Eval(List<IConditionGetter> conds, Person p, ILinkCache cache, Func<FormKey, string> ed, List<string> why, IQuestGetter quest)
    {
        var result = Tri.T; var group = Tri.F; var groupWhy = new List<string>(); var open = false;
        for (var i = 0; i < conds.Count; i++)
        {
            var w = new List<string>();
            var v = One(conds[i], p, cache, ed, w, quest);
            group = v == Tri.T || group == Tri.T ? Tri.T : v == Tri.U || group == Tri.U ? Tri.U : Tri.F;
            if (v == Tri.T) groupWhy.AddRange(w);
            open = conds[i].Flags.HasFlag(Condition.Flag.OR) && i + 1 < conds.Count;
            if (open) continue;
            if (group == Tri.F) return Tri.F;
            if (group == Tri.U) result = Tri.U;
            else why.AddRange(groupWhy);
            group = Tri.F; groupWhy = [];
        }
        return result;
    }

    static readonly HashSet<string> Specific = ["GetIsID", "GetIsRace", "GetIsClass", "GetInFaction", "GetFactionRank", "GetInCell",
        "GetInCurrentLoc", "GetInWorldspace", "LocationHasKeyword", "HasKeyword", "GetIsEditorLocation"];

    static Tri One(IConditionGetter c, Person p, ILinkCache cache, Func<FormKey, string> ed, List<string> why, IQuestGetter quest)
    {
        var d = c.Data;
        if (d.RunOnType != Condition.RunOnType.Subject || c is not IConditionFloatGetter cf) return Tri.U;
        var fn = d.Function.ToString();
        if (fn == "GetIsAliasRef" && Int(d, "ReferenceAliasIndex") is { } ai && quest.Aliases.FirstOrDefault(a => a.ID == ai) is { } al)
        {   // an alias forced to a ref or a unique actor of Skyrim's is never one of our people
            var vanilla = (!al.ForcedReference.IsNull && !al.ForcedReference.FormKey.ModKey.FileName.String.StartsWith("Argonia", StringComparison.OrdinalIgnoreCase))
                || (al.UniqueActor is { } ua && !ua.IsNull && !ua.FormKey.ModKey.FileName.String.StartsWith("Argonia", StringComparison.OrdinalIgnoreCase));
            if (vanilla) { var is1 = cf.ComparisonValue == 1 && c.CompareOperator == CompareOperator.EqualTo; return is1 ? Tri.F : Tri.U; }
            return Tri.U;
        }
        var arg = Link(d);
        double? actual = fn switch
        {
            "GetIsID" => p.Base == arg ? 1 : 0,
            "GetIsRace" => p.Race == arg ? 1 : 0,
            "GetIsSex" => Int(d, "MaleFemaleGender") is { } g ? ((g == 1) == p.Female ? 1 : 0) : null,
            "GetIsVoiceType" => InList(arg, p.Voice, cache) ? 1 : 0,
            "GetIsClass" => p.Class == arg ? 1 : 0,
            "GetInFaction" => p.FactionsKnown ? (p.Ranks.ContainsKey(arg) ? 1 : 0) : null,
            "GetFactionRank" => p.FactionsKnown ? (p.Ranks.TryGetValue(arg, out var r) ? r : -1) : null,
            "GetInCell" => p.Cell == arg ? 1 : 0,
            "GetInCurrentLoc" or "GetIsEditorLocation" => p.Locations.Count == 0 ? null : p.Locations.Contains(arg) ? 1 : 0,
            "GetInWorldspace" => p.World == arg ? 1 : 0,
            "LocationHasKeyword" => p.Locations.Count == 0 ? null : p.LocKeywords.Contains(arg) ? 1 : 0,
            "HasKeyword" => p.Keywords.Contains(arg) ? 1 : 0,
            "IsInInterior" => p.Interior ? 1 : 0,
            _ => null,
        };
        if (actual is not { } a) return Tri.U;
        var v = cf.ComparisonValue;
        var ok = c.CompareOperator switch
        {
            CompareOperator.EqualTo => a == v, CompareOperator.NotEqualTo => a != v, CompareOperator.LessThan => a < v,
            CompareOperator.LessThanOrEqualTo => a <= v, CompareOperator.GreaterThan => a > v, _ => a >= v,
        };
        // true because the person is of that kind or stands in that place, not because they are not
        if (ok && Specific.Contains(fn) && (fn == "GetFactionRank" ? a >= 0 : a == 1)) why.Add($"{fn} {ed(arg)}");
        if (ok && fn == "GetIsVoiceType" && a == 1 && p.ForeignVoice != null) why.Add($"GetIsVoiceType {ed(arg)}: a {p.ForeignVoice} voice on a person of {ed(p.Race)}");
        return ok ? Tri.T : Tri.F;
    }

    static bool InList(FormKey arg, FormKey voice, ILinkCache cache, int depth = 0)
    {
        if (arg == voice) return true;
        if (depth > 4 || !cache.TryResolve<IFormListGetter>(arg, out var fl)) return false;
        return fl.Items.Any(i => InList(i.FormKey, voice, cache, depth + 1));
    }

    static FormKey Link(IConditionDataGetter d)
    {
        foreach (var pr in d.GetType().GetProperties(BindingFlags.Public | BindingFlags.Instance))
        {
            if (pr.Name is "Reference") continue;
            object? v; try { v = pr.GetValue(d); } catch { continue; }
            if (v is not null && v is not IFormLinkGetter && v.GetType().GetProperty("Link")?.GetValue(v) is IFormLinkGetter inner) v = inner;
            if (v is IFormLinkGetter fl && !fl.IsNull) return fl.FormKey;
        }
        return FormKey.Null;
    }

    static int? Int(IConditionDataGetter d, string name) =>
        d.GetType().GetProperty(name)?.GetValue(d) is { } v ? Convert.ToInt32(v) : null;
}
