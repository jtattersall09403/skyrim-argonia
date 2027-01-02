using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Noggog;

// QuestForm: the one generic builder. Every quest form (tools/questform/schema.json; docs/design/quest-form.md, "How a
// form becomes records") becomes the same shape of records, and no quest has code of its own:
//   the quest       QUST, Run Once, Main Quest (kind main) or Side Quest, Start Game Enabled when it runs from a new game;
//                   one log entry per stage (text when shown; Complete or Fail Quest on an ending); its objectives
//   the people and things  one forced-reference alias per ref (the alias's name is the ref id); an existing ref made
//                   persistent; a new one placed from its anchor (Snap on the navmesh, or the Surface under it),
//                   persistent; a person on a base of ours templated on the form's base (hostile: its template's AI, ringed);
//                   a thing in a container, or in a person's pocket, by a create-in alias; a lock (XLOC) and an owner (XOWN) on
//                   a door or a thing placed or overridden; a new container's contents, its own copy of the base with those items
//                   and no respawn
//   the stage rows  ARG_QuestStages on the quest: every stage's work as rows of three arrays (Op, What, Num) that
//                   ARG_Effects carries out; one fragment per stage that has rows
//   the lines       topics and responses; ARG_LineEffects on every response with the line's rows; the speaks-first
//                   person's one force-greet package (template ForceGreet), the line a Blocking branch's start topic
//   the triggers    vanilla's default alias scripts (take, use, read, death); another quest's stage as rows in that quest
//   who must live   a failed ending on their death (vanilla's death script; for a main or faction quest the mortal
//                   watch, ARG_MortalWatch, with the message box), and the start's check that they are alive
// Form ids come from plugin/questform-formids.json (FormIds), named by the quest id and the ref or line id, so adding a
// quest never moves another's. Anything the builder cannot build exactly fails the build with one line naming the quest
// and the rule (Refused); it never approximates. `questform --selftest` proves each refusal on hand-made forms.
static class QuestForm
{
    public sealed class Refused(string quest, string rule, string what) : Exception($"questform {quest}: {rule}: {what}")
    {
        public readonly string Rule = rule, Quest = quest;
    }

    // ---- the operations of ARG_Effects (papyrus/ARG_Effects.psc; the numbers are the script's)
    public static class Op
    {
        public const int SetStage = 1, ShowObjective = 2, CompleteObjective = 3, FailObjective = 4, SetActive = 5, StopQuest = 6,
            IncSideQuests = 7, FailIfDead = 8, SetStageIfRunning = 9, IfStageDone = 10, IfQuestOpen = 11, StartOnStage = 12, IfStageAtMost = 13, IfHolds = 14,
            CompleteAll = 15, FailAll = 16,
            GiveItem = 20, TakeItem = 21, GiveGold = 22, TakeGold = 23, SetNumber = 24, AddNumber = 25, JoinFaction = 26,
            SetRank = 27, ChangeRegard = 28, SwitchOn = 29, SwitchOff = 30, LockDoor = 31, UnlockDoor = 32, ShowMessage = 33,
            SpeakerHostile = 34, StartQuest = 35, GiveOwnership = 36, TeachSpell = 37, ForgetSpell = 38, MakeEnemy = 39, MakePeace = 40,
            LeaveFaction = 41, AddPerk = 42, RemovePerk = 43, MarkOnMap = 44, SetBounty = 45, OwnRoom = 46, RaiseSkill = 47, OpenRecipe = 48,
            LearnIngredient = 49, Kill = 50, Fade = 51, CharacterMenu = 52, ShowChoice = 53, IfChoice = 54,
            StartFight = 55, EndFight = 56, PlayShader = 57, PlaySound = 58, StopOther = 59,
            BringToPlayer = 60, SendHome = 61, StartOther = 62, StartTimer = 63, IfMadePotion = 64, PlayScene = 65, IfAlive = 66, EvaluatePackage = 67, Into = 68, PutItem = 69, TakeFromIt = 70, IfHourIn = 71, MoveTo = 72, IfNumberIs = 73, IfNumberNot = 74, IfSeenBy = 75;
        public static readonly Dictionary<string, int> OfResult = new()
        {
            ["set_stage"] = SetStage, ["give_item"] = GiveItem, ["take_item"] = TakeItem, ["give_gold"] = GiveGold, ["take_gold"] = TakeGold,
            ["set_number"] = SetNumber, ["add_number"] = AddNumber, ["join_faction"] = JoinFaction, ["set_rank"] = SetRank,
            ["change_regard"] = ChangeRegard, ["switch_on"] = SwitchOn, ["switch_off"] = SwitchOff, ["lock_door"] = LockDoor,
            ["unlock_door"] = UnlockDoor, ["show_message"] = ShowMessage, ["speaker_hostile"] = SpeakerHostile, ["start_quest"] = StartQuest,
            ["give_ownership"] = GiveOwnership, ["teach_spell"] = TeachSpell, ["forget_spell"] = ForgetSpell, ["make_enemy"] = MakeEnemy,
            ["make_peace"] = MakePeace, ["leave_faction"] = LeaveFaction, ["add_perk"] = AddPerk, ["remove_perk"] = RemovePerk,
            ["mark_on_map"] = MarkOnMap, ["set_bounty"] = SetBounty, ["own_room"] = OwnRoom, ["raise_skill"] = RaiseSkill,
            ["open_recipe"] = OpenRecipe, ["learn_ingredient"] = LearnIngredient, ["kill"] = Kill, ["fade"] = Fade,
            ["character_menu"] = CharacterMenu, ["choice"] = ShowChoice, ["fight_to_yield"] = StartFight,
            ["bring_to_player"] = BringToPlayer, ["play_scene"] = PlayScene, ["take_made_potion"] = IfMadePotion,
            ["put_item"] = PutItem, ["take_from"] = TakeFromIt, ["move_to"] = MoveTo,
        };
    }
    public sealed record Row(int Op, FormKey What, float Num);
    public const int MaxRows = 128;
    public const int DoorStand = 150;    // a person placed by a load door stands within this many units of where the player comes out
    public const int GreetFar = 2000;   // the farthest a speaks-first person leaves his post to greet
    public const int HeldReach = 260;    // a held person speaks first to a player this near: a long cage's half-diagonal and a step
    public const int GreetReach = 500;   // a speaks-first person greets a player within this many units   // a Papyrus array made by `new` holds 128; no vanilla property array exceeds 35

    public static readonly FormKey XMarker = FormKey.Factory("00003B:Skyrim.esm"), XMarkerHeading = FormKey.Factory("000034:Skyrim.esm"), MapMarker = FormKey.Factory("000010:Skyrim.esm"), Player = FormKey.Factory("000014:Skyrim.esm"),
        Gold = FormKey.Factory("00000F:Skyrim.esm"), Achievements = FormKey.Factory("0FC85D:Skyrim.esm"),
        ForceGreetTemplate = FormKey.Factory("03C1C4:Skyrim.esm"), ForceGreetCopy = FormKey.Factory("01703F:Skyrim.esm"); // MS05InductionForcegreet
    public const string StayPackage = "DefaultSandboxEditorLocation512";   // a new person's own package (Person)
    // a held person's (a captive in a cage or bonds): the package of Skyrim's caged captives (Helgen's cage-room
    // prisoners, Ansilvund's; measured by captivestudy), standing on the spot until a quest package moves them
    public const string HeldPackage = "DefaultStayAtEditorLocation", HeldStayId = "ARG_HeldStayAtEditorLocation";
    // a held person freed walks out and away on a copy of Bethesda's freed captives' travel package
    public static readonly FormKey FreedCopy = FormKey.Factory("0CA34D:Skyrim.esm");   // dunFellglow_PrisonersFlee
    // a person waiting at her post on a stage window: a copy of Bethesda's quest-giver's stage-gated sandbox
    public static readonly FormKey WaitsCopy = FormKey.Factory("04B2C5:Skyrim.esm");   // MG02TolfdirSandboxSaarthal
    public const uint WaitsRing = 128;   // she keeps within this ring of her post (MG02's 512 is a ruin's hall; a table's room is small)
    // Bethesda's caged prisoner's stand (dunFellglow_CagedPrisonerStandStill): its interrupts are the held stay's, so no
    // fight nearby, hello or corpse takes a held person off her stay to watch it
    public static readonly FormKey CagedStand = FormKey.Factory("09362C:Skyrim.esm");
    public static readonly FormKey CageDoor = FormKey.Factory("0AA043:Skyrim.esm");   // MetalCageDoor01
    public const string StagesScript = "ARG_QuestStages", LineScript = "ARG_LineEffects", AliasScript = "ARG_AliasEffects";
    // a cast trigger's alias: ARG_AliasEffects with OnMagicEffectApply, on no other alias (a cloak's pulse queues a stack on every
    // alias that handles the event)
    public const string CastScript = "ARG_AliasCastEffects";
    // a cast-beside trigger's alias, one of the player: ARG_AliasEffects with OnSpellCast, any spell of a school cast near a person
    public const string CastBesideScript = "ARG_AliasCastBesideEffects";
    public const float CastBesideReach = 1000;
    // an entry trigger's box: ARG_AliasEffects with OnTriggerEnter, its rows run each time the player comes in
    public const string EntryScript = "ARG_AliasEntryEffects";
    public static readonly string FormIdsPath = Environment.GetEnvironmentVariable("QUESTFORM_IDS") ?? "plugin/questform-formids.json";
    public const string Kind = "questform";
    public const string WatchId = "ARG_MortalWatch";
    public const string MainMessage = "With this death the root of what was to come is cut: the main story can no longer be finished. Load an earlier save to let it grow again, or go on in the marsh as it now is.";
    public const string FactionMessage = "With this death the root of what was to come is cut: this faction's story can no longer be finished. Load an earlier save to let it grow again, or go on in the marsh as it now is.";
    // The vanilla scripts a trigger or a who-must-live row puts on an alias (docs/research/skyrim/quest-form-engine-facts.md §5e).
    public const string TakeRefScript = "defaultSetStageOnPlayerAcquireItem";
    public const string TakeScript = "defaultSetStageOnPlayerAcquire", UseScript = "defaultSetStageAliasScript",
        ReadScript = "defaultSetStageOnCloseBook", DeathScript = "defaultSetStageOnDeathRefAlias";
    // An arrival's trigger box: Skyrim.esm's defaultSetStageTRIG with vanilla's set-stage trigger script on the box,
    // reaching ZoneHalf each way and ZoneHalfHeight up and down from its spot (1,200 by 1,200 by 900 units), so a player
    // who comes near enough to hear or to be seen is inside it. The record stores the half sizes; Mutagen's Bounds are
    // the full sizes, so Box() gives it twice the reach (a box given ZoneHalf as its Bounds reached half as far, and a
    // walker came within 509 of Karsh-Naal's speakers without entering it)
    public const string ZoneScript = "defaultSetStageTrigScript";
    public static readonly FormKey ZoneBase = FormKey.Factory("033F50:Skyrim.esm");
    public const float ZoneHalf = 600, ZoneHalfHeight = 450;
    public static P3Float Box() => new(2 * ZoneHalf, 2 * ZoneHalf, 2 * ZoneHalfHeight);
    // ARG_AliasEffects's On: the event its rows run on (its death when left out); a take, use or read with an `until`
    public const int AliasOnTake = 1, AliasOnActivate = 2, AliasOnRead = 3, AliasOnCast = 4, AliasOnYield = 5,
        AliasOnWake = 6, AliasOnTheft = 7, AliasOnTimer = 8, AliasOnOpen = 9, AliasOnEnter = 10, AliasOnCastBeside = 11;
    // the triggers on the player's own alias (a forced reference to the player): the event, by the form's kind
    public static readonly Dictionary<string, int> PlayerTriggers = new() { ["wake"] = AliasOnWake, ["theft"] = AliasOnTheft, ["timer"] = AliasOnTimer };
    public const string PowerScript = "ARG_PowerEffects", AllyAlias = "ally";
    public static readonly FormKey AllyFollow = FormKey.Factory("0E314D:Skyrim.esm");   // CR12AelaFollowPlayer: a quest alias's follow-the-player package
    public const string WordSoundKey = "10F85E:Skyrim.esm";   // QSTGreybeardRumbleSD: the rumble as the Greybeards give a word
    public static readonly string[] Schools = ["Alteration", "Conjuration", "Destruction", "Illusion", "Restoration"];

    // ---- the forms
    /// Every quest form (*.json) of the directories, by file name; a directory not there holds none.
    public static List<(string path, JsonElement form)> Load(IEnumerable<string> dirs) =>
        [.. dirs.Where(Directory.Exists).SelectMany(d => Directory.GetFiles(d, "*.json")).OrderBy(Path.GetFileName, StringComparer.Ordinal)
            .Select(p => (p, JsonDocument.Parse(File.ReadAllText(p)).RootElement))];
    /// The directories the seed reads: QUESTFORM_DIRS (colon-separated), else the compiled forms.
    public static string[] Dirs() => (Environment.GetEnvironmentVariable("QUESTFORM_DIRS") ?? "out/questform")
        .Split(':', StringSplitOptions.RemoveEmptyEntries);
    public static string QuestIdOf(JsonElement f) => f.GetProperty("quest").GetProperty("id").GetString()!;

