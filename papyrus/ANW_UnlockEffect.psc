Scriptname ANW_UnlockEffect extends ActiveMagicEffect
{The effect of the test power "Argonia Unlock" (ArgoniaNewWorld.esm, given beside "Argonia Travel"): unlocks the door or container under the crosshair, whatever its lock. SKSE's Game.GetCurrentCrosshairRef. A testing tool, never part of the game a player plays.}

Event OnEffectStart(Actor akTarget, Actor akCaster)
	ObjectReference r = Game.GetCurrentCrosshairRef()
	If !r
		Debug.Notification("Argonia Unlock: aim at a door or a container first.")
	ElseIf !r.IsLocked()
		Debug.Notification("Argonia Unlock: " + r.GetDisplayName() + " is not locked.")
	Else
		r.Lock(False)
		Debug.Notification("Argonia Unlock: " + r.GetDisplayName() + " unlocked.")
	EndIf
EndEvent
