Scriptname ANW_AlarmCall extends ActiveMagicEffect
{The alarm call's script path (docs/design/soundscape.md "Alarm calls"): the effect a cloak on the player applies to a
predator near it plays the voice's call at the predator. Used only while the global ANW_AlarmCallScript is 1; with it at
0 the effect's own On Hit sound plays the call and this script is not attached to a running effect.}

Sound Property Call Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Call.Play(akTarget)
EndEvent
