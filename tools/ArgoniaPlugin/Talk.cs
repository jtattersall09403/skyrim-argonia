using System.Text.Json;
using System.Text.RegularExpressions;
using Noggog;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

// Talk: the running quest ARG_Talk and its silent voice type, which the new world's places talk through, and the voice
// every person we place gets when its base has none (a base with no voice leaves the person with no dialogue at all).
//
// The place talk store: newworld/story/talk/<place id>/<person id>.tsv, one line `<topic>\t<text>` (several lines of one
// topic are that topic's responses in order), the person id as in the place's people source; topics.json beside the
// places holds each topic's menu prompt. Place builds it into ARG_Talk: the person's placed ref is `actor:<person id>` of
// newworld/places/<place id>/formids.json (its local form id, in ArgoniaNWPlaces.esp). A greeting is one Hello INFO per
// person, standing and row (GetRelationshipRank with the player below 1 for talk.greet-stranger, 1 or more for
// talk.greet-friend, as Skyrim.esm's own); any other topic is one top-level player topic of ARG_Talk with one INFO per
// person, its rows the responses shown one at a time. Each INFO is gated GetIsReference to the person's ref. Form ids come from the quest form registry, so they keep
// for life. `talk --selftest` builds the fixture store tools/tests/fixtures/talk_place and reads it back.
static class Talk
{
    public const string PlacesEsp = "ArgoniaNWPlaces.esp";
    static readonly FormKey PlayerKey = FormKey.Factory("000014:Skyrim.esm");

    static ConditionFloat Cond(ConditionData d, CompareOperator op) => new() { CompareOperator = op, ComparisonValue = 1, Data = d };

    /// A place's form ids, read as tools/places/formids.py writes them: formids.json and its parts formids.N.json,
    /// one map; a key in two parts is an error. An id is kept for life, so a faction the place's people no longer give
    /// it (its guards gone, a household moved out) still has one and no record: such a key is left out, and the talk
    /// never names a faction the places plugin does not hold.
    public static PlaceIds PlaceFormIds(string placeDir)
    {
        var files = new List<string> { Path.Combine(placeDir, "formids.json") };
        if (Directory.Exists(placeDir)) files.AddRange(Directory.GetFiles(placeDir, "formids.*.json")
            .Select(f => (f, n: int.TryParse(Path.GetFileName(f)[8..^5], out var k) ? k : -1)).Where(t => t.n > 0)
            .OrderBy(t => t.n).Select(t => t.f));
        var ids = new Dictionary<string, uint>(StringComparer.Ordinal);
        foreach (var f in files.Where(File.Exists))
            foreach (var p in JsonDocument.Parse(File.ReadAllText(f)).RootElement.EnumerateObject())
                if (!ids.TryAdd(p.Name, p.Value.GetUInt32())) throw new InvalidOperationException($"{f}: form id key {p.Name} is in two parts");
        if (Factions(placeDir) is { } made)
            foreach (var k in ids.Keys.Where(k => k.StartsWith("fact:") && (k.Count(c => c == ':') == 1 || k.StartsWith("fact:household:")) && !made.Contains(k)).ToList()) ids.Remove(k);
        return new PlaceIds(Path.GetFileName(Path.GetFullPath(placeDir).TrimEnd('/')), ids);
    }

    /// The factions a place's people give it, by their form id keys (tools/places/people.py makes one per name of a
    /// person's faction_ranks and one per household, beside the town's and the crime faction); null with no people file.
    static HashSet<string>? Factions(string placeDir)
    {
        var f = Path.Combine(placeDir, "people.jsonl");
        if (!File.Exists(f)) return null;
        var place = Path.GetFileName(Path.GetFullPath(placeDir).TrimEnd('/')) + ".";
        var made = new HashSet<string>(StringComparer.Ordinal) { "fact:town", "fact:crime" };
        foreach (var ln in File.ReadLines(f).Where(l => l.Trim().Length > 0))
        {
            var p = JsonDocument.Parse(ln).RootElement;
            if (p.TryGetProperty("faction_ranks", out var ranks) && ranks.ValueKind == JsonValueKind.Array)
                foreach (var r in ranks.EnumerateArray())
                    if (r.GetProperty("faction").GetString()!.StartsWith(place)) made.Add("fact:" + r.GetProperty("faction").GetString()![place.Length..]);
            if (p.TryGetProperty("household", out var h) && h.ValueKind == JsonValueKind.Object && h.TryGetProperty("id", out var hid)) made.Add("fact:household:" + hid.GetString());
        }
        return made;
    }

    /// The place has never been built, so it has no form ids and nobody in the places plugin: its talk, written ahead
    /// of it, waits in the store. A place once built has its ids for life, and nobody it has built may be missing from them.
    static bool Unbuilt(string placesDir, string place) => !File.Exists(Path.Combine(placesDir, place, "formids.json"));

    /// A person among the place's people who has no form id yet joined it after its last build: only their own talk waits
    /// for the next one. A talk file of nobody the place has is an error (the caller's).
    static bool Joined(string placesDir, string place, string person)
    {
        var f = Path.Combine(placesDir, place, "people.jsonl");
        return !person.StartsWith('_') && File.Exists(f) && File.ReadLines(f).Where(l => l.Trim().Length > 0)
            .Any(l => JsonDocument.Parse(l).RootElement.TryGetProperty("id", out var id) && id.GetString() == person);
    }

    /// A place's form ids, each key looked up written to ARGONIA_IDS_LOG (`<place>\t<key>`) when it is set: the scenes'
    /// and quests' keys hold the values of the keys their last build looked up, never every id of every place
    /// (tools/questform/ids_used.py)
    public sealed class PlaceIds(string place, Dictionary<string, uint> ids)
    {
        static readonly string? Log = Environment.GetEnvironmentVariable("ARGONIA_IDS_LOG");
        void Note(string key) { if (Log != null) lock (ids) File.AppendAllText(Log, $"{place}\t{key}\n"); }
        public bool TryGetValue(string key, out uint value) { Note(key); return ids.TryGetValue(key, out value); }
        public uint this[string key] { get { Note(key); return ids[key]; } }
    }

    /// One line of a person's store: `<topic>\t<text>`, and a third column, its gate, when the answer holds only for some
    /// players: `faction:<faction id>` (the player is in the faction), `stage:<quest editor id>:<stage>` (that stage of
    /// the quest is done), either with `!` before it for its opposite.
    public static (string topic, string text, string gate) Row(string ln)
    {
        var c = ln.Split('\t');
        if (c.Length > 3) throw new InvalidOperationException($"talk: a line has {c.Length} columns (topic, text, gate): {ln}");
        return (c[0].Trim(), c.Length > 1 ? c[1].Trim() : "", c.Length > 2 ? c[2].Trim() : "");
    }

