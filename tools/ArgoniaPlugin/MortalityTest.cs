using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

// `mortal --selftest`: the people of our places are kept mortal whatever source they were carried from, and the source mods' own
// worlds are left alone (Mortality.Watched is "placed in our plugin"). Hand-made plugins, no game data: Skyrim.esm, Black Marsh.esm
// (Black Marsh & Valenwood), Murkmire.esp (King of the Murkmire) each with one Essential and Protected person; ours places one of
// each in a place, and Black Marsh.esm also places a person of its own in its own world that no place of ours holds.
static class MortalityTest
{
    const NpcConfiguration.Flag Both = NpcConfiguration.Flag.Essential | NpcConfiguration.Flag.Protected;

    static Npc Person(SkyrimMod m, string edid)
    {
        var n = new Npc(m) { EditorID = edid };
        n.Configuration.Flags |= Both;
        m.Npcs.Add(n);
        return n;
    }

    static void Place(SkyrimMod m, Npc b)
    {
        var cell = new Cell(m) { EditorID = "Cell_" + b.EditorID, Flags = Cell.Flag.IsInteriorCell };
        var r = new PlacedNpc(m) { Placement = new Placement { Position = new Noggog.P3Float(0, 0, 0) } };
        r.Base.SetTo(b);
        cell.Persistent.Add(r);
        var block = new CellBlock { BlockNumber = (int)(cell.FormKey.ID % 10), GroupType = GroupTypeEnum.InteriorCellBlock };
        block.SubBlocks.Add(new CellSubBlock { BlockNumber = (int)(cell.FormKey.ID / 10 % 10), GroupType = GroupTypeEnum.InteriorCellSubBlock, Cells = { cell } });
        m.Cells.Records.Add(block);
    }

    public static int Run()
    {
        var fails = new List<string>();
        void Check(bool ok, string what) { if (!ok) fails.Add(what); }
        SkyrimMod Mk(string f) => new(ModKey.FromFileName(f), SkyrimRelease.SkyrimSE);
        var skyrim = Mk("Skyrim.esm"); var bmv = Mk("Black Marsh.esm"); var kotm = Mk("Murkmire.esp"); var ours = Mk("Argonia.esp");
        var fromSkyrim = Person(skyrim, "SkyrimPerson"); var fromBmv = Person(bmv, "BmvPerson"); var fromKotm = Person(kotm, "KotmPerson");
        var bmvOwn = Person(bmv, "BmvOwnWorldPerson");
        Place(ours, fromSkyrim); Place(ours, fromBmv); Place(ours, fromKotm);
        Place(bmv, bmvOwn); // the source mod's own world

        foreach (var (who, n) in new[] { ("ours", ours), ("bmv's own", bmv) })
            foreach (var r in n.EnumerateMajorRecords<IPlacedNpcGetter>())
                Check(Mortality.Watched(r.FormKey.ModKey, ours.ModKey) == (who == "ours"), $"Watched of a ref placed in {who}");

        var mods = new List<ISkyrimModGetter> { skyrim, bmv, kotm };
        var before = new[] { fromSkyrim, fromBmv, fromKotm }.Count(n => n.Configuration.Flags.HasFlag(Both));
        Check(before == 3, "the sources' people start Essential and Protected");
        Mortality.Clear(ours, mods);

        foreach (var b in new[] { fromSkyrim, fromBmv, fromKotm })
        {
            var mine = ours.Npcs.FirstOrDefault(n => n.FormKey == b.FormKey);
            Check(mine != null && (mine.Configuration.Flags & Both) == 0, $"{b.EditorID}: placed in our place, overridden with Essential and Protected cleared");
        }
        Check(ours.Npcs.All(n => n.FormKey != bmvOwn.FormKey), "a person of the source mod's own world is not overridden");
        Check((bmvOwn.Configuration.Flags & Both) == Both, "that person keeps Essential and Protected");

        // the form check's rule over the load order's winners: the three of our places are mortal, and the rule does see the fourth
        var winners = new Dictionary<FormKey, INpcGetter>();
        foreach (var m in new[] { skyrim, bmv, kotm }) foreach (var n in m.Npcs) winners[n.FormKey] = n;
        foreach (var n in ours.Npcs) winners[n.FormKey] = n;
        var all = mods.Append(ours).ToList();
        INpcGetter? Npc(FormKey k) => winners.GetValueOrDefault(k);
        var bases = all.SelectMany(m => m.EnumerateMajorRecords<IPlacedNpcGetter>().Where(r => Mortality.Watched(r.FormKey.ModKey, ours.ModKey)).Select(r => r.Base.FormKey));
        var held = Mortality.Holders(Npc, bases).Distinct().Select(k => (Npc(k)!.EditorID!, Npc(k)!.Configuration.Flags.HasFlag(NpcConfiguration.Flag.Essential), Npc(k)!.Configuration.Flags.HasFlag(NpcConfiguration.Flag.Protected))).ToList();
        Check(held.Count == 3 && !QuestCheck.MortalRule(held).Any(), $"form check: {held.Count} people of our places checked, none Essential or Protected");
        Check(QuestCheck.MortalRule([("BmvOwnWorldPerson", true, true)]).Any(), "the rule would fail the unwatched person if it were watched");

        foreach (var f in fails) Console.WriteLine("FAIL " + f);
        Console.WriteLine(fails.Count == 0 ? "mortal selftest: PASS" : $"mortal selftest: {fails.Count} FAIL");
        return fails.Count == 0 ? 0 : 1;
    }
}