    static string S(JsonElement e, string k) => e.GetProperty(k).GetString()!;
    static string? So(JsonElement e, string k) => e.TryGetProperty(k, out var v) && v.ValueKind == JsonValueKind.String ? v.GetString() : null;
    static int I(JsonElement e, string k) => e.GetProperty(k).GetInt32();
    static bool B(JsonElement e, string k) => e.TryGetProperty(k, out var v) && v.ValueKind == JsonValueKind.True;
    static IEnumerable<JsonElement> A(JsonElement e, string k) => e.TryGetProperty(k, out var v) && v.ValueKind == JsonValueKind.Array ? v.EnumerateArray() : [];
    public static string Slug(string id) => new([.. id.Select(c => char.IsAsciiLetterOrDigit(c) ? c : '_')]);
    public static string Sha(string s) => Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(s)))[..12].ToLowerInvariant();

    // ---- what a ref became
    sealed class Ref
    {
        public string Id = "", Kind = ""; public uint Alias; public JsonElement Json;
        public FormKey Placed;              // the placed reference (null for a thing created in a container)
        public FormKey Base;                // its base (the item for a thing in a container)
        public bool Created, Enabled, Hostile, Npc, Fresh, Existing;   // Existing: a reference another plugin stands, used as it is
        public bool Standing;               // a person at the form's exact spot where there is no navmesh (they will not walk)
        public (FormKey door, P3Float arrival)? Door;   // the load door it stands by: where the player comes out of it
        public QuestAlias A = null!;
    }
    sealed class Built
    {
        public string Qid = "", Edid = "", Kind = ""; public JsonElement F; public Quest Q = null!;
        public Dictionary<string, Ref> Refs = [];
        public SortedDictionary<int, List<Row>> Own = [];          // a stage's own rows (the start check, results, objectives)
        public SortedDictionary<int, List<Row>> From = [];         // rows other forms add to a stage (their starts and triggers)
        public SortedDictionary<int, List<Row>> Tail = [];         // an ending's closing rows (every objective closed, the count)
        public List<string> Labels = [];
        public Dictionary<uint, List<ScriptEntry>> AliasScripts = [];
        public HashSet<int> Endings = [];
        public int Start;
        public string? Begins;             // the scene an Actor Dialogue quest begins with (its start stage's play_scene)
        public HashSet<string> Stops = []; // scenes whose end stops their quest (play_scene with stops: a hall's first hearing, which then holds nobody)
    }

    // ---- the build
    sealed class Ctx(SkyrimMod mod, List<ISkyrimModGetter> mods, FormIds ids)
    {
        public readonly SkyrimMod Mod = mod; public readonly List<ISkyrimModGetter> Mods = mods; public readonly FormIds Ids = ids;
        public readonly Dictionary<string, Built> Quests = new(StringComparer.Ordinal);
        public PlacedTable Placed = null!;   // the load order's winning refs, read only when a form names one
        public Dictionary<FormKey, (INpcGetter rec, ModKey from)> Npcs = [];
        public Dictionary<FormKey, Where> Wheres = [];
        public Dictionary<(FormKey world, int x, int y), FormKey> Grid = [];
        public Dictionary<FormKey, FormKey> CellWorld = [];
        public Dictionary<FormKey, P3Float> Arrivals = [];
        public NavWinners? NavWin;
        public Dictionary<FormKey, (string Quest, string Name)> CellNames = [];   // an interior's name, by the first form to name it
        public List<P3Float> Stood = [];   // where the people placed on navmesh stand, so no two share a spot
        public Dictionary<string, (string Quest, string Same, FormKey Placed, FormKey Base, bool Npc, bool Created)> Shared = [];   // a load door: where the player comes out of it
        public FormKey Key(string name) => new(Mod.ModKey, Ids.Take(Kind, name));
        public string Q = ""; public Built? Cur;
        public Refused No(string rule, string what) => new(Q, rule, what);
    }
    public sealed record Where(FormKey Cell, FormKey World, bool Interior, P3Float Pos);

    /// Builds every form into the mod. The forms are first all allocated (so one may start or watch another), then built.
    public static List<string> Build(SkyrimMod mod, List<ISkyrimModGetter> mods, IList<(string path, JsonElement form)> forms, FormIds ids)
    {
        var c = new Ctx(mod, mods, ids);
        if (forms.Count == 0) return [];
        c.Placed = Survey.Placed(mods);
        Survey.Lap("build: placed winners");
        c.Npcs = Survey.Winners<INpcGetter>(mods);
        Index(c);
        Survey.Lap("build: index");
        foreach (var (path, f) in forms)
        {
            var b = new Built { F = f, Qid = QuestIdOf(f), Edid = S(f.GetProperty("quest"), "editor_id"), Kind = S(f.GetProperty("quest"), "kind") };
            c.Q = b.Qid; c.Cur = b;
            if (c.Quests.ContainsKey(b.Qid)) throw c.No("unique", $"two forms of the quest ({path})");
            if (mod.Quests.Any(q => q.EditorID == b.Edid)) throw c.No("editor-id", $"{b.Edid} is already a quest of the plugin");
            b.Q = new Quest(c.Key("quest:" + b.Qid), SkyrimRelease.SkyrimSE) { EditorID = b.Edid };
            mod.Quests.Add(b.Q);
            c.Quests[b.Qid] = b;
        }
        foreach (var b in c.Quests.Values) { c.Q = b.Qid; c.Cur = b; Quest(c, b); Survey.Lap("build: quest " + b.Qid); }
        Survey.Lap("build: quests");
        foreach (var b in c.Quests.Values) { c.Q = b.Qid; c.Cur = b; Lines(c, b); Waits(c, b); }
        Survey.Lap("build: lines");
        foreach (var b in c.Quests.Values) { c.Q = b.Qid; c.Cur = b; Triggers(c, b); }
        Survey.Lap("build: triggers");
        Watch(c);
        // as Skyrim's quests hold it (0x1703c: aliases 17, 16, 18, 19, next 20)
        foreach (var q in c.Quests.Values.Select(b => b.Q).Concat(c.Mod.Quests.Where(q => q.EditorID == WatchId)))
            if (q.Aliases.Count > 0) q.NextAliasID = q.Aliases.Max(a => a.ID) + 1;
        Survey.Lap("build: quests, lines, triggers, watch");
        foreach (var b in c.Quests.Values) { c.Q = b.Qid; c.Cur = b; Places(c, b); }
        Survey.Lap("build: places");
        foreach (var b in c.Quests.Values) { c.Q = b.Qid; c.Cur = b; Finish(c, b); }
        ActorDialogueNodes(c);
        Starts.Clear();
        foreach (var b in c.Quests.Values) { c.Q = b.Qid; c.Cur = b; Starts[b.Edid] = Window(c, b); }
        return [.. c.Quests.Keys];
    }

    static readonly Dictionary<string, List<ConditionFloat>> Starts = new(StringComparer.Ordinal);
    /// The conditions that hold while a form-built quest (by editor id) can start, for talk that points at it (a rumour);
    /// null for a quest not built from a form.
    public static List<ConditionFloat>? StartWindow(string edid) => Starts.TryGetValue(edid, out var l) ? [.. l.Select(x => (ConditionFloat)x.DeepCopy())] : null;
    // The start window: the quest's stage not past its start (at it, for a quest running from a new game); the stage of the
    // quest that starts it done; and every other quest's stage that each opening line (open at the start, moving the stage)
    // asks for, when every such line asks it and no take or use trigger opens it instead.
    static List<ConditionFloat> Window(Ctx c, Built b)
    {
        var start = b.F.GetProperty("quest").GetProperty("start");
        var l = new List<ConditionFloat>();
        if (S(start, "by") == "game") l.Add(Cond(StageData(b.Q.FormKey), CompareOperator.EqualTo, b.Start));
        else
        {
            l.Add(Cond(StageData(b.Q.FormKey), CompareOperator.LessThanOrEqualTo, b.Start));
            if (S(start, "by") == "quest_stage") l.Add(Cond(Done(QuestKey(c, S(start, "quest")), I(start, "quest_stage")), CompareOperator.EqualTo, 1));
        }
        var opening = A(b.F, "lines").Where(x => I(x, "first_stage") <= b.Start && b.Start <= I(x, "last_stage") && A(x, "results").Any(r => S(r, "do") == "set_stage")).ToList();
        if (opening.Count == 0 || A(b.F, "triggers").Any(t => S(t, "kind") is "take" or "use" && I(t, "prerequisite") == b.Start)) return l;
        string[] stageWords = ["stage_is", "stage_at_least", "stage_done"];
        IEnumerable<string> Gates(JsonElement x) => A(x, "conditions").Where(cd => stageWords.Contains(S(cd, "is")) && S(cd, "quest") != b.Qid).Select(cd => cd.GetRawText());
        foreach (var raw in opening.Skip(1).Aggregate(Gates(opening[0]).ToHashSet(), (acc, x) => { acc.IntersectWith(Gates(x)); return acc; }).OrderBy(x => x, StringComparer.Ordinal))
            l.Add(Condition(c, b, JsonDocument.Parse(raw).RootElement));
        return l;
    }

    // Where every placed ref of the load order stands (cell, world, interior, position), and each world's grid of cells.
    static void Index(Ctx c)
    {
        foreach (var m in c.Mods.Append(c.Mod))
        {
            foreach (var w in m.Worldspaces)
            {
                foreach (var r in w.TopCell?.Persistent ?? [])
                    if (Arrive(c, r) && Pos(r) is { } p) c.Wheres[r.FormKey] = new Where(FormKey.Null, w.FormKey, false, p);
                foreach (var cell in w.SubCells.SelectMany(b => b.Items).SelectMany(s => s.Items))
                {
                    if (cell.Grid != null) { c.Grid[(w.FormKey, cell.Grid.Point.X, cell.Grid.Point.Y)] = cell.FormKey; c.CellWorld[cell.FormKey] = w.FormKey; }
                    foreach (var r in cell.Persistent.Concat(cell.Temporary))
                        if (Arrive(c, r) && Pos(r) is { } p) c.Wheres[r.FormKey] = new Where(cell.FormKey, w.FormKey, false, p);
                }
            }
            foreach (var cell in m.Cells.Records.SelectMany(b => b.SubBlocks).SelectMany(s => s.Cells))
                foreach (var r in cell.Persistent.Concat(cell.Temporary))
                    if (Arrive(c, r) && Pos(r) is { } p) c.Wheres[r.FormKey] = new Where(cell.FormKey, FormKey.Null, true, p);
        }
        foreach (var (k, w) in c.Wheres.ToList())
            if (!w.Interior && w.Cell.IsNull) c.Wheres[k] = w with { Cell = CellAt(c, w.World, w.Pos) };
    }
    static bool Arrival(Ctx c, string key)
    {
        try { return c.Arrivals.ContainsKey(FormKey.Factory(key)); } catch (Exception) { return false; }
    }
    static bool Arrive(Ctx c, IMajorRecordGetter r)
    {
        if (r is IPlacedObjectGetter o && o.TeleportDestination is { } t && !t.Door.IsNull) c.Arrivals[t.Door.FormKey] = t.Position;
        return true;
    }
    static P3Float? Pos(IMajorRecordGetter r) => r switch { IPlacedObjectGetter o => o.Placement?.Position, IPlacedNpcGetter n => n.Placement?.Position, _ => null };
    /// The form's heading for a new ref (`at.rz`, radians, 0 faces +y), else 0.
    /// A thing leaned or fixed by hand on a wall or a trunk: its spot gives a turn about x or y (`rx`, `ry`), and it stays
    /// exactly as set, never sunk to the ground under it.
    static (float x, float y) Tilt(Ref r)
    {
        if (!r.Json.TryGetProperty("at", out var at)) return (0, 0);
        float G(string k) => at.TryGetProperty(k, out var v) ? (float)v.GetDouble() : 0f;
        return (G("rx"), G("ry"));
    }
    static float Heading(Ref r) =>
        r.Json.TryGetProperty("at", out var at) && at.TryGetProperty("rz", out var rz) ? (float)rz.GetDouble() : 0f;

    static FormKey CellAt(Ctx c, FormKey world, P3Float p) =>
        c.Grid.TryGetValue((world, (int)MathF.Floor(p.X / 4096), (int)MathF.Floor(p.Y / 4096)), out var k) ? k : FormKey.Null;

    // ---- the quest, its stages, objectives, refs and results
    static void Quest(Ctx c, Built b)
    {
        var f = b.F; var q = b.Q; var head = f.GetProperty("quest");
        q.Name = S(head, "name");
        q.Priority = 50;
        q.Type = b.Kind == "main" ? Mutagen.Bethesda.Skyrim.Quest.TypeEnum.MainQuest : Mutagen.Bethesda.Skyrim.Quest.TypeEnum.SideQuest;
        var start = head.GetProperty("start");
        b.Start = I(start, "stage");
        var byGame = S(start, "by") == "game";
        // a town scene (blocks.md "A town scene"): a Story Manager quest on the Actor Dialogue event, as Skyrim's
        // DialogueWhiterun...Scene quests are; it runs again after its node's reset hours, so it is never RunOnce
        var byEvent = S(start, "by") == "actor_dialogue";
        // the game's opening (start.opening, a place's ref): MQ101's fragment (ARG_QF_MQ101) moves a new game's player
        // to the ref and starts this quest, which opens the character menu itself, as MQ101 starts Skyrim's own opening;
        // the quest is then not started by the game on its own
        var opening = byGame && start.TryGetProperty("opening", out var op) ? FormKey.Factory(op.GetString()!) : (FormKey?)null;
        if (opening is { } at) Opening(c, q, at);
        // a scene heard once in a game (a hall's hearing): Run Once, as Whiterun's market quarrel DialogueWhiterunArgueScene
        // 037CC2 is, so its node never starts it again
        var once = byEvent && start.TryGetProperty("once", out var on) && on.GetBoolean();
        q.Flags = byEvent ? (once ? Mutagen.Bethesda.Skyrim.Quest.Flag.RunOnce : 0) : Mutagen.Bethesda.Skyrim.Quest.Flag.RunOnce | (byGame && opening == null ? Mutagen.Bethesda.Skyrim.Quest.Flag.StartGameEnabled : 0);
        if (byEvent) { q.Event = ActorDialogue; q.Priority = 30; }
        var stages = A(f, "stages").ToList();
        if (stages.Count > 0 && !stages.Any(s => I(s, "number") == b.Start)) throw c.No("start", $"the start stage {b.Start} is not a stage");
        foreach (var s in stages.OrderBy(s => I(s, "number")))
        {
            var n = I(s, "number"); var ending = S(s, "ending");
            if (ending != "none") b.Endings.Add(n);
            var shown = B(s, "shown");
            q.Stages.Add(new QuestStage
            {
                Index = (ushort)n, Flags = (byGame || byEvent) && n == b.Start ? QuestStage.Flag.StartUpStage : 0,
                LogEntries = { new QuestLogEntry { Flags = ending == "completed" ? QuestLogEntry.Flag.CompleteQuest : ending == "failed" ? QuestLogEntry.Flag.FailQuest : 0,
                    Entry = shown ? So(s, "journal") : null } },
            });
        }
        if (S(start, "by") == "quest_stage")
        {
            var other = S(start, "quest");
            if (!c.Quests.TryGetValue(other, out var o)) throw c.No("start", $"started by {other}, which is not built from a form");
            Add(o.From, I(start, "quest_stage"), new Row(Op.StartOnStage, q.FormKey, b.Start));
        }
        Refs(c, b);
        Freed(c, b);
        if (byEvent) EventAliases(c, b, start);
        foreach (var o in A(f, "objectives"))
        {
            var obj = new QuestObjective { Index = (ushort)I(o, "number"), DisplayText = S(o, "text") };
            foreach (var t in A(o, "targets"))
                obj.Targets.Add(new QuestObjectiveTarget { AliasID = (int)RefOf(c, b, t.GetString()!, "objective target").Alias });
            q.Objectives.Add(obj);
        }
        // must live: checked alive at the start, before anything else of the start stage
        foreach (var m in A(f, "must_live"))
        {
            var r = RefOf(c, b, S(m, "ref"), "must live");
            if (!r.Npc) throw c.No("must-live", $"{r.Id} is not a person");
            if (Within(m, b.Start)) Add(b.Own, b.Start, new Row(Op.FailIfDead, r.Placed, I(m, "fail_stage")));
        }
        foreach (var s in stages.OrderBy(s => I(s, "number")))
            foreach (var res in A(s, "results"))
            {
                if (S(res, "do") == "speaker_hostile") throw c.No("vocabulary", $"stage {I(s, "number")}: speaker_hostile is a line's result");
                // an Actor Dialogue quest's scene begins with the quest (Begin on Quest Start), as Skyrim's town scenes do
                if (byEvent && I(s, "number") == b.Start && S(res, "do") == "play_scene") { b.Begins = S(res, "scene"); continue; }
                Add(b.Own, I(s, "number"), Result(c, b, res, q.FormKey, I(s, "number")));
            }
        // objectives: completed, then shown; the stage that shows the first objective makes the quest the tracked one
        var objs = A(f, "objectives").ToList();
        var first = objs.SelectMany(o => A(o, "shown_at").Select(x => x.GetInt32())).DefaultIfEmpty(-1).Min();
        foreach (var s in stages.Select(s => I(s, "number")).OrderBy(x => x))
        {
            foreach (var o in objs.Where(o => A(o, "completed_at").Any(x => x.GetInt32() == s)))
                Add(b.Own, s, new Row(Op.CompleteObjective, FormKey.Null, I(o, "number")));
            foreach (var o in objs.Where(o => A(o, "shown_at").Any(x => x.GetInt32() == s)))
                Add(b.Own, s, new Row(Op.ShowObjective, FormKey.Null, I(o, "number")));
            if (s == first) Add(b.Own, s, new Row(Op.SetActive, FormKey.Null, 0));
        }
        foreach (var s in stages.Where(s => S(s, "ending") != "none"))
        {
            var n = I(s, "number"); var done = S(s, "ending") == "completed";
            // every objective shown and still open is closed, in number order: one row up to the highest objective
            if (objs.Count > 0) Add(b.Tail, n, new Row(done ? Op.CompleteAll : Op.FailAll, FormKey.Null, objs.Max(o => I(o, "number"))));
            if (done && b.Kind != "main") Add(b.Tail, n, new Row(Op.IncSideQuests, Achievements, 0));
        }
        b.Labels.Add("quest=" + b.Qid);
        b.Labels.Add("kind=" + b.Kind);
        if (So(b.F.GetProperty("quest"), "waits_for_place") is { } wp) b.Labels.Add("waits_for_place=" + wp);
    }
    static void Add(SortedDictionary<int, List<Row>> rows, int stage, params Row[] r) { if (!rows.TryGetValue(stage, out var l)) rows[stage] = l = []; l.AddRange(r); }
    static Ref RefOf(Ctx c, Built b, string id, string where) => b.Refs.TryGetValue(id, out var r) ? r : throw c.No("refs-exist", $"{where} names {id}, which is not a ref of the form");

    // One form result as rows (`self` is the form's quest: a set_stage sets its stage).
    static Row[] Result(Ctx c, Built b, JsonElement res, FormKey self, int stage = 0)
    {
        var w = S(res, "do");
        if (w == "learn_power" && stage == 0) throw c.No("vocabulary", "learn_power is a stage's result (the learning moment plays as the stage begins)");
        if (w == "learn_power") return [new Row(Op.PlayShader, WordShader, WordSeconds), new Row(Op.PlaySound, WordSound, 0), new Row(Op.TeachSpell, Spell(c, b, S(res, "spell")), 0)];
        if (w == "give_ally") return stage > 0 ? GiveAlly(c, b, res) : throw c.No("vocabulary", "give_ally is a stage's result");
        if (!Op.OfResult.TryGetValue(w, out var op)) throw c.No("vocabulary", $"no result {w}");
        return w switch
        {
            "set_stage" => So(res, "if_held") is { } held ? [new Row(Op.IfHolds, Item(c, b, held), 1), new Row(op, FormKey.Null, I(res, "stage"))] : [new Row(op, FormKey.Null, I(res, "stage"))],
            "give_item" or "take_item" => [new Row(op, Item(c, b, S(res, "item")), I(res, "count"))],
            "give_gold" or "take_gold" => [new Row(op, Gold, I(res, "amount"))],
            "set_number" or "add_number" => [new Row(op, Number(c, S(res, "number")), (float)res.GetProperty("value").GetDouble())],
            "join_faction" or "leave_faction" => [new Row(op, Faction(c, S(res, "faction")), 0)],
            "make_enemy" or "make_peace" => [new Row(op, LoadOrderFaction(c, S(res, "faction"), w), 0)],
            "teach_spell" or "forget_spell" => [new Row(op, Spell(c, b, S(res, "spell")), 0)],
            "add_perk" or "remove_perk" => [new Row(op, Perk(c, b, S(res, "perk")), 0)],
            "mark_on_map" => [new Row(op, MarkerRef(c, b, S(res, "ref")), 0)],
            "set_bounty" => [new Row(op, LoadOrderFaction(c, S(res, "faction"), w), I(res, "amount"))],
            "own_room" => [new Row(op, Exists<ICellGetter>(c, S(res, "cell"), "cell"), 0)],
            "raise_skill" => [new Row(op, FormKey.Null, I(res, "by") + 100 * Array.IndexOf(SkillOrder, S(res, "skill")))],
            "open_recipe" => stage > 0 ? [new Row(op, Recipe(c, b, res, self, stage), 0)] : throw c.No("vocabulary", "open_recipe is a stage's result (a recipe opens when its stage is done)"),
            "learn_ingredient" => [new Row(op, IngredientKey(c, b, S(res, "item")), 0)],
            "set_rank" => [new Row(op, Faction(c, S(res, "faction")), I(res, "rank"))],
            "change_regard" => [new Row(op, PersonRef(c, b, S(res, "ref"), w), I(res, "by"))],
            "switch_on" or "switch_off" => [new Row(op, PlacedRef(c, b, S(res, "ref"), w), 0)],
            "lock_door" or "unlock_door" => [new Row(op, DoorRef(c, b, S(res, "ref"), w == "unlock_door"), 0)],
            "give_ownership" => [new Row(op, OwnedRef(c, b, S(res, "ref")), 0)],
            // a thing put into, or taken from, a container of the world (a trader's merchant chest, a chest in a house):
            // the container first, then the item (a hearing's outcome: what a stall sells, the gold it has, a valuable
            // in the winner's chest)
            "put_item" => [new Row(Op.Into, PlacedRef(c, b, S(res, "into"), w), 0), new Row(op, Item(c, b, S(res, "item")), I(res, "count"))],
            "take_from" => [new Row(Op.Into, PlacedRef(c, b, S(res, "from"), w), 0), new Row(op, Item(c, b, S(res, "item")), I(res, "count"))],
            // a person moved to a mark (a hearing's party brought as the player comes in): the mark first, then the person,
            // `side` steps of 80 units to its side so two parties stand apart
            "move_to" => [new Row(Op.Into, PlacedRef(c, b, S(res, "to"), w), 0), new Row(op, PersonRef(c, b, S(res, "ref"), w), I(res, "side"))],
            "show_message" => [new Row(op, Message(c, b, S(res, "text")), 0)],
            "speaker_hostile" => [new Row(op, FormKey.Null, 0)],
            "start_quest" => [new Row(op, QuestKey(c, S(res, "quest")), I(res, "stage"))],
            "kill" => [new Row(op, PersonRef(c, b, S(res, "ref"), w), 0)],
            "fade" => [new Row(op, FormKey.Null, S(res, "to") switch { "black" => 1, "clear" => 0, var x => throw c.No("vocabulary", $"no fade to {x}") })],
            "character_menu" => [new Row(op, FormKey.Null, 0)],
            "fight_to_yield" => [new Row(op, FightKey(c, b, S(res, "ref")), 0)],
            "bring_to_player" => [new Row(op, PersonRef(c, b, S(res, "ref"), w), 0)],
            "play_scene" => PlayScene(c, b, res, op),
            "take_made_potion" => [new Row(op, MagicEffectKey(c, S(res, "effect")), B(res, "poison") ? 1 : 0), new Row(Op.SetStage, FormKey.Null, I(res, "stage"))],
            "choice" => stage > 0 ? Choice(c, b, res, op) : throw c.No("vocabulary", "a choice is a stage's result, shown once the line that leads to it has ended"),
            _ => throw c.No("vocabulary", $"no result {w}"),
        };
    }
    // The learning moment of a power (blocks.md): the Greybeards' word-giving effect on the player, the word wall's sound,
    // then the power taught
    public static readonly FormKey WordShader = FormKey.Factory("091870:Skyrim.esm");   // GreybeardPlayerPowerAbsorbFXS
    public static readonly FormKey WordSound = FormKey.Factory(WordSoundKey);
    public const float WordSeconds = 5;
    // A fight to a yield (blocks.md): a quest of its own for the fight (priority 90, as Skyrim's DGIntimidateQuest), its
    // one alias the person, Essential only while that quest runs, so the beaten person drops to bleedout instead of dying;
    // the bleedout (ARG_AliasEffects On 5) sets this quest's stage, stops the combat and stops the fight quest, which
    // clears the alias and leaves the person mortal. Every other stage of this quest stops the fight quest too, so no way
    // out (the player leaving, another stage, an ending) leaves the person essential.
    public const string FightAlias = "opponent";
    /// A fight to a yield's own quest as FightQuest builds it: priority 90, one alias (the person), whose one script is
    /// ARG_AliasEffects on the bleedout: the one quest of ours whose alias is Essential, and only while it runs.
    public static bool IsFight(IQuestGetter q) => q.Priority == 90 && q.Aliases.Count == 1 && q.Aliases[0].Name == FightAlias
        && q.VirtualMachineAdapter?.Aliases.SingleOrDefault()?.Scripts.SingleOrDefault() is { } s && s.Name == AliasScript
        && s.Properties.OfType<IScriptIntPropertyGetter>().Any(p => p.Name == "On" && p.Data == AliasOnYield);
    static FormKey FightKey(Ctx c, Built b, string id)
    {
        var r = RefOf(c, b, id, "fight_to_yield");
        if (!r.Npc) throw c.No("fight", $"fight_to_yield names {id}, which is not a person");
        return c.Key($"fight:{b.Qid}:{id}");
    }
    static Quest FightQuest(Ctx c, Built b, Ref r, int fightStage, int pre, int sets)
    {
        var k = c.Key($"fight:{b.Qid}:{r.Id}");
        if (c.Mod.Quests.Any(q => q.FormKey == k)) throw c.No("trigger", $"{r.Id} yields twice");
        var q = new Quest(k, SkyrimRelease.SkyrimSE) { EditorID = $"{b.Edid}_Fight_{Slug(r.Id)}", Priority = 90, Flags = 0 };
        var a = new QuestAlias { ID = 0, Type = QuestAlias.TypeEnum.Reference, Name = FightAlias, Flags = QuestAlias.Flag.Essential | QuestAlias.Flag.AllowReserved };
        a.ForcedReference.SetTo(r.Placed);
        q.Aliases.Add(a);
        var e = new ScriptEntry { Name = AliasScript };
        e.Properties.AddRange(Arrays([new Row(Op.IfStageDone, b.Q.FormKey, pre), new Row(Op.SetStageIfRunning, b.Q.FormKey, sets), new Row(Op.EndFight, r.Placed, 0), new Row(Op.StopQuest, FormKey.Null, 0)]));
        e.Properties.Add(QuestKit.Int("On", AliasOnYield));
        var f = new QuestFragmentAlias { Property = new ScriptObjectProperty { Name = "", Object = new FormLink<ISkyrimMajorRecordGetter>(k), Alias = 0 } };
        f.Scripts.Add(e);
        q.VirtualMachineAdapter = new QuestAdapter { Aliases = { f } };
        c.Mod.Quests.Add(q);
        foreach (var st in A(b.F, "stages").Select(x => I(x, "number")).Where(n => n != fightStage))
            Add(b.Own, st, new Row(Op.StopOther, k, 0));
        return q;
    }
    // A magic effect of the load order, by its key or by a spell's first effect
    static FormKey MagicEffectKey(Ctx c, string key)
    {
        FormKey k;
        try { k = FormKey.Factory(key); } catch (Exception) { throw c.No("vocabulary", $"{key} is no form key"); }
        return c.Mods.SelectMany(m => m.MagicEffects).FirstOrDefault(x => x.FormKey == k)?.FormKey
            ?? c.Mods.SelectMany(m => m.Spells).FirstOrDefault(x => x.FormKey == k)?.Effects.FirstOrDefault()?.BaseEffect.FormKey
            ?? throw c.No("vocabulary", $"{key} is no magic effect or spell of the load order");
    }
    // A called ally (blocks.md): two powers of ours (a script effect running ARG_PowerEffects's rows on the cast) taught
    // by the stage. The call brings the person beside the player and starts the ally's own quest, whose one alias follows
    // the player (a copy of a vanilla alias follow package); the sending away stops that quest and puts the person back
    // where the plugin places them. A dead ally: the call shows one line and does nothing else. Nobody is made essential.
    static Row[] GiveAlly(Ctx c, Built b, JsonElement res)
    {
        var r = RefOf(c, b, S(res, "ref"), "give_ally");
        if (!r.Npc || r.Created) throw c.No("ally", $"give_ally names {r.Id}, which is not a placed person");
        var qk = c.Key($"ally:{b.Qid}:{r.Id}");
        if (c.Mod.Quests.Any(x => x.FormKey == qk)) throw c.No("ally", $"{r.Id} is given as an ally twice");
        var q = new Quest(qk, SkyrimRelease.SkyrimSE) { EditorID = $"{b.Edid}_Ally_{Slug(r.Id)}", Priority = 60, Flags = 0, Type = Mutagen.Bethesda.Skyrim.Quest.TypeEnum.None };
        var a = new QuestAlias { ID = 0, Type = QuestAlias.TypeEnum.Reference, Name = AllyAlias, Flags = QuestAlias.Flag.AllowDead | QuestAlias.Flag.AllowDisabled | QuestAlias.Flag.AllowReserved };
        a.ForcedReference.SetTo(r.Placed);
        var src = c.Mods[0].Packages.FirstOrDefault(p => p.FormKey == AllyFollow) ?? throw c.No("ally", "vanilla CR12AelaFollowPlayer is not in the load order");
        var pk = src.Duplicate(c.Key($"allypack:{b.Qid}:{r.Id}"));
        pk.EditorID = $"{b.Edid}_AllyFollow_{Slug(r.Id)}";
        pk.OwnerQuest.SetTo(qk);
        pk.Conditions.Clear();
        c.Mod.Packages.Add(pk);
        a.PackageData.Add(pk.ToLink());
        q.Aliases.Add(a);
        c.Mod.Quests.Add(q);
        var name = PersonName0(c, r);
        var dead = Message(c, b, $"{name} cannot come: {name} is dead.");
        var call = Power(c, b, r, "call", S(res, "call"), [new Row(Op.IfAlive, r.Placed, 0), new Row(Op.ShowMessage, dead, 0), new Row(Op.IfAlive, r.Placed, 1),
            new Row(Op.BringToPlayer, r.Placed, 0), new Row(Op.IfAlive, r.Placed, 1), new Row(Op.StartOther, qk, 0)]);
        var send = Power(c, b, r, "dismiss", S(res, "dismiss"), [new Row(Op.StopOther, qk, 0), new Row(Op.IfAlive, r.Placed, 1), new Row(Op.SendHome, r.Placed, 0)]);
        return [new Row(Op.TeachSpell, call, 0), new Row(Op.TeachSpell, send, 0)];
    }
    static string PersonName0(Ctx c, Ref r) => So(r.Json, "name") ?? r.Id;
    static FormKey Power(Ctx c, Built b, Ref r, string which, string name, List<Row> rows)
    {
        var e = new MagicEffect(c.Key($"allyfx:{b.Qid}:{r.Id}:{which}"), SkyrimRelease.SkyrimSE)
        {
            EditorID = $"{b.Edid}_Ally{(which == "call" ? "Call" : "Dismiss")}FX_{Slug(r.Id)}",
            Name = name,
            Flags = MagicEffect.Flag.NoArea | MagicEffect.Flag.NoDuration | MagicEffect.Flag.NoHitEvent,
            Archetype = new MagicEffectArchetype(MagicEffectArchetype.TypeEnum.Script),
            CastType = CastType.FireAndForget, TargetType = TargetType.Self,
            MagicSkill = ActorValue.None, ResistValue = ActorValue.None, SecondActorValue = ActorValue.None,
        };
        var s = new ScriptEntry { Name = PowerScript };
        s.Properties.AddRange(Arrays(rows));
        s.Properties.Add(QuestKit.Obj("Owner", b.Q.FormKey));
        e.VirtualMachineAdapter = new VirtualMachineAdapter { Scripts = { s } };
        c.Mod.MagicEffects.Add(e);
        var sp = new Spell(c.Key($"allypower:{b.Qid}:{r.Id}:{which}"), SkyrimRelease.SkyrimSE)
        {
            EditorID = $"{b.Edid}_Ally{(which == "call" ? "Call" : "Dismiss")}_{Slug(r.Id)}",
            Name = name, Type = SpellType.LesserPower, CastType = CastType.FireAndForget,
            TargetType = TargetType.Self, ChargeTime = 0,
            Effects = { new Effect { BaseEffect = e.ToNullableLink(), Data = new EffectData { Magnitude = 0, Area = 0, Duration = 0 } } },
        };
        sp.EquipmentType.SetTo(Magic.VoiceSlot); // the voice slot, as Skyrim's powers
        c.Mod.Spells.Add(sp);
        return sp.FormKey;
    }
    // A choice on a message box: the Message (one button per choice, each with its own conditions; a hidden button keeps
    // its number), shown by one row that waits for the press, then per button a guard on its number and its stage.
    static Row[] Choice(Ctx c, Built b, JsonElement res, int op)
    {
        var text = S(res, "text"); var buttons = A(res, "buttons").ToList();
        if (buttons.Count is < 2 or > 10) throw c.No("vocabulary", $"a choice has 2 to 10 buttons, not {buttons.Count}");
        var k = c.Key($"choice:{b.Qid}:{Sha(text)}");
        if (!c.Mod.Messages.Any(m => m.FormKey == k))
        {
            var m = new Message(k, SkyrimRelease.SkyrimSE) { EditorID = $"{b.Edid}_Choice_{Sha(text)[..6]}", Description = text, Flags = Mutagen.Bethesda.Skyrim.Message.Flag.MessageBox };
            foreach (var x in buttons)
            {
                var mb = new MessageButton { Text = S(x, "label") };
                foreach (var cd in A(x, "conditions")) mb.Conditions.Add(Condition(c, b, cd));
                m.MenuButtons.Add(mb);
            }
            c.Mod.Messages.Add(m);
        }
        var rows = new List<Row> { new(op, k, buttons.Count) };
        for (var i = 0; i < buttons.Count; i++) { rows.Add(new Row(Op.IfChoice, FormKey.Null, i)); rows.Add(new Row(Op.SetStage, FormKey.Null, I(buttons[i], "stage"))); }
        return [.. rows];
    }
    static FormKey PlacedRef(Ctx c, Built b, string id, string what)
    {
        var r = RefOf(c, b, id, what);
        return r.Created ? throw c.No("created", $"{what} names {id}, a thing made in a container, which has no reference to act on") : r.Placed;
    }
    // A map marker a result shows on the map: a ref of kind marker.
    static FormKey MarkerRef(Ctx c, Built b, string id) =>
        RefOf(c, b, id, "mark_on_map").Kind == "marker" ? PlacedRef(c, b, id, "mark_on_map") : throw c.No("map-marker", $"mark_on_map names {id}, which is no marker of the form");
    static FormKey PersonRef(Ctx c, Built b, string id, string what)
    {
        var r = RefOf(c, b, id, what);
        return r.Npc ? r.Placed : throw c.No("person", $"{what} names {id}, which is not a person");
    }
    // A thing a result gives the player: a placed thing of the form with an owner (a container another owns).
    static FormKey OwnedRef(Ctx c, Built b, string id)
    {
        var r = RefOf(c, b, id, "give_ownership");
        var k = PlacedRef(c, b, id, "give_ownership");
        // the form's owner, or an existing reference's own (a place's thing its owner already holds)
        var owned = r.Json.TryGetProperty("owner", out _)
            || (c.Placed.TryGetValue(k, out var src) && src.rec is IPlacedObjectGetter po && !po.Owner.IsNull);
        if (r.Kind != "thing" || !owned) throw c.No("owner", $"give_ownership names {id}, which is no thing with an owner");
        return k;
    }
    // A door a result locks or unlocks; one that is unlocked starts locked (requires a key, none given), as vanilla's quest doors.
    static FormKey DoorRef(Ctx c, Built b, string id, bool unlocked)
    {
        var r = RefOf(c, b, id, "a lock");
        if (r.Kind != "door") throw c.No("refs-exist", $"{id} is locked or unlocked and is not a door");
        if (unlocked && Overrides.Placed(c.Mod, r.Placed) is PlacedObject o && o.Lock == null)
        {
            o.Lock = new LockData { Level = LockLevel.RequiresKey };
            Label(c, $"autolock={r.Id}");
        }
        return r.Placed;
    }

    // ---- what the vocabulary names
    static readonly Dictionary<string, ActorValue> Skills = new(StringComparer.Ordinal)
    {
        ["Speech"] = ActorValue.Speech, ["Sneak"] = ActorValue.Sneak, ["Lockpicking"] = ActorValue.Lockpicking, ["Pickpocket"] = ActorValue.Pickpocket,
        ["Alchemy"] = ActorValue.Alchemy, ["OneHanded"] = ActorValue.OneHanded, ["TwoHanded"] = ActorValue.TwoHanded, ["Archery"] = ActorValue.Archery,
        ["Block"] = ActorValue.Block, ["HeavyArmor"] = ActorValue.HeavyArmor, ["LightArmor"] = ActorValue.LightArmor, ["Smithing"] = ActorValue.Smithing,
        ["Enchanting"] = ActorValue.Enchanting, ["Alteration"] = ActorValue.Alteration, ["Conjuration"] = ActorValue.Conjuration,
        ["Destruction"] = ActorValue.Destruction, ["Illusion"] = ActorValue.Illusion, ["Restoration"] = ActorValue.Restoration,
    };
    /// The form's skills in the schema's order: a raise_skill row carries the index (ARG_Effects.SkillName).
    public static readonly string[] SkillOrder = ["Speech", "Sneak", "Lockpicking", "Pickpocket", "Alchemy", "OneHanded", "TwoHanded", "Archery", "Block",
        "HeavyArmor", "LightArmor", "Smithing", "Enchanting", "Alteration", "Conjuration", "Destruction", "Illusion", "Restoration"];
    /// The skill's actor value: Skyrim's own name for it (the form holds no other).
    public static ActorValue? Skill(string s) => Skills.TryGetValue(s, out var v) ? v : null;
    /// The name the reader writes for an actor value: Skyrim's.
    public static string SkillName(ActorValue v) => v.ToString();

    // Each id the form names that the record it resolves to cannot carry (a number's id, a story item's or faction's id,
    // a container's base) is kept as a label on the quest, "name=<kind>|<what it became>|<the form's word>", so the plugin
    // reader writes the form's word back.
    static FormKey Named(Ctx c, string kind, string given, FormKey k)
    {
        if (given != k.ToString()) Label(c, $"name={kind}|{k}|{given}");
        return k;
    }
    static void Label(Ctx c, string l) { if (c.Cur is { } b && !b.Labels.Contains(l)) b.Labels.Add(l); }
    static FormKey Number(Ctx c, string id) => Named(c, "number", id, Number0(c, id));
    static FormKey Faction(Ctx c, string id) => Named(c, "faction", id, Faction0(c, id));
    // A group turned against the player or back: a faction of the load order by its form key (one of ours has no members).
    static FormKey LoadOrderFaction(Ctx c, string id, string what) =>
        id.Contains(':') ? Faction(c, id) : throw c.No("faction", $"{what} names {id}: a group turned against the player is a faction of the load order, by its form key");
    static FormKey Spell(Ctx c, Built b, string id) => Named(c, "spell", id, Spell0(c, b, id));
    /// A spell, power or ability the player is taught, by the form key the form names and the name its `names` give it:
    /// under the winning record's own name it is that spell itself (so a tome of it later teaches nothing new); under
    /// another name it is our copy carrying that name on its fixed effects, one record per spell, whichever form names
    /// it first; two forms naming one spell differently is refused.
    static FormKey Spell0(Ctx c, Built b, string id)
    {
        var tk = Exists<ISpellGetter>(c, id, "spell");
        var name = c.Quests.Values.Select(q => q.F).Prepend(b.F).Select(f => f.TryGetProperty("names", out var m) && m.TryGetProperty(id, out var v) ? v.GetString() : null)
            .FirstOrDefault(x => x != null) ?? throw c.No("spell", $"{id}: a spell taught with no name in the form's names");
        // our plugin's own power (the magic patch's, built before the quests) or the load order's winning spell
        var src = c.Mod.EnumerateMajorRecords<ISpellGetter>().FirstOrDefault(x => x.FormKey == tk)
            ?? Enumerable.Reverse(c.Mods).SelectMany(m => m.EnumerateMajorRecords<ISpellGetter>()).First(x => x.FormKey == tk);
        if (src.Name?.String == name) return tk;   // under its own name: the load order's spell itself, as a tome teaches it
        var k = c.Key("spell:" + id);
        if (c.Mod.Spells.FirstOrDefault(x => x.FormKey == k) is { } had)
            return had.Name?.String == name ? k : throw c.No("spell", $"{id}: named '{name}' here and '{had.Name?.String}' by another form");
        var copy = (Spell)((IMajorRecordGetter)src).Duplicate(k);
        copy.EditorID = $"ARG_S_{Slug(name)}";
        copy.Name = new Mutagen.Bethesda.Strings.TranslatedString(Mutagen.Bethesda.Strings.Language.English, name);
        c.Mod.Spells.Add(copy);
        return k;
    }
    static readonly Dictionary<string, string> Benches = new()
    {
        ["forge"] = "088105:Skyrim.esm", ["cookpot"] = "0A5CB3:Skyrim.esm", ["tanning"] = "07866A:Skyrim.esm", ["smelter"] = "0A5CCE:Skyrim.esm",
    };
    /// The workbench word of a crafting keyword (the reader's): Skyrim's own keyword for each.
    public static string? BenchOf(FormKey k) => Benches.FirstOrDefault(x => FormKey.Factory(x.Value) == k).Key;
    /// A recipe a stage opens: a ConstructibleObject of ours making the item (one) at the bench from the needs, open
    /// while this quest's stage is done (the way Skyrim's own gated recipes are: GetStageDone on the quest). One record
    /// per quest, stage and item.
    static FormKey Recipe(Ctx c, Built b, JsonElement res, FormKey self, int stage)
    {
        var item = S(res, "item");
        var at = Benches.TryGetValue(S(res, "at"), out var bench) ? FormKey.Factory(bench) : throw c.No("recipe", $"open_recipe at {S(res, "at")}: a recipe is made at forge, cookpot, tanning or smelter");
        var needs = A(res, "needs").ToList();
        if (needs.Count is < 1 or > 6) throw c.No("recipe", $"open_recipe {item}: a recipe needs 1 to 6 things, not {needs.Count}");
        var made = Item(c, b, item);
        var k = c.Key($"recipe:{b.Qid}:{stage}:{item}");
        if (c.Mod.ConstructibleObjects.Any(x => x.FormKey == k)) return k;
        var co = new ConstructibleObject(k, SkyrimRelease.SkyrimSE) { EditorID = $"ARG_C_{Slug(b.Qid + "_" + stage + "_" + item)}", CreatedObjectCount = 1, Items = [] };
        co.CreatedObject.SetTo(made);
        co.WorkbenchKeyword.SetTo(at);
        foreach (var n in needs)
            co.Items.Add(new ContainerEntry { Item = new ContainerItem { Item = new FormLink<IItemGetter>(Item(c, b, S(n, "item"))), Count = I(n, "count") } });
        co.Conditions.Add(Cond(Done(self, stage), CompareOperator.EqualTo, 1));
        c.Mod.ConstructibleObjects.Add(co);
        return k;
    }
    /// An ingredient the player learns every effect of: an item of the load order that is an ingredient.
    static FormKey IngredientKey(Ctx c, Built b, string id)
    {
        var k = Item(c, b, id);
        return c.Mod.EnumerateMajorRecords<IIngredientGetter>().Any(r => r.FormKey == k) || c.Mods.Any(m => m.EnumerateMajorRecords<IIngredientGetter>().Any(r => r.FormKey == k))
            ? k : throw c.No("item", $"learn_ingredient {id}: {k} is no ingredient");
    }
    static FormKey Perk(Ctx c, Built b, string id) => Named(c, "perk", id, Perk0(c, b, id));
    /// A perk the player is given or loses: our copy of a perk of the load order (the form key the form names), called
    /// by the form's `names` for that key. One record per perk; two forms naming one perk differently is refused.
    static FormKey Perk0(Ctx c, Built b, string id)
    {
        var tk = Exists<IPerkGetter>(c, id, "perk");
        var name = c.Quests.Values.Select(q => q.F).Prepend(b.F).Select(f => f.TryGetProperty("names", out var m) && m.TryGetProperty(id, out var v) ? v.GetString() : null)
            .FirstOrDefault(x => x != null) ?? throw c.No("perk", $"{id}: a perk given with no name in the form's names");
        var k = c.Key("perk:" + id);
        if (c.Mod.Perks.FirstOrDefault(x => x.FormKey == k) is { } had)
            return had.Name?.String == name ? k : throw c.No("perk", $"{id}: named '{name}' here and '{had.Name?.String}' by another form");
        var src = Enumerable.Reverse(c.Mods).SelectMany(m => m.EnumerateMajorRecords<IPerkGetter>()).First(x => x.FormKey == tk);
        var copy = (Perk)((IMajorRecordGetter)src).Duplicate(k);
        copy.EditorID = $"ARG_P_{Slug(name)}";
        copy.Name = new Mutagen.Bethesda.Strings.TranslatedString(Mutagen.Bethesda.Strings.Language.English, name);
        c.Mod.Perks.Add(copy);
        return k;
    }
    // an item named by a thing of the form is labelled "thing" (its base keeps its own word where it is placed)
    static FormKey Item(Ctx c, Built b, string id) => Named(c, b.Refs.ContainsKey(id) ? "thing" : "item", id, Item0(c, b, id));
    static FormKey Race(Ctx c, string v) => Named(c, "race", v, Race0(c, v));
    static ActorValue SkillOf(Ctx c, string s) => Skill(s) ?? throw c.No("vocabulary", $"no skill {s}");

    static FormKey QuestKey(Ctx c, string qid) =>
        c.Quests.TryGetValue(qid, out var o) ? o.Q.FormKey : throw c.No("quest", $"{qid} is not built from a form");
    /// One of our numbers by its story id, made the first time it is named; or a global of the load order by its form key
    /// (a hearing's chance-none global in a trader's chest list, made by the places' build).
    static FormKey Number0(Ctx c, string id)
    {
        if (id.Contains(':')) return Exists<IGlobalGetter>(c, id, "number");
        var k = c.Key("glob:" + id);
        if (!c.Mod.Globals.Any(g => g.FormKey == k)) c.Mod.Globals.Add(new GlobalFloat(k, SkyrimRelease.SkyrimSE) { EditorID = "ARG_N_" + Slug(id), Data = 0 });
        return k;
    }
    static FormKey Faction0(Ctx c, string id)
    {
        if (id.Contains(':')) return Exists<IFactionGetter>(c, id, "faction");
        return OurFaction(c.Mod, c.Ids, id);
    }
    /// One of our factions by its story id, made in `mod` the first time it is named (by a form or by a place talk
    /// gate, Talk.cs), under the same form id either way.
    public static FormKey OurFaction(SkyrimMod mod, FormIds ids, string id)
    {
        var k = new FormKey(mod.ModKey, ids.Take(Kind, "fac:" + id));
        if (mod.Factions.Any(g => g.FormKey == k)) return k;
        var name = QuestKit.Rows("faction").Where(r => r.GetProperty("id").GetString() == id).Select(r => r.GetProperty("name").GetString()).FirstOrDefault();
        mod.Factions.Add(new Faction(k, SkyrimRelease.SkyrimSE) { EditorID = "ARG_F_" + Slug(id), Name = name ?? id });
        return k;
    }
    /// A band's own law, copied from Skyrim's CrimeFactionKhajiitCaravans (its flags and crime values, read from Skyrim.esm:
    /// Track Crime, hidden, no arrest, attack on sight), as its caravans, hirelings and MS07's bandits keep one: a theft a
    /// member sees is a bounty with the band, and its members set on the thief.
    public const string BandLawModel = "CrimeFactionKhajiitCaravans";
    static FormKey BandLaw(Ctx c, string id)
    {
        var k = Faction0(c, id);
        var f = c.Mod.Factions.First(x => x.FormKey == k);
        var model = c.Mods[0].Factions.FirstOrDefault(x => x.EditorID == BandLawModel)
            ?? throw c.No("person", $"vanilla {BandLawModel} is not in the load order");
        f.Flags = model.Flags;
        f.CrimeValues = model.CrimeValues?.DeepCopy();
        return k;
    }
    static FormKey Exists<T>(Ctx c, string key, string what) where T : class, IMajorRecordGetter
    {
        FormKey k;
        try { k = FormKey.Factory(key); } catch (Exception) { throw c.No("form-key", $"{what} {key} is no form key"); }
        if (c.Mod.EnumerateMajorRecords<T>().Any(r => r.FormKey == k) || c.Mods.Any(m => m.EnumerateMajorRecords<T>().Any(r => r.FormKey == k))) return k;
        throw c.No("form-key", $"{what} {key} is in no plugin of the load order");
    }
    static readonly string[] ItemTypes = ["MISC", "BOOK", "WEAP", "ARMO", "ALCH", "INGR", "KEYM", "SLGM", "AMMO", "SCRL", "LIGH"];
    static Dictionary<string, FormKey>? itemsByEdid; static object? itemsFor;
    /// An item: a form key; a ref id of a thing of the form (its base); or a story item whose first Skyrim record
    /// (item_asset_record) is an item of the load order.
    static FormKey Item0(Ctx c, Built b, string id)
    {
        if (id.Contains(':')) return Exists<IItemGetter>(c, id, "item");
        if (RefJson(c, b, id) is { } rj)
        {
            if (S(rj, "kind") != "thing") throw c.No("item", $"{id} is a {S(rj, "kind")}, not a thing");
            var bas = rj.GetProperty("placement").TryGetProperty("base", out var bb) ? bb : default;
            if (bas.ValueKind != JsonValueKind.Object) throw c.No("item", $"{id} is an existing reference, not an item");
            var bk = S(bas, "kind"); var bid = S(bas, "id");
            if (bk == "template_item" || (bk == "item" && bid == id)) return OwnItem(c, b, id, rj);
            if (bk == "item") return Item0(c, b, bid);
            throw c.No("item", $"{id} is a thing of base kind {bk}, not an item");
        }
        if (c.Quests.Values.Select(q => q.F).Prepend(b.F).Any(f => f.TryGetProperty("texts", out var tx) && tx.TryGetProperty(id, out _)))
            return OwnItem(c, b, id, null);
        var edid = QuestKit.Rows("item_asset_record").Where(x => x.GetProperty("item_id").GetString() == id && x.GetProperty("ord").GetInt32() == 0)
            .Select(x => x.GetProperty("value").GetString()).FirstOrDefault() ?? throw c.No("item", $"{id}: no form key, no thing of the form and no item_asset_record");
        if (!ReferenceEquals(itemsFor, c.Mods))
        {
            itemsFor = c.Mods; itemsByEdid = new(StringComparer.OrdinalIgnoreCase);
            foreach (var m in c.Mods) foreach (var it in m.EnumerateMajorRecords<IItemGetter>()) if (it.EditorID is { } e) itemsByEdid[e] = it.FormKey;
        }
        return itemsByEdid!.TryGetValue(edid, out var k) ? k : throw c.No("item", $"{id}: its record {edid} is no item of the load order");
    }
    /// The ref of that id in this form, else in any other form being built (a lock's key another form places).
    static JsonElement? RefJson(Ctx c, Built b, string id)
    {
        foreach (var f in c.Quests.Values.Select(q => q.F).Prepend(b.F))
            foreach (var r in A(f, "refs")) if (S(r, "id") == id) return r;
        return null;
    }
    // The templates of a new item of ours whose form gives none (an item whose id is the ref's own, or a page the form
    // gives the words of): a key when some lock names it, a note when it has words, else a clay pot.
    public static readonly FormKey KeyTemplate = FormKey.Factory("10E7E6:Skyrim.esm"), NoteTemplate = FormKey.Factory("0A0F46:Skyrim.esm"),
        MiscTemplate = FormKey.Factory("0B9BD2:Skyrim.esm");
    /// A new item of ours: a `template_item` thing's copy of its template, or an item whose id is the ref's own (or a page
    /// of the form's `texts`) on the template of its kind; called by the ref's name (or the form's `names`), with the
    /// ref's text (or the form's `texts`) for a book. One record per id, whichever form names it first.
    static FormKey OwnItem(Ctx c, Built b, string id, JsonElement? rj)
    {
        var k = c.Key("item:" + id);
        if (c.Mod.EnumerateMajorRecords<IItemGetter>().Any(x => x.FormKey == k)) return Named(c, "item", id, k);
        string? Word(string field) =>
            c.Quests.Values.Select(q => q.F).Prepend(b.F).Select(f => f.TryGetProperty(field, out var m) && m.TryGetProperty(id, out var v) ? v.GetString() : null).FirstOrDefault(x => x != null);
        var name = (rj is { } r0 ? So(r0, "name") : null) ?? Word("names") ?? throw c.No("item", $"{id}: a new item with no name");
        var text = (rj is { } r1 ? So(r1, "text") : null) ?? Word("texts");
        var bas = rj is { } r2 ? r2.GetProperty("placement").GetProperty("base") : default;
        FormKey tk; string? template = null;
        if (bas.ValueKind == JsonValueKind.Object && S(bas, "kind") == "template_item") { template = S(bas, "id"); tk = Item0(c, b, template); }
        else if (c.Quests.Values.Select(q => q.F).Prepend(b.F).SelectMany(f => A(f, "refs")).Any(x => x.TryGetProperty("lock", out var l) && So(l, "key") == id)) tk = KeyTemplate;
        else tk = text != null ? NoteTemplate : MiscTemplate;
        var src = Enumerable.Reverse(c.Mods).SelectMany(m => m.EnumerateMajorRecords<IItemGetter>()).FirstOrDefault(x => x.FormKey == tk)
            ?? throw c.No("item", $"{id}: its template {tk} is no item of the load order");
        var copy = (IItemGetter)((IMajorRecordGetter)src).Duplicate(k);
        var rec = (IMajorRecord)copy;
        rec.EditorID = $"ARG_I_{Slug(id)}";
        // the name the player sees, set on each kind's own name (the shared name interfaces miss a key's)
        var full = new Mutagen.Bethesda.Strings.TranslatedString(Mutagen.Bethesda.Strings.Language.English, name);
        switch (copy)
        {
            case Key x: x.Name = full; break; case Book x: x.Name = full; break; case MiscItem x: x.Name = full; break;
            case Armor x: x.Name = full; break; case Weapon x: x.Name = full; break; case Ingredient x: x.Name = full; break;
            case Ingestible x: x.Name = full; break;
        }
        var got = copy switch { Key x => x.Name?.String, Book x => x.Name?.String, MiscItem x => x.Name?.String, Armor x => x.Name?.String,
            Weapon x => x.Name?.String, Ingredient x => x.Name?.String, Ingestible x => x.Name?.String, _ => null };
        if (got != name) throw c.No("item", $"{id}: its copy of {tk} took the name '{got}', not '{name}'");
        if (copy is Book bk2)
        {
            if (text != null) bk2.BookText = text;
            bk2.Teaches = null; bk2.VirtualMachineAdapter = null;
        }
        switch (copy)
        {
            case Key kk: kk.VirtualMachineAdapter = null; c.Mod.Keys.Add(kk); break;
            case Book bo: c.Mod.Books.Add(bo); break;
            case MiscItem mi: mi.VirtualMachineAdapter = null; c.Mod.MiscItems.Add(mi); break;
            case Armor ar: c.Mod.Armors.Add(ar); break;
            case Weapon we: c.Mod.Weapons.Add(we); break;
            case Ingredient ig: c.Mod.Ingredients.Add(ig); break;
            case Ingestible ie: c.Mod.Ingestibles.Add(ie); break;
            default: throw c.No("item", $"{id}: its template {tk} is a {copy.GetType().Name}, which the builder does not copy");
        }
        // a made model of ours (base.model, a path under meshes/argonia/): the copy draws it in place of its template's;
        // the model's own texture data (MODT) is left out, as the engine rebuilds it
        var model = bas.ValueKind == JsonValueKind.Object ? So(bas, "model") : null;
        if (model != null)
        {
            if (copy is not MiscItem mm) throw c.No("item", $"{id}: a made model is given only to a misc item, not a {copy.GetType().Name}");
            if (!model.StartsWith("argonia/")) throw c.No("item", $"{id}: a made model lies under meshes/argonia/, not {model}");
            mm.Model = new Model { File = new Mutagen.Bethesda.Plugins.Assets.AssetLink<Mutagen.Bethesda.Skyrim.Assets.SkyrimModelAssetType>(model.Replace('/', '\\')) };
        }
        // an enchantment of the load order's on a weapon of ours (base.enchantment): the copy bears it with the charge of the
        // load order's first weapon that bears the same one
        var ench = bas.ValueKind == JsonValueKind.Object ? So(bas, "enchantment") : null;
        if (ench != null)
        {
            if (copy is not Weapon ew) throw c.No("item", $"{id}: an enchantment is given only to a weapon, not a {copy.GetType().Name}");
            var ek = Exists<IObjectEffectGetter>(c, ench, "enchantment");
            var like = c.Mods.SelectMany(m => m.Weapons).FirstOrDefault(w => w.ObjectEffect.FormKey == ek && w.EnchantmentAmount > 0)
                ?? throw c.No("item", $"{id}: no weapon of the load order bears {ench}, so its charge is not known");
            ew.ObjectEffect.SetTo(ek);
            ew.EnchantmentAmount = like.EnchantmentAmount;
        }
        if (template != null) Label(c, $"name=template|{k}|{template}");
        return Named(c, "item", id, k);
    }

    static FormKey Message(Ctx c, Built b, string text)
    {
        var k = c.Key($"msg:{b.Qid}:{Sha(text)}");
        if (!c.Mod.Messages.Any(m => m.FormKey == k))
            c.Mod.Messages.Add(new Message(k, SkyrimRelease.SkyrimSE) { EditorID = $"{b.Edid}_Msg_{Sha(text)[..6]}", Description = text, Flags = Mutagen.Bethesda.Skyrim.Message.Flag.MessageBox });
        return k;
    }
    static FormKey Race0(Ctx c, string v)
    {
        if (v.Contains(':')) return Exists<IRaceGetter>(c, v, "race");
        var name = v.StartsWith("race.") ? v[5..] : v;
        foreach (var m in Enumerable.Reverse(c.Mods))
            foreach (var r in m.Races)
                if (string.Equals(r.EditorID, name, StringComparison.OrdinalIgnoreCase) || string.Equals(r.EditorID, name + "Race", StringComparison.OrdinalIgnoreCase)) return r.FormKey;
        throw c.No("race", $"no race {v} in the load order");
    }

    // ---- the refs
    public const int DontHavokSettle = 0x20000000;
    /// A base the game drops into the world as a loose, havok-driven thing: an item of any kind.
    static bool IsLoose(Ctx c, FormKey baseKey) => BaseRec(c, baseKey) is IItemGetter;
    // The game fills a quest's aliases in their order, and a thing created in a container or on a person needs that
    // alias filled first: a created thing that the form lists before its holder moves to just after it; every other
    // alias keeps its place.
    static List<JsonElement> HoldersFirst(List<JsonElement> refs)
    {
        static string? Holder(JsonElement j) => j.TryGetProperty("placement", out var p) ? So(p, "container") ?? So(p, "carried_by") : null;
        var ids = refs.Select(j => S(j, "id")).ToHashSet();
        var done = new HashSet<string>(); var waiting = new Dictionary<string, List<JsonElement>>(); var outp = new List<JsonElement>();
        void Add(JsonElement j)
        {
            outp.Add(j); var id = S(j, "id"); done.Add(id);
            if (waiting.Remove(id, out var w)) foreach (var x in w) Add(x);
        }
        foreach (var j in refs)
        {
            var h = Holder(j);
            if (h != null && ids.Contains(h) && !done.Contains(h))
            {
                if (!waiting.TryGetValue(h, out var l)) waiting[h] = l = [];
                l.Add(j);
            }
            else Add(j);
        }
        foreach (var l in waiting.Values) outp.AddRange(l);   // a loop of holders: the start check says so
        return outp;
    }
    static void Refs(Ctx c, Built b)
    {
        var refs = HoldersFirst(A(b.F, "refs").ToList());
        foreach (var j in refs)
        {
            var r = new Ref { Id = S(j, "id"), Kind = S(j, "kind"), Json = j, Alias = c.Ids.Alias(b.Qid, S(j, "id")), Enabled = B(j, "enabled"), Hostile = B(j, "hostile") };
            if (b.Refs.ContainsKey(r.Id)) throw c.No("unique-ids", $"two refs {r.Id}");
            b.Refs[r.Id] = r;
        }
        // containers first: a thing in a container names the container's alias
        // every ref the builder refuses is named in the one pass, never the first alone
        var refused = new List<Refused>();
        foreach (var r in b.Refs.Values)
            try { Place(c, b, r); }
            catch (Refused e) { refused.Add(e); }
        if (refused.Count > 0) throw new Refused(refused[0].Quest, refused[0].Rule, string.Join("\n  ", refused.Select(e => e.Message[(e.Message.IndexOf(": ", StringComparison.Ordinal) + 2)..])));
        foreach (var r in b.Refs.Values.Where(r => r.Fresh)) Decorate(c, b, r);
        // a place that changes (blocks.md): a ref with a `parent` hangs on that marker of the form, as Skyrim's sets of
        // references do on one enable parent (the Hist's states, Whiterun's siege); `parent_opposite` shows it while the
        // marker is off. A switch of the marker changes the whole set at once.
        foreach (var r in b.Refs.Values.Where(r => So(r.Json, "parent") != null))
        {
            var pr = RefOf(c, b, S(r.Json, "parent"), $"{r.Id}'s parent");
            if (pr.Kind != "marker" || !pr.Fresh || So(pr.Json, "parent") != null) throw c.No("parent", $"{r.Id}: its parent {pr.Id} is no marker the form places, or hangs on another");
            if (!r.Fresh || r.Created || !r.Enabled) throw c.No("parent", $"{r.Id}: only a thing or person the form places, enabled, hangs on a parent (the parent says when it shows)");
            var ep = new EnableParent { Flags = B(r.Json, "parent_opposite") ? EnableParent.Flag.SetEnableStateToOppositeOfParent : 0 };
            ep.Reference.SetTo(pr.Placed);
            switch (Overrides.Placed(c.Mod, r.Placed))
            {
                case PlacedObject po: po.EnableParent = ep; break;
                case PlacedNpc pn: pn.EnableParent = ep; break;
                default: throw c.No("parent", $"{r.Id} is not a placed reference of ours");
            }
        }
        // the things the quest takes back from the player (a take_item naming the ref): quest objects while the quest
        // runs, as Skyrim's handed-in things are, so the player cannot sell or drop what the quest needs
        var handedIn = A(b.F, "stages").SelectMany(s => A(s, "results")).Concat(A(b.F, "lines").SelectMany(l => A(l, "results")))
            .Where(x => S(x, "do") == "take_item").Select(x => S(x, "item")).ToHashSet();
        foreach (var r in b.Refs.Values)
        {
            var a = new QuestAlias { ID = r.Alias, Type = QuestAlias.TypeEnum.Reference, Name = r.Id };
            if (r.Created)
            {
                var pl = r.Json.GetProperty("placement");
                var cont = b.Refs[So(pl, "container") ?? S(pl, "carried_by")];
                a.CreateReferenceToObject = new CreateReferenceToObject { AliasID = (short)cont.Alias, Create = CreateReferenceToObject.CreateEnum.In, Level = Level.Easy };
                a.CreateReferenceToObject.Object.SetTo(r.Base);
            }
            else
            {
                a.ForcedReference.SetTo(r.Placed);
                if (!r.Enabled) a.Flags = QuestAlias.Flag.AllowDisabled;
                // a person's alias fills whether they live or not: a quest that reads their death (a death trigger, who
                // must live, the start check) starts and moves on when they died before it began
                if (r.Npc) a.Flags = (a.Flags ?? 0) | QuestAlias.Flag.AllowDead;
            }
            if (r.Kind == "thing" && handedIn.Contains(r.Id)) a.Flags = (a.Flags ?? 0) | QuestAlias.Flag.QuestObject;
            r.A = a;
            b.Q.Aliases.Add(a);
        }
    }

    static void Place(Ctx c, Built b, Ref r)
    {
        var j = r.Json; var p = j.GetProperty("placement");
        if (r.Hostile && r.Kind != "person") throw c.No("hostile", $"{r.Id} is hostile and not a person");
        // a ref another form names too is the same reference: one placement, which both forms must state alike
        var same = $"{r.Kind}|{p.GetRawText()}|{r.Enabled}|{r.Hostile}|{(j.TryGetProperty("lock", out var l1) ? l1.GetRawText() : "")}|{So(j, "owner")}|{(j.TryGetProperty("contents", out var c1) ? c1.GetRawText() : "")}|{(j.TryGetProperty("level", out var lv1) ? lv1.GetInt32() : null)}";
        if (c.Shared.TryGetValue(r.Id, out var had))
        {
            if (had.Same != same) throw c.No("shared-ref", $"{r.Id} is placed otherwise by {had.Quest}");
            if (had.Created) throw c.No("shared-ref", $"{r.Id} is made in a container for {had.Quest}; a made thing belongs to one quest");
            (r.Placed, r.Base, r.Npc) = (had.Placed, had.Base, had.Npc);
            if (r.Npc && j.TryGetProperty("level", out _)) Label(c, $"level={r.Id}");   // its fixed level, for this quest's reader
            if (p.TryGetProperty("base", out var sb) && S(sb, "kind") == "item" && S(sb, "id") != r.Id) Item(c, b, S(sb, "id"));   // its item word, for this quest's reader
            return;
        }
        try { PlaceOnce(c, b, r, p); r.Fresh = true; }
        finally { if (!r.Placed.IsNull || r.Created) c.Shared[r.Id] = (b.Qid, same, r.Placed, r.Base, r.Npc, r.Created); }
    }

    static void PlaceOnce(Ctx c, Built b, Ref r, JsonElement p)
    {
        var j0 = r.Json;
        if (p.TryGetProperty("existing", out var ex))
        {
            if (r.Hostile) throw c.No("hostile", $"{r.Id}: a person the player fights is a new placement (its base of ours is made aggressive)");
            FormKey k;
            try { k = FormKey.Factory(ex.GetString()!); } catch (Exception) { throw c.No("form-key", $"{r.Id}: {ex.GetString()} is no form key"); }
            if (!c.Placed.TryGetValue(k, out var src) && Overrides.Placed(c.Mod, k) == null) throw c.No("placement", $"{r.Id}: {k} is no placed reference of the load order");
            var rec = (IPlacedGetter?)Overrides.Placed(c.Mod, k) ?? src.rec;
            r.Npc = rec is IPlacedNpcGetter;
            if ((r.Kind == "person") != r.Npc) throw c.No("placement", $"{r.Id}: a {r.Kind} placed as {(r.Npc ? "an actor" : "an object")}");
            r.Base = rec switch { IPlacedNpcGetter pn => pn.Base.FormKey, IPlacedObjectGetter po => po.Base.FormKey, _ => FormKey.Null };
            if (r.Kind == "door" && !c.Mods.Any(m => m.Doors.Any(d => d.FormKey == r.Base))) throw c.No("placement", $"{r.Id}: {k} is not a door");
            var parent = rec switch { IPlacedNpcGetter pn => pn.EnableParent, IPlacedObjectGetter po => po.EnableParent, _ => null };
            if (parent != null && !parent.Reference.IsNull) throw c.No("placement", $"{r.Id}: {k} hangs on an enable parent, so the form cannot say when it is on");
            r.Placed = k; r.Existing = true;
            Persist(c, k, r.Enabled, j0.TryGetProperty("lock", out _) || j0.TryGetProperty("owner", out _));
            return;
        }
        var bas = p.GetProperty("base"); var bk = S(bas, "kind"); var bid = S(bas, "id");
        var holder = So(p, "container") is { } cn ? (cn, "thing", "container") : So(p, "carried_by") is { } cb ? (cb, "person", "carrier") : default;
        if (holder.Item1 != null)
        {
            if (p.TryGetProperty("anchor", out _) || (p.TryGetProperty("container", out _) && p.TryGetProperty("carried_by", out _))) throw c.No("placement", $"{r.Id}: more than one of an anchor, a container and a carrier");
            if (r.Kind != "thing" || bk is not ("item" or "template_item")) throw c.No("placement", $"{r.Id}: only an item thing sits in a {holder.Item3}");
            if (!r.Enabled) throw c.No("placement", $"{r.Id}: a thing made in a {holder.Item3} is there from the quest's start (enabled)");
            if (!b.Refs.TryGetValue(holder.Item1, out var box) || box.Kind != holder.Item2) throw c.No("placement", $"{r.Id}: its {holder.Item3} {holder.Item1} is not a {holder.Item2} of the form");
            r.Base = bk == "template_item" ? OwnItem(c, b, r.Id, r.Json) : Item(c, b, bid); r.Created = true;
            return;
        }
        if (!p.TryGetProperty("anchor", out var anchor)) throw c.No("placement", $"{r.Id}: a new placement with neither an anchor, a container nor a carrier");
        var (cell, world, interior, at) = Spot(c, b, r, anchor);
        var key = c.Key($"ref:{r.Id}");
        var edid = $"ARG_R_{Slug(r.Id)}";
        var flags = 0x400 | (r.Enabled ? 0 : 0x800);
        IPlaced placed;
        if (r.Kind == "person")
        {
            if (bk != "template_person") throw c.No("placement", $"{r.Id}: a new person is a template_person");
            var npc = Person(c, b, r, bid);
            // by a load door, facing where the player comes out of it (heading 0 is north, +y; clockwise)
            var face = r.Door is { } dr ? new P3Float(0, 0, MathF.Atan2(dr.arrival.X - at.X, dr.arrival.Y - at.Y)) : new P3Float(0, 0, Heading(r));
            var a = new PlacedNpc(key, SkyrimRelease.SkyrimSE) { EditorID = edid, MajorRecordFlagsRaw = flags, Placement = new Placement { Position = at, Rotation = face } };
            a.Base.SetTo(npc); r.Base = npc; r.Npc = true; placed = a;
        }
        else
        {
            if (bk == "template_person") throw c.No("placement", $"{r.Id}: a {r.Kind} placed as a person");
            r.Base = bk == "template_item" ? OwnItem(c, b, r.Id, r.Json) : bk == "item" ? Item(c, b, bid) : Exists<IPlaceableObjectGetter>(c, bid, "base");
            if (j0.TryGetProperty("contents", out var contents)) r.Base = Contents(c, b, r, bk, bid, contents);
            else if (bk == "existing_base" && So(j0, "name") != null && IsContainer(c.Mods, r.Base)) r.Base = Contents(c, b, r, bk, bid, null);
            else if (r.Kind == "thing" && bk == "existing_base" && So(j0, "name") is { } shown) r.Base = NamedThing(c, r, bid, shown, So(p.GetProperty("base"), "sound"));
            if (r.Kind == "door" && !c.Mods.Any(m => m.Doors.Any(d => d.FormKey == r.Base))) throw c.No("placement", $"{r.Id}: base {bid} is not a door");
            // a door the player opens needs a name: an unnamed base (MetalCageDoor01NoName, a ruin prop on the same mesh as
            // MetalCageDoor01) shows no prompt and cannot be opened
            // (named in any plugin that holds it: a localized master's name reads only as present, its text never read)
            if (r.Kind == "door" && c.Mods.SelectMany(m => m.Doors).Where(d => d.FormKey == r.Base).ToList() is { Count: > 0 } dns && dns.All(d => d.Name == null))
                throw c.No("placement", $"{r.Id}: door base {bid} ({dns[0].EditorID}) has no name, so the game shows no prompt on it");
            // a thing picked from a plant stands as our copy of the plant, exactly at its spot (a plant is placed by hand,
            // hanging or lying, and never moves)
            if (So(j0, "picked") is { } plant) r.Base = Picked(c, r, plant, r.Base);
            else if (S(anchor, "rule") == "surface" && Tilt(r) == (0, 0)) at = Seat(c, b, r, cell, world, interior, at, r.Base);
            // a loose thing stays exactly where it is seated, as Bethesda's placed quest pieces do (DA01's broken Azura's
            // Star, C01's blade piece: the ref flag Don't Havok Settle); a thing meant to fall says `falls`
            if (r.Kind == "thing" && IsLoose(c, r.Base) && !B(j0, "falls")) flags |= DontHavokSettle;
            var o = new PlacedObject(key, SkyrimRelease.SkyrimSE) { EditorID = edid, MajorRecordFlagsRaw = flags, Placement = new Placement { Position = at, Rotation = new P3Float(Tilt(r).x, Tilt(r).y, Heading(r)) } };
            o.Base.SetTo(r.Base); placed = o;
            if (j0.TryGetProperty("count", out var cnt)) o.ItemCount = cnt.GetInt32();
        }
        r.Placed = key;
        if (interior) Overrides.Interior(c.Mod, c.Mods, cell).Persistent.Add(placed);
        else Overrides.World(c.Mod, c.Mods, world).TopCell!.Persistent.Add(placed);
        c.Wheres[key] = new Where(cell, world, interior, at);
    }

    // A thing picked by E from a plant, as Bethesda stands a quest plant (A Return to Your Roots' Crimson Nirnroot, a
    // flora): our copy of the plant (a tree such as the hanging moss, or a flora), named for the thing, its harvest
    // giving the thing; a plant is static, so it stays on its spot whatever comes by, and shows itself picked.
    static bool Plant(Ref r) => r.Json.TryGetProperty("picked", out var p) && p.ValueKind == JsonValueKind.String;
    static FormKey Picked(Ctx c, Ref r, string plant, FormKey item)
    {
        if (r.Kind != "thing") throw c.No("picked", $"{r.Id}: picked is for a thing");
        FormKey pk;
        try { pk = FormKey.Factory(plant); } catch (Exception) { throw c.No("picked", $"{r.Id}: picked {plant} is no form key"); }
        var k = c.Key($"plant:{r.Id}");
        var name = So(r.Json, "name") ?? throw c.No("picked", $"{r.Id}: a picked thing needs its name");
        var full = new Mutagen.Bethesda.Strings.TranslatedString(Mutagen.Bethesda.Strings.Language.English, name);
        var edid = $"ARG_P_{Slug(r.Id)}";
        if (!c.Mod.Trees.ContainsKey(k) && !c.Mod.Florae.ContainsKey(k))
        {
            if (Enumerable.Reverse(c.Mods).SelectMany(m => m.Trees).FirstOrDefault(x => x.FormKey == pk) is { } tree)
            {
                var t = (Tree)tree.Duplicate(k);
                t.EditorID = edid; t.Name = full; t.Ingredient = new FormLinkNullable<IHarvestTargetGetter>(item); t.VirtualMachineAdapter = null;
                c.Mod.Trees.Add(t);
            }
            else if (Enumerable.Reverse(c.Mods).SelectMany(m => m.Florae).FirstOrDefault(x => x.FormKey == pk) is { } flora)
            {
                var f = (Flora)flora.Duplicate(k);
                f.EditorID = edid; f.Name = full; f.Ingredient = new FormLinkNullable<IHarvestTargetGetter>(item); f.VirtualMachineAdapter = null;
                c.Mod.Florae.Add(f);
            }
            else throw c.No("picked", $"{r.Id}: picked {plant} is neither a tree nor a flora of the load order");
            Label(c, $"name=picked|{k}|{plant}");
        }
        return k;
    }

    // A new container's contents: our own copy of the form's container base with exactly those items and no respawn.
    // A named container of an existing base is that copy too, carrying the form's name and holding only what the form
    // puts in it (the base's own loot is levelled; nothing is levelled against the player, decision 0035).
    static FormKey Contents(Ctx c, Built b, Ref r, string bk, string bid, JsonElement? contents)
    {
        if (r.Kind != "thing" || bk != "existing_base") throw c.No("contents", $"{r.Id}: contents are set on a new container, a thing of an existing base");
        var baseKey = r.Base;
        var src = Enumerable.Reverse(c.Mods).SelectMany(m => m.Containers).FirstOrDefault(x => x.FormKey == baseKey)
            ?? throw c.No("contents", $"{r.Id}: base {bid} is no container of the load order");
        var k = c.Key($"cont:{r.Id}");
        var cont = src.Duplicate(k);
        cont.EditorID = $"ARG_R_{Slug(r.Id)}_Cont";
        cont.Flags &= ~Container.Flag.Respawns;
        // the load order is read without its strings files, so a localized base's name does not survive the copy, and
        // a container with no name shows no prompt and cannot be opened: the form's name, else the kind of container its
        // editor id says (the read-back leaves that default out, as the form does)
        cont.Name = So(r.Json, "name") ?? ContainerWord(src.EditorID);
        cont.Items = contents is not { } items ? null : items.EnumerateArray()
            .Select(x => new ContainerEntry { Item = new ContainerItem { Item = new FormLink<IItemGetter>(ItemIn(c, b, S(x, "item"), r)), Count = I(x, "count") } })
            .ToExtendedList();
        c.Mod.Containers.Add(cont);
        Named(c, "base", bid, k);
        return k;
    }
    /// A thing the player uses by a name of its own (a chime, a socket): an activator of ours with the shape of the load
    /// order's static or activator, the form's name (a base with none shows no prompt and cannot be used) and, where the
    /// form gives one, the sound it makes when used. The base's own scripts are left out: they look for links that a
    /// thing of ours has not. A base of another kind is placed as it is.
    static FormKey NamedThing(Ctx c, Ref r, string bid, string name, string? sound)
    {
        var baseKey = r.Base;
        var mods = Enumerable.Reverse(c.Mods).ToList();
        IMajorRecordGetter? src = (IMajorRecordGetter?)mods.SelectMany(m => m.Activators).FirstOrDefault(x => x.FormKey == baseKey)
            ?? mods.SelectMany(m => m.Statics).FirstOrDefault(x => x.FormKey == baseKey);
        if (src is null) return sound is null ? baseKey : throw c.No("placement", $"{r.Id}: only an activator or a static is given a sound, and {bid} is neither");
        var k = c.Key($"acti:{r.Id}");
        var a = new Mutagen.Bethesda.Skyrim.Activator(k, SkyrimRelease.SkyrimSE) { EditorID = $"ARG_R_{Slug(r.Id)}_Acti", Name = name };
        a.Model = (src is IActivatorGetter s0 ? s0.Model : ((IStaticGetter)src).Model)?.DeepCopy();
        a.ObjectBounds = (src is IActivatorGetter s1 ? s1.ObjectBounds : ((IStaticGetter)src).ObjectBounds).DeepCopy();
        if (sound != null) a.ActivationSound.SetTo(FormKey.Factory(sound));
        c.Mod.Activators.Add(a);
        return Named(c, "base", bid, k);
    }
    public static string ContainerWord(string? editorId)
    {
        var e = editorId ?? "";
        foreach (var w in new[] { "Strongbox", "Chest", "Barrel", "Sack", "Satchel", "Urn", "Coffin", "Basket", "Crate", "Wardrobe", "Dresser", "Cupboard", "EndTable", "Drawer" })
            if (e.Contains(w, StringComparison.OrdinalIgnoreCase)) return w == "EndTable" ? "End Table" : w;
        return "Container";
    }
    static FormKey ItemIn(Ctx c, Built b, string id, Ref r)
    {
        if (b.Refs.ContainsKey(id)) throw c.No("contents", $"{r.Id}: content {id} is a ref of the form: name an item by its own id");
        return Item(c, b, id);
    }

    static LockLevel LevelOf(Ctx c, string w) => w switch
    {
        "novice" => LockLevel.Novice, "apprentice" => LockLevel.Apprentice, "adept" => LockLevel.Adept, "expert" => LockLevel.Expert,
        "master" => LockLevel.Master, "key" => LockLevel.RequiresKey, _ => throw c.No("lock", $"no lock level {w}"),
    };
    public static bool IsContainer(IEnumerable<ISkyrimModGetter> mods, FormKey k) => mods.Any(m => m.Containers.Any(x => x.FormKey == k));

    // A lock (XLOC) and an owner (XOWN) on the placed reference: on our new placement, or on our override of an existing one
    // (which says something the winning record does not: a form that states what the reference already has is refused).
    static void Decorate(Ctx c, Built b, Ref r)
    {
        var j = r.Json;
        var hasLock = j.TryGetProperty("lock", out var lk); var hasOwner = j.TryGetProperty("owner", out var ow);
        if (!hasLock && !hasOwner) return;
        var what = hasLock ? "lock" : "owner";
        if (r.Created) throw c.No(what, $"{r.Id}: a thing made in a container or a pocket has no reference to {(hasLock ? "lock" : "own")}");
        var o = Overrides.Placed(c.Mod, r.Placed) as PlacedObject ?? throw c.No(what, $"{r.Id}: only a placed object takes a {what}");
        var before = c.Placed.TryGetValue(r.Placed, out var src) ? src.rec as IPlacedObjectGetter : null;
        // a reference a quest locks or gives an owner is persistent in its own record, as Skyrim's quest doors and chests
        // are: one temporary in its place and made persistent only by our override loses the override's lock when its
        // cell or a save is loaded again (Sesk's cage, MN04: locked on a new game, unlocked after a load)
        if (before != null && (before.MajorRecordFlagsRaw & 0x400) == 0)
            throw c.No(what, $"{r.Id}: its reference is temporary in its own place; make it persistent there (its row's flags: persistent), so its {what} holds through a load");
        if (hasLock)
        {
            if (r.Kind == "thing" ? !IsContainer(c.Mods.Append(c.Mod), r.Base) : r.Kind != "door") throw c.No("lock", $"{r.Id}: only a door or a container is locked");
            var level = LevelOf(c, S(lk, "level"));
            FormKey? key = null;
            if (So(lk, "key") is { } kid)
            {
                var kk = Item(c, b, kid);
                if (!c.Mods.Append(c.Mod).Any(m => m.Keys.Any(x => x.FormKey == kk))) throw c.No("lock", $"{r.Id}: its key {kid} is no key item");
                key = kk;
            }
            // a cage's lock always has a key, and the record says who carries it: with none, an actor may unlock it, so a
            // captive whom a fight reaches opens her own cage (Bethesda's locked cages are all keyed)
            if (key == null && r.Kind == "door" && (o.Base.FormKey == CageDoor || before?.Base.FormKey == CageDoor))
                throw c.No("lock", $"{r.Id}: a cage's lock has no key; state its key and who carries it");
            if (before?.Lock is { } was && ((int)was.Level & 0xFF) == ((int)level & 0xFF) && (was.Key.IsNull ? null : (FormKey?)was.Key.FormKey) == key) throw c.No("lock", $"{r.Id}: the lock states what the reference already has");
            var ld = new LockData { Level = level };
            if (key is { } kv) ld.Key.SetTo(kv);
            o.Lock = ld;
        }
        if (hasOwner)
        {
            if (r.Kind != "thing") throw c.No("owner", $"{r.Id}: only a thing has an owner");
            var oid = ow.GetString()!;
            FormKey owner;
            if (b.Refs.TryGetValue(oid, out var pr))
            {
                if (!pr.Npc) throw c.No("owner", $"{r.Id}: its owner {oid} is not a person");
                if (b.Refs.Values.Count(x => x.Npc && x.Base == pr.Base) != 1) throw c.No("owner", $"{r.Id}: its owner {oid} shares a base with another person of the form, so the record cannot name one");
                owner = pr.Base;
            }
            else owner = Faction(c, oid);
            if (before is { } bo && bo.Owner.FormKey == owner) throw c.No("owner", $"{r.Id}: the owner states what the reference already has");
            o.Owner.SetTo(owner);
        }
    }

    // The spot a new placement stands on: from `at` when the form gives it, else the anchor ref's; then the rule:
    // navmesh, the nearest free triangle centre of the cell's navmeshes; surface, the modelled surface or land under it
    // nearest the spot's height.
    static (FormKey cell, FormKey world, bool interior, P3Float at) Spot(Ctx c, Built b, Ref r, JsonElement anchor)
    {
        var rule = S(anchor, "rule");
        FormKey cell, world; bool interior; P3Float p;
        // a load door as the anchor of the person who speaks first, or of a ref with no `at`: where the player comes out of
        // it, whatever `at` says (the door decides the spot); anyone else stands at `at`
        var speaksFirst = A(b.F, "lines").Any(l => S(l, "kind") == "speaks_first" && S(l, "speaker") == r.Id);
        var nearDoor = anchor.TryGetProperty("near", out var nd) && Arrival(c, nd.GetString()!) && (speaksFirst || !r.Json.TryGetProperty("at", out _));
        if (!nearDoor && r.Json.TryGetProperty("at", out var at))
        {
            interior = B(at, "interior");
            try { cell = FormKey.Factory(S(at, "cell")); } catch (Exception) { throw c.No("placement", $"{r.Id}: at.cell {S(at, "cell")} is no form key"); }
            p = new P3Float((float)at.GetProperty("x").GetDouble(), (float)at.GetProperty("y").GetDouble(), (float)at.GetProperty("z").GetDouble());
            // an exterior spot may name its worldspace for its cell (a new-world place's quest spot): the cell holding x, y
            if (!interior && !c.CellWorld.ContainsKey(cell) && c.CellWorld.ContainsValue(cell))
            {
                world = cell;
                cell = CellAt(c, world, p);
                if (cell.IsNull) throw c.No("placement", $"{r.Id}: {p.X:F0},{p.Y:F0} is in no cell of worldspace {world}");
            }
            else world = interior ? FormKey.Null : c.CellWorld.TryGetValue(cell, out var w) ? w : throw c.No("placement", $"{r.Id}: exterior cell {cell} is in no world of the load order");
            if (!interior && CellAt(c, world, p) != cell) throw c.No("placement", $"{r.Id}: {p.X:F0},{p.Y:F0} is not in cell {cell}");
        }
        else if (anchor.TryGetProperty("near", out var near))
        {
            FormKey nk;
            try { nk = FormKey.Factory(near.GetString()!); } catch (Exception) { throw c.No("placement", $"{r.Id}: anchor {near.GetString()} is no form key"); }
            if (!c.Wheres.TryGetValue(nk, out var wh)) throw c.No("placement", $"{r.Id}: anchor {nk} is no placed reference of the load order");
            (cell, world, interior, p) = (wh.Cell, wh.World, wh.Interior, wh.Pos);
            // a load door: where the player comes out of it, a step further on, so the spot is in front of it and
            // clear of the player's own arrival point
            if (c.Arrivals.TryGetValue(nk, out var arr))
            {
                r.Door = (nk, arr);
                float dx = arr.X - p.X, dy = arr.Y - p.Y, dl = MathF.Max(1, MathF.Sqrt(dx * dx + dy * dy));
                p = new P3Float(arr.X + 100 * dx / dl, arr.Y + 100 * dy / dl, arr.Z);
                if (!interior) cell = CellAt(c, world, p);
            }
        }
        else throw c.No("not-placed", $"{r.Id}: not placed yet: a place anchor needs the form's `at` (its spot, set in the place studio's Quests layer)");
        if (rule == "navmesh")
        {
            // a swimmer keeps the depth its spot gives, over a navmesh within 300 across and well below it
            // (PlaceCheck.Swims): settled first, since the steps below take a height from the ground or the navmesh
            if (r.Kind == "person" && !nearDoor && PlaceCheck.Swims(p.Z, WaterAt(c, cell, world, interior))
                && NearestOn(c, Neighbours(c.Grid, cell, world, interior, p), p, float.MaxValue, take: false) is { dist: <= 300 } bed && p.Z - bed.at.Z > 40)
            {
                Console.WriteLine($"questform {c.Q}: {r.Id} swims at {p.X:F0},{p.Y:F0},{p.Z:F0}, over the navmesh at {bed.at.Z:F0}, {bed.dist:F0} across");
                return (cell, world, interior, new P3Float(MathF.Round(p.X), MathF.Round(p.Y), MathF.Round(p.Z)));
            }
            // the nearest point of a navmesh at the spot's level: by a load door, at the player's feet (within 100 up or
            // down, so never the water's navmesh under a pier); else within 200 of the form's height
            // outdoors the form's height is the ground's: the surface under the spot nearest it (a record gives no height)
            // (unless a navmesh lies right under the spot at the form's own height: one over a surface the reader does not
            // see, such as a giant tree's roots)
            if (!nearDoor && !interior && Surfaces(c, cell, world, interior, p) is { Count: > 0 } ground
                && NearestOn(c, Neighbours(c.Grid, cell, world, interior, p), p, 200, take: false) is not { dist: <= 1 })
                p = new P3Float(p.X, p.Y, ground.MinBy(h => MathF.Abs(h.Top - p.Z))!.Top);
            // by a load door with no navmesh at the player's level within DoorStand of the spot: on the surface there, so
            // he stands a step from where the player comes out and need not walk to greet
            if (nearDoor && NearestOn(c, Neighbours(c.Grid, cell, world, interior, p), p, 100, take: false) is not { dist: <= DoorStand })
            {
                var deck = Surfaces(c, cell, world, interior, p).Where(h => MathF.Abs(h.Top - p.Z) <= 100).MinBy(h => MathF.Abs(h.Top - p.Z))
                    ?? throw c.No("placement", $"{r.Id}: no navmesh and no surface at the player's level within {DoorStand} of where the player comes out of {r.Door!.Value.door}");
                r.Standing = true;
                var at3 = new P3Float(MathF.Round(p.X), MathF.Round(p.Y), MathF.Ceiling(deck.Top) + 1);
                Console.WriteLine($"questform {c.Q}: {r.Id} stands on {deck.EditorId ?? deck.Kind} at {at3.X:F0},{at3.Y:F0},{at3.Z:F0}, a step from where the player comes out of {r.Door!.Value.door}: no navmesh at that level within {DoorStand}");
                return (interior ? cell : CellAt(c, world, at3), world, interior, at3);
            }
            var on = NearestOn(c, Neighbours(c.Grid, cell, world, interior, p), p, nearDoor ? 100 : 200);
            if (on is { } o && o.dist <= 300)
            {
                // a unit over the navmesh, never under it
                var at2 = new P3Float(MathF.Round(o.at.X), MathF.Round(o.at.Y), MathF.Ceiling(o.at.Z) + 1);
                return (interior ? cell : CellAt(c, world, at2), world, interior, at2);
            }
            // no navmesh where the form puts a person: one who is not fought stands at the form's exact spot and will not
            // walk; a person the player fights, or one placed by a door, needs navmesh
            var why = on == null ? $"no navmesh at its level in or beside cell {cell}" : $"the nearest navmesh at its level is {on.Value.dist:F0} units from its spot";
            if (r.Kind != "person" || r.Hostile || nearDoor || !r.Json.TryGetProperty("at", out _))
                throw c.No("placement", $"{r.Id}: {why}{(r.Hostile ? " (a person the player fights must stand on navmesh)" : "")}");
            // on the floor under the form's spot: the highest surface no more than 100 above its height
            var floor = Surfaces(c, cell, world, interior, p).Where(h => h.Top <= p.Z + 100).MaxBy(h => h.Top)
                ?? throw c.No("placement", $"{r.Id}: {why}, and no floor under its spot {p.X:F0},{p.Y:F0},{p.Z:F0} to stand on");
            r.Standing = true;
            var stand = new P3Float(MathF.Round(p.X), MathF.Round(p.Y), MathF.Round(floor.Top) + 1);
            Console.WriteLine($"questform {c.Q}: {r.Id} stands at its spot {stand.X:F0},{stand.Y:F0},{stand.Z:F0} on {floor.EditorId ?? floor.Kind} in {cell}: {why}, so they will not walk");
            return (cell, world, interior, stand);
        }
        var hits = Surfaces(c, cell, world, interior, p, everyCrossing: true);
        if (hits.Count == 0) throw c.No("placement", $"{r.Id}: no surface under {p.X:F0},{p.Y:F0}");
        // a thing (not a person) is seated from its mesh by Seat, once its base is known
        if (r.Kind != "person") return (cell, world, interior, new P3Float(MathF.Round(p.X), MathF.Round(p.Y), MathF.Round(p.Z)));
        return (cell, world, interior, new P3Float(MathF.Round(p.X), MathF.Round(p.Y), MathF.Round(Settle(hits.Select(h => (h.Top, h.Kind == "mesh")), p.Z))));
    }

    /// A thing on a surface settles onto the first real surface beneath its spot, every crossing of every mesh under it
    /// counted (a bridge's logs, a deck, a floor), never only the land: a spot seated by hand on a structure (a surface
    /// within SettleDrop below it) keeps its height; a spot in the air drops to the highest surface under it; one under
    /// every surface goes to the nearest.
    public const float SettleDrop = 24;
    public static float Settle(IEnumerable<(float top, bool mesh)> surfaces, float z)
    {
        var l = surfaces.ToList();
        if (l.Count == 0) return z;
        if (l.Any(h => h.top <= z + 1 && h.top >= z - SettleDrop)) return z;
        var below = l.Where(h => h.top <= z + 4).Select(h => h.top).ToList();
        return below.Count > 0 ? below.Max() : l.MinBy(h => MathF.Abs(h.top - z)).top;
    }

    /// A thing on a surface is seated by its mesh's real triangles, never its bounds (A-real-meshes-not-boxes): its feet
    /// are the mesh's lowest vertices, turned to its heading. A spot whose every foot is on a surface or sunk into one
    /// by no more than SettleDrop was seated by hand and keeps its origin exactly; otherwise it is sunk until every foot
    /// reaches the surface under it (A-seat-by-sinking: the lowest reach among the surface most feet stand on wins, the rest sink in). A door hung on a
    /// frame (another surface thing of the form at the very same spot) takes the frame's seat, as a cage's door
    /// shares its cage's origin. A base with no mesh to read settles by its origin.
    static P3Float Seat(Ctx c, Built b, Ref r, FormKey cell, FormKey world, bool interior, P3Float at, FormKey baseKey)
    {
        if (r.Kind == "door" && Frame(c, b, r) is { } frame && frame.Base != r.Base)
            return Seat(c, b, frame.r, cell, world, interior, at, frame.Base);
        // an editor marker (an X marker, a zone, an auto load door's marker) or a base with no mesh to read is seated as
        // it always was: its origin settled on the surface under it, then its bounds' floor rested there (scene spots and
        // markers the walked places stand on keep their built heights)
        var feet = Marker(c, baseKey) ? [] : Feet(c, baseKey, Heading(r));
        if (feet.Count == 0)
        {
            var hits = Surfaces(c, cell, world, interior, at, everyCrossing: true);
            return BoundsRest(c, cell, world, interior, new P3Float(at.X, at.Y, MathF.Round(Settle(hits.Select(h => (h.Top, h.Kind == "mesh")), at.Z))), baseKey);
        }
        var reach = new List<float>(); var seated = true;
        foreach (var f in feet)
        {
            var tops = Surfaces(c, cell, world, interior, new P3Float(at.X + f.X, at.Y + f.Y, at.Z + f.Z), everyCrossing: true).Select(h => h.Top).ToList();
            if (tops.Count == 0) continue;
            var fz = at.Z + f.Z;
            if (!tops.Any(t => t >= fz - 1 && t <= fz + SettleDrop)) seated = false;
            reach.Add(Settle(tops.Select(t => (t, true)), fz) - f.Z);
        }
        if (seated || reach.Count == 0) return at;
        // the surface most feet reach: a foot that falls past an edge (off a deck, over a bank) to a surface far below
        // the others' is not what the thing stands on
        var mid = reach.OrderBy(z => z).ElementAt(reach.Count / 2);
        var z0 = reach.Where(z => z >= mid - 2 * SettleDrop).Min();
        Console.WriteLine($"questform {c.Q}: {r.Id} seated by its mesh's {feet.Count} feet at z {z0:F0} (form {at.Z:F0}; reaches {reach.Min():F0} to {reach.Max():F0})");
        return new P3Float(at.X, at.Y, MathF.Round(z0));
    }

    /// A marker's or a meshless base's rest: its bounds' floor on the highest surface under its bounds' corners within 40.
    static P3Float BoundsRest(Ctx c, FormKey cell, FormKey world, bool interior, P3Float at, FormKey baseKey)
    {
        var ob = BaseRec(c, baseKey) is IObjectBoundedGetter bd ? bd.ObjectBounds : null;
        if (ob == null) return at;
        var below = MathF.Min(0, ob.First.Z);
        var z = at.Z;
        foreach (var x in new[] { ob.First.X + 4f, 0f, ob.Second.X - 4f })
            foreach (var y in new[] { ob.First.Y + 4f, 0f, ob.Second.Y - 4f })
                foreach (var h in Surfaces(c, cell, world, interior, new P3Float(at.X + x, at.Y + y, at.Z)))
                    if (MathF.Abs(h.Top - (at.Z + below)) <= 40) z = MathF.Max(z, MathF.Ceiling(h.Top - below));
        return new P3Float(at.X, at.Y, z);
    }

    /// The form's surface thing a door hangs on: another non-door thing placed by a surface anchor at the door's very spot.
    static (Ref r, FormKey Base)? Frame(Ctx c, Built b, Ref door)
    {
        if (!door.Json.TryGetProperty("at", out var da)) return null;
        foreach (var o in b.Refs.Values)
        {
            if (o == door || o.Kind != "thing" || !o.Json.TryGetProperty("at", out var oa)) continue;
            if (!o.Json.TryGetProperty("placement", out var op) || !op.TryGetProperty("anchor", out var an) || S(an, "rule") != "surface") continue;
            if (!op.TryGetProperty("base", out var ob) || S(ob, "kind") != "existing_base") continue;
            bool same(string k) => Math.Abs(oa.GetProperty(k).GetDouble() - da.GetProperty(k).GetDouble()) < 0.5;
            if (S(oa, "cell") == S(da, "cell") && same("x") && same("y") && same("z"))
                return (o, Exists<IPlaceableObjectGetter>(c, S(ob, "id"), "base"));
        }
        return null;
    }

    static IPlaceableObjectGetter? BaseRec(Ctx c, FormKey baseKey) =>
        c.Mod.EnumerateMajorRecords<IPlaceableObjectGetter>().Concat(Enumerable.Reverse(c.Mods).SelectMany(m => m.EnumerateMajorRecords<IPlaceableObjectGetter>()))
            .FirstOrDefault(x => x.FormKey == baseKey);
    static bool Marker(Ctx c, FormKey baseKey) =>
        ((BaseRec(c, baseKey) as IModeledGetter)?.Model?.File.DataRelativePath.Path ?? "").Contains("Marker", StringComparison.OrdinalIgnoreCase);

    /// A base's feet: its mesh's lowest vertices (within 2 units of the lowest), turned by its heading (radians,
    /// clockwise from +y), at most 16 spread over its footprint; none when the base has no mesh the load order holds.
    static readonly Dictionary<FormKey, List<P3Float>> feetOf = [];
    static List<P3Float> Feet(Ctx c, FormKey baseKey, float heading)
    {
        if (!feetOf.TryGetValue(baseKey, out var low))
        {
            var rec = BaseRec(c, baseKey);
            var model = (rec as IModeledGetter)?.Model?.File.DataRelativePath.Path;
            var tris = (model == null ? null : Surface.Mesh(new Surface.Assets(Surface.Paths), model)) ?? [];
            var vs = tris.SelectMany(t => new[] { t.a, t.b, t.c }).ToList();
            low = [];
            if (vs.Count > 0)
            {
                var min = vs.Min(v => v.Z);
                var bottom = vs.Where(v => v.Z <= min + 2).DistinctBy(v => (MathF.Round(v.X / 8), MathF.Round(v.Y / 8))).ToList();
                low = bottom.Count <= 16 ? bottom : [.. bottom.OrderBy(v => MathF.Atan2(v.Y, v.X)).Where((_, i) => i % (bottom.Count / 16 + 1) == 0)];
            }
            feetOf[baseKey] = low;
        }
        float cs = MathF.Cos(heading), sn = MathF.Sin(heading);
        // a heading turns clockwise seen from above (0 faces +y)
        return [.. low.Select(v => new P3Float(v.X * cs + v.Y * sn, -v.X * sn + v.Y * cs, v.Z))];
    }

    /// The water's height in a cell: its own, else its world's default; an interior's only when it has water.
    static float? WaterAt(Ctx c, FormKey cell, FormKey world, bool interior)
    {
        var w = c.Placed.Copies(new[] { cell }).LastOrDefault();
        if (interior) return w != null && w.Flags.HasFlag(Cell.Flag.HasWater) ? w.WaterHeight : null;
        return w?.WaterHeight is float h && h < 1e6f ? h : Survey.WorldWinner(c.Mods, world).rec.LandDefaults?.DefaultWaterHeight;
    }

    /// Every modelled surface (and the land, outdoors) under a spot.
    static List<Surface.Hit> Surfaces(Ctx c, FormKey cell, FormKey world, bool interior, P3Float p, bool everyCrossing = false)
    {
        var assets = new Surface.Assets(Surface.Paths);
        if (!interior) return Surface.Under(c.Mods, assets, world, p.X, p.Y, everyCrossing: everyCrossing);
        Surface.Bases(c.Mods);
        var refs = c.Mods.SelectMany(m => m.Cells.Records.SelectMany(x => x.SubBlocks).SelectMany(x => x.Cells)).Where(x => x.FormKey == cell)
            .SelectMany(x => x.Persistent.Concat(x.Temporary)).OfType<IPlacedObjectGetter>().GroupBy(o => o.FormKey).Select(g => g.Last()).Where(o => o.Placement != null);
        try { return Surface.UnderRefs(refs, assets, p.X, p.Y, everyCrossing: true, strict: true); }
        catch (Surface.UnreadModel e) { throw c.No("seat", $"a spot in {cell}: {e.Message}"); }
    }

    /// The cells whose navmeshes may hold a spot: an interior's own; an exterior cell and the eight round it (a navmesh
    /// of an exterior cell is kept in the cell its triangles start in).
    public static List<FormKey> Neighbours(Dictionary<(FormKey world, int x, int y), FormKey> grid, FormKey cell, FormKey world, bool interior, P3Float p)
    {
        if (interior) return [cell];
        int gx = (int)MathF.Floor(p.X / 4096), gy = (int)MathF.Floor(p.Y / 4096);
        var l = new List<FormKey>();
        for (var dx = -1; dx <= 1; dx++) for (var dy = -1; dy <= 1; dy++) if (grid.TryGetValue((world, gx + dx, gy + dy), out var k)) l.Add(k);
        return l;
    }
    /// A navmesh's data read once into plain arrays: the binary overlay parses its vertices and triangles again at every
    /// read, which made gigabytes of garbage and most of a seed's time when walks and nearest-point searches read them.
    public sealed record NavLite(P3Float[] V, (int a, int b, int c, short e0, short e1, short e2, int flags)[] T, (FormKey mesh, int tri)[] L);
    static readonly Dictionary<FormKey, NavLite?> navLite = [];
    public static NavLite? Lite(FormKey k, INavigationMeshGetter? n)
    {
        if (navLite.TryGetValue(k, out var l)) return l;
        if (n?.Data is not { } d) return navLite[k] = null;
        var v = d.Vertices.ToArray();
        var t = d.Triangles.Select(x => (x.Vertices.X, x.Vertices.Y, x.Vertices.Z, x.EdgeLink_0_1, x.EdgeLink_1_2, x.EdgeLink_2_0, (int)x.Flags)).ToArray();
        var ls = d.EdgeLinks.Select(e => (e.Mesh.FormKey, (int)e.TriangleIndex)).ToArray();
        return navLite[k] = new NavLite(v, t.Select(x => ((int)x.Item1, (int)x.Item2, (int)x.Item3, x.Item4, x.Item5, x.Item6, x.Item7)).ToArray(), ls);
    }

    /// The winning navmesh of those cells with the triangle centre nearest the spot (in x and y), or null.
    public static FormKey? NearestMesh(List<ISkyrimModGetter> mods, List<FormKey> cells, P3Float p)
    {
        var t0 = System.Diagnostics.Stopwatch.GetTimestamp();
        try { return NearestMeshImpl(mods, cells, p); }
        finally { Survey.Spend("nearest mesh", t0); }
    }
    static FormKey? NearestMeshImpl(List<ISkyrimModGetter> mods, List<FormKey> cells, P3Float p)
    {
        var meshes = Survey.Placed(mods).Copies(cells).SelectMany(x => x.NavigationMeshes.Select(n => n.FormKey)).ToHashSet();
        FormKey? best = null; var bd = float.MaxValue;
        foreach (var (k, n) in Survey.Navs(mods).Winners(meshes))
        {
            if (Lite(k, n) is not { } d) continue;
            foreach (var t in d.T)
            {
                var a = d.V[t.a]; var b = d.V[t.b]; var e = d.V[t.c];
                float x = (a.X + b.X + e.X) / 3 - p.X, y = (a.Y + b.Y + e.Y) / 3 - p.Y, dd = x * x + y * y;
                if (dd < bd) { bd = dd; best = k; }
            }
        }
        return best;
    }

    /// The nearest point of the winning navmeshes of those cells to the spot in x and y, among triangles whose height
    /// there is within `dz` of the spot's (a used point, where another placed person stands, is passed over): the
    /// navmesh, the point and its distance; null when none.
    static (FormKey mesh, P3Float at, float dist)? NearestOn(Ctx c, List<FormKey> cells, P3Float p, float dz, bool take = true)
    {
        var t0 = System.Diagnostics.Stopwatch.GetTimestamp();
        try { return NearestOnImpl(c, cells, p, dz, take); }
        finally { Survey.Spend("nearest point", t0); }
    }
    static (FormKey mesh, P3Float at, float dist)? NearestOnImpl(Ctx c, List<FormKey> cells, P3Float p, float dz, bool take)
    {
        var meshes = c.Placed.Copies(cells).SelectMany(x => x.NavigationMeshes.Select(n => n.FormKey)).ToHashSet();
        var navs = Navs(c);
        (FormKey, P3Float, float)? best = null;
        foreach (var k in meshes)
        {
            if (!navs.TryGetValue(k, out var n) || Lite(k, n) is not { } d) continue;
            var v = d.V;
            foreach (var t in d.T)
            {
                P3Float a = v[t.a], b = v[t.b], e = v[t.c];
                var (dist, z) = PlaceCheck.Nearest2D(a, b, e, p.X, p.Y);
                if (MathF.Abs(z - p.Z) > dz || (best is { } bb && dist >= bb.Item3)) continue;
                // the point itself: the spot when inside, else the nearest point of the edge (a step in from it)
                var q = Inward(a, b, e, p, dist);
                if (take && c.Stood.Any(s0 => (s0.X - q.X) * (s0.X - q.X) + (s0.Y - q.Y) * (s0.Y - q.Y) < 60 * 60)) continue;
                best = (k, new P3Float(q.X, q.Y, z), dist);
            }
        }
        if (take && best is { } r) c.Stood.Add(r.Item2);
        return best;
    }
    // The point of a triangle nearest x,y: the spot itself when it is inside, else a point 20 units in from the nearest
    // edge point towards the triangle's centre.
    static P3Float Inward(P3Float a, P3Float b, P3Float e, P3Float p, float dist)
    {
        if (dist <= 0) return p;
        var best = (d: float.MaxValue, x: 0f, y: 0f);
        foreach (var (u, w) in new[] { (a, b), (b, e), (e, a) })
        {
            float ex = w.X - u.X, ey = w.Y - u.Y, len = ex * ex + ey * ey;
            var t = len < 1e-6f ? 0 : Math.Clamp(((p.X - u.X) * ex + (p.Y - u.Y) * ey) / len, 0, 1);
            float px = u.X + t * ex, py = u.Y + t * ey, dd = (p.X - px) * (p.X - px) + (p.Y - py) * (p.Y - py);
            if (dd < best.d) best = (dd, px, py);
        }
        float cx = (a.X + b.X + e.X) / 3, cy = (a.Y + b.Y + e.Y) / 3, l = MathF.Max(1, MathF.Sqrt((cx - best.x) * (cx - best.x) + (cy - best.y) * (cy - best.y)));
        var step = MathF.Min(20, l);
        return new P3Float(best.x + step * (cx - best.x) / l, best.y + step * (cy - best.y) / l, p.Z);
    }
    /// The triangle of a navmesh (the winning copy) whose centre is nearest the spot in x and y, and that distance.
    static (int tri, float dist) NearestTriangle(Ctx c, FormKey mesh, P3Float p)
    {
        var d = Lite(mesh, Navs(c)[mesh])!; var v = d.V;
        var best = (tri: -1, dist: float.PositiveInfinity);
        for (var i = 0; i < d.T.Length; i++)
        {
            var t = d.T[i];
            float x = (v[t.a].X + v[t.b].X + v[t.c].X) / 3 - p.X, y = (v[t.a].Y + v[t.b].Y + v[t.c].Y) / 3 - p.Y, dd = MathF.Sqrt(x * x + y * y);
            if (dd < best.dist) best = (i, dd);
        }
        return best;
    }
    static NavWinners Navs(Ctx c)
    {
        if (c.NavWin == null) { Survey.Lap("navs: before"); c.NavWin = new NavWinners(c); Survey.Lap("navs: after"); }
        return c.NavWin;
    }
    /// The winning navmesh of each form key (the last plugin's copy with data), read on first touch from the cell that
    /// holds it, so a walk into any cell still finds its mesh: the table keeps each mesh's cell, never every mesh's
    /// record (every navmesh of the load order held whole was a quarter of a seed's live heap, 2026-12-18).
    sealed class NavWinners
    {
        readonly Ctx c;
        readonly Dictionary<FormKey, (FormKey a, FormKey b)> cellOf = [];   // a world mesh's cell by its coordinates read either way round (PlaceCheck reads them so)
        readonly Dictionary<FormKey, INavigationMeshGetter> loose = [];   // a mesh whose cell the grid does not hold
        readonly Dictionary<FormKey, INavigationMeshGetter?> got = [];
        public NavWinners(Ctx c)
        {
            this.c = c;
            foreach (var m in c.Mods)
                foreach (var n in m.EnumerateMajorRecords<INavigationMeshGetter>())
                {
                    if (n.Data is not { } d) continue;
                    var cell = d.Parent switch
                    {
                        IWorldspaceNavmeshParentGetter w => (c.Grid.GetValueOrDefault((w.Parent.FormKey, w.Coordinates.X, w.Coordinates.Y)),
                                                             c.Grid.GetValueOrDefault((w.Parent.FormKey, w.Coordinates.Y, w.Coordinates.X))),
                        ICellNavmeshParentGetter cp => (cp.Parent.FormKey, FormKey.Null),
                        _ => (FormKey.Null, FormKey.Null),
                    };
                    if (cell.Item1.IsNull && cell.Item2.IsNull) { loose[n.FormKey] = n; cellOf.Remove(n.FormKey); }
                    else { cellOf[n.FormKey] = cell; loose.Remove(n.FormKey); }
                }
        }
        public bool TryGetValue(FormKey k, out INavigationMeshGetter n)
        {
            if (loose.TryGetValue(k, out n!)) return true;
            if (!got.TryGetValue(k, out var hit))
            {
                hit = null;
                if (cellOf.TryGetValue(k, out var cell))
                    foreach (var cp in c.Placed.Copies(new[] { cell.a, cell.b }.Where(x => !x.IsNull)))
                        foreach (var nv in cp.NavigationMeshes)
                            if (nv.FormKey == k && nv.Data != null) hit = nv;
                got[k] = hit;
            }
            n = hit!;
            return hit != null;
        }
        public INavigationMeshGetter this[FormKey k] => TryGetValue(k, out var n) ? n : throw new KeyNotFoundException(k.ToString());
    }
    /// Whether a walk over the winning navmeshes joins two spots: from the triangle nearest one to the triangle nearest the
    /// other, across the triangles' shared edges and the edge links between navmeshes.
    // a person's width: a walk through a gap narrower than this is no walk for a person (place-streets: a gap between two
    // pieces narrower than a person, about 60 units, is a trap); Skyrim's pathing takes no edge narrower than its actor
    public const float PersonWidth = 60;
    static readonly Dictionary<FormKey, HashSet<int>> rims = [];
    /// The vertices on a navmesh's open rim: the ends of its edges with no triangle and no link beyond.
    static HashSet<int> Rim(FormKey k, NavLite d)
    {
        if (rims.TryGetValue(k, out var r)) return r;
        r = [];
        foreach (var t in d.T)
        {
            var e = new[] { (int)t.e0, (int)t.e1, (int)t.e2 }; var vs = new[] { t.a, t.b, t.c };
            for (var k2 = 0; k2 < 3; k2++) if (e[k2] < 0) { r.Add(vs[k2]); r.Add(vs[(k2 + 1) % 3]); }
        }
        return rims[k] = r;
    }
    /// A walk over navmesh from a to b; with `width`, only across edges at least that wide (a person's way, not a mouse's).
    static bool Walk(Ctx c, (FormKey world, FormKey cell, bool interior) space, P3Float a, P3Float b, float width = 0)
    {
        var t0 = System.Diagnostics.Stopwatch.GetTimestamp();
        try { return WalkImpl(c, space, a, b, width); }
        finally { Survey.Spend("walk", t0); }
    }
    static bool WalkImpl(Ctx c, (FormKey world, FormKey cell, bool interior) space, P3Float a, P3Float b, float width)
    {
        (FormKey, int)? Near(P3Float p) =>
            NearestMesh(c.Mods, Neighbours(c.Grid, space.cell, space.world, space.interior, p), p) is { } m ? (m, NearestTriangle(c, m, p).tri) : null;
        if (Near(a) is not { } from || Near(b) is not { } to) return false;
        var navs = Navs(c);
        var seen = new HashSet<(FormKey, int)> { from }; var queue = new Queue<(FormKey, int)>([from]);
        while (queue.Count > 0)
        {
            var (m, i) = queue.Dequeue();
            if ((m, i) == to) return true;
            if (!navs.TryGetValue(m, out var nv) || Lite(m, nv) is not { } d || i < 0 || i >= d.T.Length) continue;
            var t = d.T[i];
            var e = new[] { (int)t.e0, (int)t.e1, (int)t.e2 };   // flag bits 0-2: that edge is a link to another navmesh
            var vs = new[] { t.a, t.b, t.c };
            for (var k = 0; k < 3; k++)
            {
                if (e[k] < 0) continue;
                // a pinch: an edge shorter than the width whose both ends lie on the mesh's open rim (a doorway, a gap
                // between two cut-outs), where a short edge inside open ground has room round it
                if (width > 0 && Rim(m, d) is { } rim && rim.Contains(vs[k]) && rim.Contains(vs[(k + 1) % 3]))
                {
                    P3Float p = d.V[vs[k]], q = d.V[vs[(k + 1) % 3]];
                    if (MathF.Sqrt((p.X - q.X) * (p.X - q.X) + (p.Y - q.Y) * (p.Y - q.Y)) < width) continue;
                }
                (FormKey, int) n = (t.flags & (1 << k)) != 0
                    ? (e[k] < d.L.Length ? d.L[e[k]] : default)
                    : (m, e[k]);
                if (n != default && seen.Add(n)) queue.Enqueue(n);
            }
        }
        return false;
    }

    // A person the player fights keeps its template's AI data, as Skyrim's placed hostiles do, with the aggro radius on
    // (Skyrim's way to keep a hostile from engaging or chasing beyond a ring round it: 161 of Skyrim.esm's actors): its
    // template's radii, or where it has none Skyrim's commonest ring for actors of its race (measured from the load
    // order's actors with the ring on). Its aggression is the template's when that is Aggressive or more (it fights by
    // its factions, as Skyrim's crab does, never a camp for being people); a template not aggressive at all is raised
    // to Very Aggressive inside its ring; brave at least, so it fights on.
    // A held person freed: from her stage on she walks out of her cage and away to a ref of the form, as Bethesda's freed
    // captives do (dunFellglow_PrisonersFlee 0CA34D: a travel package to a marker, on GetStage at least the release's;
    // captivestudy freed). It stands first among her base's packages, so it wins over her stay from that stage on, and
    // the freeing stage re-evaluates her package (Fellglow's release fragment calls EvaluatePackage on each prisoner).
    static void Freed(Ctx c, Built b)
    {
        foreach (var r in b.Refs.Values)
        {
            if (!r.Json.TryGetProperty("freed", out var fr)) continue;
            var held = r.Json.TryGetProperty("held", out var hj) && hj.ValueKind == JsonValueKind.True;
            if (!held) throw c.No("freed", $"{r.Id}: freed is the second half of a held person, and {r.Id} is not held");
            var to = PlacedRef(c, b, S(fr, "to"), $"{r.Id}'s freed");
            // her walk out: from her spot to the marker over the walking mesh, or the travel package finds no way and
            // she stands in her open cage
            if (c.Wheres.TryGetValue(r.Placed, out var from) && c.Wheres.TryGetValue(to, out var end))
            {
                if (!Walk(c, (from.World, from.Cell, from.Interior), from.Pos, end.Pos))
                    throw c.No("freed", $"{r.Id}: no walk over navmesh from her spot ({from.Pos.X:F0},{from.Pos.Y:F0},{from.Pos.Z:F0}) to {S(fr, "to")} ({end.Pos.X:F0},{end.Pos.Y:F0},{end.Pos.Z:F0})");
                // a cage's doorway in the walking mesh narrower than a person holds her in as its bars do
                if (!Walk(c, (from.World, from.Cell, from.Interior), from.Pos, end.Pos, PersonWidth))
                    throw c.No("freed", $"{r.Id}: the walk from her spot to {S(fr, "to")} passes a gap in the walking mesh narrower than a person ({PersonWidth:F0}): widen the cage's doorway in the place's walking mesh (a walk zone through it, place-streets)");
                Console.WriteLine($"questform {c.Q}: {r.Id} walks when freed from {from.Pos.X:F0},{from.Pos.Y:F0} to {S(fr, "to")} at {end.Pos.X:F0},{end.Pos.Y:F0}, a walk over navmesh joins them");
            }
            var src = c.Mods[0].Packages.FirstOrDefault(p => p.FormKey == FreedCopy) ?? throw c.No("freed", "vanilla dunFellglow_PrisonersFlee is not in the load order");
            var p = src.Duplicate(c.Key($"pack:{b.Qid}:freed:{r.Id}"));
            p.EditorID = $"{b.Edid}_Freed_{Slug(r.Id)}";
            p.OwnerQuest.SetTo(b.Q.FormKey);
            p.Conditions.Clear();
            p.Conditions.Add(Cond(StageData(b.Q.FormKey), CompareOperator.GreaterThanOrEqualTo, I(fr, "stage")));
            var target = new LocationTarget(); target.Link.SetTo(to);
            ((PackageDataLocation)p.Data[0]).Location = new LocationTargetRadius { Target = target, Radius = 128 };
            c.Mod.Packages.Add(p);
            var n = c.Mod.Npcs.FirstOrDefault(x => x.FormKey == c.Key($"npc:{r.Id}")) ?? throw c.No("freed", $"{r.Id}: freed is for a new person of ours");
            n.Packages.Insert(0, p.ToLink());
            // the stage that frees her makes her choose her package again at once, as Fellglow's release stage does for
            // each prisoner (QF_dunFellglowKeepQST Fragment_12): left to the engine's own next look she stands on
            Add(b.Own, I(fr, "stage"), new Row(Op.EvaluatePackage, r.Placed, 0));
        }
    }

    // A person the player comes back to waits at her post while the quest's stages from..to are open, whatever her
    // routine says, as Skyrim's quest-givers do: an alias package on the quest's stage window, a sandbox within a small
    // ring of a ref (MG02TolfdirSandboxSaarthal 04B2C5, TG01BrynjolfRemainsAtFlagon 0A2797), after the alias's force-greet
    // so a greeting still walks her up; the window's first stage, and the stage after it, make her choose again at once
    // (MG02's and TG01's stage fragments call EvaluatePackage). Her routine is her base's own and comes back after.
    static void Waits(Ctx c, Built b)
    {
        foreach (var r in b.Refs.Values)
        {
            if (!r.Json.TryGetProperty("waits", out var w)) continue;
            if (!r.Npc) throw c.No("waits", $"{r.Id}: waits is for a person");
            var atId = S(w, "at");
            var at = atId.Contains(':') ? FormKey.Factory(atId) : PlacedRef(c, b, atId, $"{r.Id}'s post");
            int from = I(w, "from"), to = I(w, "to");
            var src = c.Mods[0].Packages.FirstOrDefault(x => x.FormKey == WaitsCopy) ?? throw c.No("waits", "vanilla MG02TolfdirSandboxSaarthal is not in the load order");
            var p = src.Duplicate(c.Key($"pack:{b.Qid}:waits:{r.Id}"));
            p.EditorID = $"{b.Edid}_Waits_{Slug(r.Id)}";
            p.OwnerQuest.SetTo(b.Q.FormKey);
            p.Conditions.Clear();
            p.Conditions.Add(Cond(StageData(b.Q.FormKey), CompareOperator.GreaterThanOrEqualTo, from));
            p.Conditions.Add(Cond(StageData(b.Q.FormKey), CompareOperator.LessThanOrEqualTo, to));
            var target = new LocationTarget(); target.Link.SetTo(at);
            p.Data.Values.OfType<PackageDataLocation>().First().Location = new LocationTargetRadius { Target = target, Radius = WaitsRing };
            c.Mod.Packages.Add(p);
            r.A.PackageData.Add(p.ToLink());
            Add(b.Own, from, new Row(Op.EvaluatePackage, r.Placed, 0));
            var after = A(b.F, "stages").Select(st => I(st, "number")).Where(n => n > to).DefaultIfEmpty(-1).Min();
            if (after >= 0) Add(b.Own, after, new Row(Op.EvaluatePackage, r.Placed, 0));
            Console.WriteLine($"questform {c.Q}: {r.Id} waits at {atId} within {WaitsRing} from stage {from} to {to}");
        }
    }

    // the one held stay package of the plugin: DefaultStayAtEditorLocation duplicated with Ignore Combat and the caged
    // prisoner's interrupts (captivestudy flags)
    static FormKey HeldStay(Ctx c, IPackageGetter stay)
    {
        var key = c.Key("pack:held-stay");
        if (c.Mod.Packages.ContainsKey(key)) return key;
        var p = stay.Duplicate(key);
        p.EditorID = HeldStayId;
        p.Flags |= Package.Flag.IgnoreCombat;
        var caged = c.Mods[0].Packages.FirstOrDefault(x => x.FormKey == CagedStand) ?? throw c.No("person", "vanilla dunFellglow_CagedPrisonerStandStill is not in the load order");
        p.InterruptOverride = caged.InterruptOverride;
        p.InterruptFlags = caged.InterruptFlags;
        c.Mod.Packages.Add(p);
        return key;
    }
    static AIData HeldAI(Ctx c, INpcGetter t)
    {
        var seen = new HashSet<FormKey>();
        while (!t.Template.IsNull && t.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.AIData) && seen.Add(t.FormKey)
               && c.Npcs.TryGetValue(t.Template.FormKey, out var up))
            t = up.rec;
        var a = t.AIData;
        return new AIData
        {
            Aggression = Aggression.Unaggressive, Confidence = a.Confidence, EnergyLevel = a.EnergyLevel, Responsibility = a.Responsibility,
            Mood = a.Mood, Assistance = Assistance.HelpsNobody, AggroRadiusBehavior = false, Warn = a.Warn, WarnOrAttack = a.WarnOrAttack, Attack = a.Attack,
        };
    }
    /// A person of ours who is neither hostile nor held sees a crime as Bethesda's townsfolk do: the template's AI data
    /// with Morality "No crime" and Unaggressive, attacking nobody unless provoked (Neetrenaza 01412F, who said "Hey! Hands off!" to a seen theft at proving-ground
    /// station 31). The world-encounter templates' Morality "Any crime" (WEThief 103510, WEAssassin 1051FB,
    /// WEAdventurer 10553F) is a criminal's, who answers nobody's theft: MN05's walks 7 and 2026-12-18 (F138, #128).
    static AIData WitnessAI(Ctx c, INpcGetter t)
    {
        var seen = new HashSet<FormKey>();
        while (!t.Template.IsNull && t.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.AIData) && seen.Add(t.FormKey)
               && c.Npcs.TryGetValue(t.Template.FormKey, out var up))
            t = up.rec;
        var a = t.AIData;
        return new AIData
        {
            Aggression = Aggression.Unaggressive, Confidence = a.Confidence, EnergyLevel = a.EnergyLevel, Responsibility = Responsibility.NoCrime,
            Mood = a.Mood, Assistance = a.Assistance, AggroRadiusBehavior = false, Warn = a.Warn, WarnOrAttack = a.WarnOrAttack, Attack = a.Attack,
        };
    }
    static AIData HostileAI(Ctx c, INpcGetter t)
    {
        var seen = new HashSet<FormKey>();
        while (!t.Template.IsNull && t.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.AIData) && seen.Add(t.FormKey)
               && c.Npcs.TryGetValue(t.Template.FormKey, out var up))
            t = up.rec;
        var a = t.AIData;
        var ai = new AIData
        {
            Aggression = a.Aggression >= Aggression.Aggressive ? a.Aggression : Aggression.VeryAggressive,
            Confidence = a.Confidence >= Confidence.Brave ? a.Confidence : Confidence.Brave,
            EnergyLevel = a.EnergyLevel, Responsibility = Responsibility.NoCrime, Mood = a.Mood, Assistance = a.Assistance,
            AggroRadiusBehavior = true, Warn = a.Warn, WarnOrAttack = a.WarnOrAttack, Attack = a.Attack,
        };
        if (ai.Warn == 0 && ai.WarnOrAttack == 0 && ai.Attack == 0)
            (ai.Warn, ai.WarnOrAttack, ai.Attack) = CommonRing(c, t.Race.FormKey);
        return ai;
    }

    /// Where a person's spells and perks come from: up the template chain while Use Spell List is set.
    public static INpcGetter? SpellSource(Func<FormKey, INpcGetter?> npc, FormKey key)
    {
        var seen = new HashSet<FormKey>();
        var t = npc(key);
        while (t != null && !t.Template.IsNull && t.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.SpellList) && seen.Add(t.FormKey)
               && npc(t.Template.FormKey) is { } up)
            t = up;
        return t;
    }

    static readonly Dictionary<FormKey, (uint, uint, uint)> Rings = [];
    static (uint, uint, uint) CommonRing(Ctx c, FormKey race)
    {
        if (Rings.TryGetValue(race, out var hit)) return hit;
        var ringed = c.Npcs.Values.Select(v => v.rec).Where(x => x.AIData.AggroRadiusBehavior && x.AIData.Attack > 0).ToList();
        var pool = ringed.Where(x => x.Race.FormKey == race).ToList();
        var top = (pool.Count > 0 ? pool : ringed).GroupBy(x => (x.AIData.Warn, x.AIData.WarnOrAttack, x.AIData.Attack))
            .OrderByDescending(g => g.Count()).Select(g => g.Key).FirstOrDefault();
        return Rings[race] = top;
    }

    // A new person's base of ours: everything from the template but the stats (a fixed level, decision 0035) and, for a
    // person the player fights, the AI data (HostileAI).
    static FormKey Person(Ctx c, Built b, Ref r, string tpl)
    {
        var tk = Exists<INpcGetter>(c, tpl, "template");
        var t = c.Npcs.TryGetValue(tk, out var tw) ? tw.rec : c.Mod.Npcs.First(x => x.FormKey == tk);
        var k = c.Key($"npc:{r.Id}");
        var n = new Npc(k, SkyrimRelease.SkyrimSE) { EditorID = $"ARG_R_{Slug(r.Id)}_Base" };
        n.Template.SetTo(tk);
        n.Race.SetTo(t.Race.FormKey);
        n.Class.SetTo(t.Class.FormKey);
        const NpcConfiguration.TemplateFlag all = NpcConfiguration.TemplateFlag.Traits | NpcConfiguration.TemplateFlag.Factions | NpcConfiguration.TemplateFlag.SpellList
            | NpcConfiguration.TemplateFlag.AIData | NpcConfiguration.TemplateFlag.AIPackages | NpcConfiguration.TemplateFlag.ModelAnimation | NpcConfiguration.TemplateFlag.BaseData
            | NpcConfiguration.TemplateFlag.Inventory | NpcConfiguration.TemplateFlag.Script | NpcConfiguration.TemplateFlag.DefPackList | NpcConfiguration.TemplateFlag.AttackData
            | NpcConfiguration.TemplateFlag.Keywords;
        // never the template's AI packages: a vanilla template's home packages (Neetrenaza's Windhelm Assemblage) carry
        // the new person there, at once while unloaded. Ours stays and sandboxes where it is placed, as Bethesda's
        // placed NPCs do (DefaultSandboxEditorLocation512); an alias's packages (speaks first, follow) still come first
        n.Configuration.TemplateFlags = (r.Hostile ? all & ~NpcConfiguration.TemplateFlag.AIData : all)
            & ~NpcConfiguration.TemplateFlag.AIPackages & ~NpcConfiguration.TemplateFlag.DefPackList;
        var held = r.Json.TryGetProperty("held", out var hj) && hj.ValueKind == JsonValueKind.True;
        var stayId = held ? HeldPackage : StayPackage;
        var stay = c.Mods[0].Packages.FirstOrDefault(p => p.EditorID == stayId)
            ?? throw c.No("person", $"vanilla {stayId} is not in the load order");
        // a held person stands on our copy of it with Ignore Combat, as Bethesda's caged prisoner does
        // (dunFellglow_CagedPrisonerStandStill 09362C): no fight nearby takes her out to watch it
        var stayKey = held ? HeldStay(c, stay) : stay.FormKey;
        n.Packages.Add(new FormLink<IPackageGetter>(stayKey));
        // the name the player sees is the form's: base data (the name among it) is then ours, not the template's
        if (So(r.Json, "name") is { } name) { n.Name = name; n.Configuration.TemplateFlags &= ~NpcConfiguration.TemplateFlag.BaseData; }
        // a fixed level: the form's, else the template's own
        short? lv = r.Json.TryGetProperty("level", out var fl) ? (short)fl.GetInt32() : null;
        if (lv != null) Label(c, $"level={r.Id}");
        n.Configuration.Level = new NpcLevel { Level = lv ?? (t.Configuration.Level is INpcLevelGetter l ? l.Level : Math.Max((short)1, t.Configuration.CalcMinLevel)) };
        n.Configuration.Flags = PersonFlags(t.Configuration.Flags, r.Hostile);
        // the person's own kit, as Skyrim dresses any NPC: an outfit the load order holds, worn in place of the
        // template's, and the weapons it carries then (the template's inventory, outfit with it, is no longer taken).
        // `outfit: none` is no outfit at all: bare bones, whose template carries Ancient Nord arms and draugr loot
        var arms = A(r.Json, "weapons").Select(w => Arm(c, w.GetString()!)).ToList();
        if (So(r.Json, "outfit") is { } outfit)
        {
            if (outfit != "none") n.DefaultOutfit.SetTo(Exists<IOutfitGetter>(c, outfit, "outfit"));
            n.Configuration.TemplateFlags &= ~NpcConfiguration.TemplateFlag.Inventory;
            n.Items = [.. arms];
        }
        else if (arms.Count > 0)
        {
            // weapons alone: the template's own kit kept (its outfit and inventory, copied from where its chain takes
            // them) and the named weapons carried beside it
            var (o, items) = TemplateKit(x => c.Npcs.TryGetValue(x, out var w) ? w.rec : null, t)
                ?? throw c.No("person", $"{r.Id}: its template's inventory comes from a levelled list, so weapons cannot be added to it");
            if (o is { } of) n.DefaultOutfit.SetTo(of);
            n.Configuration.TemplateFlags &= ~NpcConfiguration.TemplateFlag.Inventory;
            n.Items = [.. items.Select(e => new ContainerEntry { Item = new ContainerItem { Item = new FormLink<IItemGetter>(e.item), Count = e.count } }), .. arms];
        }
        // `fights_as`: her class, combat style, spells and perks are another person's of the load order (a battlemage's),
        // where the template that gives her looks has none; the level stays the form's
        if (So(r.Json, "fights_as") is { } fights)
        {
            var fk = Exists<INpcGetter>(c, fights, "fighter");
            var f = SpellSource(x => c.Npcs.TryGetValue(x, out var w) ? w.rec : null, fk) ?? throw c.No("person", $"{r.Id}: {fights} is no person");
            n.Class.SetTo(f.Class.FormKey);
            n.CombatStyle.SetTo(f.CombatStyle.FormKey);
            n.ActorEffect = [.. (f.ActorEffect ?? []).Select(x => new FormLink<ISpellRecordGetter>(x.FormKey))];
            n.Perks = [.. (f.Perks ?? []).Select(x => x.DeepCopy())];
            n.Configuration.TemplateFlags &= ~NpcConfiguration.TemplateFlag.SpellList;
            Label(c, $"name=fights|{k}|{fights}");
        }
        if (r.Hostile)
            n.AIData = HostileAI(c, t);
        else if (held)
        {
            // a held person never joins a fight: Bethesda's captives are Unaggressive and help nobody (captivestudy:
            // dunFellglow_LvlVampirePrisoner, dunPrisonerFaction's members), so her captors' fight with the player, whose
            // faction she may share, leaves her out of combat and free to talk at her open cage
            n.AIData = HeldAI(c, t);
            n.Configuration.TemplateFlags &= ~NpcConfiguration.TemplateFlag.AIData;
        }
        else
        {
            n.AIData = WitnessAI(c, t);
            n.Configuration.TemplateFlags &= ~NpcConfiguration.TemplateFlag.AIData;
        }
        // a person of ours keeps the law of where it stands, never a Skyrim hold's: the template's factions are written
        // on the base without any faction that tracks crime outside our plugins (a Windhelm template's
        // CrimeFactionEastmarch would charge a murder in Black Marsh to Eastmarch), and its crime faction is the
        // place's own (`crime_faction`, the compiler's, from the place's draft) or none, as Skyrim's bandits have none
        n.Configuration.TemplateFlags &= ~NpcConfiguration.TemplateFlag.Factions;
        foreach (var f in TemplateFactions(c, t).Where(f => !ForeignCrime(c, f.faction)))
            n.Factions.Add(new RankPlacement { Faction = new FormLink<IFactionGetter>(f.faction), Rank = f.rank });
        if (So(r.Json, "crime_faction") is { } crime && !r.Hostile)
        {
            // a band's own faction of ours (`band`) is its crime faction, made as Skyrim's caravans' (BandLaw)
            var ck = crime.Contains(':') ? Exists<IFactionGetter>(c, crime, "crime faction") : BandLaw(c, crime);
            n.CrimeFaction.SetTo(ck);
            if (!n.Factions.Any(x => x.Faction.FormKey == ck)) n.Factions.Add(new RankPlacement { Faction = new FormLink<IFactionGetter>(ck), Rank = 0 });
        }
        var allies = A(r.Json, "allies").Select(x => x.GetString()!).ToList();
        if (allies.Count > 0)
        {
            // a person of ours stands with a group (a fighter of a hostile-held place with its people, as a bandit camp's
            // fighters share one faction with everyone in it): the group's faction beside the template's: a load-order
            // faction by its key (a place's), or a faction of the form by its id
            foreach (var a in allies)
            {
                var fk = a.Contains(':') ? Exists<IFactionGetter>(c, a, "ally faction") : Faction(c, a);
                if (!n.Factions.Any(x => x.Faction.FormKey == fk)) n.Factions.Add(new RankPlacement { Faction = new FormLink<IFactionGetter>(fk), Rank = 0 });
            }
            Label(c, $"allies={r.Id}|{string.Join(",", allies)}");
        }
        c.Mod.Npcs.Add(n);
        return k;
    }

    // A faction that tracks crime (a hold's or a town's law) and is not of our own plugins: Skyrim's and its mods'
    public static bool IsForeignCrime(IFactionGetter? f) =>
        f != null && f.Flags.HasFlag(Mutagen.Bethesda.Skyrim.Faction.FactionFlag.TrackCrime) && !f.FormKey.ModKey.FileName.String.StartsWith("Argonia", StringComparison.OrdinalIgnoreCase);
    static readonly Dictionary<FormKey, bool> Foreign = [];
    static bool ForeignCrime(Ctx c, FormKey k)
    {
        if (Foreign.TryGetValue(k, out var hit)) return hit;
        IFactionGetter? f = null;
        for (var i = c.Mods.Count - 1; i >= 0 && f == null; i--) f = c.Mods[i].Factions.FirstOrDefault(x => x.FormKey == k);
        return Foreign[k] = IsForeignCrime(f);
    }

    /// The factions a template's people carry: its own, or its template's where it takes them from it.
    // A weapon a person carries, or the arrows a bow of theirs shoots (a quiver's worth)
    static ContainerEntry Arm(Ctx c, string key)
    {
        FormKey k;
        try { k = FormKey.Factory(key); } catch (Exception) { throw c.No("form-key", $"weapon {key} is no form key"); }
        var ammo = c.Mods.Any(m => m.EnumerateMajorRecords<IAmmunitionGetter>().Any(x => x.FormKey == k));
        if (!ammo) Exists<IWeaponGetter>(c, key, "weapon");
        return new ContainerEntry { Item = new ContainerItem { Item = new FormLink<IItemGetter>(k), Count = ammo ? 24 : 1 } };
    }

    // The kit a template gives: its default outfit and inventory, from the first base up its chain that does not take
    // its inventory from its own template; null where that chain reaches a levelled list
    public static (FormKey? outfit, List<(FormKey item, int count)> items)? TemplateKit(Func<FormKey, INpcGetter?> npc, INpcGetter t)
    {
        for (var i = 0; i < 16; i++)
        {
            if (!t.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.Inventory) || t.Template.IsNull)
                return (t.DefaultOutfit.IsNull ? null : t.DefaultOutfit.FormKey,
                        [.. (t.Items ?? []).Select(x => (x.Item.Item.FormKey, x.Item.Count))]);
            if (npc(t.Template.FormKey) is not { } up) return null;
            t = up;
        }
        return null;
    }

    public static List<(FormKey faction, sbyte rank)> TemplateFactions(Func<FormKey, INpcGetter?> npc, INpcGetter t)
    {
        for (var i = 0; i < 16 && t.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.Factions) && !t.Template.IsNull && npc(t.Template.FormKey) is { } up; i++) t = up;
        return [.. t.Factions.Select(f => (f.Faction.FormKey, f.Rank))];
    }
    static List<(FormKey faction, sbyte rank)> TemplateFactions(Ctx c, INpcGetter t) =>
        TemplateFactions(k => c.Npcs.TryGetValue(k, out var w) ? w.rec : c.Mod.Npcs.FirstOrDefault(x => x.FormKey == k), t);

    /// A ref of the load order made persistent in our plugin (an alias's forced ref must be), with its starting state.
    static void Persist(Ctx c, FormKey key, bool enabled, bool force = false)
    {
        var mine = Overrides.Placed(c.Mod, key);
        var wh = c.Wheres[key];
        if (mine == null)
        {
            var src = c.Placed[key].rec;
            var off = (src.MajorRecordFlagsRaw & 0x800) != 0;
            if ((src.MajorRecordFlagsRaw & 0x400) != 0 && off == !enabled && !force) return;
            mine = (IPlaced)((IMajorRecordGetter)src).DeepCopy();
            if (wh.Interior) Overrides.Interior(c.Mod, c.Mods, wh.Cell).Persistent.Add(mine);
            else Overrides.World(c.Mod, c.Mods, wh.World).TopCell!.Persistent.Add(mine);
        }
        else if (!wh.Interior)
        {
            // another step overrode it in its exterior cell: move that override to the world's persistent cell
            var world = Overrides.World(c.Mod, c.Mods, wh.World);
            if (!world.TopCell!.Persistent.Contains(mine))
            {
                foreach (var bl in world.SubCells) foreach (var sb in bl.Items) foreach (var cl in sb.Items) { cl.Temporary.Remove(mine); cl.Persistent.Remove(mine); }
                world.TopCell.Persistent.Add(mine);
            }
        }
        else
        {
            var cell = Overrides.Interior(c.Mod, c.Mods, wh.Cell);
            if (cell.Temporary.Remove(mine)) cell.Persistent.Add(mine);
        }
        mine.MajorRecordFlagsRaw = (mine.MajorRecordFlagsRaw | 0x400) & ~0x800 | (enabled ? 0 : 0x800);
    }

    // ---- the lines
    static readonly char[] Ends = ['.', '!', '?'];
    /// A line's words as responses, a subtitle each: whole sentences packed while a response stays within Pack
    /// characters (Skyrim's: nine in ten responses under 120, docs/research/skyrim/dialogue-measures.md); a sentence
    /// longer than SentenceMax (the most Skyrim shows at once) is split across responses at a word boundary, at the last
    /// comma, semicolon or dash before SentenceMax, else the last space, never inside a word.
    public const int Pack = 120, SentenceMax = 150;
    public static List<string> Pieces(string text)
    {
        var lines = new List<string>();
        foreach (var sentence in System.Text.RegularExpressions.Regex.Split(text.Trim(), @"(?<=[.!?])\s+").SelectMany(Split))
            if (lines.Count > 0 && lines[^1].Length + 1 + sentence.Length <= Pack) lines[^1] += " " + sentence; else lines.Add(sentence);
        return lines;
    }

    static IEnumerable<string> Split(string sentence)
    {
        while (sentence.Length > SentenceMax)
        {
            var at = sentence.LastIndexOfAny([',', ';', '-', '\u2013', '\u2014'], SentenceMax - 1, SentenceMax);
            var cut = at > 0 && sentence[at + 1] == ' ' ? at + 1 : sentence.LastIndexOf(' ', SentenceMax, SentenceMax + 1);
            if (at > 0 && cut < 0) cut = at + 1;
            if (cut <= 0) break;   // one word longer than a response: left whole
            yield return sentence[..cut].TrimEnd();
            sentence = sentence[cut..].TrimStart();
        }
        yield return sentence;
    }

    public static readonly FormKey MQ101 = FormKey.Factory("03372B:Skyrim.esm");

    // MQ101 overridden over the load order's winner (Argonia.esp's, whose fragment is ARG_QF_MQ101) with the opening's two
    // properties filled: where a new game wakes and the quest it opens with
    static void Opening(Ctx c, Quest q, FormKey at)
    {
        if (c.Mod.Quests.Any(x => x.FormKey == MQ101)) throw c.No("opening", "two quests open the game");
        var win = c.Mods.Select(m => m.Quests.FirstOrDefault(x => x.FormKey == MQ101)).LastOrDefault(x => x != null)
            ?? throw c.No("opening", "MQ101 is in no plugin of the load order");
        var mq = c.Mod.Quests.GetOrAddAsOverride(win);
        var s = (mq.VirtualMachineAdapter as QuestAdapter)?.Scripts.FirstOrDefault(x => x.Name == "ARG_QF_MQ101")
            ?? throw c.No("opening", "MQ101's winner has no ARG_QF_MQ101 (Argonia.esp's opening)");
        s.Properties.RemoveAll(p => p.Name is "StartMarker" or "Opening");
        s.Properties.Add(new ScriptObjectProperty { Name = "StartMarker", Flags = ScriptProperty.Flag.Edited, Object = new FormLink<ISkyrimMajorRecordGetter>(at) });
        s.Properties.Add(new ScriptObjectProperty { Name = "Opening", Flags = ScriptProperty.Flag.Edited, Object = q.ToLink<ISkyrimMajorRecordGetter>() });
    }

    static void Lines(Ctx c, Built b)
    {
        var lines = A(b.F, "lines").ToList();
        var byId = new Dictionary<string, JsonElement>();
        foreach (var l in lines) if (!byId.TryAdd(S(l, "id"), l)) throw c.No("unique-ids", $"two lines {S(l, "id")}");
        var talk = c.Mod.Quests.FirstOrDefault(x => x.EditorID == "ARG_Talk");
        var topics = new Dictionary<string, DialogTopic>();
        var infos = new Dictionary<string, DialogResponses>();
        // the owner of a line: the form's quest, or the always-running ARG_Talk for a line open only once the quest has
        // ended (a stopped quest's topics are never offered; GetStage still reads its last stage)
        Quest Owner(JsonElement l)
        {
            var first = I(l, "first_stage"); var last = I(l, "last_stage");
            if (!b.Endings.Any(e => e >= first && e <= last)) return b.Q;
            if (b.Endings.Min() > first) throw c.No("line-window", $"{S(l, "id")} is open before the first ending and into it");
            return talk ?? throw c.No("owner", $"{S(l, "id")} is open after the quest ends, and there is no ARG_Talk to hold it");
        }
        DialogTopic Topic(string key, string edid, Quest owner, Func<DialogTopic, DialogBranch?> branch)
        {
            if (topics.TryGetValue(key, out var t)) return t;
            t = new DialogTopic(c.Key($"dial:{b.Qid}:{key}"), SkyrimRelease.SkyrimSE) { EditorID = edid, Priority = 60 }; // above place talk (40): a quest's topics head the menu, as Skyrim's quest topics (50-99) sit above town talk (30-40)
            t.Quest.SetTo(owner.FormKey);
            var br = branch(t);
            if (br != null) t.Branch.SetTo(br.FormKey);
            c.Mod.DialogTopics.Add(t);
            return topics[key] = t;
        }
        DialogBranch Branch(string key, string edid, Quest owner, DialogTopic start, DialogBranch.Flag flags)
        {
            var br = new DialogBranch(c.Key($"branch:{b.Qid}:{key}"), SkyrimRelease.SkyrimSE) { EditorID = edid, Category = DialogBranch.CategoryType.Player, Flags = flags };
            br.Quest.SetTo(owner.FormKey); br.StartingTopic.SetTo(start.FormKey);
            c.Mod.DialogBranches.Add(br);
            return br;
        }
        DialogTopic Hello(Quest owner)
        {
            var after = owner != b.Q;
            return Topic(after ? "hello-after" : "hello", b.Edid + (after ? "_HelloAfter" : "_Hello"), owner, t =>
            {
                t.Category = DialogTopic.CategoryEnum.Misc; t.Subtype = DialogTopic.SubtypeEnum.Hello; t.SubtypeName = new RecordType("HELO");
                return null;
            });
        }
        DialogResponses Info(string name, JsonElement l, Quest owner, bool begin)
        {
            var id = S(l, "id");
            var info = new DialogResponses(c.Key($"{name}:{b.Qid}:{id}"), SkyrimRelease.SkyrimSE) { Flags = new DialogResponseFlags() };
            byte k = 1;
            foreach (var piece in Pieces(S(l, "text"))) info.Responses.Add(new DialogResponse { Text = piece, ResponseNumber = k++, Emotion = Emotion.Neutral });
            var speaker = PlacedRef(c, b, S(l, "speaker"), $"line {id}'s speaker");
            if (!b.Refs[S(l, "speaker")].Npc) throw c.No("speaker", $"line {id}: {S(l, "speaker")} is not a person");
            info.Conditions.Add(Cond(new GetIsReferenceConditionData { Target = { Link = { FormKey = speaker } } }, CompareOperator.EqualTo, 1));
            info.Conditions.Add(Cond(StageData(b.Q.FormKey), CompareOperator.GreaterThanOrEqualTo, I(l, "first_stage")));
            info.Conditions.Add(Cond(StageData(b.Q.FormKey), CompareOperator.LessThanOrEqualTo, I(l, "last_stage")));
            foreach (var cd in A(l, "conditions")) info.Conditions.Add(Condition(c, b, cd));
            var rows = A(l, "results").SelectMany(res => Result(c, b, res, b.Q.FormKey)).ToList();
            // a name said to the player opens that person's topic; an opening that links on to its answers runs no
            // fragment (speaks-first-leads), so the name is recorded by the answers it leads to
            if (!(A(l, "answers").Any() && l.TryGetProperty("kind", out var lk) && lk.GetString() == "speaks_first"))
                rows.AddRange(HeardRows(c, S(l, "text")));
            if (rows.Count > MaxRows) throw c.No("result-limits", $"line {id} holds {rows.Count} rows, over {MaxRows}");
            var script = new ScriptEntry { Name = LineScript };
            script.Properties.AddRange(Arrays(rows));
            script.Properties.Add(new ScriptObjectProperty { Name = "Owner", Object = new FormLink<ISkyrimMajorRecordGetter>(b.Q.FormKey) });
            script.Properties.Add(new ScriptStringProperty { Name = "Line", Data = id });
            script.Properties.Add(new ScriptBoolProperty { Name = "Written", Data = B(l, "written") });
            info.VirtualMachineAdapter = new DialogResponsesAdapter { Scripts = { script } };
            if (rows.Count > 0)
            {
                var frag = new ScriptFragment { ScriptName = LineScript, FragmentName = begin ? "Fragment_Begin" : "Fragment_End" };
                info.VirtualMachineAdapter.ScriptFragments = begin ? new ScriptFragments { FileName = LineScript, OnBegin = frag } : new ScriptFragments { FileName = LineScript, OnEnd = frag };
            }
            infos[id] = info;
            return info;
        }
        var scenes = new Dictionary<string, List<(JsonElement l, DialogTopic t)>>();
        // the questions first, so each answer joins its question's branch
        var answerBranch = new Dictionary<string, (DialogBranch? br, Quest owner)>();
        foreach (var l in lines)
        {
            var id = S(l, "id"); var kind = S(l, "kind"); var owner = Owner(l);
            if (kind is "topic")
            {
                var prompt = So(l, "prompt") ?? throw c.No("schema", $"topic line {id} has no prompt");
                var key = $"topic:{(owner == b.Q ? "" : "after:")}{prompt}";
                DialogBranch? made = null;
                var t = Topic(key, $"{b.Edid}_T_{Sha(key)[..8]}", owner, t =>
                {
                    t.Name = prompt; t.Category = DialogTopic.CategoryEnum.Topic; t.Subtype = DialogTopic.SubtypeEnum.Custom; t.SubtypeName = new RecordType("CUST");
                    return made = Branch(key, $"{b.Edid}_B_{Sha(key)[..8]}", owner, t, DialogBranch.Flag.TopLevel);
                });
                t.Responses.Add(Info("info", l, owner, ChainOnly(l)));
                foreach (var a in A(l, "answers"))
                    if (!answerBranch.ContainsKey(a.GetString()!)) answerBranch[a.GetString()!] = (c.Mod.DialogBranches.First(x => x.FormKey == t.Branch.FormKey), owner);
            }
            else if (kind is "speaks_first")
            {
                // Bethesda's shape (MQ103FarengarIntroForcegreet 0DD02D, MQ102AlvorHelpForcegreet 0996DA): the opening line is
                // the start topic of a Blocking branch, its response gated on the force-greet package being current, so it
                // opens the dialogue whenever the package brings him to the player, and again if the player walks away and
                // he comes back; it never moves the stage when the player answers it. Its answers are top-level topics
                // (Bethesda's continuation sits in a Top-level branch, MQ103FarengarIntroA0): linked from the opening, and
                // offered in the menu while the window holds; the answer sets the stage that closes it.
                if (owner != b.Q) throw c.No("speaks-first", $"{id} is open after the quest ends");
                var key = $"speaks-first:{id}";
                var t = Topic(key, $"{b.Edid}_SF_{Sha(key)[..8]}", owner, t =>
                {
                    t.Category = DialogTopic.CategoryEnum.Topic; t.Subtype = DialogTopic.SubtypeEnum.Custom; t.SubtypeName = new RecordType("CUST");
                    return Branch(key, $"{b.Edid}_SFB_{Sha(key)[..8]}", owner, t, DialogBranch.Flag.Blocking);
                });
                foreach (var a in A(l, "answers"))
                    if (!answerBranch.ContainsKey(a.GetString()!)) answerBranch[a.GetString()!] = (null, owner);
            }
        }
        // an exchange in order: an answer's own answers follow it in the same branch (Bethesda's chains of linked
        // topics), each offered only as a reply to the line before it
        for (var grew = true; grew;)
        {
            grew = false;
            foreach (var l in lines.Where(l => S(l, "kind") == "answer" && answerBranch.ContainsKey(S(l, "id"))))
                foreach (var a in A(l, "answers"))
                    if (!answerBranch.ContainsKey(a.GetString()!)) { answerBranch[a.GetString()!] = answerBranch[S(l, "id")]; grew = true; }
        }
        foreach (var l in lines)
        {
            var id = S(l, "id"); var kind = S(l, "kind"); var owner = Owner(l);
            switch (kind)
            {
                case "topic": break;
                case "answer":
                {
                    if (!answerBranch.TryGetValue(id, out var ab)) throw c.No("answer", $"answer line {id} is no question's answer");
                    var prompt = So(l, "prompt") ?? throw c.No("schema", $"answer line {id} has no prompt");
                    var key = $"answer:{ab.br?.EditorID ?? id}:{prompt}";
                    var t = Topic(key, $"{b.Edid}_A_{Sha(key)[..8]}", ab.owner, t =>
                    {
                        t.Name = prompt; t.Category = DialogTopic.CategoryEnum.Topic; t.Subtype = DialogTopic.SubtypeEnum.Custom; t.SubtypeName = new RecordType("CUST");
                        return ab.br ?? Branch(key, $"{b.Edid}_AB_{Sha(key)[..8]}", ab.owner, t, DialogBranch.Flag.TopLevel);
                    });
                    t.Responses.Add(Info("info", l, ab.owner, ChainOnly(l)));
                    break;
                }
                case "greeting":
                {
                    // Random, as Skyrim's greetings are: of a person's greetings that hold, the game picks one
                    var gi = Info("info", l, owner, false);
                    gi.Flags!.Flags |= DialogResponses.Flag.Random;
                    Hello(owner).Responses.Add(gi);
                    break;
                }
                case "speaks_first":
                {
                    var key = $"speaks-first:{id}";
                    var t = Topic(key, $"{b.Edid}_SF_{Sha(key)[..8]}", owner, _ => throw new InvalidOperationException("made above"));
                    if (t.Responses.Count > 0) throw c.No("speaks-first", $"{id}: one speaks-first line per topic");
                    t.Responses.Add(Info("info", l, owner, true));
                    ForceGreet(c, b, l, t);
                    break;
                }
                case "scene":
                {
                    // a line of an ending scene with speakers: a topic of the Scene subtype, one per line, in a Scene below
                    var sid = So(l, "scene") ?? throw c.No("schema", $"scene line {id} names no scene");
                    if (owner != b.Q) throw c.No("scene", $"{id} is open after the quest ends");
                    var key = $"scene:{sid}:{id}";
                    var t = Topic(key, $"{b.Edid}_SC_{Sha(key)[..8]}", owner, t =>
                    {
                        t.Category = DialogTopic.CategoryEnum.Scene; t.Subtype = DialogTopic.SubtypeEnum.Scene; t.SubtypeName = new RecordType("SCEN");
                        return null;
                    });
                    t.Responses.Add(Info("info", l, owner, false));
                    if (!scenes.TryGetValue(sid, out var sl)) scenes[sid] = sl = [];
                    sl.Add((l, t));
                    break;
                }
                default: throw c.No("vocabulary", $"line {id}: no kind {kind}");
            }
        }
        foreach (var (sid, sl) in scenes) Scene(c, b, sid, sl);
        var played = A(b.F, "stages").SelectMany(st => A(st, "results")).Concat(lines.SelectMany(l => A(l, "results")))
            .Where(x => S(x, "do") == "play_scene").Select(x => S(x, "scene")).ToHashSet();
        foreach (var p in played) if (!scenes.ContainsKey(p)) throw c.No("scene", $"play_scene names {p}, which no scene line has");
        foreach (var p in scenes.Keys) if (!played.Contains(p)) throw c.No("scene", $"scene {p} is never played");
        foreach (var l in lines)
            foreach (var a in A(l, "answers"))
            {
                if (!infos.ContainsKey(a.GetString()!) || !byId.TryGetValue(a.GetString()!, out var al) || S(al, "kind") != "answer") throw c.No("refs-exist", $"line {S(l, "id")}: its answer {a.GetString()} is not an answer line");
                var target = topics.Values.First(t => t.Responses.Contains(infos[a.GetString()!]));
                if (!infos[S(l, "id")].LinkTo.Any(x => x.FormKey == target.FormKey)) infos[S(l, "id")].LinkTo.Add(target.ToLink());
            }
        if (b.Q.Aliases.Count(a => a.PackageData.Count > 0) > 1) throw c.No("speaks-first", "more than one person speaks first");
    }

    /// An ending scene with speakers (blocks.md): a Scene owned by the quest, its actors the speakers' aliases, one phase
    /// per line in the form's order, each phase one dialogue action by the line's speaker saying the line's topic. Started
    /// by a stage's or line's play_scene row (Start(), never Begin on Quest Start); the last line's rows end it.
    static Row[] PlayScene(Ctx c, Built b, JsonElement res, int op)
    {
        if (B(res, "stops")) b.Stops.Add(S(res, "scene"));
        return [new Row(op, c.Key($"scene:{b.Qid}:{S(res, "scene")}"), 0)];
    }

    static void Scene(Ctx c, Built b, string sid, List<(JsonElement l, DialogTopic t)> sl)
    {
        var sc = new Scene(c.Key($"scene:{b.Qid}:{sid}"), SkyrimRelease.SkyrimSE) { EditorID = $"{b.Edid}_Scene_{Slug(sid)}", Flags = 0 };
        sc.Quest.SetTo(b.Q.FormKey);
        // a town scene: begins with its quest and stops it as it ends; a death or a fight ends it (Skyrim's town scenes'
        // actor flags). No phase has completion conditions, as none of Skyrim's town chat scenes has: a phase with them
        // holds until they are true, so each phase ends when its one line is said and the scene lasts its lines' time
        var town = b.Begins == sid;
        if (town) sc.Flags = Mutagen.Bethesda.Skyrim.Scene.Flag.BeginOnQuestStart | Mutagen.Bethesda.Skyrim.Scene.Flag.StopQuestOnEnd;
        // a scene whose end stops its quest (Stop Quest on End, as a town scene's): a hall's first hearing, so its quest holds
        // its speakers no longer once it has played (the elder it holds could start no other hearing)
        else if (b.Stops.Contains(sid)) sc.Flags = Mutagen.Bethesda.Skyrim.Scene.Flag.StopQuestOnEnd;
        // a scene heard by a player who comes near (an overheard scene, a hearing): its first phase says nothing and
        // completes only when the player is within `player_within` of the first speaker, and the lines follow from the
        // second phase, as Skyrim's camp scenes wait (dunHaltedStreamCaveScene, dunPinewatchBanditChatter01: an empty
        // phase 0 whose completion conditions are GetDistance to the player on the speakers, the lines from phase 1).
        // A phase's start conditions skip it when false, so a hold there lets the lines run unheard. An overheard
        // scene ends when the speakers see him and fight: a hostile camp is heard only while it has not seen the player
        var within = sl.Count > 0 && sl[0].l.TryGetProperty("player_within", out var pw) ? pw.GetInt32() : 0;
        if (sl.Skip(1).Any(x => x.l.TryGetProperty("player_within", out _))) throw c.No("scene", $"{sid}: only a scene's first line waits for the player");
        var behave = town || within > 0 ? SceneActor.BehaviorFlag.DeathEnd | SceneActor.BehaviorFlag.CombatEnd | SceneActor.BehaviorFlag.DialoguePause
                          : SceneActor.BehaviorFlag.DeathEnd | SceneActor.BehaviorFlag.CombatPause | SceneActor.BehaviorFlag.DialoguePause;
        var off = 0;
        if (within > 0)
        {
            var first = b.Refs[S(sl[0].l, "speaker")];
            var near = new GetDistanceConditionData { RunOnType = Mutagen.Bethesda.Skyrim.Condition.RunOnType.QuestAlias, RunOnTypeIndex = (int)first.Alias };
            near.Target.Link.SetTo(Player);
            var hold = new ScenePhase { Name = "wait for the player" };
            hold.CompletionConditions.Add(Cond(near, CompareOperator.LessThanOrEqualTo, within));
            sc.Phases.Add(hold);
            off = 1;
        }
        for (var i = 0; i < sl.Count; i++)
        {
            var (l, t) = sl[i];
            var who = b.Refs[S(l, "speaker")];
            if (!sc.Actors.Any(x => x.ID == who.Alias)) sc.Actors.Add(new SceneActor { ID = who.Alias, Flags = 0, BehaviorFlags = behave });
            sc.Phases.Add(new ScenePhase { Name = $"line {i + 1}" });
            var at = (uint)(i + off);
            var act = new SceneAction { Type = SceneAction.TypeEnum.Dialog, Name = S(l, "id"), ActorID = (int)who.Alias, Index = (uint)(i + 1), StartPhase = at, EndPhase = at };
            act.Topic.SetTo(t.FormKey);
            sc.Actions.Add(act);
            if (i < sl.Count - 1 && A(l, "results").Any()) throw c.No("scene", $"{S(l, "id")}: only a scene's last line has results");
        }
        sc.LastActionIndex = (uint)sl.Count;
        c.Mod.Scenes.Add(sc);
        Label(c, $"name=scene|{sc.FormKey}|{sid}");
    }

    static readonly RecordType ActorDialogue = new("ADIA");
    static readonly FormKey ActorDialogueEvent = FormKey.Factory("015FCE:Skyrim.esm");   // the Story Manager's Actor Dialogue event node

    /// A town scene's two event aliases (Skyrim's Actor1 and Actor2 of DialogueWhiterun...Scene quests): filled from the
    /// Actor Dialogue event's two actors, each one of the scene's speakers, loaded, awake, in no scene and within reach of
    /// the spot. The engine offers the event only for two idle people together, so the quest starts only when both
    /// speakers stand there ready to talk; otherwise an alias does not fill and the quest does not start.
    static void EventAliases(Ctx c, Built b, JsonElement start)
    {
        var sp = A(start, "speakers").Select(x => RefOf(c, b, x.GetString()!, "speaker")).ToList();
        var spot = RefOf(c, b, S(start, "spot"), "spot");
        if (sp.Count != 2 || sp.Any(r => !r.Npc) || sp[0].Id == sp[1].Id) throw c.No("actor-dialogue", "two speakers, each a person");
        if (spot.Kind != "marker") throw c.No("actor-dialogue", $"spot {spot.Id} is not a marker");
        var reach = I(start, "reach");
        foreach (var data in new[] { "R1", "R2" })
        {
            var a = new QuestAlias { ID = c.Ids.Alias(b.Qid, $"actor dialogue {data}"), Type = QuestAlias.TypeEnum.Reference, Name = $"actor dialogue {data}", Flags = QuestAlias.Flag.AllowReserved,
                FindMatchingRefFromEvent = new FindMatchingRefFromEvent { FromEvent = ActorDialogue, EventData = (GetEventDataConditionData.EventMember)BitConverter.ToUInt16(System.Text.Encoding.ASCII.GetBytes(data)) } };
            var is0 = new GetIsReferenceConditionData(); is0.Target.Link.SetTo(sp[0].Placed);
            var is1 = new GetIsReferenceConditionData(); is1.Target.Link.SetTo(sp[1].Placed);
            var first = Cond(is0, CompareOperator.EqualTo, 1); first.Flags = Mutagen.Bethesda.Skyrim.Condition.Flag.OR;
            var dist = new GetDistanceConditionData(); dist.Target.Link.SetTo(spot.Placed);
            a.Conditions.AddRange([first, Cond(is1, CompareOperator.EqualTo, 1), Cond(dist, CompareOperator.LessThanOrEqualTo, reach),
                Cond(new GetSleepingConditionData(), CompareOperator.EqualTo, 0), Cond(new IsInSceneConditionData(), CompareOperator.EqualTo, 0),
                Cond(new HasLoaded3DConditionData(), CompareOperator.EqualTo, 1)]);
            b.Q.Aliases.Add(a);
        }
    }

    /// The Story Manager nodes of the town scenes: one branch of ours under the Actor Dialogue event node, after its
    /// last child, and in it one quest node a scene, its conditions the scene's hours, its quest's reset hours the
    /// form's (Skyrim's WhiterunConvoScenes branch and its quest nodes, 24 hours each).
    static void ActorDialogueNodes(Ctx c)
    {
        var mine = c.Quests.Values.Where(b => S(b.F.GetProperty("quest").GetProperty("start"), "by") == "actor_dialogue").OrderBy(b => b.Qid, StringComparer.Ordinal).ToList();
        if (mine.Count == 0) return;
        var nodes = c.Mods.SelectMany(m => m.EnumerateMajorRecords<IAStoryManagerNodeGetter>()).Concat(c.Mod.EnumerateMajorRecords<IAStoryManagerNodeGetter>())
            .GroupBy(n => n.FormKey).ToDictionary(g => g.Key, g => g.Last());
        var kids = nodes.Values.Where(n => n.Parent.FormKey == ActorDialogueEvent).ToList();
        // after the event node's last child: the end of its chain of previous siblings (when masters leave two ends, as
        // Skyrim.esm's and a DLC's children can, the one the load order lists last)
        var last = kids.Where(n => !kids.Any(o => o.PreviousSibling.FormKey == n.FormKey)).Select(n => n.FormKey).DefaultIfEmpty(FormKey.Null).Last();
        Console.Error.WriteLine($"questform: Actor Dialogue children ends: {string.Join(",", kids.Where(n => !kids.Any(o => o.PreviousSibling.FormKey == n.FormKey)).Select(n => $"{n.EditorID}<{n.PreviousSibling.FormKey}"))}; ours after the last");
        var branch = new StoryManagerBranchNode(c.Key("smnode:actor_dialogue"), SkyrimRelease.SkyrimSE) { EditorID = "ARG_TownScenes" };
        branch.Parent.SetTo(ActorDialogueEvent);
        if (!last.IsNull) branch.PreviousSibling.SetTo(last);
        c.Mod.StoryManagerBranchNodes.Add(branch);
        var prev = FormKey.Null;
        foreach (var b in mine)
        {
            var start = b.F.GetProperty("quest").GetProperty("start");
            var h = A(start, "hours").Select(x => x.GetInt32()).ToList();
            var n = new StoryManagerQuestNode(c.Key($"smnode:{b.Qid}"), SkyrimRelease.SkyrimSE) { EditorID = $"{b.Edid}_Node" };
            n.Parent.SetTo(branch.FormKey);
            if (!prev.IsNull) n.PreviousSibling.SetTo(prev);
            if (h.Count % 2 != 0) throw c.No("actor-dialogue", $"{b.Qid}: hours are runs [from, to, from, to ...]");
            if (h.Count > 2)
            {
                // several runs in one day (an elder who sits in the morning and again in the afternoon): from the first's
                // start to the last's end, and outside each gap between them, as (t >= a1) AND (t < b1 OR t >= a2) AND
                // ... AND (t < bn): Skyrim joins a condition flagged OR with the next one and ANDs the groups
                if (Enumerable.Range(0, h.Count - 1).Any(i => h[i] >= h[i + 1])) throw c.No("actor-dialogue", $"{b.Qid}: hour runs {string.Join(",", h)} are not in order within one day");
                n.Conditions.Add(Cond(new GetCurrentTimeConditionData(), CompareOperator.GreaterThanOrEqualTo, h[0]));
                for (var g = 1; g + 1 < h.Count; g += 2)
                {
                    var before = Cond(new GetCurrentTimeConditionData(), CompareOperator.LessThan, h[g]);
                    before.Flags = Mutagen.Bethesda.Skyrim.Condition.Flag.OR;
                    n.Conditions.AddRange([before, Cond(new GetCurrentTimeConditionData(), CompareOperator.GreaterThanOrEqualTo, h[g + 1])]);
                }
                n.Conditions.Add(Cond(new GetCurrentTimeConditionData(), CompareOperator.LessThan, h[^1]));
            }
            else if (h[0] != 0 || h[1] != 24)
            {
                var from = Cond(new GetCurrentTimeConditionData(), CompareOperator.GreaterThanOrEqualTo, h[0]);
                var to = Cond(new GetCurrentTimeConditionData(), CompareOperator.LessThan, h[1]);
                if (h[0] > h[1]) from.Flags = Mutagen.Bethesda.Skyrim.Condition.Flag.OR;   // round midnight: from or before to
                n.Conditions.AddRange([from, to]);
            }
            // a scene that follows another quest's stage (a hall's hearing of the main quest): its node holds that quest's
            // stage too, as Windhelm's palace scenes hold GetStage(DialogueWindhelm)
            if (start.TryGetProperty("when", out var when))
                foreach (var cd in when.EnumerateArray())
                {
                    if (S(cd, "is") is not ("stage_is" or "stage_at_least")) throw c.No("actor-dialogue", $"{b.Qid}: a town scene follows a quest's stage, not {S(cd, "is")}");
                    n.Conditions.Add(Condition(c, b, cd));
                }
            var e = new StoryManagerQuest { HoursUntilReset = I(start, "reset_hours") };
            e.Quest.SetTo(b.Q.FormKey);
            n.Quests.Add(e);
            c.Mod.StoryManagerQuestNodes.Add(n);
            prev = n.FormKey;
        }
    }

    /// <summary>A person's flags from his template: its sex, and for one who is no foe its ghost flag, which is what
    /// keeps a vanilla ghost from being hurt; a ghost the player is meant to fight never has it.</summary>
    internal static NpcConfiguration.Flag PersonFlags(NpcConfiguration.Flag template, bool hostile) =>
        NpcConfiguration.Flag.AutoCalcStats | (template & NpcConfiguration.Flag.Female)
        | (hostile ? 0 : template & NpcConfiguration.Flag.IsGhost);

    /// How far from his post a speaks-first person greets the player. A person of the place the form uses as he stands
    /// (another plugin's reference, at his own post with his day routine), by a door or not: anywhere in sight across his
    /// space, since the quest window keeps it to the moment the story sends the player to him. A person the form places by
    /// a load door: from where the player comes out of it when that is farther than the usual reach (a gang-master at his
    /// post across a landing), so he leaves his post as the player comes out. Any other the form places: the usual reach.
    internal static float GreetRadius(bool existing, float? doorFar) =>
        existing ? GreetFar
        : doorFar is { } far && far + 300 > GreetReach ? MathF.Min(far + 300, GreetFar) : GreetReach;

    /// The one package a quest has: its speaks-first person walks up and opens the line (a copy of vanilla's
    /// MS05InductionForcegreet, template ForceGreet), while the line is open, never in combat or through a load door.
    static void ForceGreet(Ctx c, Built b, JsonElement l, DialogTopic topic)
    {
        var r = b.Refs[S(l, "speaker")];
        if (r.A.PackageData.Count > 0) throw c.No("speaks-first", $"{r.Id} speaks first twice");
        // he walks up to the player: he stands on navmesh, and by a load door within the greeting's reach of where the player
        // comes out of it, with a walk over navmesh between
        // one standing where there is no navmesh greets only from a step from where the player comes out of a load door
        // a held person (a captive in a cage) speaks first where she stands, without walking: the player need not aim at her
        // through the cage's collision, which takes the talk key's aim (MetalCage01's walls are solid planes)
        var held = r.Json.TryGetProperty("held", out var hj) && hj.ValueKind == System.Text.Json.JsonValueKind.True;
        if (r.Standing && r.Door == null && !held) throw c.No("speaks-first", $"{r.Id} stands where there is no navmesh, so cannot walk up to the player");
        if (r.Fresh && r.Door is { } dr && c.Wheres.TryGetValue(r.Placed, out var wh))
        {
            var dist = MathF.Sqrt((wh.Pos.X - dr.arrival.X) * (wh.Pos.X - dr.arrival.X) + (wh.Pos.Y - dr.arrival.Y) * (wh.Pos.Y - dr.arrival.Y));
            if (r.Standing)
            {
                if (dist > DoorStand) throw c.No("speaks-first", $"{r.Id} stands where there is no navmesh, {dist:F0} units from where the player comes out of {dr.door}, beyond {DoorStand}");
                Console.WriteLine($"questform {c.Q}: {r.Id} speaks first from {wh.Pos.X:F0},{wh.Pos.Y:F0},{wh.Pos.Z:F0}, {dist:F0} units from where the player comes out of {dr.door} ({dr.arrival.X:F0},{dr.arrival.Y:F0},{dr.arrival.Z:F0}), facing it; no navmesh there, so he greets without walking");
            }
            else
            {
                // the player's arrival on navmesh: then a walk must join it to him; with no navmesh there, he stands on the
                // nearest navmesh at that level (Spot) and greets once the player has walked within reach
                var arrivalOn = NearestOn(c, Neighbours(c.Grid, wh.Cell, wh.World, wh.Interior, dr.arrival), dr.arrival, 100, take: false) is { dist: <= 150 };
                if (arrivalOn && !Walk(c, (wh.World, wh.Cell, wh.Interior), dr.arrival, wh.Pos)) throw c.No("speaks-first", $"{r.Id}: no walk over navmesh from where the player comes out of {dr.door} to his spot");
                if (arrivalOn && dist > GreetReach) throw c.No("speaks-first", $"{r.Id} stands {dist:F0} units from where the player comes out of {dr.door}, beyond the greeting's {GreetReach}");
                Console.WriteLine($"questform {c.Q}: {r.Id} speaks first from {wh.Pos.X:F0},{wh.Pos.Y:F0},{wh.Pos.Z:F0}, {dist:F0} units from where the player comes out of {dr.door} ({dr.arrival.X:F0},{dr.arrival.Y:F0},{dr.arrival.Z:F0}), facing it; "
                    + (arrivalOn ? "a walk over navmesh joins them" : $"no navmesh where the player comes out, so he greets once the player is within {GreetReach} of him"));
            }
        }
        // he greets once the player is within reach of his post (GreetRadius)
        float? doorFar = null;
        if (r.Door is { } d2 && c.Wheres.TryGetValue(r.Placed, out var w2))
        {
            doorFar = MathF.Sqrt((w2.Pos.X - d2.arrival.X) * (w2.Pos.X - d2.arrival.X) + (w2.Pos.Y - d2.arrival.Y) * (w2.Pos.Y - d2.arrival.Y));
            Console.WriteLine($"questform {c.Q}: {r.Id} greets a player within {GreetRadius(r.Existing, doorFar):F0} of his post ({doorFar:F0} from where the player comes out of {d2.door})");
        }
        var reach = held ? HeldReach : GreetRadius(r.Existing, doorFar);
        var src = c.Mods[0].Packages.FirstOrDefault(p => p.FormKey == ForceGreetCopy) ?? throw c.No("speaks-first", "vanilla MS05InductionForcegreet is not in the load order");
        var p = src.Duplicate(c.Key($"pack:{b.Qid}:{S(l, "id")}"));
        p.EditorID = $"{b.Edid}_ForceGreet";
        p.OwnerQuest.SetTo(b.Q.FormKey);
        p.Conditions.Clear();
        p.Conditions.Add(Cond(StageData(b.Q.FormKey), CompareOperator.GreaterThanOrEqualTo, I(l, "first_stage")));
        p.Conditions.Add(Cond(StageData(b.Q.FormKey), CompareOperator.LessThanOrEqualTo, I(l, "last_stage")));
        // the stages of the window the line skips (GetStage != n): the package greets only where the line opens
        foreach (var cd in A(l, "conditions").Where(cd => S(cd, "is") == "stage_is")) p.Conditions.Add(Condition(c, b, cd));
        p.Conditions.Add(Cond(new IsInCombatConditionData(), CompareOperator.EqualTo, 0));
        p.Conditions.Add(Cond(new IsPlayerMovingIntoNewSpaceConditionData(), CompareOperator.EqualTo, 0));
        // and only while the player is within its reach: a force-greet that is his package while it cannot greet (a
        // held person who never walks up) stays pending, and the game refuses every save while one is pending and
        // opens its talk wherever the player stands (Sesk, MN04: "You cannot save right now", her talk at 4,776 units)
        var near = new GetDistanceConditionData(); near.Target.Link.SetTo(Player);
        p.Conditions.Add(Cond(near, CompareOperator.LessThanOrEqualTo, reach));
        // no sight test: a cage's collision blocks sight through its bars, so a held person speaks first on nearness alone
        // (the reach above)
        ((PackageDataTopic)p.Data[7]).Topics.Clear();
        ((PackageDataTopic)p.Data[7]).Topics.Add(new TopicReference { Reference = { FormKey = topic.FormKey } });
        var wait = new LocationTarget(); wait.Link.SetTo(r.Placed);
        ((PackageDataLocation)p.Data[8]).Location = new LocationTargetRadius { Target = wait, Radius = 150 };
        ((PackageDataLocation)p.Data[62]).Location.Radius = (uint)reach;   // the player within reach of the package start greets
        // input 75 is the template's "Forcegreet Distance": how near the player he walks before he speaks (300); a held
        // person speaks from where she stands, so hers is the reach that sets the greeting off: she is already that near
        // (0 here walked her right up to the player, out of a cage that was unlocked: Sesk, MN04 15)
        ((PackageDataLocation)p.Data[75]).Location.Radius = held ? (uint)reach : 300;
        c.Mod.Packages.Add(p);
        r.A.PackageData.Add(p.ToLink());
        // the opening holds while the force-greet is his current package (Bethesda's GetIsCurrentPackage on 0DD039, 0996DB)
        foreach (var info in topic.Responses)
        {
            var cp = new GetIsCurrentPackageConditionData(); cp.Package.Link.SetTo(p.FormKey);
            info.Conditions.Add(Cond(cp, CompareOperator.EqualTo, 1));
        }
    }

    // a line whose only results are its chain's step numbers runs them as it begins, so the replies linked from it are
    // offered by them (the replies a line links to are put before its end fragment runs)
    static bool ChainOnly(JsonElement l) => A(l, "results").Any() && A(l, "results").All(r => S(r, "do") == "set_number" && (So(r, "number") ?? "").StartsWith("chain."));

    // ---- conditions
    static ConditionFloat Cond(ConditionData d, CompareOperator op, float v) => new() { CompareOperator = op, ComparisonValue = v, Data = d };
    static GetStageConditionData StageData(FormKey q) { var d = new GetStageConditionData(); d.Quest.Link.SetTo(q); return d; }
    static T OnPlayer<T>(T d) where T : ConditionData { d.RunOnType = Mutagen.Bethesda.Skyrim.Condition.RunOnType.Reference; d.Reference.SetTo(Player); return d; }
    static T On<T>(T d, FormKey r) where T : ConditionData { d.RunOnType = Mutagen.Bethesda.Skyrim.Condition.RunOnType.Reference; d.Reference.SetTo(r); return d; }
    static readonly Dictionary<string, CompareOperator> Ops = new() { ["="] = CompareOperator.EqualTo, ["!="] = CompareOperator.NotEqualTo, ["<"] = CompareOperator.LessThan,
        ["<="] = CompareOperator.LessThanOrEqualTo, [">"] = CompareOperator.GreaterThan, [">="] = CompareOperator.GreaterThanOrEqualTo };
    public static CompareOperator Negate(CompareOperator o) => o switch
    {
        CompareOperator.EqualTo => CompareOperator.NotEqualTo, CompareOperator.NotEqualTo => CompareOperator.EqualTo,
        CompareOperator.GreaterThanOrEqualTo => CompareOperator.LessThan, CompareOperator.LessThan => CompareOperator.GreaterThanOrEqualTo,
        CompareOperator.GreaterThan => CompareOperator.LessThanOrEqualTo, _ => CompareOperator.GreaterThan,
    };
    static ConditionFloat Condition(Ctx c, Built b, JsonElement cd)
    {
        var w = S(cd, "is");
        var (d, op, v) = w switch
        {
            "stage_is" => ((ConditionData)StageData(QuestKey(c, S(cd, "quest"))), CompareOperator.EqualTo, (float)I(cd, "stage")),
            "stage_at_least" => (StageData(QuestKey(c, S(cd, "quest"))), CompareOperator.GreaterThanOrEqualTo, I(cd, "stage")),
            "stage_done" => (Done(QuestKey(c, S(cd, "quest")), I(cd, "stage")), CompareOperator.EqualTo, 1),
            "number_compare" => (Glob(Number(c, S(cd, "number"))), Ops.TryGetValue(S(cd, "op"), out var o) ? o : throw c.No("vocabulary", $"no op {S(cd, "op")}"), (float)cd.GetProperty("value").GetDouble()),
            "in_faction" => (OnPlayer(InFaction(Faction(c, S(cd, "faction")))), CompareOperator.EqualTo, 1),
            "rank_at_least" => (OnPlayer(FactionRank(Faction(c, S(cd, "faction")))), CompareOperator.GreaterThanOrEqualTo, I(cd, "rank")),
            "item_count_at_least" => (OnPlayer(Count(Item(c, b, S(cd, "item")))), CompareOperator.GreaterThanOrEqualTo, I(cd, "count")),
            "gold_at_least" => (OnPlayer(Count(Gold)), CompareOperator.GreaterThanOrEqualTo, I(cd, "gold")),
            "skill_at_least" => (OnPlayer(new GetActorValueConditionData { ActorValue = SkillOf(c, S(cd, "skill")) }), CompareOperator.GreaterThanOrEqualTo, I(cd, "value")),
            "alive" => (On(new GetDeadConditionData(), PersonRef(c, b, S(cd, "ref"), "alive")), CompareOperator.EqualTo, 0),
            "dead" => (On(new GetDeadConditionData(), PersonRef(c, b, S(cd, "ref"), "dead")), CompareOperator.EqualTo, 1),
            "speaker_is" => (IsRef(PersonRef(c, b, S(cd, "ref"), "speaker_is")), CompareOperator.EqualTo, 1),
            "regard_at_least" => (On(Rank(), PersonRef(c, b, S(cd, "ref"), "regard_at_least")), CompareOperator.GreaterThanOrEqualTo, I(cd, "value")),
            "race_is" => (OnPlayer(RaceIs(Race(c, S(cd, "value")))), CompareOperator.EqualTo, 1),
            "sex_is" => (OnPlayer(new GetIsSexConditionData { MaleFemaleGender = S(cd, "value") switch { "male" => MaleFemaleGender.Male, "female" => MaleFemaleGender.Female, var x => throw c.No("vocabulary", $"no sex {x}") } }), CompareOperator.EqualTo, 1),
            "spoken_before" => (new GetTalkedToPCConditionData(), CompareOperator.EqualTo, 1),
            "not_spoken_before" => (new GetTalkedToPCConditionData(), CompareOperator.EqualTo, 0),
            _ => throw c.No("vocabulary", $"no condition {w}"),
        };
        if (B(cd, "not"))
        {
            if (w == "number_compare") throw c.No("vocabulary", "number_compare is never negated: its op says it");
            op = Negate(op);
        }
        return Cond(d, op, v);
    }
    static GetStageDoneConditionData Done(FormKey q, int s) { var d = new GetStageDoneConditionData { Stage = s }; d.Quest.Link.SetTo(q); return d; }
    static GetGlobalValueConditionData Glob(FormKey g) { var d = new GetGlobalValueConditionData(); d.Global.Link.SetTo(g); return d; }
    static GetInFactionConditionData InFaction(FormKey f) { var d = new GetInFactionConditionData(); d.Faction.Link.SetTo(f); return d; }
    static GetFactionRankConditionData FactionRank(FormKey f) { var d = new GetFactionRankConditionData(); d.Faction.Link.SetTo(f); return d; }
    static GetItemCountConditionData Count(FormKey i) { var d = new GetItemCountConditionData(); d.ItemOrList.Link.SetTo(i); return d; }
    static GetIsReferenceConditionData IsRef(FormKey r) { var d = new GetIsReferenceConditionData(); d.Target.Link.SetTo(r); return d; }
    static GetRelationshipRankConditionData Rank() { var d = new GetRelationshipRankConditionData(); d.TargetNpc.Link.SetTo(Player); return d; }
    static GetIsRaceConditionData RaceIs(FormKey r) { var d = new GetIsRaceConditionData(); d.Race.Link.SetTo(r); return d; }

    // ---- triggers
    static void Triggers(Ctx c, Built b)
    {
        var seen = new HashSet<string>();
        foreach (var t in A(b.F, "triggers"))
        {
            var id = S(t, "id"); var kind = S(t, "kind");
            if (!seen.Add(id)) throw c.No("unique-ids", $"two triggers {id}");
            if (kind == "cast")
            {
                // a spell of a school cast on a person by the player: ARG_AliasCastEffects on the person's alias, on the magic
                // effect applied (as MG01 hooks its spell test on its target's alias); its rows set a number, or the stage
                var cr = RefOf(c, b, S(t, "ref"), $"trigger {id}");
                if (!cr.Npc) throw c.No("trigger", $"{id}: a spell is cast on a person");
                var school = S(t, "school");
                if (!Schools.Contains(school)) throw c.No("vocabulary", $"{id}: no school {school}");
                if (t.TryGetProperty("beside", out var bs) && bs.GetBoolean())
                {
                    // any spell of the school cast near the person, a summoning or a bound weapon among them (neither lands on
                    // them): ARG_AliasCastBesideEffects on an alias of the player of its own; its row sets a number
                    var bn = S(t, "number");
                    var ba = new QuestAlias { ID = c.Ids.Alias(b.Qid, $"player:{id}"), Type = QuestAlias.TypeEnum.Reference, Name = $"player:{id}" };
                    ba.ForcedReference.SetTo(Player);
                    b.Q.Aliases.Add(ba);
                    var be = new ScriptEntry { Name = CastBesideScript };
                    be.Properties.AddRange(Arrays([new Row(Op.SetNumber, Number(c, bn), 1)]));
                    be.Properties.Add(QuestKit.Int("On", AliasOnCastBeside));
                    be.Properties.Add(new ScriptStringProperty { Name = "School", Data = school });
                    be.Properties.Add(QuestKit.Obj("Beside", cr.Placed));
                    be.Properties.Add(new ScriptFloatProperty { Name = "Reach", Data = CastBesideReach });
                    b.AliasScripts[ba.ID] = [be];
                    b.Labels.Add($"trigger={id}|castbeside|{cr.Id}|{school}|number={bn}|-1|-1|");
                    continue;
                }
                var ce = new ScriptEntry { Name = CastScript };
                List<Row> crow = So(t, "number") is { } num ? [new Row(Op.SetNumber, Number(c, num), 1)]
                    : [new Row(Op.IfStageDone, b.Q.FormKey, I(t, "prerequisite")), new Row(Op.SetStageIfRunning, b.Q.FormKey, I(t, "sets"))];
                ce.Properties.AddRange(Arrays(crow));
                ce.Properties.Add(QuestKit.Int("On", AliasOnCast));
                ce.Properties.Add(new ScriptStringProperty { Name = "School", Data = school });
                var eff = So(t, "effect");
                if (eff != null)
                {
                    // the one spell or effect the person asks for (MG01's StoneScript names its spells): a spell by its first effect
                    var ek = FormKey.Factory(eff);
                    var mg = c.Mods.SelectMany(m => m.MagicEffects).FirstOrDefault(x => x.FormKey == ek)?.FormKey
                        ?? c.Mods.SelectMany(m => m.Spells).FirstOrDefault(x => x.FormKey == ek)?.Effects.FirstOrDefault()?.BaseEffect.FormKey
                        ?? throw c.No("vocabulary", $"{id}: {eff} is no spell or magic effect of the load order");
                    ce.Properties.Add(QuestKit.Obj("Effect", mg));
                }
                AddAliasScript(c, b, cr, ce, id);
                b.Labels.Add($"trigger={id}|cast|{cr.Id}|{school}{(eff != null ? "~" + eff : "")}|" +(So(t, "number") is { } n2 ? $"number={n2}|-1|-1|" : $"{I(t, "prerequisite")}|{I(t, "sets")}|"));
                continue;
            }
            if (kind == "sequence")
            {
                // pieces struck in an order open the way, as Dawnguard's Arkngthamz resonators (DLC01dunDBChimeMasterSCRIPT
                // holds its chimes, DLC01dunDBChime, by linked refs and wakes its guardians on a wrong order): each piece's
                // alias counts the order on in a number of ours on its activation (ARG_AliasEffects On 2), a wrong piece
                // shows the `message`, resets it and sets the `wrong` stage, the last right piece sets the stage; the first
                // piece begins the order again whenever it is struck, and is never wrong
                var parts = A(t, "refs").Select(x => RefOf(c, b, x.GetString()!, $"trigger {id}")).ToList();
                if (parts.Count < 2 || parts.Select(x => x.Id).Distinct().Count() != parts.Count) throw c.No("trigger", $"{id}: a sequence is two or more different things");
                if (parts.Any(x => x.Npc || x.Kind == "door")) throw c.No("trigger", $"{id}: a sequence is struck on things, not people or doors");
                var sp = I(t, "prerequisite"); var ss = I(t, "sets");
                int? wrong = t.TryGetProperty("wrong", out var wj) ? wj.GetInt32() : null;
                var jar = So(t, "message");
                var g = Number(c, $"sequence.{id}");
                for (var k = 1; k <= parts.Count; k++)
                {
                    List<Row> open = [new(Op.IfStageDone, b.Q.FormKey, sp), new(Op.IfStageAtMost, b.Q.FormKey, ss - 1)];
                    var rows = new List<Row>(open) { new(Op.IfNumberIs, g, k - 1), new(Op.AddNumber, g, 1) };
                    if (k == 1) rows = [.. open, new(Op.IfNumberNot, g, 1), new(Op.SetNumber, g, 1)];
                    else if (jar != null) rows.AddRange([.. open, new(Op.IfNumberNot, g, k), new(Op.ShowMessage, Message(c, b, jar), 0)]);
                    if (k > 1 && wrong is { } w) rows.AddRange([.. open, new(Op.IfNumberNot, g, k), new(Op.SetStageIfRunning, b.Q.FormKey, w)]);
                    if (k > 1) rows.AddRange([.. open, new(Op.IfNumberNot, g, k), new(Op.SetNumber, g, 0)]);
                    if (k == parts.Count) rows.AddRange([new(Op.IfStageDone, b.Q.FormKey, sp), new(Op.IfNumberIs, g, k), new(Op.SetStageIfRunning, b.Q.FormKey, ss)]);
                    var se = new ScriptEntry { Name = AliasScript };
                    se.Properties.AddRange(Arrays(rows));
                    se.Properties.Add(QuestKit.Int("On", AliasOnActivate));
                    AddAliasScript(c, b, parts[k - 1], se, id);
                }
                b.Labels.Add($"trigger={id}|sequence|{string.Join(",", parts.Select(x => x.Id))}|{wrong ?? -1}|{sp}|{ss}|");
                continue;
            }
            var pre = I(t, "prerequisite"); var sets = I(t, "sets");
            if (PlayerTriggers.TryGetValue(kind, out var onP))
            {
                // the player's sleep, first theft or a timer of game hours: ARG_AliasEffects on an alias of the player of its
                // own (as the Dark Brotherhood's visit waits on the sleep; OnItemAdded with Items Stolen risen, as TGRNTPlayer; a game-time update),
                // its rows the stage set from its prerequisite; a timer's clock is started by its prerequisite stage
                var pa = new QuestAlias { ID = c.Ids.Alias(b.Qid, $"player:{id}"), Type = QuestAlias.TypeEnum.Reference, Name = $"player:{id}" };
                pa.ForcedReference.SetTo(Player);
                b.Q.Aliases.Add(pa);
                var pe = new ScriptEntry { Name = AliasScript };
                pe.Properties.AddRange(Arrays([new Row(Op.IfStageDone, b.Q.FormKey, pre), new Row(Op.SetStageIfRunning, b.Q.FormKey, sets)]));
                pe.Properties.Add(QuestKit.Int("On", onP));
                var hours = "";
                if (kind == "timer")
                {
                    var h = (float)t.GetProperty("hours").GetDouble();
                    if (h <= 0) throw c.No("trigger", $"{id}: a timer of {h} hours");
                    pe.Properties.Add(new ScriptFloatProperty { Name = "Hours", Data = h });
                    Add(b.Own, pre, new Row(Op.StartTimer, b.Q.FormKey, pa.ID));
                    hours = $"hours={h}|";
                }
                b.AliasScripts[pa.ID] = [pe];
                b.Labels.Add($"trigger={id}|{kind}|player|{hours}{pre}|{sets}|");
                continue;
            }
            if (kind == "quest_stage")
            {
                var other = S(t, "quest");
                if (!c.Quests.TryGetValue(other, out var o)) throw c.No("trigger", $"{id}: {other} is not built from a form, so its stage cannot move this quest");
                Add(o.From, I(t, "quest_stage"), new Row(Op.IfStageDone, b.Q.FormKey, pre), new Row(Op.SetStageIfRunning, b.Q.FormKey, sets));
                b.Labels.Add($"trigger={id}|quest_stage|{other}|{I(t, "quest_stage")}|{pre}|{sets}|");
                continue;
            }
            var r = RefOf(c, b, S(t, "ref"), $"trigger {id}");
            if (kind == "yield")
            {
                // a fight's yield: the fight quest of its own (FightQuest), started by the stage's fight_to_yield
                var yr = RefOf(c, b, S(t, "ref"), $"trigger {id}");
                if (!yr.Npc) throw c.No("trigger", $"{id}: only a person yields");
                var fs = A(b.F, "stages").Where(st => A(st, "results").Any(x => S(x, "do") == "fight_to_yield" && S(x, "ref") == yr.Id)).Select(st => I(st, "number")).ToList();
                if (fs.Count != 1) throw c.No("trigger", $"{id}: {fs.Count} stages start a fight with {yr.Id}, not one");
                if (I(t, "prerequisite") != fs[0]) throw c.No("trigger", $"{id}: the yield's prerequisite is not the stage that starts the fight ({fs[0]})");
                FightQuest(c, b, yr, fs[0], I(t, "prerequisite"), I(t, "sets"));
                b.Labels.Add($"trigger={id}|yield|{yr.Id}|{I(t, "prerequisite")}|{I(t, "sets")}|");
                continue;
            }
            if (kind == "enter")
            {
                // the player coming into a room through its way in, each time, within the trigger's hours: a trigger box
                // of the form (on defaultSetStageTRIG's base, as an arrival's) whose alias carries ARG_AliasEntryEffects;
                // its rows set the stage while the quest stands at the prerequisite and the hour is one of `hours` (a
                // hall's court: the next hearing starts when the player comes in in its hours)
                if (r.Kind != "marker" || r.Base != ZoneBase || !r.Fresh) throw c.No("trigger", $"{id}: an entry is a marker of the form on defaultSetStageTRIG ({ZoneBase}), placed by the form");
                var hrs = A(t, "hours").Select(x => x.GetInt32()).ToList();
                if (hrs.Count < 2 || hrs.Count % 2 != 0) throw c.No("trigger", $"{id}: hours are runs [from, to, from, to ...]");
                var mask = 0;
                for (var k = 0; k < hrs.Count; k += 2)
                    for (var hh = 0; hh < (hrs[k + 1] > hrs[k] ? hrs[k + 1] - hrs[k] : hrs[k + 1] + 24 - hrs[k]); hh++) mask |= 1 << ((hrs[k] + hh) % 24);
                var ebox = Overrides.Placed(c.Mod, r.Placed) as PlacedObject ?? throw c.No("trigger", $"{id}: {r.Id} is not a placed object of ours");
                ebox.Primitive = new PlacedPrimitive { Type = PlacedPrimitive.TypeEnum.Box, Bounds = Box(), Color = System.Drawing.Color.FromArgb(0, 204, 76, 51), Unknown = 0.15f };
                var ee = new ScriptEntry { Name = EntryScript };
                ee.Properties.AddRange(Arrays([new Row(Op.IfStageDone, b.Q.FormKey, pre), new Row(Op.IfStageAtMost, b.Q.FormKey, pre),
                    new Row(Op.IfHourIn, FormKey.Null, mask), new Row(Op.SetStageIfRunning, b.Q.FormKey, sets)]));
                ee.Properties.Add(QuestKit.Int("On", AliasOnEnter));
                AddAliasScript(c, b, r, ee, id);
                b.Labels.Add($"trigger={id}|enter|{r.Id}|{string.Join(",", hrs)}|{pre}|{sets}|");
                continue;
            }
            if (kind == "arrive")
            {
                // the player arriving at a place: a trigger box there (Skyrim.esm's defaultSetStageTRIG, 288 of its 330
                // set-stage boxes), vanilla's set-stage trigger script on the box itself with this quest, the stage and
                // its prerequisite; the box is the ref (a marker of the form on that base), made by the form
                if (r.Kind != "marker" || r.Base != ZoneBase || !r.Fresh) throw c.No("trigger", $"{id}: an arrival is a marker of the form on defaultSetStageTRIG ({ZoneBase}), placed by the form");
                if (t.TryGetProperty("until", out _)) throw c.No("trigger", $"{id}: an arrival has no until");
                var box = Overrides.Placed(c.Mod, r.Placed) as PlacedObject ?? throw c.No("trigger", $"{id}: {r.Id} is not a placed object of ours");
                if (box.VirtualMachineAdapter?.Scripts.Count > 0) throw c.No("trigger", $"{id}: {r.Id} is already the box of another arrival");
                box.Primitive = new PlacedPrimitive { Type = PlacedPrimitive.TypeEnum.Box, Bounds = Box(), Color = System.Drawing.Color.FromArgb(0, 204, 76, 51), Unknown = 0.15f };
                box.VirtualMachineAdapter = new VirtualMachineAdapter();
                box.VirtualMachineAdapter.Scripts.Add(QuestKit.Script(ZoneScript, QuestKit.Obj("myQuest", b.Q.FormKey), QuestKit.Int("stage", sets), QuestKit.Int("prereqStageOPT", pre)));
                b.Labels.Add($"trigger={id}|{kind}|{r.Id}|{pre}|{sets}|");
                continue;
            }
            // takes of one thing, or deaths of one person, that set one stage from several stages are one script, from the
            // lowest of them (a later one is reached through it: the script's prerequisite is then done)
            int? until = t.TryGetProperty("until", out var ut) ? ut.GetInt32() : null;
            var untilLabel = until is { } u0 ? $"until={u0}|" : "";
            if (kind is "take" or "death" && A(b.F, "triggers").Any(o => S(o, "kind") == kind && S(o, "ref") == r.Id && I(o, "sets") == sets && I(o, "prerequisite") < pre
                && (o.TryGetProperty("until", out var ou) ? ou.GetInt32() : (int?)null) == until))
            {
                b.Labels.Add($"trigger={id}|{kind}|{r.Id}|{untilLabel}{pre}|{sets}|{(B(t, "choice") ? "choice" : "")}");
                continue;
            }
            // a door or a container the player opens (picked, keyed or already unlocked): ARG_AliasEffects on OnOpen, which a locked
            // door does not raise when the player only tries it, as OnActivate would; the rows guard the prerequisite,
            // an until and the stage
            if (kind == "open")
            {
                if (r.Kind == "thing" ? !IsContainer(c.Mods.Append(c.Mod), r.Base) : r.Kind != "door") throw c.No("trigger", $"{id}: only a door or a container is opened");
                var oe = new ScriptEntry { Name = AliasScript };
                var rows = new List<Row> { new(Op.IfStageDone, b.Q.FormKey, pre) };
                if (until is { } uo)
                {
                    if (uo <= pre) throw c.No("trigger", $"{id}: its until {uo} is not after its prerequisite {pre}");
                    rows.Add(new Row(Op.IfStageAtMost, b.Q.FormKey, uo - 1));
                }
                rows.Add(new Row(Op.SetStageIfRunning, b.Q.FormKey, sets));
                oe.Properties.AddRange(Arrays(rows));
                oe.Properties.Add(QuestKit.Int("On", AliasOnOpen));
                AddAliasScript(c, b, r, oe, id);
                b.Labels.Add($"trigger={id}|{kind}|{r.Id}|{untilLabel}{pre}|{sets}|{(B(t, "choice") ? "choice" : "")}");
                continue;
            }
            // a take, use or death with an `until`: it moves the quest only while the quest's stage is below that stage
            // (ARG_AliasEffects on the event vanilla's script for the kind hooks: IfStageDone the prerequisite,
            // IfStageAtMost until - 1, then the stage, set while the quest runs)
            if (until is { } u)
            {
                if (u <= pre) throw c.No("trigger", $"{id}: its until {u} is not after its prerequisite {pre}");
                var on = kind switch
                {
                    "death" => r.Npc ? 0 : throw c.No("trigger", $"{id}: only a person dies"),
                    "take" => r.Kind == "thing" ? (Plant(r) ? AliasOnActivate : AliasOnTake) : throw c.No("trigger", $"{id}: only a thing is taken"),
                    "use" => r.Created ? throw c.No("trigger", $"{id}: a thing made in a container is taken, not used")
                        : c.Mods.Any(m => m.Books.Any(x => x.FormKey == r.Base)) ? AliasOnRead : AliasOnActivate,
                    _ => throw c.No("vocabulary", $"no trigger kind {kind}"),
                };
                var ue = new ScriptEntry { Name = AliasScript };
                // a taking in someone's sight (`seen`): the same event moves the quest to another stage while that person
                // detects the player; its rows come first, and the stage they set closes the plain take's
                var rows = new List<Row>(); var seenLabel = "";
                if (t.TryGetProperty("seen", out var sight))
                {
                    var by = b.Refs[S(sight, "by")]; int su = I(sight, "until"), ss = I(sight, "sets");
                    if (kind != "take" || !by.Npc) throw c.No("trigger", $"{id}: only a thing is taken in a person's sight");
                    if (su <= pre || ss < u) throw c.No("trigger", $"{id}: in sight it sets {ss} until {su}, which leaves the plain take (until {u}) open after it");
                    rows.AddRange([new(Op.IfStageDone, b.Q.FormKey, pre), new(Op.IfStageAtMost, b.Q.FormKey, su - 1), new(Op.IfSeenBy, by.Placed, 0), new(Op.SetStageIfRunning, b.Q.FormKey, ss)]);
                    seenLabel = $"seen={by.Id}~{ss}~{su}|";
                }
                rows.AddRange([new(Op.IfStageDone, b.Q.FormKey, pre), new(Op.IfStageAtMost, b.Q.FormKey, u - 1), new(Op.SetStageIfRunning, b.Q.FormKey, sets)]);
                ue.Properties.AddRange(Arrays(rows));
                if (on != 0) ue.Properties.Add(QuestKit.Int("On", on));
                AddAliasScript(c, b, r, ue, id);
                b.Labels.Add($"trigger={id}|{kind}|{r.Id}|{untilLabel}{seenLabel}{pre}|{sets}|{(B(t, "choice") ? "choice" : "")}");
                continue;
            }
            if (t.TryGetProperty("seen", out _)) throw c.No("trigger", $"{id}: a taking in sight states the plain take's `until`");
            ScriptEntry s = kind switch
            {
                // a thing picked from a plant is taken when the player harvests the plant: its activation
                "take" => r.Kind != "thing" ? throw c.No("trigger", $"{id}: only a thing is taken")
                    : Plant(r) ? QuestKit.Script(UseScript, QuestKit.Int("stage", sets), QuestKit.Int("prereqStageOPT", pre), QuestKit.Int("TriggerType", 0))
                    : QuestKit.Script(TakeScript, QuestKit.Obj("myQST", b.Q.FormKey), QuestKit.Int("preReqStage", pre), QuestKit.Int("StageToSet", sets)),
                "use" => r.Created ? throw c.No("trigger", $"{id}: a thing made in a container is taken, not used")
                    : c.Mods.Any(m => m.Books.Any(x => x.FormKey == r.Base)) ? QuestKit.Script(ReadScript, QuestKit.Int("preReqStage", pre), QuestKit.Int("StageToSet", sets))
                    : QuestKit.Script(UseScript, QuestKit.Int("stage", sets), QuestKit.Int("prereqStageOPT", pre), QuestKit.Int("TriggerType", 0)),
                "death" => r.Npc ? QuestKit.OnDeath(b.Q, pre, sets) : throw c.No("trigger", $"{id}: only a person dies"),
                _ => throw c.No("vocabulary", $"no trigger kind {kind}"),
            };
            if (kind == "take" && b.AliasScripts.TryGetValue(r.Alias, out var have) && have.Any(x => x.Name == TakeScript) && !r.Created
                && Overrides.Placed(c.Mod, r.Placed) is PlacedObject po && r.Fresh)
            {
                // a second take of a placed thing from another stage: vanilla's reference script, on the thing itself
                po.VirtualMachineAdapter ??= new VirtualMachineAdapter();
                if (po.VirtualMachineAdapter.Scripts.Any(x => x.Name == TakeRefScript)) throw c.No("trigger", $"{id}: {r.Id} is taken from three stages");
                po.VirtualMachineAdapter.Scripts.Add(QuestKit.Script(TakeRefScript, QuestKit.Obj("myQST", b.Q.FormKey), QuestKit.Int("preReqStage", pre), QuestKit.Int("StageToSet", sets)));
            }
            else AddAliasScript(c, b, r, s, id);
            b.Labels.Add($"trigger={id}|{kind}|{r.Id}|{pre}|{sets}|{(B(t, "choice") ? "choice" : "")}");
        }
        // a death trigger open from the start: a death before the quest began moves it as it starts (the start check)
        foreach (var t in A(b.F, "triggers").Where(t => S(t, "kind") == "death" && I(t, "prerequisite") == b.Start))
            Add(b.Own, b.Start, new Row(Op.FailIfDead, b.Refs[S(t, "ref")].Placed, I(t, "sets")));
        // who must live, outside the mortal watch: vanilla's death script sets the failed ending from any stage; within a
        // window, ARG_AliasEffects with the window's guards
        foreach (var m in A(b.F, "must_live"))
        {
            if (B(m, "main_message")) { if (b.Kind == "minor") throw c.No("main-message", $"{S(m, "ref")}: a minor quest's death shows no message"); continue; }
            var r = b.Refs[S(m, "ref")];
            if (!m.TryGetProperty("from", out _) && !m.TryGetProperty("to", out _))
                AddAliasScript(c, b, r, QuestKit.OnDeath(b.Q, -1, I(m, "fail_stage")), $"must live {r.Id}");
            else
            {
                var e = new ScriptEntry { Name = AliasScript };
                e.Properties.AddRange(Arrays([.. Window(b.Q.FormKey, m), new Row(Op.SetStageIfRunning, b.Q.FormKey, I(m, "fail_stage"))]));
                AddAliasScript(c, b, r, e, $"must live {r.Id}");
            }
        }
    }
    /// Whether a who-must-live row's window (from, to; either may be left out) holds the stage.
    static bool Within(JsonElement m, int stage) =>
        (!m.TryGetProperty("from", out var f) || stage >= f.GetInt32()) && (!m.TryGetProperty("to", out var t) || stage <= t.GetInt32());
    /// The guards of a who-must-live window: the next row runs only from its first stage up to its last.
    static List<Row> Window(FormKey q, JsonElement m)
    {
        var l = new List<Row>();
        if (m.TryGetProperty("from", out var f)) l.Add(new Row(Op.IfStageDone, q, f.GetInt32()));
        if (m.TryGetProperty("to", out var t)) l.Add(new Row(Op.IfStageAtMost, q, t.GetInt32()));
        return l;
    }
    static void AddAliasScript(Ctx c, Built b, Ref r, ScriptEntry s, string what)
    {
        if (!b.AliasScripts.TryGetValue(r.Alias, out var l)) b.AliasScripts[r.Alias] = l = [];
        if (l.Any(x => x.Name == s.Name)) throw c.No("trigger", $"{what}: {r.Id} already carries {s.Name} (one trigger of a kind per ref)");
        l.Add(s);
    }

    // ---- the places: an interior the form names otherwise than the load order's winning cell is named so in our plugin
    // (what the player reads on its doors and its loading screen); a place outdoors keeps its map markers' names
    static void Places(Ctx c, Built b)
    {
        if (!b.F.TryGetProperty("places", out var places)) return;
        foreach (var pl in places.EnumerateObject())
        {
            if (!B(pl.Value, "interior")) continue;
            var key = FormKey.Factory(pl.Name); var name = S(pl.Value, "name");
            // one cell, one name: a cell two quests name takes one neutral name true of all of it, in both records
            if (c.CellNames.TryGetValue(key, out var had) && had.Name != name)
                throw c.No("place", $"cell {pl.Name} is \"{name}\" here and \"{had.Name}\" in {had.Quest}: give both records one name for it");
            c.CellNames.TryAdd(key, (c.Q, name));
            var win = c.Placed.TryGetCell(key, out var w) ? w.rec : throw c.No("place", $"{pl.Name} is no cell of the load order");
            var mine = c.Mod.Cells.Records.SelectMany(x => x.SubBlocks).SelectMany(x => x.Cells).FirstOrDefault(x => x.FormKey == key);
            var now = mine?.Name?.String ?? win.Name?.String;
            // the census's own name with its settlement after it ("House, Lilmoth") is how the paper game tells places
            // apart; the cell keeps its name. A name of its own (a record's placeName) is written
            if (now == name || (now != null && name.StartsWith(now + ", ", StringComparison.Ordinal))) continue;
            Overrides.Interior(c.Mod, c.Mods, key).Name = name;
            Console.WriteLine($"questform {c.Q}: cell {key} named \"{name}\" (was \"{now}\")");
        }
    }

    // ---- the mortal watch: one always-running quest holding every person a main or faction quest cannot go on without
    static void Watch(Ctx c)
    {
        var rows = c.Quests.Values.SelectMany(b => A(b.F, "must_live").Where(m => B(m, "main_message")).Select(m => (b, m)))
            .OrderBy(x => x.b.Qid, StringComparer.Ordinal).ThenBy(x => S(x.m, "ref"), StringComparer.Ordinal).ToList();
        if (rows.Count == 0) return;
        var w = new Quest(c.Key("watch"), SkyrimRelease.SkyrimSE)
        {
            EditorID = WatchId, Priority = 0, Type = Mutagen.Bethesda.Skyrim.Quest.TypeEnum.None,
            Flags = Mutagen.Bethesda.Skyrim.Quest.Flag.StartGameEnabled | Mutagen.Bethesda.Skyrim.Quest.Flag.RunOnce,
        };
        c.Mod.Quests.Add(w);
        var vm = new QuestAdapter();
        foreach (var (b, m) in rows)
        {
            c.Q = b.Qid; c.Cur = b;
            var r = b.Refs[S(m, "ref")];
            var id = c.Ids.Alias("watch", $"{b.Qid}|{r.Id}");
            var msg = c.Key("watchmsg:" + b.Kind);
            if (!c.Mod.Messages.Any(x => x.FormKey == msg))
                c.Mod.Messages.Add(new Message(msg, SkyrimRelease.SkyrimSE)
                {
                    EditorID = b.Kind == "main" ? "ARG_MortalWatchMain" : "ARG_MortalWatchFaction",
                    Description = b.Kind == "main" ? MainMessage : FactionMessage, Flags = Mutagen.Bethesda.Skyrim.Message.Flag.MessageBox,
                });
            var a = new QuestAlias { ID = id, Type = QuestAlias.TypeEnum.Reference, Name = $"{b.Qid}|{r.Id}", Flags = QuestAlias.Flag.AllowDisabled | QuestAlias.Flag.Optional };
            a.ForcedReference.SetTo(r.Placed);
            w.Aliases.Add(a);
            var s = new ScriptEntry { Name = AliasScript };
            s.Properties.AddRange(Arrays([new Row(Op.IfQuestOpen, b.Q.FormKey, 0), .. Window(b.Q.FormKey, m), new Row(Op.ShowMessage, msg, 0),
                .. Window(b.Q.FormKey, m), new Row(Op.SetStageIfRunning, b.Q.FormKey, I(m, "fail_stage"))]));
            if (So(m, "message") is { } given && given != (b.Kind == "main" ? MainMessage : FactionMessage)) throw c.No("message", $"{r.Id}: the death message is the {b.Kind} quests' own, not the form's");
            var f = new QuestFragmentAlias { Property = new ScriptObjectProperty { Name = "", Object = new FormLink<ISkyrimMajorRecordGetter>(w.FormKey), Alias = (short)id } };
            f.Scripts.Add(s);
            vm.Aliases.Add(f);
        }
        w.VirtualMachineAdapter = vm;
    }

    static readonly HashSet<int> Guards = [Op.IfStageDone, Op.IfQuestOpen, Op.IfStageAtMost, Op.IfHolds, Op.IfChoice, Op.IfMadePotion, Op.IfAlive];

    /// A stage's own set_stage (with the guards standing before it; a choice's buttons excepted) moved after every other
    /// row of the stage, in order:
    /// SetStage runs the next stage's rows at once, so every row of this stage (another quest moved by it, an item given)
    /// must have run before the quest moves on.
    public static List<Row> OnwardLast(List<Row> rows)
    {
        var rest = new List<Row>(); var onward = new List<Row>(); var held = new List<Row>();
        foreach (var r in rows)
        {
            if (Guards.Contains(r.Op)) { held.Add(r); continue; }
            // a choice's buttons stay with the choice they answer
            var to = r.Op == Op.SetStage && !held.Any(h => h.Op == Op.IfChoice) ? onward : rest;
            to.AddRange(held); held.Clear();
            to.Add(r);
        }
        return [.. rest, .. held, .. onward];
    }

    // ---- the quest's script: every stage's rows in three arrays, a fragment per stage that has rows
    static void Finish(Ctx c, Built b)
    {
        var rows = new List<Row>(); var stages = new List<int>(); var from = new List<int>(); var to = new List<int>();
        foreach (var s in b.Q.Stages.Select(s => (int)s.Index).OrderBy(x => x))
        {
            var mine = b.Own.GetValueOrDefault(s) ?? [];
            // the start check first, then the stage's results and objectives, then others' rows, then the ending's
            // closing rows, then the stage's own onward moves; Stop is always the last row
            var all = OnwardLast(mine.Where(r => r.Op == Op.FailIfDead).Concat(mine.Where(r => r.Op != Op.FailIfDead))
                .Concat(b.From.GetValueOrDefault(s) ?? []).Concat(b.Tail.GetValueOrDefault(s) ?? []).ToList());
            if (b.Endings.Contains(s)) all.Add(new Row(Op.StopQuest, FormKey.Null, 0));
            if (all.Count == 0) continue;
            stages.Add(s); from.Add(rows.Count); rows.AddRange(all); to.Add(rows.Count);
        }
        foreach (var s in b.From.Keys.Concat(b.Own.Keys).Concat(b.Tail.Keys)) if (!b.Q.Stages.Any(x => x.Index == s)) throw c.No("stages-exist", $"rows for stage {s}, which is not a stage");
        // counted as rules.built_rows (the form's own rows) and check_set (with the rows other forms add) count them
        var added = b.From.Values.Sum(l => l.Count);
        if (rows.Count - added > MaxRows) throw c.No("result-limits", $"the stages hold {rows.Count - added} rows once built, over {MaxRows}");
        if (rows.Count > MaxRows) throw c.No("result-limits", $"its stages hold {rows.Count} rows once built with the rows other forms add, over {MaxRows}");
        var script = new ScriptEntry { Name = StagesScript };
        script.Properties.AddRange(Arrays(rows));
        script.Properties.Add(new ScriptIntListProperty { Name = "Stages", Data = stages.ToExtendedList() });
        script.Properties.Add(new ScriptIntListProperty { Name = "StageFrom", Data = from.ToExtendedList() });
        script.Properties.Add(new ScriptIntListProperty { Name = "StageTo", Data = to.ToExtendedList() });
        script.Properties.Add(new ScriptStringProperty { Name = "QuestId", Data = b.Qid });
        script.Properties.Add(new ScriptStringProperty { Name = "Kind", Data = b.Kind });
        script.Properties.Add(new ScriptStringListProperty { Name = "Labels", Data = b.Labels.ToExtendedList() });
        var vm = new QuestAdapter { FileName = StagesScript, Scripts = { script } };
        foreach (var s in stages) vm.Fragments.Add(new QuestScriptFragment { Stage = (ushort)s, StageIndex = 0, ScriptName = StagesScript, FragmentName = $"Fragment_{s}" });
        foreach (var (alias, scripts) in b.AliasScripts.OrderBy(x => x.Key))
        {
            var f = new QuestFragmentAlias { Property = new ScriptObjectProperty { Name = "", Object = new FormLink<ISkyrimMajorRecordGetter>(b.Q.FormKey), Alias = (short)alias } };
            f.Scripts.AddRange(scripts);
            vm.Aliases.Add(f);
        }
        b.Q.VirtualMachineAdapter = vm;
    }

    static Dictionary<string, string>? _names;   // person id -> the name the game shows, every place's people source

    /// The rows that record each person of our places whose name a line says (SetNumber of ARG_Heard_<person> to 1): the
    /// global is the place talk's (ArgoniaScenes.esp), found in the load order, in this plugin, or made here when the
    /// talk is built into this same plugin (Talk.Place, the same form id key).
    static IEnumerable<Row> HeardRows(Ctx c, string text)
    {
        if (_names == null)
        {
            _names = new(StringComparer.Ordinal);
            var dir = Path.Combine("newworld", "sources", "people");
            foreach (var f in Directory.Exists(dir) ? Directory.GetFiles(dir, "*.json") : [])
                foreach (var kv in Talk.PeopleNames(Path.Combine("newworld", "story", "talk"), Path.GetFileNameWithoutExtension(f))) _names[kv.Key] = kv.Value;
        }
        foreach (var (pid, name) in _names.OrderBy(k => k.Key, StringComparer.Ordinal))
        {
            if (!Talk.Says(text, name)) continue;
            var edid = "ARG_Heard_" + Slug(pid);
            var g = c.Mods.SelectMany(m => m.Globals).LastOrDefault(x => x.EditorID == edid)?.FormKey
                    ?? c.Mod.Globals.FirstOrDefault(x => x.EditorID == edid)?.FormKey;
            if (g == null)
            {
                var fk = new FormKey(c.Mod.ModKey, c.Ids.Take("questform", "talk:heard:" + pid));
                c.Mod.Globals.Add(new GlobalShort(fk, SkyrimRelease.SkyrimSE) { EditorID = edid, Data = 0 });
                g = fk;
            }
            yield return new Row(24, g.Value, 1);
        }
    }

    public static IEnumerable<ScriptProperty> Arrays(List<Row> rows) =>
    [
        new ScriptIntListProperty { Name = "Op", Data = rows.Select(r => r.Op).ToExtendedList() },
        new ScriptObjectListProperty { Name = "What", Objects = rows.Select(r => new ScriptObjectProperty { Object = new FormLink<ISkyrimMajorRecordGetter>(r.What) }).ToExtendedList() },
        new ScriptFloatListProperty { Name = "Num", Data = rows.Select(r => r.Num).ToExtendedList() },
    ];
}