    /// A gate as its condition: GetInFaction on the player, or GetStageDone; `!` compares not equal. A faction is ours
    /// (story id, editor id ARG_F_<id>): found in the load order (the main quests' plugin) or else made here, the way
    /// the quest form makes it; a quest is found by its editor id in the load order or in this plugin.
    public static ConditionFloat Gate(SkyrimMod mod, FormIds ids, IReadOnlyList<ISkyrimModGetter>? mods, string gate, string where)
    {
        var neg = gate.StartsWith('!'); var p = (neg ? gate[1..] : gate).Split(':');
        ConditionData d;
        if (p.Length == 2 && p[0] == "faction" && p[1].Length > 0)
        {
            var edid = "ARG_F_" + QuestForm.Slug(p[1]);
            var f = (mods ?? []).SelectMany(m => m.Factions).LastOrDefault(x => x.EditorID == edid)?.FormKey ?? QuestForm.OurFaction(mod, ids, p[1]);
            var x = new GetInFactionConditionData { RunOnType = Mutagen.Bethesda.Skyrim.Condition.RunOnType.Reference }; x.Reference.SetTo(PlayerKey); x.Faction.Link.SetTo(f); d = x;
        }
        else if (p.Length == 3 && p[0] == "stage" && int.TryParse(p[2], out var n))
        {
            var q = mod.Quests.FirstOrDefault(x => x.EditorID == p[1])?.FormKey ?? (mods ?? []).SelectMany(m => m.Quests).LastOrDefault(x => x.EditorID == p[1])?.FormKey
                    ?? throw new InvalidOperationException($"talk: {where}: gate {gate}: no quest {p[1]} in the load order");
            var x = new GetStageDoneConditionData { Stage = n }; x.Quest.Link.SetTo(q); d = x;
        }
        else throw new InvalidOperationException($"talk: {where}: gate '{gate}' is neither faction:<id> nor stage:<quest>:<stage> (either with ! before it)");
        return Cond(d, neg ? CompareOperator.NotEqualTo : CompareOperator.EqualTo);
    }

    /// A gate read back from its condition, as the store writes it; null for a condition that is no gate.
    static string? GateOf(IConditionGetter c, Func<FormKey, string?> factionId, Func<FormKey, string?> questEdid)
    {
        var neg = c.CompareOperator == CompareOperator.NotEqualTo ? "!" : "";
        return c.Data switch
        {
            IGetInFactionConditionDataGetter f when f.RunOnType == Mutagen.Bethesda.Skyrim.Condition.RunOnType.Reference => $"{neg}faction:{factionId(f.Faction.Link.FormKey)}",
            IGetStageDoneConditionDataGetter s => $"{neg}stage:{questEdid(s.Quest.Link.FormKey)}:{s.Stage}",
            _ => null,
        };
    }

