using System.Text.Json;
using System.Text.Json.Nodes;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

// `questform --selftest`: the generic builder's refusals, proved off game on hand-made forms. The load order is one small
// plugin made here (one interior cell with one persistent person); no game data is read. Each case builds its forms with
// QuestForm.Build into an empty plugin and names the rule it must be refused by; the control case builds clean.
static class QuestFormTest
{
    const string BaseForm = """
    {"version":1,
     "quest":{"id":"quest.t.a","editor_id":"ARG_T_A","name":"Test","kind":"minor","start":{"by":"game","stage":10}},
     "stages":[{"number":10,"shown":true,"journal":"Start.","ending":"none","results":[]},
               {"number":20,"shown":true,"journal":"End.","ending":"completed","results":[]}],
     "objectives":[],
     "refs":[{"id":"p","kind":"person","enabled":true,"placement":{"existing":"PERSON"}}],
     "lines":[{"id":"l","speaker":"p","kind":"topic","prompt":"Hello.","text":"Hello.","written":true,"conditions":[],"results":[],
               "first_stage":10,"last_stage":10,"answers":[]}],
     "triggers":[],"must_live":[]}
    """;

    public static int Run(string[] a)
    {
        if (a.Length != 1 || a[0] != "--selftest") { Console.Error.WriteLine("questform --selftest"); return 2; }
        var ids = Path.GetTempFileName();
        try
        {
            File.WriteAllText(ids, "{\"blocks\":{\"questform\":\"0x800000-0x8FFFFF\"},\"ids\":{}}");
            return Cases(ids);
        }
        finally { File.Delete(ids); }
    }

