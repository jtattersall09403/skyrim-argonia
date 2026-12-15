Scriptname TIF_ARG_BoatTravel extends TopicInfo Hidden
{A boatman's travel line: one script for every boatman and destination, set by each line's properties
(the destination's marker and the fare), as vanilla's carriage takes the fare and fast-travels the player.
With map fast travel turned off (the player's setting, ARG_Settings), the passage turns it on for the trip and off
again once the player has landed (a wait runs only after the loading screen), as Bethesda's survival mode turns fast
travel on beside a travel service.
A line with a Journey message (the rootworm) goes as vanilla's carriage does (CarriageSystemScript: FadeToBlackImod
applied, held, the player moved, then FadeToBlackBackImod): the camera shakes (Game.ShakeCamera, as
DLC1VQ04BloodbowlFurnitureScript), the screen fades to black, the Journey box tells the passage while the screen is
held black, the player is moved, and the shake and the fade back follow. Boat and coach lines set no Journey and
move at once.}

ObjectReference Property Destination Auto
{where the boat lands: the destination place's map marker or landing}
Int Property Fare Auto
{gold, fixed per destination}
MiscObject Property Gold001 Auto
{Skyrim.esm 00000F}
ImageSpaceModifier Property FadeOut Auto
{FadeToBlackImod, Skyrim.esm 0F756D (measured by editor id); only with Journey}
ImageSpaceModifier Property FadeHold Auto
{FadeToBlackHoldImod, Skyrim.esm 0F756E}
ImageSpaceModifier Property FadeBack Auto
{FadeToBlackBackImod, Skyrim.esm 0F756F}
Message Property Journey Auto
{the passage's text, shown while the screen is held black; none = move at once}
Float Property ShakeStrength = 0.0 Auto
{camera shake strength at the start and the end of the journey; 0 = none}

;BEGIN FRAGMENT Fragment_0
Function Fragment_0(ObjectReference akSpeakerRef)
	Actor player = Game.GetPlayer()
	If player.GetItemCount(Gold001) < Fare
		Return
	EndIf
	player.RemoveItem(Gold001, Fare)
	bool wasOff = !Game.IsFastTravelEnabled()
	If wasOff
		Game.EnableFastTravel(true)
	EndIf
	If Journey
		If ShakeStrength > 0.0
			Game.ShakeCamera(None, ShakeStrength, 1.5)
		EndIf
		FadeOut.Apply()
		Utility.Wait(2.0)
		FadeOut.PopTo(FadeHold)
		Journey.Show()
	EndIf
	Game.FastTravel(Destination)
	If wasOff
		Utility.Wait(0.5)
		Game.EnableFastTravel(false)
	EndIf
	If Journey
		Utility.Wait(0.5)
		If ShakeStrength > 0.0
			Game.ShakeCamera(None, ShakeStrength, 1.5)
		EndIf
		FadeHold.PopTo(FadeBack)
		FadeHold.Remove()
	EndIf
EndFunction
;END FRAGMENT