    /// Builds the place talk of `talkDir` into ARG_Talk; `placesDir` holds each place's formids.json. Nothing is built
    /// (0 returned) when the store is absent. A person with no ref in formids.json, an unknown topic or an empty line
    /// stops the build.
    public static int Place(SkyrimMod mod, string talkDir, string placesDir, FormIds ids, string quest = "ARG_Talk",
                            IReadOnlyList<ISkyrimModGetter>? mods = null)
    {
        if (!Directory.Exists(talkDir)) { Console.WriteLine($"talk: no place talk at {talkDir}"); return 0; }
        var prompts = JsonDocument.Parse(File.ReadAllText(Path.Combine(talkDir, "topics.json"))).RootElement.EnumerateObject().ToDictionary(p => p.Name, p => p.Value.GetString()!);
        var q = mod.Quests.FirstOrDefault(x => x.EditorID == quest) ?? throw new InvalidOperationException($"talk: no {quest} quest to hold the place talk");
        FormKey Key(string name) => new(mod.ModKey, ids.Take("questform", "talk:" + name));
        var rows = new List<(string topic, string person, FormKey who, List<string> lines, string gate)>();
        var names = new Dictionary<string, Dictionary<string, string>>();   // place -> person id -> the name the game shows
        var guards = new Dictionary<string, FormKey>();   // place -> its guard faction: the place's guards tell its shared answers too
        foreach (var dir in Directory.GetDirectories(talkDir).OrderBy(d => d, StringComparer.Ordinal))
        {
            var place = Path.GetFileName(dir);
            names[place] = PeopleNames(talkDir, place);
            var fids = PlaceFormIds(Path.Combine(placesDir, place));
            if (fids.TryGetValue(FormKeyOf("_guard"), out var gl)) guards[place] = new FormKey(ModKey.FromFileName(PlacesEsp), gl);
            if (Unbuilt(placesDir, place))
            {   // the town's key is looked up all the same, so the place's first ids make this step stale (ids_used.py)
                fids.TryGetValue(FormKeyOf("_place"), out _);
                Console.WriteLine($"talk: {place} waits: the place has never been built (no formids.json)");
                continue;
            }
            foreach (var f in Directory.GetFiles(dir, "*.tsv").OrderBy(f => f, StringComparer.Ordinal))
            {
                var person = Path.GetFileNameWithoutExtension(f);
                // _place.tsv holds the place's shared answers: told by anyone of the town faction who has none of their own
                var key = KeyIn(fids, person);
                if (!fids.TryGetValue(key, out var local) && Joined(placesDir, place, person))
                {
                    Console.WriteLine($"talk: {person} waits: they joined {place} after its last build, which gives them their form id");
                    continue;
                }
                if (local == 0) throw new InvalidOperationException($"talk: {person} has no form ({key}) in {place}/formids.json");
                var who = new FormKey(ModKey.FromFileName(PlacesEsp), local);
                foreach (var ln in File.ReadAllLines(f).Where(l => l.Trim().Length > 0))
                {
                    var (topic, text, gate) = Row(ln);
                    if (topic.StartsWith(NameTopic))
                    {   // a topic named for a person of the place, its prompt their name
                        var pid = topic[NameTopic.Length..];
                        if (!names[place].TryGetValue(pid, out var nm)) throw new InvalidOperationException($"talk: {person}: topic '{topic}' names no person of {place}'s people source");
                        prompts[topic] = nm;
                    }
                    else if (!prompts.ContainsKey(topic)) throw new InvalidOperationException($"talk: {person}: topic '{topic}' is not in topics.json");
                    if (text.Length == 0) throw new InvalidOperationException($"talk: {person} {topic}: an empty line");
                    if (person.StartsWith('_') && topic.StartsWith("talk.greet-")) throw new InvalidOperationException($"talk: {place}: a greeting in {person}.tsv (greetings are a person's own)");
                    if (gate.Length > 0 && topic.StartsWith("talk.greet-")) throw new InvalidOperationException($"talk: {person} {topic}: a greeting is never gated");
                    var speaker = person.StartsWith('_') ? $"{person}:{place}" : person;
                    // a topic's rows of one speaker and gate are one INFO's responses, wherever they stand in the file
                    var at = rows.FindIndex(r => r.person == speaker && r.topic == topic && r.gate == gate);
                    if (at >= 0) rows[at].lines.Add(text);
                    else rows.Add((topic, speaker, who, [text], gate));
                }
            }
        }
        // a topic told two ways is one topic with two INFOs whose gates exclude each other (a gate and its opposite), as
        // Skyrim's own are: never two answers that could both hold
        // or a gate and the opposite of one it implies (implies.json beside topics.json: joining the order implies being
        // its contact, so "in the order" and "not its contact" never both hold); between them neither answer shows
        var implies = File.Exists(Path.Combine(talkDir, "implies.json"))
            ? JsonDocument.Parse(File.ReadAllText(Path.Combine(talkDir, "implies.json"))).RootElement.EnumerateObject()
                .ToDictionary(p => p.Name, p => p.Value.EnumerateArray().Select(x => x.GetString()!).ToHashSet())
            : [];
        bool Excludes(string a, string b) => a == "!" + b || b == "!" + a
            || (b.StartsWith('!') && implies.TryGetValue(a, out var ia) && ia.Contains(b[1..]))
            || (a.StartsWith('!') && implies.TryGetValue(b, out var ib) && ib.Contains(a[1..]));
        foreach (var g in rows.Where(r => !r.topic.StartsWith("talk.greet-")).GroupBy(r => (r.topic, r.person)))
        {
            var gates = g.Select(r => r.gate).ToList();
            if (gates.Count == 1) continue;
            if (gates.Count != 2 || gates.Any(x => x.Length == 0) || !Excludes(gates[0], gates[1]))
                throw new InvalidOperationException($"talk: {g.Key.person} {g.Key.topic}: its answers' gates ({string.Join(", ", gates.Select(x => x.Length == 0 ? "none" : x))}) overlap: a topic told two ways has two answers, a gate and its opposite (!gate)");
        }
        var infos = 0;
        DialogTopic? hello = null;
        foreach (var g in rows.GroupBy(r => r.topic).OrderBy(g => g.Key, StringComparer.Ordinal))
        {
            var greet = g.Key is "talk.greet-stranger" or "talk.greet-friend";
            DialogTopic t;
            if (greet)
            {
                if (hello == null)
                {
                    hello = new DialogTopic(Key("hello"), SkyrimRelease.SkyrimSE) { EditorID = "ARG_Talk_Hello", Priority = 50 };
                    hello.Quest.SetTo(q.FormKey);
                    hello.Category = DialogTopic.CategoryEnum.Misc; hello.Subtype = DialogTopic.SubtypeEnum.Hello; hello.SubtypeName = new RecordType("HELO");
                    mod.DialogTopics.Add(hello);
                }
                t = hello;
            }
            else
            {
                var id = TopicEdid(g.Key);
                var branch = new DialogBranch(Key($"branch:{g.Key}"), SkyrimRelease.SkyrimSE) { EditorID = id + "Branch", Category = DialogBranch.CategoryType.Player, Flags = DialogBranch.Flag.TopLevel };
                t = new DialogTopic(Key($"topic:{g.Key}"), SkyrimRelease.SkyrimSE) { EditorID = id, Name = prompts[g.Key], Priority = 40 }; // below the quests' topics (60), as Skyrim's town talk (30-40) sits below its quest topics
                branch.Quest.SetTo(q.FormKey); branch.StartingTopic.SetTo(t.FormKey);
                t.Quest.SetTo(q.FormKey); t.Branch.SetTo(branch.FormKey);
                t.Category = DialogTopic.CategoryEnum.Topic; t.Subtype = DialogTopic.SubtypeEnum.Custom; t.SubtypeName = new RecordType("CUST");
                mod.DialogBranches.Add(branch); mod.DialogTopics.Add(t);
            }
            // a topic's rows are one INFO, a response a row, shown one at a time; a greeting's rows are alternatives,
            // one Random INFO each, as Skyrim's are: of a person's greetings whose conditions hold, the game picks one
            foreach (var (r, i, lines) in g.OrderBy(r => r.person.StartsWith(Shared) ? 2 : r.person.StartsWith('_') ? 1 : 0).ThenBy(r => r.person, StringComparer.Ordinal)
                         .SelectMany(r => greet ? r.lines.Select((l, i) => (r, i, new List<string> { l })) : [(r, 0, r.lines)]))
            {
                var info = new DialogResponses(Key(r.gate.Length > 0 ? $"info:{g.Key}:{r.person}:if:{r.gate}" : i == 0 ? $"info:{g.Key}:{r.person}" : $"info:{g.Key}:{r.person}:{i}"), SkyrimRelease.SkyrimSE) { Flags = new DialogResponseFlags { Flags = greet ? DialogResponses.Flag.Random : 0 } };
                if (!greet) info.Prompt = prompts[g.Key];
                byte n = 1;
                foreach (var piece in lines.SelectMany(QuestForm.Pieces)) info.Responses.Add(new DialogResponse { Text = piece, ResponseNumber = n++, Emotion = Emotion.Neutral });
                // no INFO of Skyrim.esm carries more than eight responses (inspect responsecounts: one at eight, three at
                // seven); the shared Services answers at nine were offered in the game and never said
                if (info.Responses.Count > MaxResponses)
                    throw new InvalidOperationException($"talk: {r.person} {g.Key}{(r.gate.Length > 0 ? " if " + r.gate : "")}: {info.Responses.Count} responses, more than the {MaxResponses} Skyrim's own answers ever carry: shorten it (talk_check --place counts them)");
                // a person's own entry first, the place's shared one after it: the game says the first whose conditions hold
                if (r.person.StartsWith('_'))
                {   // a pool's answer: its faction; the place's shared answer: its town faction OR its guards' (a guard is asked
                    // the way, the services and the people of the place like anyone of it, after the guards' own pool)
                    var f = new GetInFactionConditionData(); f.Faction.Link.SetTo(r.who); var c = Cond(f, CompareOperator.EqualTo);
                    info.Conditions.Add(c);
                    if (r.person.StartsWith(Shared + ":") && guards.TryGetValue(r.person[(Shared.Length + 1)..], out var gk) && gk != r.who)
                    {
                        c.Flags = Mutagen.Bethesda.Skyrim.Condition.Flag.OR;
                        var g2 = new GetInFactionConditionData(); g2.Faction.Link.SetTo(gk); info.Conditions.Add(Cond(g2, CompareOperator.EqualTo));
                    }
                }
                else { var d = new GetIsReferenceConditionData(); d.Target.Link.SetTo(r.who); info.Conditions.Add(Cond(d, CompareOperator.EqualTo)); }
                if (r.gate.Length > 0) info.Conditions.Add(Gate(mod, ids, mods, r.gate, $"{r.person} {g.Key}"));
                if (g.Key.StartsWith(NameTopic))
                {   // offered once the person's name has been said to the player (owner, 2026-12-08)
                    var heard = new GetGlobalValueConditionData(); heard.Global.Link.SetTo(Heard(mod, ids, g.Key[NameTopic.Length..]));
                    info.Conditions.Add(Cond(heard, CompareOperator.EqualTo));
                }
                // a line that says a person's name makes that person's topic open: the name's global set as it ends
                var place = r.person.Contains(':') ? r.person[(r.person.IndexOf(':') + 1)..] : r.person.Split('.')[0];
                var said = names.TryGetValue(place, out var pn)
                    ? pn.Where(n => Says(string.Join(" ", lines), n.Value)).Select(n => n.Key).OrderBy(x => x, StringComparer.Ordinal).ToList()
                    : [];
                if (said.Count > 0)
                {
                    var rowsSaid = said.Select(pid => new QuestForm.Row(24, Heard(mod, ids, pid), 1)).ToList();
                    var script = new ScriptEntry { Name = QuestForm.LineScript };
                    script.Properties.AddRange(QuestForm.Arrays(rowsSaid));
                    script.Properties.Add(new ScriptObjectProperty { Name = "Owner", Object = new FormLink<ISkyrimMajorRecordGetter>(q.FormKey) });
                    var frag = new ScriptFragment { ScriptName = QuestForm.LineScript, FragmentName = "Fragment_End" };
                    info.VirtualMachineAdapter = new DialogResponsesAdapter { Scripts = { script }, ScriptFragments = new ScriptFragments { FileName = QuestForm.LineScript, OnEnd = frag } };
                }
                if (greet)
                {
                    var rank = new GetRelationshipRankConditionData(); rank.TargetNpc.Link.SetTo(PlayerKey);
                    info.Conditions.Add(Cond(rank, g.Key == "talk.greet-friend" ? CompareOperator.GreaterThanOrEqualTo : CompareOperator.LessThan));
                }
                t.Responses.Add(info); infos++;
            }
        }
        Console.WriteLine($"talk: {rows.Select(r => r.person).Distinct().Count()} people, {rows.Select(r => r.topic).Distinct().Count()} topics, {infos} responses");
        return infos;
    }

