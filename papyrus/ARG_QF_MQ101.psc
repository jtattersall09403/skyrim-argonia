Scriptname ARG_QF_MQ101 extends Quest Hidden
{MQ101's fragment script in Argonia.esp's override of MQ101. The engine starts MQ101 on a new game, and the player is
in no cell until MQ101's stage 0 moves them: Live Another Life's stage-0 fragment does Player.MoveTo(NewStartMarker) and
then starts its chargen quest, and so do we (decision 0034). Here the move is to the new world's start marker
(ArgoniaNewWorld.esm), and ANW_TravelGive runs character creation and puts the "Argonia Travel" power on the shout
button. Every card of ours loads that plugin, so the start is unconditional.}

; ArgoniaNWStartMarker (0x802, a persistent reference in the world's persistent cell, so it is found with no cell loaded)
; and ANW_TravelGive (0x090000, tools/newworld/idspace.py row travel-give).
Int Property NWMarkerId = 0x802 AutoReadOnly
Int Property NWGiveId = 0x90000 AutoReadOnly
; Survival Mode's "has the player been prompted" (ccQDRSSE001-SurvivalMode.esl, Survival_PlayerHasBeenPrompted): its
; prompt shows when a new game first stands outside, which in our opening is mid-scene on the landing; answered "off"
; here, as a new game's default, and left to the Gameplay Settings menu
Int Property SurvivalPromptedId = 0x8DF AutoReadOnly

; The opening, as data: a quest plugin that holds the game's opening quest overrides MQ101 and fills these. StartMarker
; is where a new game wakes (unfilled: ArgoniaNWStartMarker); Opening is the quest the game opens with, started once the
; player is there, which opens the character menu itself (unfilled: the menu opens at once).
ObjectReference Property StartMarker Auto
Quest Property Opening Auto

;BEGIN FRAGMENT Fragment_0
Function Fragment_0()
	Actor player = Game.GetPlayer()
	player.RemoveAllItems()
	ObjectReference nwMarker = StartMarker
	If !nwMarker
		nwMarker = Game.GetFormFromFile(NWMarkerId, "ArgoniaNewWorld.esm") as ObjectReference
	EndIf
	ANW_TravelGive nwGive = Game.GetFormFromFile(NWGiveId, "ArgoniaNewWorld.esm") as ANW_TravelGive
	GlobalVariable prompted = Game.GetFormFromFile(SurvivalPromptedId, "ccQDRSSE001-SurvivalMode.esl") as GlobalVariable
	If prompted
		prompted.SetValueInt(1)
	EndIf
	player.MoveTo(nwMarker)
	nwGive.BeginNewGame(True, Opening)   ; the race, face and body screen, then the opening once the player is dressed
	Stop()
EndFunction
;END FRAGMENT
