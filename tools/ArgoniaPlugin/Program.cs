return Dispatch(args);

// one command of the tool; `many` runs several in one process (Many.cs)
int Dispatch(string[] a)
{
    switch (a.FirstOrDefault())
    {
        case "study": Study.Run(a[1]); break;
        case "fixup": Fixup.Run(a[1], a[2..]); break;
        case "seq": return Seq.Run(a[1], a[2]);
        case "nwverify": return NewWorldVerify.Run(a[1..]);
        case "probe": Probe.Run(a[1], a[2]); break;
        case "list": return Listing.Run(a[1], a[2], a[3..]);
        case "find": Find.Run(a[1], a[2]); break;
        case "seed": Surface.Paths = a[2..]; Generate.Run(a[1], a[2..]); break;
        case "cell": CellStudy.Run(a[1], a[2]); break;
        case "waterblend": return a[1] == "flows" ? WaterBlend.Flows(a[2]) : WaterBlend.Study(a[2]);
        case "waterstudy": return WaterStudy.Run(a[1..]);
        case "survey":Survey.Run(a[1..]); break;
        case "gives": GiveStudy.Run(a[1..]); break;
        case "lockstudy": LockStudy.Run(a[1..]); break;
        case "havokstudy": return HavokStudy.Run(a[1..]);
        case "spells": return SpellStudy.Run(a[1..]);
        case "magicstudy": return MagicStudy.Run(a[1..]);
        case "seat": Seat.Run(a[1..]); break;
        case "blockstudy": BlockTestStudy.Run(a[1]); break;
        case "locationstudy": return LocationStudy.Run(a[1..]);
        case "doornamestudy": return DoorNameStudy.Run(a[1..]);
        case "precedentstudy": PrecedentStudy.Run(a[1]); break;
        case "captivestudy": return CaptiveStudy.Run(a[1..]);
        case "queststarts": return QuestStarts.Run(a[1..]);
        case "surface": Surface.Run(a[1..]); break;
        case "surface-strict":   // a surface read over one ref of model a[1] at the origin: refuses when the model is unread
            Console.WriteLine(Surface.StrictProbe(a[1], a[2..]));
            break;
        case "asset": File.WriteAllBytes(a[2], new Surface.Assets(a[3..]).Read(a[1]) ?? throw new FileNotFoundException(a[1])); break; // read only, to a scratch path
        case "inspect": Inspect.Run(a[1], a[2..]); break;
        case "quests": Study2.Run(a[1], a[2..]); break;
        case "newworld": return NewWorld.Run(a[1..]);
        case "nwborders": return NewWorldBorders.Run(a[1..]);
        case "formids": return FormIds.Run(a[1..]);
        case "atmos": return NewWorldAtmosphere.Run(a[1..]);
        case "sound": return SoundStudy.Run(a[1..]);
        case "scenestudy": return SceneStudy.Run(a[1..]);
        case "musicstudy": return MusicStudy.Run(a[1..]);
        case "musicwin": return MusicWin.Run(a[1..]);
        case "auditstudy": return AuditStudy.Run(a[1..]);
        case "alarmstudy":return AlarmStudy.Run(a[1..]);
        case "soundfiles": return SoundFiles.Run(a[1..]);
        case "soundcal": return SoundCal.Run(a[1..]);
        case "wavestudy": return WaveStudy.Run(a[1..]);
        case "nwmap": return NewWorldMap.Run(a[1..]);
        case "nwmarkers": return NewWorldMarkers.Run(a[1..]);
        case "placecheck": return a.Length > 1 && a[1] == "--selftest" ? PlaceCheck.SelfTest() : PlaceCheck.Run(a[1], a[2..]);
        case "questcheck": return a.Length > 1 && a[1] == "--selftest" ? QuestCheck.SelfTest() : QuestCheck.Run(a[1], a[2], a[3..]);
        case "mortal": return a.Length > 1 && a[1] == "--selftest" ? MortalityTest.Run() : 2;
        case "talkreach": return TalkReach.Run(a[1..]);
        case "vanillatalk": return VanillaTalk.Run(a[1..]);
        case "npcfac": return NpcFactions.Run(a[1..]);
        case "refsof": return RefsOf.Run(a[1], a[2]);
        case "infos": return InfoDump.Run(a[1], a[2]);
        case "speaksfirst": return SpeaksFirstCheck.Run(a[1]);
        case "coreholds": return a.Length > 1 && a[1] == "--selftest" ? CoreHolds.SelfTest()
            : a.Length > 5 && a[1] == "--check" ? (CoreHolds.CheckBuilt(a[2], a[5..], a[3], a[4], Environment.GetEnvironmentVariable("VERBOSE") == "1") == 0 ? 0 : 1) : 2;
        case "talk": return a.Length > 1 && a[1] == "--selftest" ? Talk.SelfTest() : 2;
        case "questform": return QuestFormTest.Run(a[1..]);
        case "questform-read": return QuestFormRead.Run(a[1], a[2], a[3..]);
        case "many": return Many.Run(a[1], Dispatch);
        case "seed-forms": return SeedForms.Run(a[1], a[2], a[3], a[4..]);
        default: Console.Error.WriteLine("ArgoniaPlugin seed <out.esp> <plugins...> | list <esp> <md> | survey <plugins...> | study|quests|cell|find ..."); return 2;
    }
    return 0;
}
