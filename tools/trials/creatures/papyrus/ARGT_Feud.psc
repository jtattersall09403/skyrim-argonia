Scriptname ARGT_Feud extends Quest
{A trial, never in the player's game: what each of the lake's kinds is to each other kind, and whether pairs of them fight when they're
put near each other, as they're made and with one faction taken off. Started by hand: startquest.}

ActorBase[] Property Kinds Auto
String[] Property Tags Auto
Int[] Property PairA Auto
Int[] Property PairB Auto
Faction Property TakenOff Auto
Int Property TakenOffFrom Auto
Float Property Seconds = 40.0 Auto

Event OnInit()
	RegisterForSingleUpdate(1.0)
EndEvent

Function Say(String asWhat)
	Debug.Trace("ARGM feud: " + asWhat + " @" + Utility.GetCurrentRealTime())
EndFunction

Actor Function Put(Int aiKind, Float afX, Float afY)
	Actor beast = Game.GetPlayer().PlaceAtMe(Kinds[aiKind], 1, True, True) as Actor
	beast.SetPosition(Game.GetPlayer().GetPositionX() + afX, Game.GetPlayer().GetPositionY() + afY, -500.0)
	beast.Enable()
	Return beast
EndFunction

Event OnUpdate()
	Say("begins")
	; what each is to each, as the game itself reckons it: 0 neutral, 1 enemy, 2 ally, 3 friend
	Int i = 0
	While i < Kinds.Length
		Int j = i
		While j < Kinds.Length
			Actor a = Put(i, 4200.0, 0.0)
			Actor b = Put(j, 4200.0, 5600.0)
			Utility.Wait(1.0)
			Say(Tags[i] + " to " + Tags[j] + " " + a.GetFactionReaction(b) + ", back " + b.GetFactionReaction(a) + ", hostile " + a.IsHostileToActor(b) + " " + b.IsHostileToActor(a))
			Away(a)
			Away(b)
			j += 1
		EndWhile
		i += 1
	EndWhile
	i = 0
	While i < PairA.Length
		Pair(PairA[i], PairB[i], False)
		If PairA[i] == TakenOffFrom || PairB[i] == TakenOffFrom
			Pair(PairA[i], PairB[i], True)
		EndIf
		i += 1
	EndWhile
	Say("ends")
	Debug.Notification("Trial ended: feud")
EndEvent

Function Away(Actor akBeast)
	akBeast.StopCombat()
	akBeast.Disable()
	akBeast.Delete()
EndFunction

Function Pair(Int aiA, Int aiB, Bool abWithout)
	; 60 m from the player and 12 m from each other
	Actor a = Put(aiA, 4200.0, -420.0)
	Actor b = Put(aiB, 4200.0, 420.0)
	String how = Tags[aiA] + " beside " + Tags[aiB]
	If abWithout
		how += ", without its own faction"
		If aiA == TakenOffFrom
			a.RemoveFromFaction(TakenOff)
		EndIf
		If aiB == TakenOffFrom
			b.RemoveFromFaction(TakenOff)
		EndIf
	EndIf
	Utility.Wait(1.0)
	Say(how + ": " + a.GetFactionReaction(b) + " and " + b.GetFactionReaction(a))
	Float began = Utility.GetCurrentRealTime()
	Float healthA = a.GetActorValue("Health")
	Float healthB = b.GetActorValue("Health")
	Bool fought = False
	While Utility.GetCurrentRealTime() - began < Seconds && !fought
		If a.GetCombatTarget() == b || b.GetCombatTarget() == a
			fought = True
			Say(how + ": they fight, " + (a.GetDistance(b) / 70.0) + " m apart, after " + (Utility.GetCurrentRealTime() - began) + " s")
			Utility.Wait(15.0)
		EndIf
		Utility.Wait(0.5)
	EndWhile
	Say(how + ": over, fought " + fought + ", lost " + (healthA - a.GetActorValue("Health")) + " and " + (healthB - b.GetActorValue("Health")) + ", nearest the player " + (a.GetDistance(Game.GetPlayer()) / 70.0) + " m")
	Away(a)
	Away(b)
	Utility.Wait(2.0)
EndFunction
