switch (args.FirstOrDefault())
{
    case "study": Study.Run(args[1]); break;
    case "fixup": Fixup.Run(args[1], args[2..]); break;
    case "seq": return Seq.Run(args[1], args[2]);
    case "nwverify": return NewWorldVerify.Run(args[1..]);
    case "probe": Probe.Run(args[1], args[2]); break;
    case "list": return Listing.Run(args[1], args[2], args[3..]);
    case "find": Find.Run(args[1], args[2]); break;
    case "seed": Surface.Paths = args[2..]; Generate.Run(args[1], args[2..]); break;
    case "cell": CellStudy.Run(args[1], args[2]); break;
    case "waterblend": return args[1] == "flows" ? WaterBlend.Flows(args[2]) : WaterBlend.Study(args[2]);
    case "waterstudy": return WaterStudy.Run(args[1..]);
    case "survey":Survey.Run(args[1..]); break;
    case "gives": GiveStudy.Run(args[1..]); break;
    case "lockstudy": LockStudy.Run(args[1..]); break;
    case "spells": return SpellStudy.Run(args[1..]);
    case "magicstudy": return MagicStudy.Run(args[1..]);
    case "seat": Seat.Run(args[1..]); break;
    case "blockstudy": BlockTestStudy.Run(args[1]); break;
    case "locationstudy": return LocationStudy.Run(args[1..]);
    case "doornamestudy": return DoorNameStudy.Run(args[1..]);
    case "precedentstudy": PrecedentStudy.Run(args[1]); break;
    case "captivestudy": return CaptiveStudy.Run(args[1..]);
    case "queststarts": return QuestStarts.Run(args[1..]);
    case "surface": Surface.Run(args[1..]); break;
    case "asset": File.WriteAllBytes(args[2], new Surface.Assets(args[3..]).Read(args[1]) ?? throw new FileNotFoundException(args[1])); break; // read only, to a scratch path
    case "inspect": Inspect.Run(args[1], args[2..]); break;
    case "quests": Study2.Run(args[1], args[2..]); break;
    case "newworld": return NewWorld.Run(args[1..]);
    case "nwborders": return NewWorldBorders.Run(args[1..]);
    case "formids": return FormIds.Run(args[1..]);
    case "atmos": return NewWorldAtmosphere.Run(args[1..]);
    case "sound": return SoundStudy.Run(args[1..]);
    case "scenestudy": return SceneStudy.Run(args[1..]);
    case "musicstudy": return MusicStudy.Run(args[1..]);
    case "auditstudy": return AuditStudy.Run(args[1..]);
    case "alarmstudy":return AlarmStudy.Run(args[1..]);
    case "soundfiles": return SoundFiles.Run(args[1..]);
    case "soundcal": return SoundCal.Run(args[1..]);
    case "wavestudy": return WaveStudy.Run(args[1..]);
    case "nwmap": return NewWorldMap.Run(args[1..]);
    case "placecheck": return args.Length > 1 && args[1] == "--selftest" ? PlaceCheck.SelfTest() : PlaceCheck.Run(args[1], args[2..]);
    case "questcheck": return args.Length > 1 && args[1] == "--selftest" ? QuestCheck.SelfTest() : QuestCheck.Run(args[1], args[2], args[3..]);
    case "mortal": return args.Length > 1 && args[1] == "--selftest" ? MortalityTest.Run() : 2;
    case "talkreach": return TalkReach.Run(args[1..]);
    case "npcfac": return NpcFactions.Run(args[1..]);
    case "refsof": return RefsOf.Run(args[1], args[2]);
    case "infos": return InfoDump.Run(args[1], args[2]);
    case "speaksfirst": return SpeaksFirstCheck.Run(args[1]);
    case "coreholds": return args.Length > 1 && args[1] == "--selftest" ? CoreHolds.SelfTest()
        : args.Length > 5 && args[1] == "--check" ? (CoreHolds.CheckBuilt(args[2], args[5..], args[3], args[4], Environment.GetEnvironmentVariable("VERBOSE") == "1") == 0 ? 0 : 1) : 2;
    case "talk": return args.Length > 1 && args[1] == "--selftest" ? Talk.SelfTest() : 2;
    case "questform": return QuestFormTest.Run(args[1..]);
    case "questform-read": return QuestFormRead.Run(args[1], args[2], args[3..]);
    case "seed-forms": return SeedForms.Run(args[1], args[2], args[3], args[4..]);
    default: Console.Error.WriteLine("ArgoniaPlugin seed <out.esp> <plugins...> | list <esp> <md> | survey <plugins...> | study|quests|cell|find ..."); return 2;
}
return 0;