    /// The quests' rumours (a form's `rumours`: a place person outside the cast pointing at the quest, talk-write rule
    /// 6) into ARG_Talk: one top-level topic ARG_Talk_Rumours ("Rumours"), one INFO per quest and person, gated
    /// GetIsReference to the person's placed ref and to the quest's start window (QuestForm.StartWindow), so the rumour is
    /// heard only while the quest can start. A quest not built (refused) carries no rumour; a person with no placed
    /// ref stops the build.
    /// Each form-built quest's start window (QuestForm.StartWindow: stage conditions only), written by the Argonia.esp
    /// seed for the quests' rumours, which are built after the places plugin (their tellers are its people).
    public static void SaveWindows(string path, List<(string path, JsonElement form)> forms)
    {
        var o = new Dictionary<string, List<object>>();
        foreach (var (_, f) in forms)
        {
            var edid = f.GetProperty("quest").GetProperty("editor_id").GetString()!;
            if (QuestForm.StartWindow(edid) is not { } w) continue;
            o[edid] = [.. w.Select(c => (object)(c.Data switch
            {
                IGetStageConditionDataGetter g => new { fn = "stage", quest = g.Quest.Link.FormKey.ToString(), stage = 0, op = c.CompareOperator.ToString(), value = c.ComparisonValue },
                IGetStageDoneConditionDataGetter g => new { fn = "done", quest = g.Quest.Link.FormKey.ToString(), stage = g.Stage, op = c.CompareOperator.ToString(), value = c.ComparisonValue },
                _ => throw new InvalidOperationException($"{edid}: a start window condition {c.Data.GetType().Name} is not a stage's"),
            }))];
        }
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(path))!);
        File.WriteAllText(path, JsonSerializer.Serialize(o));
    }

    /// The windows SaveWindows wrote, as a window function for Rumours.
    public static Func<string, List<ConditionFloat>?> LoadWindows(string path)
    {
        var d = JsonDocument.Parse(File.ReadAllText(path)).RootElement;
        return edid =>
        {
            if (!d.TryGetProperty(edid, out var l)) return null;
            return [.. l.EnumerateArray().Select(x =>
            {
                ConditionData data;
                var q = FormKey.Factory(x.GetProperty("quest").GetString()!);
                if (x.GetProperty("fn").GetString() == "stage") { var g = new GetStageConditionData(); g.Quest.Link.SetTo(q); data = g; }
                else { var g = new GetStageDoneConditionData { Stage = x.GetProperty("stage").GetInt32() }; g.Quest.Link.SetTo(q); data = g; }
                return new ConditionFloat { Data = data, CompareOperator = Enum.Parse<CompareOperator>(x.GetProperty("op").GetString()!), ComparisonValue = x.GetProperty("value").GetSingle() };
            })];
        };
    }

    public static int Rumours(SkyrimMod mod, List<(string path, JsonElement form)> forms, string placesDir, FormIds ids,
                              Func<string, List<ConditionFloat>?>? window = null, string quest = "ARG_Talk")
    {
        window ??= QuestForm.StartWindow;
        var rows = new List<(string edid, string person, FormKey who, List<string> lines)>();
        foreach (var (path, f) in forms)
        {
            if (!f.TryGetProperty("rumours", out var rs)) continue;
            var edid = f.GetProperty("quest").GetProperty("editor_id").GetString()!;
            foreach (var r in rs.EnumerateArray())
            {
                var place = r.GetProperty("place").GetString()!; var person = r.GetProperty("person").GetString()!;
                var fids = PlaceFormIds(Path.Combine(placesDir, place));
                if (!fids.TryGetValue("actor:" + person, out var local)) throw new InvalidOperationException($"rumours: {person} has no placed ref in {place}/formids.json ({path})");
                var text = r.GetProperty("text").GetString()!;
                var at = rows.FindIndex(x => x.edid == edid && x.person == person);
                if (at >= 0) rows[at].lines.Add(text);
                else rows.Add((edid, person, new FormKey(ModKey.FromFileName(PlacesEsp), local), [text]));
            }
        }
        if (rows.Count == 0) return 0;
        var q = mod.Quests.First(x => x.EditorID == quest);
        FormKey Key(string name) => new(mod.ModKey, ids.Take("questform", "talk:" + name));
        const string prompt = "Have you heard any rumours?";
        var branch = new DialogBranch(Key("branch:talk.rumours"), SkyrimRelease.SkyrimSE) { EditorID = "ARG_Talk_RumoursBranch", Category = DialogBranch.CategoryType.Player, Flags = DialogBranch.Flag.TopLevel };
        var t = new DialogTopic(Key("topic:talk.rumours"), SkyrimRelease.SkyrimSE) { EditorID = "ARG_Talk_Rumours", Name = "Rumours", Priority = 40 };
        branch.Quest.SetTo(q.FormKey); branch.StartingTopic.SetTo(t.FormKey);
        t.Quest.SetTo(q.FormKey); t.Branch.SetTo(branch.FormKey);
        t.Category = DialogTopic.CategoryEnum.Topic; t.Subtype = DialogTopic.SubtypeEnum.Custom; t.SubtypeName = new RecordType("CUST");
        mod.DialogBranches.Add(branch); mod.DialogTopics.Add(t);
        foreach (var r in rows.OrderBy(x => x.edid, StringComparer.Ordinal).ThenBy(x => x.person, StringComparer.Ordinal))
        {
            var gate = window(r.edid);
            if (gate == null) { Console.WriteLine($"rumours: {r.edid} was not built, so {r.person} tells none of it"); continue; }
            var info = new DialogResponses(Key($"info:talk.rumours:{r.edid}:{r.person}"), SkyrimRelease.SkyrimSE) { Prompt = prompt };
            byte n = 1;
            foreach (var piece in r.lines.SelectMany(QuestForm.Pieces)) info.Responses.Add(new DialogResponse { Text = piece, ResponseNumber = n++, Emotion = Emotion.Neutral });
            var d = new GetIsReferenceConditionData(); d.Target.Link.SetTo(r.who);
            info.Conditions.Add(Cond(d, CompareOperator.EqualTo));
            info.Conditions.AddRange(gate);
            t.Responses.Add(info);
        }
        Console.WriteLine($"rumours: {t.Responses.Count} responses for {t.Responses.Count} quest and person pairs");
        return t.Responses.Count;
    }

    public static int SelfTest()
    {
        var fx = Path.Combine("tools", "tests", "fixtures", "talk_place");
        var mod = new SkyrimMod(ModKey.FromFileName("Argonia.esp"), SkyrimRelease.SkyrimSE);
        Add(mod);
        var reg = Path.Combine(Path.GetTempPath(), $"talk-selftest-ids-{Environment.ProcessId}.json");
        File.WriteAllText(reg, "{\"blocks\":{\"questform\":\"0x800000-0x8FFFFF\"},\"ids\":{}}");
        int infos;
        var rumourForm = JsonDocument.Parse("{\"quest\":{\"editor_id\":\"ARG_TEST\"},\"rumours\":[{\"place\":\"fxplace\",\"person\":\"fxplace.ana\",\"text\":\"They say the weir is robbed.\"}]}").RootElement;
        var startGate = new GetStageConditionData(); startGate.Quest.Link.SetTo(FormKey.Factory("000D62:Skyrim.esm"));
        int rumours;
        try
        {
            var fids = FormIds.Load(reg);
            infos = Place(mod, Path.Combine(fx, "talk"), Path.Combine(fx, "places"), fids);
            rumours = Rumours(mod, [("fixture", rumourForm)], Path.Combine(fx, "places"), fids,
                              e => e == "ARG_TEST" ? [new ConditionFloat { CompareOperator = CompareOperator.LessThanOrEqualTo, ComparisonValue = 10, Data = startGate }] : null);
        }
        finally { File.Delete(reg); }
        Generate.InfoOrder(mod);
        var dir = Directory.CreateTempSubdirectory("talk-selftest").FullName;
        var path = Path.Combine(dir, "Argonia.esp");
        var fails = new List<string>();
        void Check(bool ok, string what) { if (!ok) fails.Add(what); }
        try
        {
            mod.BeginWrite.ToPath(path).WithNoLoadOrder().WithExtraIncludedMasters([ModKey.FromFileName(PlacesEsp)]).Write();
            var back = (ISkyrimModGetter)SkyrimMod.CreateFromBinaryOverlay(path, SkyrimRelease.SkyrimSE);
            var rec = back.DialogTopics.SelectMany(t => t.Responses.Select(r => (t, r))).ToList();
            Check(infos == 9 && rumours == 1 && rec.Count == 10, $"10 responses, built {infos} + {rumours} read back {rec.Count}");
            // a topic told two ways: one topic, two INFOs, gated on the player's faction and its opposite
            var place = back.DialogTopics.Where(t => t.EditorID == "ARG_Talk_Place").ToList();
            static bool InFac(IDialogResponsesGetter r, CompareOperator op) => r.Conditions.Any(c => c.Data is IGetInFactionConditionDataGetter g
                && c.CompareOperator == op && c is IConditionFloatGetter f && f.ComparisonValue == 1 && g.RunOnType == Mutagen.Bethesda.Skyrim.Condition.RunOnType.Reference);
            Check(place.Count == 1 && place[0].Responses.Count == 2, "one This place topic with two answers");
            Check(place.Count == 1 && place[0].Responses.Any(r => InFac(r, CompareOperator.NotEqualTo) && r.Responses.Count == 1 && r.Responses[0].Text.String == "Stranger answer."), "the stranger's answer: the player not in the faction");
            Check(place.Count == 1 && place[0].Responses.Any(r => InFac(r, CompareOperator.EqualTo) && r.Responses.Count == 2 && r.Responses[1].Text.String == "Member second line."), "the member's answer: the player in the faction, its two lines one INFO");
            var tb = ReadBack(path, Path.Combine(fx, "talk"), Path.Combine(fx, "places"), "ARG_Talk");
            Check(tb.Count == 0, $"the place talk reads back to zero, gates and all: {string.Join("; ", tb)}");
            // gates that could both hold are refused: two answers of one topic must be a gate and its opposite
            var bad = Directory.CreateTempSubdirectory("talk-selftest-bad").FullName;
            try
            {
                Directory.CreateDirectory(Path.Combine(bad, "fxplace"));
                File.Copy(Path.Combine(fx, "talk", "topics.json"), Path.Combine(bad, "topics.json"));
                File.WriteAllText(Path.Combine(bad, "fxplace", "fxplace.bo.tsv"), "talk.place\tOne.\tfaction:faction.fx-order\ntalk.place\tTwo.\tstage:ARG_X:10\n");
                var m2 = new SkyrimMod(ModKey.FromFileName("Argonia.esp"), SkyrimRelease.SkyrimSE); Add(m2);
                var reg2 = Path.Combine(dir, "ids2.json"); File.WriteAllText(reg2, "{\"blocks\":{\"questform\":\"0x800000-0x8FFFFF\"},\"ids\":{}}");
                string? err = null;
                try { Place(m2, bad, Path.Combine(fx, "places"), FormIds.Load(reg2)); } catch (InvalidOperationException e) { err = e.Message; }
                Check(err != null && err.Contains("overlap"), $"overlapping gates refused: {err ?? "built"}");
                // a gate and the opposite of one it implies are exclusive once implies.json declares it
                File.WriteAllText(Path.Combine(bad, "fxplace", "fxplace.bo.tsv"), "talk.place\tMember.\tfaction:faction.fx-order\ntalk.place\tStranger.\t!faction:faction.fx-contact\n");
                File.WriteAllText(Path.Combine(bad, "implies.json"), "{\"faction:faction.fx-order\": [\"faction:faction.fx-contact\"]}");
                var m3 = new SkyrimMod(ModKey.FromFileName("Argonia.esp"), SkyrimRelease.SkyrimSE); Add(m3);
                err = null;
                try { Place(m3, bad, Path.Combine(fx, "places"), FormIds.Load(reg2)); } catch (InvalidOperationException e) { err = e.Message; }
                Check(err == null, $"a gate and the opposite of what it implies are accepted: {err}");
                // the talk of a place never built waits, and stops nobody else's
                Directory.CreateDirectory(Path.Combine(bad, "fxahead"));
                File.WriteAllText(Path.Combine(bad, "fxahead", "_place.tsv"), "talk.place\tWritten ahead.\n");
                var m4 = new SkyrimMod(ModKey.FromFileName("Argonia.esp"), SkyrimRelease.SkyrimSE); Add(m4);
                err = null;
                try { Place(m4, bad, Path.Combine(fx, "places"), FormIds.Load(reg2)); } catch (InvalidOperationException e) { err = e.Message; }
                Check(err == null && !m4.DialogTopics.SelectMany(t => t.Responses).SelectMany(x => x.Responses).Any(x => x.Text.String == "Written ahead."),
                      $"the talk of a place never built waits: {err}");
            }
            finally { Directory.Delete(bad, true); }
            // a faction's id outlives the faction: with no guard among the people, the shared answer names no guard faction
            var lone = Directory.CreateTempSubdirectory("talk-selftest-lone").FullName;
            try
            {
                var lp = Path.Combine(lone, "fxplace"); Directory.CreateDirectory(lp);
                File.Copy(Path.Combine(fx, "places", "fxplace", "formids.json"), Path.Combine(lp, "formids.json"));
                File.WriteAllText(Path.Combine(lp, "people.jsonl"), "{\"id\":\"fxplace.ana\",\"faction_ranks\":[{\"faction\":\"fxplace.town\",\"rank\":0}]}\n");
                Check(!PlaceFormIds(lp).TryGetValue("fact:guard", out _) && PlaceFormIds(lp).TryGetValue("fact:town", out _), "a faction nobody of the place is in has no form to name");
                File.AppendAllText(Path.Combine(lp, "people.jsonl"), "{\"id\":\"fxplace.bo\",\"faction_ranks\":[{\"faction\":\"fxplace.guard\",\"rank\":0}]}\n");
                Check(PlaceFormIds(lp).TryGetValue("fact:guard", out _), "a faction somebody is in is named");
                Check(KeyIn(PlaceFormIds(lp), Shared) == "fact:town", "the shared answer is the town's where there is one");
                File.WriteAllText(Path.Combine(lp, "formids.json"), "{\"fact:guard\":65540}");
                Check(KeyIn(PlaceFormIds(lp), Shared) == "fact:guard", "a place of guards alone: the shared answer is its guards'");
                Check(Joined(lone, "fxplace", "fxplace.ana") && !Joined(lone, "fxplace", "fxplace.nobody") && !Joined(lone, "fxplace", Shared),
                      "the talk of one of the place's people who joined after its last build waits; a talk file of nobody there is an error");
            }
            finally { Directory.Delete(lone, true); }
            var rum = back.DialogTopics.Where(t => t.EditorID == "ARG_Talk_Rumours").SelectMany(t => t.Responses).ToList();
            Check(rum.Count == 1 && rum[0].Responses[0].Text.String == "They say the weir is robbed." && rum[0].Conditions.Any(c => c.Data is IGetStageConditionDataGetter && c.CompareOperator == CompareOperator.LessThanOrEqualTo),
                  "the rumour is gated to its person and to the quest's start window");
            // the windows file the Argonia.esp seed writes for the rumours built after the places plugin: the window
            // read back from it gates the same, and the rumours read back against their forms to zero
            var wf = Path.Combine(dir, "windows.json");
            File.WriteAllText(wf, "{\"ARG_TEST\":[{\"fn\":\"stage\",\"quest\":\"000D62:Skyrim.esm\",\"stage\":0,\"op\":\"LessThanOrEqualTo\",\"value\":10}]}");
            var lw = LoadWindows(wf)("ARG_TEST");
            Check(lw is { Count: 1 } && lw[0].Data is GetStageConditionData && lw[0].CompareOperator == CompareOperator.LessThanOrEqualTo && lw[0].ComparisonValue == 10, "a saved start window loads back as its stage condition");
            var rb = RumoursBack(path, [("fixture", rumourForm)], Path.Combine(fx, "places"), LoadWindows(wf));
            Check(rb.Count == 0, $"the rumours read back to zero: {string.Join("; ", rb)}");
            var ana = FormKey.Factory("010001:" + PlacesEsp); var bo = FormKey.Factory("010002:" + PlacesEsp);
            static bool Gated(IDialogResponsesGetter r, FormKey who, CompareOperator? rank) =>
                r.Conditions.Any(c => c.Data is IGetIsReferenceConditionDataGetter g && g.Target.Link.FormKey == who && c.CompareOperator == CompareOperator.EqualTo)
                && (rank == null || r.Conditions.Any(c => c.Data is IGetRelationshipRankConditionDataGetter && c.CompareOperator == rank && c is IConditionFloatGetter f && f.ComparisonValue == 1));
            var hello = rec.Where(x => x.t.EditorID == "ARG_Talk_Hello").Select(x => x.r).ToList();
            Check(hello.Count == 3, "three Hello responses: a greeting a row");
            Check(hello.Any(r => Gated(r, ana, CompareOperator.LessThan) && r.Responses.Count == 1 && r.Responses[0].Text.String == "Second stranger line." && r.Flags!.Flags.HasFlag(DialogResponses.Flag.Random)), "Ana's second stranger greeting is its own Random INFO");
            Check(hello.Any(r => Gated(r, ana, CompareOperator.LessThan) && r.Responses[0].Text.String == "Stranger line."), "Ana's stranger greeting: her ref, rank < 1");
            Check(hello.Any(r => Gated(r, ana, CompareOperator.GreaterThanOrEqualTo) && r.Responses[0].Text.String == "Friend line."), "Ana's friend greeting: her ref, rank >= 1");
            var self = back.DialogTopics.Where(t => t.EditorID == "ARG_Talk_Self").ToList();
            Check(self.Count == 1 && self[0].Name?.String == "Yourself" && self[0].Responses.Count == 4, "one top-level Yourself topic with four responses");
            Check(self.Count == 1 && self[0].Responses[^2].Responses[0].Text.String == "The guard says." && self[0].Responses[^2].Conditions.Any(c => c.Data is IGetInFactionConditionDataGetter g && g.Faction.Link.FormKey == FormKey.Factory("010004:" + PlacesEsp)), "a pool is gated to its faction, after the people's own and before the shared answer");
            var town = FormKey.Factory("010003:" + PlacesEsp);
            Check(self.Count == 1 && self[0].Responses[^1].Responses[0].Text.String == "The place says." && self[0].Responses[^1].Conditions.Any(c => c.Data is IGetInFactionConditionDataGetter g && g.Faction.Link.FormKey == town && c.CompareOperator == CompareOperator.EqualTo && c is IConditionFloatGetter f && f.ComparisonValue == 1), "the shared answer is gated to the town faction and comes after the people's own");
            Check(self.Count == 1 && self[0].Responses.Any(r => Gated(r, ana, null) && r.Responses.Count == 2 && r.Responses[1].Text.String == "Second line."), "Ana's two lines are one INFO, in order");
            Check(self.Count == 1 && self[0].Responses.Any(r => Gated(r, bo, null) && r.Responses[0].Text.String == "Bo speaks."), "Bo's response is gated to Bo's ref");
            Check(back.DialogBranches.Count == 3 && back.DialogBranches.All(b => b.Flags == DialogBranch.Flag.TopLevel), "three top-level branches (Yourself, This place, Rumours)");
        }
        finally { Directory.Delete(dir, true); }
        foreach (var f in fails) Console.WriteLine("FAIL " + f);
        Console.WriteLine(fails.Count == 0 ? "talk selftest: PASS" : $"talk selftest: {fails.Count} FAIL");
        return fails.Count == 0 ? 0 : 1;
    }

    /// The places' own talk quest, in the plugin built after ArgoniaNWPlaces.esp (plugin.sh scenes): ARG_Talk's shape
    /// without the voice, which stays in Argonia.esp.
    public const string PlaceQuest = "ARG_PlaceTalk";
    public static void AddPlaceQuest(SkyrimMod mod, FormIds ids)
    {
        // its form id is the registry's, as every record of the talk: a next-free id of the plugin can be one the
        // registry hands to a talk record later in the same build
        var q = new Quest(new FormKey(mod.ModKey, ids.Take("questform", "talk:quest:" + PlaceQuest)), SkyrimRelease.SkyrimSE) { EditorID = PlaceQuest };
        mod.Quests.Add(q);
        q.Name = "Place talk"; q.Flags = Quest.Flag.StartGameEnabled; q.Priority = 20; q.Type = Quest.TypeEnum.Misc;
        q.Stages.Add(new QuestStage { Index = 0, Flags = QuestStage.Flag.StartUpStage, LogEntries = { new QuestLogEntry { Flags = 0 } } });
    }

    /// The place talk read back from a written plugin and compared with the store: every (topic, person, text) of the
    /// store is one response set of the quest gated to that person's ref, and nothing else; the differences, or none.
    public const string Shared = "_place";
    /// The most responses one answer carries: Skyrim.esm's most (inspect responsecounts).
    public const int MaxResponses = 8;
    /// A topic named for a person of the place: `talk.name:<person id>`, its prompt the person's name.
    public const string NameTopic = "talk.name:";

    /// The topic's editor id: ARG_Talk_<Topic> for a standing topic, ARG_Talk_Name_<person> for a person's.
    public static string TopicEdid(string topic) => topic.StartsWith(NameTopic)
        ? "ARG_Talk_Name_" + QuestForm.Slug(topic[NameTopic.Length..])
        : "ARG_Talk_" + string.Concat(topic.Split('.')[1].Split('-').Select(p => char.ToUpper(p[0]) + p[1..]));

    /// The place's people by id with the name the game shows them by, from its people source (newworld/sources/people,
    /// beside the talk store's story folder); a person shown as "Guard" has no name of their own to be heard.
    public static Dictionary<string, string> PeopleNames(string talkDir, string place)
    {
        var f = Path.GetFullPath(Path.Combine(talkDir, "..", "..", "sources", "people", place + ".json"));
        var d = new Dictionary<string, string>(StringComparer.Ordinal);
        if (!File.Exists(f)) return d;
        var root = JsonDocument.Parse(File.ReadAllText(f)).RootElement;
        if (root.ValueKind != JsonValueKind.Object || !root.TryGetProperty("people", out var people)) return d;   // lookups.json and the like
        foreach (var p in people.EnumerateArray())
            if (p.TryGetProperty("name", out var n) && n.GetString() is { Length: > 0 } s && s != "Guard"
                && p.TryGetProperty("id", out var id) && id.GetString() is { } pid) d[pid] = s;
        return d;
    }

    /// Whether a line says a name, as a whole word (a name followed by 's counts).
    public static bool Says(string text, string name) =>
        Regex.IsMatch(text, $@"(?<![\w-]){Regex.Escape(name)}(?![\w-])");

    /// The global that records a person's name has been said to the player: ARG_Heard_<person>, 0 until a line says it.
    static FormKey Heard(SkyrimMod mod, FormIds ids, string pid)
    {
        var made = mod.Globals.FirstOrDefault(x => x.EditorID == "ARG_Heard_" + QuestForm.Slug(pid));   // a scene's line may have made it
        if (made != null) return made.FormKey;
        var fk = new FormKey(mod.ModKey, ids.Take("questform", "talk:heard:" + pid));
        if (!mod.Globals.ContainsKey(fk))
            mod.Globals.Add(new GlobalShort(fk, SkyrimRelease.SkyrimSE) { EditorID = "ARG_Heard_" + QuestForm.Slug(pid), Data = 0 });
        return fk;
    }

    /// The formids key a talk file's lines are gated to: a person's placed ref; `_place` the town faction (the shared
    /// answer, said last); `_<faction>` a pool, said by everyone of that faction (`_guard`, `_household.<id>`) who
    /// has no line of their own, before the shared answer.
    /// A place of guards alone (Marshgate Watch's four wardens) has no town faction: its shared answer is its guards'.
    static string KeyIn(PlaceIds fids, string stem) => stem == Shared && !fids.TryGetValue(FormKeyOf(Shared), out _)
        && fids.TryGetValue(FormKeyOf("_guard"), out _) ? FormKeyOf("_guard") : FormKeyOf(stem);
    static string FormKeyOf(string stem) => stem == Shared ? "fact:town"
        : stem.StartsWith('_') ? "fact:" + (stem.StartsWith("_household.") ? "household:" + stem["_household.".Length..] : stem[1..]) : "actor:" + stem;

    public static List<string> ReadBack(string esp, string talkDir, string placesDir, string quest = PlaceQuest,
                                        IReadOnlyList<ISkyrimModGetter>? mods = null)
    {
        // a gate is compared by the editor ids it names (a faction's ARG_F_<id>, a quest's own)
        static string Want(string gate)
        {
            if (gate.Length == 0) return "";
            var neg = gate.StartsWith('!') ? "!" : ""; var p = gate.TrimStart('!').Split(':');
            return p[0] == "faction" ? $"{neg}faction:ARG_F_{QuestForm.Slug(p[1])}" : gate;
        }
        var want = new HashSet<string>();
        foreach (var dir in Directory.GetDirectories(talkDir))
        {
            if (Unbuilt(placesDir, Path.GetFileName(dir))) continue;
            var fids = PlaceFormIds(Path.Combine(placesDir, Path.GetFileName(dir)));
            foreach (var f in Directory.GetFiles(dir, "*.tsv"))
            {
                var name = Path.GetFileNameWithoutExtension(f);
                if (!fids.TryGetValue(KeyIn(fids, name), out var mine) && Joined(placesDir, Path.GetFileName(dir), name)) continue;
                if (mine == 0) throw new InvalidOperationException($"talk: {name} has no form in {Path.GetFileName(dir)}/formids.json");
                var who = new FormKey(ModKey.FromFileName(PlacesEsp), mine).ToString();
                if (name == Shared && KeyIn(fids, name) == FormKeyOf(Shared) && fids.TryGetValue(FormKeyOf("_guard"), out var gl)) who += "+" + new FormKey(ModKey.FromFileName(PlacesEsp), gl);
                foreach (var g in File.ReadAllLines(f).Where(l => l.Trim().Length > 0).Select(Row).GroupBy(r => (r.topic, r.gate)))
                    if (g.Key.topic.StartsWith("talk.greet-")) foreach (var r in g) want.Add($"hello|{who}||{r.text}"); // a greeting a row
                    else want.Add($"{g.Key.topic}|{who}|{Want(g.Key.gate)}|{string.Join(" ", g.Select(r => r.text))}");
            }
        }
        // a person's topic is read back by its editor id (ARG_Talk_Name_<person>), the store's topics named for people
        var byEdid = want.Select(w => w.Split('|')[0]).Where(t => t.StartsWith(NameTopic)).Distinct().ToDictionary(TopicEdid, t => t);
        var back = SkyrimMod.CreateFromBinaryOverlay(esp, SkyrimRelease.SkyrimSE);
        var q = back.Quests.Single(x => x.EditorID == quest);
        var all = (mods ?? []).Append(back).ToList();
        // each form a gate names is resolved by the load order's link cache, once: a walk of every record of the load
        // order per condition took minutes once the hearings' talk gated on their stages
        var cache = all.ToImmutableLinkCache<ISkyrimMod, ISkyrimModGetter>();
        var edids = new Dictionary<FormKey, string?>();
        string? Edid(FormKey k)
        {
            if (!edids.TryGetValue(k, out var e))
                edids[k] = e = cache.TryResolveIdentifier(k, out var id) && id is not null ? id : k.ToString();
            return e;
        }
        var got = new HashSet<string>();
        foreach (var t in back.DialogTopics.Where(t => t.Quest.FormKey == q.FormKey && t.EditorID != "ARG_Talk_Rumours"))
            foreach (var r in t.Responses)
            {
                var data = r.Conditions.Select(c => c.Data).ToList();
                var who = data.OfType<IGetIsReferenceConditionDataGetter>().Select(d => d.Target.Link.FormKey)
                    .Concat(data.OfType<IGetInFactionConditionDataGetter>().Where(d => d.RunOnType != Mutagen.Bethesda.Skyrim.Condition.RunOnType.Reference).Select(d => d.Faction.Link.FormKey)).Select(k => k.ToString()).Aggregate((a, b) => a + "+" + b);
                var topic = t.Subtype == DialogTopic.SubtypeEnum.Hello ? "hello"
                    : byEdid.TryGetValue(t.EditorID!, out var named) ? named
                    : "talk." + Regex.Replace(t.EditorID!["ARG_Talk_".Length..], "(?<!^)([A-Z])", "-$1").ToLowerInvariant();
                var gate = string.Join(",", r.Conditions.Select(c => GateOf(c, Edid, Edid)).OfType<string>());
                got.Add($"{topic}|{who}|{gate}|{string.Join(" ", r.Responses.Select(x => x.Text.String))}");
            }
        // a greeting's two standings share one Hello topic: compared as hello
        return [.. want.Except(got).Select(x => "store only: " + x).Concat(got.Except(want).Select(x => "built only: " + x)).Order()];
    }

    /// The rumours read back: every (teller's ref, text) the forms give is one response of ARG_Talk_Rumours, and nothing
    /// else; a rumour whose quest has no window (not built) is told by nobody, on both sides.
    public static List<string> RumoursBack(string esp, List<(string path, JsonElement form)> forms, string placesDir, Func<string, List<ConditionFloat>?> window)
    {
        var want = new HashSet<string>();
        foreach (var (_, f) in forms)
        {
            if (!f.TryGetProperty("rumours", out var rs) || window(f.GetProperty("quest").GetProperty("editor_id").GetString()!) == null) continue;
            foreach (var g in rs.EnumerateArray().GroupBy(r => (r.GetProperty("place").GetString()!, r.GetProperty("person").GetString()!)))
                want.Add($"{new FormKey(ModKey.FromFileName(PlacesEsp), PlaceFormIds(Path.Combine(placesDir, g.Key.Item1))["actor:" + g.Key.Item2])}|{string.Join(" ", g.Select(r => r.GetProperty("text").GetString()!.Trim()))}");
        }
        // a person's topic is read back by its editor id (ARG_Talk_Name_<person>), the store's topics named for people
        var byEdid = want.Select(w => w.Split('|')[0]).Where(t => t.StartsWith(NameTopic)).Distinct().ToDictionary(TopicEdid, t => t);
        var back = SkyrimMod.CreateFromBinaryOverlay(esp, SkyrimRelease.SkyrimSE);
        var got = back.DialogTopics.Where(t => t.EditorID == "ARG_Talk_Rumours").SelectMany(t => t.Responses)
            .Select(r => $"{r.Conditions.Select(c => c.Data).OfType<IGetIsReferenceConditionDataGetter>().Single().Target.Link.FormKey}|{string.Join(" ", r.Responses.Select(x => x.Text.String))}").ToHashSet();
        return [.. want.Except(got).Select(x => "forms only: " + x).Concat(got.Except(want).Select(x => "built only: " + x)).Order()];
    }

    public static void Add(SkyrimMod mod)
    {
        var q = mod.Quests.AddNew("ARG_Talk");
        q.Name = "Talk";
        q.Flags = Quest.Flag.StartGameEnabled;
        q.Priority = 20;
        q.Type = Quest.TypeEnum.Misc;
        q.Stages.Add(new QuestStage { Index = 0, Flags = QuestStage.Flag.StartUpStage, LogEntries = { new QuestLogEntry { Flags = 0 } } });
        mod.VoiceTypes.AddNew("ARG_TalkSilentVoice");
    }

    // Every person we place has a voice: a base of ours drawn through Use Traits speaks with its template's voice, and a
    // voiceless BM&V template (1DE49D, ArgonianMaleTribeLeader1) leaves the person with no dialogue at all. The template at
    // the end of the Traits chain is overridden with ARG_TalkSilentVoice, as Add does for voiceless talkers.
    public static void Voices(SkyrimMod mod, List<ISkyrimModGetter> mods)
    {
        var npcs = Survey.Winners<INpcGetter>(mods);
        foreach (var n in mod.Npcs) npcs[n.FormKey] = (n, mod.ModKey);
        var silent = mod.VoiceTypes.First(v => v.EditorID == "ARG_TalkSilentVoice");
        var races = Survey.Winners<IRaceGetter>(mods);
        var done = new List<string>();
        foreach (var r in mod.EnumerateMajorRecords<IPlacedNpcGetter>().ToList())
        {
            if (!npcs.TryGetValue(r.Base.FormKey, out var b) || b.rec.FormKey.ModKey != mod.ModKey) continue;
            if (!races.TryGetValue(b.rec.Race.FormKey, out var race) || !race.rec.Flags.HasFlag(Race.Flag.Playable)) continue; // people, not creatures
            var v = b.rec;
            for (var i = 0; i < 8 && v.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.Traits) && npcs.TryGetValue(v.Template.FormKey, out var t); i++) v = t.rec;
            if (!v.Voice.IsNull) continue;
            var own = mod.Npcs.FirstOrDefault(x => x.FormKey == v.FormKey);
            if (own == null) { own = (Npc)v.DeepCopy(); mod.Npcs.Add(own); }
            own.Voice.SetTo(silent.FormKey);
            npcs[own.FormKey] = (own, mod.ModKey);
            done.Add(own.EditorID ?? own.FormKey.ToString());
        }
        Console.WriteLine($"voices: {done.Count} voiceless bases given ARG_TalkSilentVoice ({string.Join(", ", done)})");
    }
}
