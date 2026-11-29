Scriptname ANW_GlobalForDuration extends ActiveMagicEffect
{Holds a global above 0 while its effect runs: +1 when the effect starts, -1 when it ends, never below 0, so overlapping
effects hold it until the last one ends. Generic; the soundscape's alarm uses it to hush the layers gated on the global.}

GlobalVariable Property Held Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Held.Mod(1)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	If Held.GetValue() >= 1
		Held.Mod(-1)
	Else
		Held.SetValue(0)
	EndIf
EndEvent
