// A house for sale (tools/places/homes.py says how and why): one quest of ours a place, one top-level topic a house on
// its seller, whose line takes the gold and gives the key through the quest forms' response script (ARG_LineEffects).
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Strings;
using Noggog;

static class Homes
{
    static TranslatedString T(string s) => new(Language.English, s);
    static string Str(JsonElement e, string k) => e.GetProperty(k).GetString()!;
    static ScriptObjectProperty Obj(string? fk) => new() { Object = fk is null ? new FormLink<ISkyrimMajorRecordGetter>() : new FormLink<ISkyrimMajorRecordGetter>(C.Fk(fk)), Alias = -1 };

    static DialogResponses Info(string fk, string prompt, string reply, FormKey npc, FormKey key, int? price)
    {
        var info = new DialogResponses(C.Fk(fk), C.Rel) { Flags = new DialogResponseFlags(), Prompt = T(prompt) };
        info.Responses.Add(new DialogResponse { Text = T(reply), ResponseNumber = 1, Emotion = Emotion.Neutral });
        info.Conditions.Add(new ConditionFloat { CompareOperator = CompareOperator.EqualTo, ComparisonValue = 1, Data = new GetIsIDConditionData { Object = { Link = { FormKey = npc } } } });
        var has = new GetItemCountConditionData { RunOnType = Condition.RunOnType.Target };
        has.ItemOrList.Link.SetTo(key);
        info.Conditions.Add(new ConditionFloat { CompareOperator = CompareOperator.EqualTo, ComparisonValue = 0, Data = has });
        if (price is { } p)
            info.Conditions.Add(new ConditionFloat { CompareOperator = CompareOperator.GreaterThanOrEqualTo, ComparisonValue = p, Data = new GetGoldConditionData { RunOnType = Condition.RunOnType.Target } });
        return info;
    }

    public static void Build(Write.Ctx ctx, JsonElement homes)
    {
        var mod = ctx.Mod;
        var q = homes.GetProperty("quest");
        var quest = C.Fk(Str(q, "fk"));
        mod.Quests.Add(new Quest(quest, C.Rel) { EditorID = Str(q, "edid"), Name = T(Str(q, "name")), Flags = Quest.Flag.StartGameEnabled, Priority = 50, Type = Quest.TypeEnum.Misc });
        string script = Str(homes, "script"), gold = Str(homes, "gold");
        var ops = homes.GetProperty("ops").EnumerateArray().Select(o => o.GetInt32()).ToArray();
        foreach (var s in homes.GetProperty("sales").EnumerateArray())
        {
            string edid = Str(s, "edid"), prompt = Str(s, "prompt"), key = Str(s, "key");
            var npc = C.Fk(Str(s, "npc"));
            var price = s.GetProperty("price").GetInt32();
            var branch = new DialogBranch(C.Fk(Str(s, "branch")), C.Rel) { EditorID = edid + "_Branch", Category = DialogBranch.CategoryType.Player, Flags = DialogBranch.Flag.TopLevel };
            branch.Quest.SetTo(quest);
            branch.StartingTopic.SetTo(C.Fk(Str(s, "topic")));
            mod.DialogBranches.Add(branch);
            var topic = new DialogTopic(C.Fk(Str(s, "topic")), C.Rel)
            {
                EditorID = edid, Name = T(prompt), Priority = 50, Category = DialogTopic.CategoryEnum.Topic,
                Subtype = DialogTopic.SubtypeEnum.Custom, SubtypeName = new RecordType("CUST"),
            };
            topic.Quest.SetTo(quest);
            topic.Branch.SetTo(branch.FormKey);
            var sale = Info(Str(s, "info"), prompt, Str(s, "reply"), npc, C.Fk(key), price);
            var e = new ScriptEntry { Name = script, Flags = ScriptEntry.Flag.Local };
            var what = new ScriptObjectListProperty { Name = "What", Flags = ScriptProperty.Flag.Edited };
            what.Objects.Add(Obj(gold)); what.Objects.Add(Obj(key));
            e.Properties.Add(new ScriptIntListProperty { Name = "Op", Flags = ScriptProperty.Flag.Edited, Data = new ExtendedList<int>(ops) });
            e.Properties.Add(what);
            e.Properties.Add(new ScriptFloatListProperty { Name = "Num", Flags = ScriptProperty.Flag.Edited, Data = new ExtendedList<float>(new float[] { price, 1 }) });
            var owner = Obj(Str(q, "fk")); owner.Name = "Owner"; owner.Flags = ScriptProperty.Flag.Edited;
            e.Properties.Add(owner);
            var ad = new DialogResponsesAdapter { Version = 5, ObjectFormat = 2 };
            ad.Scripts.Add(e);
            ad.ScriptFragments = new ScriptFragments { FileName = script, OnEnd = new ScriptFragment { ScriptName = script, FragmentName = "Fragment_End" } };
            sale.VirtualMachineAdapter = ad;
            topic.Responses.Add(sale);
            topic.Responses.Add(Info(Str(s, "short_info"), prompt, Str(s, "short"), npc, C.Fk(key), null));
            mod.DialogTopics.Add(topic);
        }
    }
}
