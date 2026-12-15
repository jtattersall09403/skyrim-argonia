using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

// ServiceGate: a person's trade or training opened by a quest number (docs/design/blocks.md, "A service opened by a
// quest number"). Rows of newworld/story/data/service_gates.json (place, seq, person, number) name a give of a place
// record; the places build leaves that person out of our barter and trainer factions (tools/places/people.py), so
// none of the places plugin's ServiceTalk lines (ArgoniaNWPlaces.esp, tools/ArgoniaPlaces/Build/ServiceTalk.cs) passes
// for them. This pass overrides ServiceTalk's topic in the quests plugin and adds one copy of its line (a barter line,
// or the training line of the skill whose JobTrainer<Skill>Faction the person is in), conditioned on the person's
// base (GetIsID), the quest number's global == 1 and, for barter, GetOffersServicesNow: as Bethesda gates a person's
// service on a quest's state in its own lines (Skyrim.esm's DA06 gates a trainer's training line on its quest's stage:
// CoreHolds.cs cites it, read with `plugin.sh inspect infos:<topic>`). The skill's trainer line keeps its skill-faction condition.
static class ServiceGate
{
    const string BarterTopic = "ANP_ServiceTalkOfferServicesTopic", TrainTopic = "ANP_ServiceTalkOffersTrainingTopic";
    public record Gate(string Place, int Seq, string Person, string Number);

    public static List<Gate> Load(string gates) => File.Exists(gates)
        ? JsonDocument.Parse(File.ReadAllText(gates)).RootElement.GetProperty("gates").EnumerateArray()
            .Select(g => new Gate(g.GetProperty("place").GetString()!, g.GetProperty("seq").GetInt32(), g.GetProperty("person").GetString()!, g.GetProperty("number").GetString()!)).ToList()
        : [];

    static string KindOf(string giveFile, Gate g)
    {
        foreach (var l in File.ReadLines(giveFile).Where(l => l.Length > 2))
        {
            var r = JsonDocument.Parse(l).RootElement;
            if (r.GetProperty("place_id").GetString() == g.Place && r.GetProperty("seq").GetInt32() == g.Seq) return r.GetProperty("give_kind_id").GetString()!;
        }
        throw new InvalidDataException($"service gate: {g.Place} has no give at seq {g.Seq}");
    }

    static ConditionFloat Cond(ConditionData d) => new() { CompareOperator = CompareOperator.EqualTo, ComparisonValue = 1, Data = d };

    /// Adds each gated person's line to this plugin; returns how many lines it added.
    public static int Apply(SkyrimMod mod, IReadOnlyList<ISkyrimModGetter> mods, FormIds ids, string gates, string giveFile, string placesDir)
    {
        var n = 0;
        foreach (var g in Load(gates))
        {
            var kind = KindOf(giveFile, g);
            var pf = Talk.PlaceFormIds(Path.Combine(placesDir, g.Place));
            var key = "npc:" + g.Person;
            if (!pf.TryGetValue(key, out var local)) throw new InvalidDataException($"service gate: {g.Place}: no form id for {key}");
            var npcKey = new FormKey(ModKey.FromFileName(Talk.PlacesEsp), local);
            var npc = mods.SelectMany(m => m.Npcs).LastOrDefault(x => x.FormKey == npcKey)
                ?? throw new InvalidDataException($"service gate: {g.Place}: {npcKey} is not in the places plugin");
            var glob = mod.Globals.FirstOrDefault(x => x.EditorID == "ARG_N_" + QuestForm.Slug(g.Number))
                ?? throw new InvalidDataException($"service gate: no quest builds the number {g.Number} (a quest form must name it)");
            var train = kind == "trainer";
            if (!train && !kind.StartsWith("trader")) throw new InvalidDataException($"service gate: {g.Place} seq {g.Seq} is a {kind}: only a trader or a trainer is a service");
            var topic = mods.SelectMany(m => m.DialogTopics).LastOrDefault(t => t.EditorID == (train ? TrainTopic : BarterTopic))
                ?? throw new InvalidDataException("service gate: the places plugin holds no ServiceTalk topic (a trader or trainer in a place builds it)");
            // the person's skill factions (JobTrainer<Skill>Faction): never our own trainer faction, which every training line asks for
            var skillFactions = npc.Factions.Select(f => f.Faction.FormKey).Where(f => mods.SelectMany(m => m.Factions)
                .Any(x => x.FormKey == f && (x.EditorID ?? "").StartsWith("JobTrainer") && x.EditorID != "JobTrainerFaction")).ToHashSet();
            var npcFactions = skillFactions;
            // the copied line: the one barter line; or the training line whose skill faction the person is in
            var line = topic.Responses.Where(i => train
                    ? i.Conditions.Select(c => c.Data).OfType<IGetInFactionConditionDataGetter>().Any(d => npcFactions.Contains(d.Faction.Link.FormKey))
                    : true).ToList();
            if (line.Count != 1) throw new InvalidDataException($"service gate: {g.Person}: {line.Count} ServiceTalk lines fit (one expected)");
            var o = mod.DialogTopics.FirstOrDefault(t => t.FormKey == topic.FormKey);
            if (o == null) { o = topic.DeepCopy(); o.Responses.Clear(); mod.DialogTopics.Add(o); }
            var info = (DialogResponses)line[0].Duplicate(new FormKey(mod.ModKey, ids.Take("questform", $"servicegate:{g.Place}:{g.Seq}")));
            info.EditorID = null;
            info.Conditions.Clear();
            var who = new GetIsIDConditionData(); who.Object.Link.SetTo(npcKey);
            info.Conditions.Add(Cond(who));
            var v = new GetGlobalValueConditionData(); v.Global.Link.SetTo(glob.FormKey);
            info.Conditions.Add(Cond(v));
            // barter inside the vendor faction's hours; training only for the skill's trainer faction, as the original line
            if (train) foreach (var c in line[0].Conditions.Where(c => c.Data is IGetInFactionConditionDataGetter d && npcFactions.Contains(d.Faction.Link.FormKey))) info.Conditions.Add(c.DeepCopy());
            else info.Conditions.Add(Cond(new GetOffersServicesNowConditionData()));
            o.Responses.Add(info);
            n++;
        }
        Console.WriteLine($"service gates: {n} service line(s) opened by a quest number");
        return n;
    }
}
