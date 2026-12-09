Scriptname ARG_AliasEntryEffects extends ARG_AliasEffects Hidden
{An entry trigger's alias (On 10): a trigger box of the form, its rows run each time the player comes into it, as a
room's way in that starts what is due whenever the player arrives (a hall's next hearing). Only these aliases hear
OnTriggerEnter. An entry that comes while one is being run is dropped (the Busy state), and nothing here waits.}

Event OnTriggerEnter(ObjectReference akActionRef)
	If akActionRef == Game.GetPlayer()
		GoToState("Busy")
		ARG_Effects.Run(Op, What, Num, 0, Op.Length, GetOwningQuest(), GetReference())
		GoToState("")
	EndIf
EndEvent

State Busy
	Event OnTriggerEnter(ObjectReference akActionRef)
	EndEvent
EndState
