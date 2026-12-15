Scriptname ARG_Settings extends MCM_ConfigBase
{The player's settings page "Argonia" (MCM Helper: mcm/MCM/Config/Argonia/config.json, its defaults in settings.ini),
applied on the first start, on every game load and on every change: quest markers on the compass, map and over the
target (off by default); the compass bar; the major cities shown on the map from the start. Held by the quest ARG_Settings
(tools/ArgoniaPlugin/Settings.cs).}

ObjectReference[] Property Cities Auto
{the major cities' map markers in ArgoniaNewWorld.esm (newworld/sources/map/cities_on_map.json)}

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
	; the cities: shown on the map without fast travel until found (AddToMap(false)), or hidden as the civil war hides
	; a marker (Disable)
	bool shown = GetModSettingBool("bCitiesOnMap:Main")
	int i = 0
	While i < Cities.Length
		If shown
			Cities[i].Enable()
			Cities[i].AddToMap(false)
		Else
			Cities[i].Disable()
		EndIf
		i += 1
	EndWhile
EndFunction
