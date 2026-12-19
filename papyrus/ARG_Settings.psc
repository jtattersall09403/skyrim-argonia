Scriptname ARG_Settings extends MCM_ConfigBase
{The player's settings page "Argonia" (MCM Helper: mcm/MCM/Config/Argonia/config.json, its defaults in settings.ini),
applied on the first start, on every game load and on every change: quest markers on the compass, map and over the
target (off by default); the compass bar; the major cities shown on the map from the start. Held by the quest ARG_Settings
(tools/ArgoniaPlugin/Settings.cs).
The map markers are never a property of this script: a save keeps the property values a script first had, so a game
already running would keep an old list. Apply reads two FormList records of Argonia.esp by GetFormFromFile each time:
ARG_CitiesOnMap (the major cities' markers) and ARG_MapMarkersRetired (markers an older list put on the map, hidden
again by ArgoniaLocalMap.HideIfUnfound unless the player found them; the lists come from
newworld/sources/map/cities_on_map.json).}

ObjectReference[] Property Cities Auto
{kept only so a save that holds it loads without a missing-property warning; never read (see above)}

Event OnConfigInit()
	Apply()
EndEvent

Event OnGameReload()
	Parent.OnGameReload()
	Apply()
EndEvent

Event OnSettingChange(string a_ID)
	Apply()
EndEvent

Function Apply()
	; the game's own settings for quest markers: the compass and map markers, and the marker floating over the target
	; (SkyrimPrefs.ini [GamePlay], as the game's Settings menu sets them); the compass itself stays. The game's setting
	; leaves the local map's quest markers, so our plugin ArgoniaLocalMap reads it and hides them: the switch covers the local map too.
	bool markers = GetModSettingBool("bQuestMarkers:Main")
	Utility.SetINIBool("bShowQuestMarkers:GamePlay", markers)
	Utility.SetINIBool("bShowFloatingQuestMarkers:GamePlay", markers)
	; the compass bar at the top of the screen (SkyrimPrefs.ini [Interface], the game's own setting); off by default, as
	; Simple Compass Hud Widget's dial shows the facing
	Utility.SetINIBool("bShowCompass:Interface", GetModSettingBool("bCompassBar:Main"))
	; the map never offers fast travel (owner, #128), as Bethesda's survival mode turns it off; a boatman's passage turns
	; it on for its trip (TIF_ARG_BoatTravel)
	Game.EnableFastTravel(false)
	; the cityList: shown on the map without fast travel until found (AddToMap(false)), or hidden as the civil war hides
	; a marker (Disable)
	FormList cityList = Game.GetFormFromFile(0x910001, "Argonia.esp") as FormList
	FormList retired = Game.GetFormFromFile(0x910002, "Argonia.esp") as FormList
	bool shown = GetModSettingBool("bCitiesOnMap:Main")
	int i = 0
	While i < cityList.GetSize()
		ObjectReference city = cityList.GetAt(i) as ObjectReference
		If shown
			city.Enable()
			city.AddToMap(false)
		Else
			city.Disable()
		EndIf
		i += 1
	EndWhile
	; the markers an older list showed: hidden again, unless found, whatever the save holds of them
	i = 0
	While i < retired.GetSize()
		ObjectReference old = retired.GetAt(i) as ObjectReference
		If cityList.Find(old) < 0
			ArgoniaLocalMap.HideIfUnfound(old)
		EndIf
		i += 1
	EndWhile
EndFunction
