// Stock: the containers and outfits a place's stock rows make (tools/places/stock/plan.py decides every item; the
// contract is docs/design/place-studio.md, Stock). A container of ours is a copy of the ref's source base holding
// exactly the plan's items (set dressing kept from the source, the stock row's items and gold), never respawning, under
// the plan's name where the place names the thing;
// a key of ours is a copy of the template key named for the container whose lock it opens;
// an outfit of ours is the worn rows plus the base outfit's set dressing. Nothing levelled: every item is fixed.
using System.Text.Json;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;
using Noggog;

static class Stock
{
    public static ContainerEntry Entry(Write.Ctx ctx, JsonElement e) => new()
    {
        Item = new ContainerItem { Item = new FormLink<IItemGetter>(ctx.Link(e.GetProperty("item").GetString()!)), Count = e.GetProperty("count").GetInt32() },
    };

    public static void Build(Write.Ctx ctx, JsonElement stock)
    {
        // a key of ours per keyed lock: a copy of the plan's template key under the container's key name (the plan sets
        // it as the lock's key and puts it with its holder)
        if (stock.TryGetProperty("keys", out var keys))
            foreach (var k in keys.EnumerateArray())
            {
                var t = Source<IKeyGetter>(ctx, ctx.Link(k.GetProperty("from").GetString()!), "a key");
                var o = (Key)t.Duplicate(C.Fk(k.GetProperty("fk").GetString()!));
                o.EditorID = k.GetProperty("edid").GetString();
                o.Name = new Mutagen.Bethesda.Strings.TranslatedString(Mutagen.Bethesda.Strings.Language.English, k.GetProperty("name").GetString()!);
                o.Value = 0;
                ctx.Localize(o);
                ctx.Mod.Keys.Add(o);
            }
        // a note of ours lying in a container: a copy of a plain vanilla sheet under our name, with our words
        if (stock.TryGetProperty("notes", out var papers) && papers.ValueKind == JsonValueKind.Array)
            foreach (var k in papers.EnumerateArray().Where(k => k.ValueKind == JsonValueKind.Object))
            {
                var o = (Book)Source<IBookGetter>(ctx, ctx.Link(k.GetProperty("from").GetString()!), "a book").Duplicate(C.Fk(k.GetProperty("fk").GetString()!));
                o.EditorID = k.GetProperty("edid").GetString();
                o.Name = new Mutagen.Bethesda.Strings.TranslatedString(Mutagen.Bethesda.Strings.Language.English, k.GetProperty("name").GetString()!);
                o.BookText = new Mutagen.Bethesda.Strings.TranslatedString(Mutagen.Bethesda.Strings.Language.English, k.GetProperty("text").GetString()!);
                o.Description = null; o.Value = 0;
                ctx.Localize(o);
                ctx.Mod.Books.Add(o);
            }
        foreach (var c in stock.GetProperty("containers").EnumerateArray())
        {
            var from = ctx.Link(c.GetProperty("from").GetString()!);
            var src = Source<IContainerGetter>(ctx, from, "a container");
            if (src is Container copied && People.HoldsLevelled(copied.Items))
                People.Flatten(copied.Items);  // our copy of a foreign container keeps no levelled list (0035)
            var o = (Container)src.Duplicate(C.Fk(c.GetProperty("fk").GetString()!));
            o.EditorID = c.GetProperty("edid").GetString();
            o.Flags &= ~Container.Flag.Respawns;  // an authored container never respawns
            o.Items = new ExtendedList<ContainerEntry>(c.GetProperty("items").EnumerateArray().Select(e => Entry(ctx, e)));
            if (c.TryGetProperty("name", out var nm) && nm.GetString() is { } name)
                o.Name = new Mutagen.Bethesda.Strings.TranslatedString(Mutagen.Bethesda.Strings.Language.English, name);  // a thing the place names
            ctx.Localize(o);
            ctx.Mod.Containers.Add(o);
        }
        // a door the place names (a room's inner door, as "Runners' Room"): a copy of the ref's base under that name
        if (stock.TryGetProperty("doors", out var named))
            foreach (var d in named.EnumerateArray())
            {
                var from = ctx.Link(d.GetProperty("from").GetString()!);
                var src = Source<IDoorGetter>(ctx, from, "a door");
                var o = (Door)src.Duplicate(C.Fk(d.GetProperty("fk").GetString()!));
                o.EditorID = d.GetProperty("edid").GetString();
                o.Name = new Mutagen.Bethesda.Strings.TranslatedString(Mutagen.Bethesda.Strings.Language.English, d.GetProperty("name").GetString()!);
                ctx.Localize(o);
                ctx.Mod.Doors.Add(o);
            }
        // a thing the place names that a player takes ("The Giant's Eye"): a copy of the held piece under that name, the
        // mod's scripts and enchantment left with the mod's own
        if (stock.TryGetProperty("named", out var things))
            foreach (var d in things.EnumerateArray())
            {
                var o = (Armor)Source<IArmorGetter>(ctx, ctx.Link(d.GetProperty("from").GetString()!), "a piece of armour or jewellery").Duplicate(C.Fk(d.GetProperty("fk").GetString()!));
                o.EditorID = d.GetProperty("edid").GetString();
                o.Name = new Mutagen.Bethesda.Strings.TranslatedString(Mutagen.Bethesda.Strings.Language.English, d.GetProperty("name").GetString()!);
                o.VirtualMachineAdapter = null;
                o.ObjectEffect.Clear();
                ctx.Localize(o);
                ctx.Mod.Armors.Add(o);
            }
        foreach (var f in stock.GetProperty("outfits").EnumerateArray())
        {
            var ot = new Outfit(C.Fk(f.GetProperty("fk").GetString()!), C.Rel) { EditorID = f.GetProperty("edid").GetString() };
            ot.Items = new ExtendedList<IFormLinkGetter<IOutfitTargetGetter>>(
                f.GetProperty("items").EnumerateArray().Select(i => (IFormLinkGetter<IOutfitTargetGetter>)new FormLink<IOutfitTargetGetter>(ctx.Link(i.GetString()!))));
            ctx.Mod.Outfits.Add(ot);
        }
    }

    // The record a copy of ours is made from: a piece of a mod that is no master of ours has been copied into this plugin
    // first (ForeignCopy), and is read from there, since no file on disk holds that copy yet
    static T Source<T>(Write.Ctx ctx, FormKey from, string kind) where T : class, Mutagen.Bethesda.Plugins.Records.IMajorRecordGetter =>
        from.ModKey != ctx.Mod.ModKey ? People.Cache.Resolve<T>(from)
        : ctx.Fc.Copies.TryGetValue(from, out var own) && own is T t ? t
        : throw new InvalidDataException($"stock: {C.Key(from)} is not {kind}");
}
