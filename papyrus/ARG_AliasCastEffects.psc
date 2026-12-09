Scriptname ARG_AliasCastEffects extends ARG_AliasEffects Hidden
{A cast trigger's alias (On 4): the player casts a spell of the School skill, or the one Effect, on its reference (as
MG01's spell test hooks the cast on its target's alias). Only these aliases hear OnMagicEffectApply: every other alias
of a quest form carries ARG_AliasEffects, which has no handler, so an effect applied over and over (a cloak's pulse)
queues no stacks there. An apply that comes while one is being judged is dropped (the Busy state), and nothing in the
handler waits.}

Event OnMagicEffectApply(ObjectReference akCaster, MagicEffect akEffect)
	GoToState("Busy")
	If akCaster == Game.GetPlayer() && ((Effect && akEffect == Effect) || (!Effect && akEffect.GetAssociatedSkill() == School))
		ARG_Effects.Run(Op, What, Num, 0, Op.Length, GetOwningQuest(), GetReference())
	EndIf
	GoToState("")
EndEvent

State Busy
	Event OnMagicEffectApply(ObjectReference akCaster, MagicEffect akEffect)
	EndEvent
EndState
