Scriptname ARG_PowerEffects extends ActiveMagicEffect Hidden
{A quest form's rows run when the player casts a power of the form (ARG_Effects; docs/design/quest-form.md): an ally's
call and its sending away. Owner is the form's quest. The rows guard themselves (a dead ally: a line, and nothing else).}

Int[] Property Op Auto
Form[] Property What Auto
Float[] Property Num Auto
Quest Property Owner Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	ARG_Effects.Run(Op, What, Num, 0, Op.Length, Owner, None)
EndEvent
