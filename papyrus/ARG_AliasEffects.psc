Scriptname ARG_AliasEffects extends ReferenceAlias Hidden
{A quest form's rows run on one event of the alias's reference (ARG_Effects; docs/design/quest-form.md). On says which,
as vanilla's set-stage scripts hook them: 0 its death (the mortal watch, a who-must-live window, a death trigger with an
until); 1 the player takes it (defaultSetStageOnPlayerAcquire's OnContainerChanged); 2 the player activates it
(defaultSetStageAliasScript's OnActivate); 3 it is read (defaultSetStageOnCloseBook's OnRead); 4 the player casts a
spell of the School skill (or the one Effect) on it (OnMagicEffectApply, as MG01's spell test hooks the cast on its
target's alias); 5 it yields in a fight (OnEnterBleedout: its fight quest's alias is Essential while the fight runs). The rows
guard themselves, so an event that comes again does nothing again.}

Int[] Property Op Auto
Form[] Property What Auto
Float[] Property Num Auto
Int Property On = 0 Auto
String Property School = "" Auto
MagicEffect Property Effect = None Auto

Event OnEnterBleedout()
	If On == 5
		ARG_Effects.Run(Op, What, Num, 0, Op.Length, GetOwningQuest(), GetReference())
	EndIf
EndEvent

Event OnCombatStateChanged(Actor akTarget, Int aeCombatState)
	; a fight the player walked away from: out of combat, the fight quest stops, so the person is mortal and calm again
	If On == 5 && aeCombatState == 0
		GetOwningQuest().Stop()
	EndIf
EndEvent

Event OnMagicEffectApply(ObjectReference akCaster, MagicEffect akEffect)
	If On == 4 && akCaster == Game.GetPlayer() && ((Effect && akEffect == Effect) || (!Effect && akEffect.GetAssociatedSkill() == School))
		ARG_Effects.Run(Op, What, Num, 0, Op.Length, GetOwningQuest(), GetReference())
	EndIf
EndEvent

Event OnDeath(Actor akKiller)
	If On == 0
		ARG_Effects.Run(Op, What, Num, 0, Op.Length, GetOwningQuest(), GetReference())
	EndIf
EndEvent

Event OnContainerChanged(ObjectReference akNewContainer, ObjectReference akOldContainer)
	If On == 1 && akNewContainer == Game.GetPlayer()
		ARG_Effects.Run(Op, What, Num, 0, Op.Length, GetOwningQuest(), GetReference())
	EndIf
EndEvent

Event OnActivate(ObjectReference akActionRef)
	If On == 2 && akActionRef == Game.GetPlayer()
		ARG_Effects.Run(Op, What, Num, 0, Op.Length, GetOwningQuest(), GetReference())
	EndIf
EndEvent

Event OnRead()
	If On == 3
		ARG_Effects.Run(Op, What, Num, 0, Op.Length, GetOwningQuest(), GetReference())
	EndIf
EndEvent
