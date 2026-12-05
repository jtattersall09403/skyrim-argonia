Scriptname ANW_TravelGive extends Quest
{ANW_TravelGive (ArgoniaNewWorld.esm, start game enabled): gives the player the test lesser powers "Argonia Travel" and "Argonia Unlock" (any new game, and any save the plugin joins) and runs the new world's own start: ARG_QF_MQ101 (Argonia.esp) puts a new game's player on ArgoniaNWStartMarker and calls BeginNewGame, which opens character creation, dresses the player and puts the power on the shout button. Engine glue only.}

Spell Property Power Auto
Spell Property Unlock Auto
Armor Property Tunic Auto
Armor Property Footwraps Auto

Event OnInit()
	Actor player = Game.GetPlayer()
	If !player.HasSpell(Power)
		player.AddSpell(Power, False)
	EndIf
	If Unlock && !player.HasSpell(Unlock)
		player.AddSpell(Unlock, False)
	EndIf
EndEvent

Bool showMenu = True

; showsMenu False: the opening quest opens the character menu itself; until it does the player sees the hold in first
; person, as Skyrim's cart ride hides the default body, and keeps what the opening gives
Function BeginNewGame(Bool showsMenu = True)
	showMenu = showsMenu
	; an update runs only in game mode, so the race menu opens once the cell around the marker is loaded
	RegisterForSingleUpdate(0.5)
EndFunction

Event OnUpdate()
	Actor player = Game.GetPlayer()
	If showMenu
		Game.ForceThirdPerson()
		player.UnequipAll()
		player.RemoveAllItems()
		Game.PrecacheCharGen()
		Game.ShowRaceMenu()
		Utility.Wait(0.1) ; game time only: returns after the race menu closes
	Else
		Game.ForceFirstPerson()
		Game.PrecacheCharGen()
	EndIf
	player.AddItem(Tunic, 1, True)
	player.AddItem(Footwraps, 1, True)
	player.EquipItem(Tunic, False, True)
	player.EquipItem(Footwraps, False, True)
	If !player.HasSpell(Power)
		player.AddSpell(Power, False)
	EndIf
	If Unlock && !player.HasSpell(Unlock)
		player.AddSpell(Unlock, False)
	EndIf
	player.EquipSpell(Power, 2) ; slot 2 is the voice slot: the shout button casts the power
	If showMenu
		Game.ForceThirdPerson()
	EndIf
	StartSound()
EndEvent

; A new game's sound, as Skyrim's opening sets it (MQ101's first stage forces a weather and adds MUSSpecialIntro)
; instead of waiting on the region: a weather of the region the player stands in made active (region sounds play by
; the weather's kind), and the opening theme added once (ANW_MUSStart, plays one selection; the region's music follows).
; Wherever the start is, the region is the player's own.
Function StartSound()
	Weather w = Weather.FindWeather(0) ; 0: a pleasant weather of the current region's list
	If w
		w.SetActive(False, False)
	EndIf
	MusicType opening = Game.GetFormFromFile(StartMusicId, "ArgoniaNewWorld.esm") as MusicType
	If opening
		opening.Add()
		Utility.Wait(150.0) ; the Overture is 2 min 22 s; then taken off, as MQ101 takes its intro music off
		opening.Remove()
	EndIf
EndFunction

Int Property StartMusicId = 0x901E1 AutoReadOnly ; ANW_MUSStart (tools/newworld/idspace.py row music)
