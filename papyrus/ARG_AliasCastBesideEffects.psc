Scriptname ARG_AliasCastBesideEffects extends ARG_AliasEffects Hidden
{A cast-beside trigger's alias (On 11), an alias of the player: the player casts any spell of the School skill within
Reach of the person Beside, whatever it lands on (a summoned creature, a bound weapon), heard as the vanilla quests hear
the player's casts (OnSpellCast on the player's alias: MQ104PlayerScript). Only these aliases hear OnSpellCast; nothing
here waits, and the rows guard themselves, so a cast that comes again does nothing again.}

ObjectReference Property Beside Auto
Float Property Reach = 1000.0 Auto

Event OnSpellCast(Form akSpell)
	Spell s = akSpell as Spell
	If s && Beside && s.GetNumEffects() > 0
		MagicEffect m = s.GetNthEffectMagicEffect(0)
		If m && m.GetAssociatedSkill() == School && GetReference().GetDistance(Beside) <= Reach
			ARG_Effects.Run(Op, What, Num, 0, Op.Length, GetOwningQuest(), GetReference())
		EndIf
	EndIf
EndEvent