    static int Cases(string idsPath)
    {
        var bad = 0;
        // responses: whole sentences packed within QuestForm.Pack, a long sentence never cut
        {
            var s40 = new string('a', 39) + ".";
            var p = QuestForm.Pieces($"{s40} {s40} {s40} {s40}");
            var longOne = new string('b', 139) + "."; // 140: within 150, stands whole
            var q = QuestForm.Pieces($"{s40} {longOne} {s40}");
            if (p.Count != 2 || p.Any(x => x.Length > QuestForm.Pack) || q.Count != 3 || q[1] != longOne)
            { Console.WriteLine($"FAIL pieces: {string.Join(" | ", p.Select(x => x.Length))} / {string.Join(" | ", q.Select(x => x.Length))}"); bad++; }
            else Console.WriteLine("ok pieces: packed within 120, a long sentence whole");
            var w = string.Join(" ", Enumerable.Repeat("word", 12));
            var comma = QuestForm.Pieces($"{w}, {w}, {w}, {w}, {w}, {w}.");
            var plain = QuestForm.Pieces($"{w} {w} {w} {w} {w} {w}.");
            if (comma.Count < 2 || plain.Count < 2 || comma.Concat(plain).Any(x => x.Length > QuestForm.SentenceMax || x.StartsWith(' ') || x.EndsWith(' ')) || !comma[0].EndsWith(",") || string.Join(" ", plain) != $"{w} {w} {w} {w} {w} {w}.")
            { Console.WriteLine("FAIL pieces split"); bad++; }
            else Console.WriteLine("ok pieces: a long sentence split at a comma or a space, no word cut");
        }
        // the held stay's read-back: Ignore Combat and the caged prisoner's interrupts, both required
        {
            var m0 = new SkyrimMod(ModKey.FromFileName("Held.esp"), SkyrimRelease.SkyrimSE);
            var cagedP = new Package(m0);
            dynamic dp = cagedP;
            dp.InterruptOverride = (dynamic)Enum.ToObject(typeof(Package).GetProperty("InterruptOverride")!.PropertyType, 3);
            dp.InterruptFlags = (dynamic)Enum.ToObject(typeof(Package).GetProperty("InterruptFlags")!.PropertyType, 0x10);
            var good = new Package(m0) { Flags = Package.Flag.IgnoreCombat, InterruptOverride = cagedP.InterruptOverride, InterruptFlags = cagedP.InterruptFlags };
            var noOverride = new Package(m0) { Flags = Package.Flag.IgnoreCombat };
            var noIgnore = new Package(m0) { InterruptOverride = cagedP.InterruptOverride, InterruptFlags = cagedP.InterruptFlags };
            if (QuestFormRead.HeldStayFault(good, cagedP) is not null || QuestFormRead.HeldStayFault(noOverride, cagedP) is null
                || QuestFormRead.HeldStayFault(noIgnore, cagedP) is null)
            { Console.WriteLine("FAIL held stay: the read-back does not require the caged prisoner's interrupts and Ignore Combat"); bad++; }
            else Console.WriteLine("ok held stay: Ignore Combat and the caged prisoner's interrupts required");
        }
        // the load order: one plugin with one interior cell holding one persistent person; its placed key goes into each form
        var fx = new SkyrimMod(ModKey.FromFileName("Fixture.esm"), SkyrimRelease.SkyrimSE);
        var npc = new Npc(fx) { EditorID = "FxBase" };
        fx.Npcs.Add(npc);
        var cell = new Cell(fx) { EditorID = "FxCell", Flags = Cell.Flag.IsInteriorCell };
        var placed = new PlacedNpc(fx) { Placement = new Placement { Position = new Noggog.P3Float(0, 0, 0) } };
        placed.Base.SetTo(npc);
        cell.Persistent.Add(placed);
        var block = new CellBlock { BlockNumber = (int)(cell.FormKey.ID % 10), GroupType = GroupTypeEnum.InteriorCellBlock };
        block.SubBlocks.Add(new CellSubBlock { BlockNumber = (int)(cell.FormKey.ID / 10 % 10), GroupType = GroupTypeEnum.InteriorCellSubBlock, Cells = { cell } });
        fx.Cells.Records.Add(block);
        var person = placed.FormKey.ToString();
        var spell = new Spell(fx) { EditorID = "FxSpell", Name = "Flicker" };
        fx.Spells.Add(spell);
        var faction = new Faction(fx) { EditorID = "FxFaction" };
        fx.Factions.Add(faction);
        var perk = new Perk(fx) { EditorID = "FxPerk" };
        fx.Perks.Add(perk);
        var mark = new PlacedObject(fx) { Placement = new Placement { Position = new Noggog.P3Float(0, 0, 0) } };
        cell.Persistent.Add(mark);
        var mark2 = new PlacedObject(fx) { Placement = new Placement { Position = new Noggog.P3Float(64, 0, 0) } };
        cell.Persistent.Add(mark2);
        var ingr = new Ingredient(fx) { EditorID = "FxIngr" };
        fx.Ingredients.Add(ingr);
        var food = new Ingestible(fx) { EditorID = "FxFood" };
        fx.Ingestibles.Add(food);
        string Recipe(string at, int n) => $$"""[{"do":"open_recipe","item":"{{food.FormKey}}","at":"{{at}}","needs":[{{string.Join(",", Enumerable.Range(0, n).Select(i => $$"""{"item":"{{ingr.FormKey}}","count":{{i + 1}}}"""))}}]}]""";
        string Teach(string w, string key) => $$"""[{"do":"{{w}}","spell":"{{key}}"}]""";

        JsonNode Form(Action<JsonNode>? tweak = null)
        {
            var f = JsonNode.Parse(BaseForm.Replace("PERSON", person))!;
            tweak?.Invoke(f);
            return f;
        }
        // rule null: the forms must build; else they must be refused by that rule
        void T(string name, string? rule, Action<SkyrimMod>? prep, params JsonNode[] forms)
        {
            string got;
            try
            {
                var mod = new SkyrimMod(ModKey.FromFileName("Argonia.esp"), SkyrimRelease.SkyrimSE);
                prep?.Invoke(mod);
                var list = forms.Select((f, i) => ($"case{i}.json", JsonDocument.Parse(f.ToJsonString()).RootElement)).ToList();
                QuestForm.Build(mod, [fx], list, FormIds.Load(idsPath));
                got = "built";
            }
            catch (QuestForm.Refused r) { got = r.Rule; }
            catch (Exception e) { got = "crash " + e.GetType().Name + ": " + e.Message; }
            var ok = got == (rule ?? "built");
            if (!ok) bad++;
            Console.WriteLine($"{(ok ? "PASS" : "FAIL")} {name}: expected {rule ?? "built"}, got {got}");
        }
        void R(string name, string? rule, Action<JsonNode> tweak, Action<SkyrimMod>? prep = null) => T(name, rule, prep, Form(tweak));

        R("control: a clean form builds", null, f => { });
        // a sequence (MN15's chime door): things struck in an order set a stage, a wrong strike another
        void Seq(JsonNode f, string refs)
        {
            f["refs"]!.AsArray().Add(JsonNode.Parse("{\"id\":\"c1\",\"kind\":\"thing\",\"enabled\":true,\"placement\":{\"existing\":\"" + mark.FormKey + "\"}}"));
            f["refs"]!.AsArray().Add(JsonNode.Parse("{\"id\":\"c2\",\"kind\":\"thing\",\"enabled\":true,\"placement\":{\"existing\":\"" + mark2.FormKey + "\"}}"));
            f["stages"]!.AsArray().Add(JsonNode.Parse("""{"number":15,"shown":true,"journal":"Wrong.","ending":"none","results":[]}"""));
            f["triggers"] = JsonNode.Parse("[{\"id\":\"s\",\"kind\":\"sequence\",\"refs\":" + refs + ",\"prerequisite\":10,\"sets\":20,\"wrong\":15}]");
        }
        R("a sequence of two things builds", null, f => Seq(f, """["c1","c2"]"""));
        R("a sequence of one thing twice", "trigger", f => Seq(f, """["c1","c1"]"""));
        R("a sequence struck on a person", "trigger", f => Seq(f, """["c1","p"]"""));
        R("no such result word", "vocabulary", f => f["stages"]![0]!["results"] = JsonNode.Parse("""[{"do":"conjure"}]"""));
        R("no such condition word", "vocabulary", f => f["lines"]![0]!["conditions"] = JsonNode.Parse("""[{"is":"wearing_green"}]"""));
        R("a start stage that is not a stage", "start", f => f["quest"]!["start"]!["stage"] = 15);
        T("two forms of one quest", "unique", null, Form(), Form());
        R("a quest whose editor id the plugin already holds", "editor-id", f => { }, mod =>
            mod.Quests.Add(new Quest(new FormKey(mod.ModKey, 0x900000), SkyrimRelease.SkyrimSE) { EditorID = "ARG_T_A" }));
        R("a result naming a ref not in the form", "refs-exist", f => f["stages"]![0]!["results"] = JsonNode.Parse("""[{"do":"switch_on","ref":"nobody"}]"""));
        R("speaker_hostile as a stage's result", "vocabulary", f => f["stages"]![0]!["results"] = JsonNode.Parse("""[{"do":"speaker_hostile"}]"""));
        R("not on number_compare", "vocabulary", f => f["lines"]![0]!["conditions"] = JsonNode.Parse("""[{"is":"number_compare","number":"n","op":">=","value":1,"not":true}]"""));
        R("a minor quest's who-must-live with main_message", "main-message", f =>
            f["must_live"] = JsonNode.Parse("""[{"ref":"p","fail_stage":20,"main_message":true}]"""));
        R("a must_live message that is not the kind's own", "message", f =>
        {
            f["quest"]!["kind"] = "main";
            f["must_live"] = JsonNode.Parse("""[{"ref":"p","fail_stage":20,"main_message":true,"message":"Some other words."}]""");
        });
        R("a placement with neither anchor nor container", "placement", f =>
            f["refs"]![0]!["placement"] = JsonNode.Parse("""{"base":{"kind":"existing_base","id":"00003B:Skyrim.esm"}}"""));
        R("a hostile existing person", "hostile", f => f["refs"]![0]!["hostile"] = true);
        R("a spell taught under our name", null, f => { f["names"] = JsonNode.Parse($$"""{"{{spell.FormKey}}":"Shadow"}""");
            f["stages"]![0]!["results"] = JsonNode.Parse(Teach("teach_spell", spell.FormKey.ToString())); });
        {   // a spell taught under its own name is the load order's spell itself: no copy of ours is made
            var own = new SkyrimMod(ModKey.FromFileName("Argonia.esp"), SkyrimRelease.SkyrimSE);
            var f = Form(f => { f["names"] = JsonNode.Parse($$"""{"{{spell.FormKey}}":"Flicker"}""");
                f["stages"]![0]!["results"] = JsonNode.Parse(Teach("teach_spell", spell.FormKey.ToString())); });
            string got;
            try { QuestForm.Build(own, [fx], [("own.json", JsonDocument.Parse(f.ToJsonString()).RootElement)], FormIds.Load(idsPath));
                  got = own.Spells.Count == 0 ? "built" : $"built with {own.Spells.Count} copies"; }
            catch (Exception e) { got = "crash " + e.Message; }
            if (got != "built") bad++;
            Console.WriteLine($"{(got == "built" ? "PASS" : "FAIL")} a spell taught under its own name: expected built, no copy, got {got}");
        }
        R("a spell taught with no name", "spell", f => f["stages"]![0]!["results"] = JsonNode.Parse(Teach("teach_spell", spell.FormKey.ToString())));
        R("a spell of no plugin", "form-key", f => { f["names"] = JsonNode.Parse("""{"000001:Nowhere.esm":"Shadow"}""");
            f["stages"]![0]!["results"] = JsonNode.Parse(Teach("forget_spell", "000001:Nowhere.esm")); });
        R("a group turned hostile that is a faction of ours", "faction", f =>
            f["stages"]![0]!["results"] = JsonNode.Parse("""[{"do":"make_enemy","faction":"faction.ours"}]"""));
        R("a faction of the load order turned hostile", null, f =>
            f["stages"]![0]!["results"] = JsonNode.Parse($$"""[{"do":"make_enemy","faction":"{{faction.FormKey}}"},{"do":"leave_faction","faction":"{{faction.FormKey}}"}]"""));
        R("a perk given under our name", null, f => { f["names"] = JsonNode.Parse($$"""{"{{perk.FormKey}}":"Quiet Step"}""");
            f["stages"]![0]!["results"] = JsonNode.Parse($$"""[{"do":"add_perk","perk":"{{perk.FormKey}}"},{"do":"remove_perk","perk":"{{perk.FormKey}}"}]"""); });
        R("a perk given with no name", "perk", f =>
            f["stages"]![0]!["results"] = JsonNode.Parse($$"""[{"do":"add_perk","perk":"{{perk.FormKey}}"}]"""));
        R("a perk of no plugin", "form-key", f => { f["names"] = JsonNode.Parse("""{"000001:Nowhere.esm":"Quiet Step"}""");
            f["stages"]![0]!["results"] = JsonNode.Parse("""[{"do":"add_perk","perk":"000001:Nowhere.esm"}]"""); });
        R("a marker put on the map", null, f => { ((JsonArray)f["refs"]!).Add(JsonNode.Parse($$$"""{"id":"m","kind":"marker","enabled":true,"placement":{"existing":"{{{mark.FormKey}}}"}}"""));
            f["stages"]![0]!["results"] = JsonNode.Parse("""[{"do":"mark_on_map","ref":"m"}]"""); });
        R("a person put on the map", "map-marker", f =>
            f["stages"]![0]!["results"] = JsonNode.Parse("""[{"do":"mark_on_map","ref":"p"}]"""));
        R("a bounty set on a faction of the load order", null, f =>
            f["stages"]![0]!["results"] = JsonNode.Parse($$"""[{"do":"set_bounty","faction":"{{faction.FormKey}}","amount":0}]"""));
        R("a bounty set on a faction of ours", "faction", f =>
            f["stages"]![0]!["results"] = JsonNode.Parse("""[{"do":"set_bounty","faction":"faction.ours","amount":100}]"""));
        R("a room made the player's", null, f =>
            f["stages"]![0]!["results"] = JsonNode.Parse($$"""[{"do":"own_room","cell":"{{cell.FormKey}}"}]"""));
        R("a room of no plugin", "form-key", f =>
            f["stages"]![0]!["results"] = JsonNode.Parse("""[{"do":"own_room","cell":"000001:Nowhere.esm"}]"""));
        R("a skill raised", null, f =>
            f["stages"]![0]!["results"] = JsonNode.Parse("""[{"do":"raise_skill","skill":"Sneak","by":5}]"""));
        R("a recipe opened at a cook pot", null, f => f["stages"]![0]!["results"] = JsonNode.Parse(Recipe("cookpot", 2)));
        R("a recipe opened at the forge, with six needs", null, f => f["stages"]![0]!["results"] = JsonNode.Parse(Recipe("forge", 6)));
        R("a recipe with seven needs", "recipe", f => f["stages"]![0]!["results"] = JsonNode.Parse(Recipe("forge", 7)));
        R("a recipe with no needs", "recipe", f => f["stages"]![0]!["results"] = JsonNode.Parse(Recipe("forge", 0)));
        R("a recipe at no bench", "recipe", f => f["stages"]![0]!["results"] = JsonNode.Parse(Recipe("anvil", 1)));
        R("a recipe opened by a line", "vocabulary", f => f["lines"]![0]!["results"] = JsonNode.Parse(Recipe("forge", 1)));
        R("an ingredient learned", null, f => f["stages"]![0]!["results"] = JsonNode.Parse($$"""[{"do":"learn_ingredient","item":"{{ingr.FormKey}}"}]"""));
        R("a food learned as an ingredient", "item", f => f["stages"]![0]!["results"] = JsonNode.Parse($$"""[{"do":"learn_ingredient","item":"{{food.FormKey}}"}]"""));
        {
            // a stage that moves on and also moves another quest: the other quest moves first (SetStage runs the next
            // stage's rows at once); a guarded onward move keeps its guard before it
            var other = FormKey.Factory("000ABC:Fixture.esm");
            QuestForm.Row R0(int op, int n) => new(op, FormKey.Null, n);
            var got = QuestForm.OnwardLast([R0(QuestForm.Op.SetStage, 30), new(QuestForm.Op.IfStageDone, other, 10),
                new(QuestForm.Op.SetStageIfRunning, other, 20), new(QuestForm.Op.IfHolds, other, 1), R0(QuestForm.Op.SetStage, 40), R0(QuestForm.Op.GiveGold, 5)]);
            var want = new[] { QuestForm.Op.IfStageDone, QuestForm.Op.SetStageIfRunning, QuestForm.Op.GiveGold, QuestForm.Op.SetStage, QuestForm.Op.IfHolds, QuestForm.Op.SetStage };
            var ok = got.Select(r => r.Op).SequenceEqual(want) && got[3].Num == 30 && got[5].Num == 40;
            // a choice's buttons stay where they answer it
            var ch = QuestForm.OnwardLast([R0(QuestForm.Op.ShowChoice, 0), R0(QuestForm.Op.IfChoice, 0), R0(QuestForm.Op.SetStage, 30), R0(QuestForm.Op.GiveGold, 5)]);
            ok &= ch.Select(r => r.Op).SequenceEqual(new[] { QuestForm.Op.ShowChoice, QuestForm.Op.IfChoice, QuestForm.Op.SetStage, QuestForm.Op.GiveGold });
            if (!ok) bad++;
            Console.WriteLine($"{(ok ? "PASS" : "FAIL")} a stage's own onward move runs after its other rows: {string.Join(",", got.Select(r => $"{r.Op}:{r.Num}"))}");
        }
        {
            // a speaks-first person's greeting reach: a person of the place the form uses as he stands leaves his post for a
            // player anywhere across his space, whether or not a load door leads to him; one the form places by a door
            // greets from where the player comes out of it; any other the form places, within the usual reach
            var cases = new (string, bool, float?, float)[] {
                ("a person of the place, no door", true, null, QuestForm.GreetFar),
                ("a person of the place by a near door", true, 120f, QuestForm.GreetFar),
                ("a person of the place by a far door", true, 900f, QuestForm.GreetFar),
                ("a placed person, no door", false, null, QuestForm.GreetReach),
                ("a placed person by a near door", false, 120f, QuestForm.GreetReach),
                ("a placed person by a door across a landing", false, 900f, 1200f),
                ("a placed person by a door beyond reach", false, 5000f, QuestForm.GreetFar) };
            foreach (var (name, existing, far, want) in cases)
            {
                var got = QuestForm.GreetRadius(existing, far);
                var ok = MathF.Abs(got - want) < 0.01f;
                if (!ok) bad++;
                Console.WriteLine($"{(ok ? "PASS" : "FAIL")} greeting reach, {name}: {got} (want {want})");
            }
        }
        {
            // a ghost who talks cannot be hurt, as its vanilla template cannot; one set as a foe can be
            const NpcConfiguration.Flag g = NpcConfiguration.Flag.IsGhost | NpcConfiguration.Flag.Female | NpcConfiguration.Flag.Respawn;
            var calm = QuestForm.PersonFlags(g, false);
            var foe = QuestForm.PersonFlags(g, true);
            var ok = calm == (NpcConfiguration.Flag.AutoCalcStats | NpcConfiguration.Flag.Female | NpcConfiguration.Flag.IsGhost)
                && foe == (NpcConfiguration.Flag.AutoCalcStats | NpcConfiguration.Flag.Female);
            if (!ok) bad++;
            Console.WriteLine($"{(ok ? "PASS" : "FAIL")} a ghost's flags: talks {calm}, foe {foe}");
        }
        Console.WriteLine(bad == 0 ? "questform selftest: PASS" : $"questform selftest: FAIL ({bad} wrong)");
        // a thing settles onto the first real surface beneath it: seated by hand on a bridge's logs it stays there; in the air
        // over bare ground it drops to the land; just under the land it comes up onto it
        foreach (var (name, hits, z, want) in new (string, (float, bool)[], float, float)[] {
            ("on a bridge", [(14.4f, true), (8f, false)], 21.5f, 21.5f),
            ("in the air over the ground", [(8f, false)], 200f, 8f),
            ("in the air over a bridge", [(14.4f, true), (8f, false)], 200f, 14.4f),
            ("just under the land", [(8f, false)], 5f, 8f) })
        {
            var got = QuestForm.Settle(hits, z);
            if (MathF.Abs(got - want) > 0.01f) { bad++; Console.WriteLine($"FAIL settle {name}: {got} (want {want})"); }
            else Console.WriteLine($"ok settle {name}: {got}");
        }
        return bad == 0 ? 0 : 1;
    }
}
