Scriptname ANW_TravelGive extends Quest
{ANW_TravelGive (ArgoniaNewWorld.esm, start game enabled): gives the player the test lesser powers "Argonia Travel" and "Argonia Unlock" (any new game, and any save the plugin joins) and runs the new world's own start: ARG_QF_MQ101 (Argonia.esp) puts a new game's player on ArgoniaNWStartMarker and calls BeginNewGame, which opens the race, face and body screen, dresses the player and puts the power on the shout button. Engine glue only.}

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
Quest openingQuest

; The race, face and body screen opens once the cell around the marker is loaded. With the opening (akOpening) it asks
; no name: Done closes it (ArgoniaNaming.Shape), the player wakes in the hold in third person, and the opening's first
; speaker asks the name with the name entry alone. showsMenu False skips the screen. The opening is started here once
; the player is dressed, so what its first stage gives is kept
Function BeginNewGame(Bool showsMenu = True, Quest akOpening = None)
	showMenu = showsMenu
	openingQuest = akOpening
	; an update runs only in game mode, so the race menu opens once the cell around the marker is loaded
	RegisterForSingleUpdate(0.5)
EndFunction

Event OnUpdate()
	Actor player = Game.GetPlayer()
	; the default outfit (Skyrim's iron set) is put on when the player's body first loads, after MQ101's stage 0: taken off
	; here, with the menu or without it
	player.UnequipAll()
	player.RemoveAllItems()
	If showMenu
		Game.ForceThirdPerson()
		Game.PrecacheCharGen()
		If openingQuest
			ArgoniaNaming.Shape()
		EndIf
		; the race menu shows the player's body as it stands: just after the outfit is taken off, the first screen showed
		; it on its side, and a change of race (which rebuilds the body) set it upright (walk 128). The body is rebuilt
		; and loaded before the menu opens, as a change of race does (SKSE Actor.QueueNiNodeUpdate)
		player.QueueNiNodeUpdate()
		Int tries = 0
		Utility.Wait(0.2)
		While !player.Is3DLoaded() && tries < 20
			Utility.Wait(0.1)
			tries += 1
		EndWhile
		Game.ShowRaceMenu()
		Utility.Wait(0.1) ; game time only: returns after the race menu closes
		Game.ForceThirdPerson() ; the game starts, and is mostly played, in third person (owner, 2026-12-07)
	Else
		Game.ForceFirstPerson()
		Game.PrecacheCharGen()
		; a new game's screen is held black until a menu or a script lifts it (MQ101's cart ride fades it up the same
		; way): with no race menu yet, the hold is faded up here
		Game.FadeOutGame(False, True, 0.0, 1.5)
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
	If openingQuest
		openingQuest.Start()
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