// Nobody is essential or protected (docs/research/skyrim/quest-form-engine-facts.md §3): at the end of the seed, every
// person of ours, every base a person placed in our plugin (the people of our places, whatever mod they were carried
// from) takes those flags from (through Use Base Data templates), and every alias of a quest of ours is cleared of both. questcheck's `mortal` reads it back.
static class Mortality
{
    const NpcConfiguration.Flag Both = NpcConfiguration.Flag.Essential | NpcConfiguration.Flag.Protected;
    const QuestAlias.Flag AliasBoth = QuestAlias.Flag.Essential | QuestAlias.Flag.Protected;
    /// The plugin whose placed people are ours to keep mortal: ours, which holds every person of our places, placed by
    /// us or carried into a place from a source mod.
    public static bool Watched(ModKey m, ModKey ours) => m == ours;

    /// The record each placed person of the watched plugins takes Essential and Protected from: its base, or through a
    /// template with Use Base Data, the end of that chain.
    public static IEnumerable<FormKey> Holders(Func<FormKey, INpcGetter?> npc, IEnumerable<FormKey> bases)
    {
        foreach (var b in bases.Distinct())
        {
            var k = b; var guard = 0;
            while (npc(k) is { } n && n.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.BaseData) && !n.Template.IsNull && guard++ < 16)
                k = n.Template.FormKey;
            if (npc(k) != null) yield return k;
        }
    }

    public static void Clear(SkyrimMod mod, List<ISkyrimModGetter> mods)
    {
        var winners = Survey.Winners<INpcGetter>(mods);
        INpcGetter? Npc(FormKey k) => (INpcGetter?)mod.Npcs.FirstOrDefault(n => n.FormKey == k) ?? (winners.TryGetValue(k, out var w) ? w.rec : null);
        var bases = mods.Append(mod).SelectMany(m => m.EnumerateMajorRecords<IPlacedNpcGetter>().Where(r => Watched(r.FormKey.ModKey, mod.ModKey)).Select(r => r.Base.FormKey))
            .Concat(mod.Npcs.Select(n => n.FormKey));
        int npcs = 0, aliases = 0;
        foreach (var k in Holders(Npc, bases).Distinct())
        {
            var n = Npc(k)!;
            if ((n.Configuration.Flags & Both) == 0) continue;
            var mine = mod.Npcs.FirstOrDefault(x => x.FormKey == k);
            if (mine == null) { mine = (Npc)n.DeepCopy(); mod.Npcs.Add(mine); }
            mine.Configuration.Flags &= ~Both;
            npcs++;
        }
        foreach (var q in mod.Quests.Where(q => q.FormKey.ModKey == mod.ModKey && !QuestForm.IsFight(q)))   // a fight to a yield's own alias stays Essential
            foreach (var a in q.Aliases.Where(a => a.Flags is { } f && (f & AliasBoth) != 0)) { a.Flags &= ~AliasBoth; aliases++; }
        Console.WriteLine($"mortality: {npcs} people's bases and {aliases} aliases cleared of Essential and Protected");
    }
}
