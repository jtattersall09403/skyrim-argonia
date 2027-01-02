Scriptname ARGT_Notice extends Quest
{A trial, never in the player's game: puts one creature at a time in the water round the player, at each distance, facing them and facing
away, and writes down when it starts to fight and how far off it was. Started by hand: startquest.}

ActorBase Property Kind Auto
String Property Tag Auto
Float[] Property Metres Auto
Float Property Deep = -350.0 Auto
Float Property Seconds = 20.0 Auto

Event OnInit()
	RegisterForSingleUpdate(1.0)
EndEvent

Function Say(String asWhat)
	Debug.Trace("ARGM notice " + Tag + ": " + asWhat + " @" + Utility.GetCurrentRealTime())
EndFunction

Event OnUpdate()
	Actor player = Game.GetPlayer()
	Float homeX = player.GetPositionX()
	Float homeY = player.GetPositionY()
	Float homeZ = player.GetPositionZ()
	Say("begins, swimming " + player.IsSwimming() + ", at " + homeX + " " + homeY + " " + homeZ)
	Int i = 0
	While i < Metres.Length
		Int facing = 0
		While facing < 2
			player.SetPosition(homeX, homeY, homeZ)
			Utility.Wait(1.0)
			One(player, Metres[i], facing, i * 47.0 + facing * 180.0)
			facing += 1
		EndWhile
		i += 1
	EndWhile
	Say("ends")
	Debug.Notification("Trial ended: " + Tag)
EndEvent

Function One(Actor player, Float afMetres, Int aiFacing, Float afBearing)
	Actor beast = player.PlaceAtMe(Kind, 1, True, True) as Actor
	Float way = afMetres * 70.0
	beast.SetPosition(player.GetPositionX() + way * Math.Sin(afBearing), player.GetPositionY() + way * Math.Cos(afBearing), Deep)
	; its own heading: towards the player, or straight away from them
	Float turn = afBearing + 180.0 * (1 - aiFacing)
	While turn >= 360.0
		turn -= 360.0
	EndWhile
	beast.SetAngle(0.0, 0.0, turn)
	beast.Enable()
	Float began = Utility.GetCurrentRealTime()
	String how = afMetres + " m, facing "
	If aiFacing == 0
		how += "them"
	Else
		how += "away"
	EndIf
	Say(how + ": put there, loaded " + beast.Is3DLoaded() + ", level " + beast.GetLevel() + ", health " + beast.GetActorValue("Health"))
	Bool sawThem = False
	Bool fights = False
	Float nearest = way
	Float health = player.GetActorValue("Health")
	Bool bitten = False
	While Utility.GetCurrentRealTime() - began < Seconds && !bitten
		Float off = beast.GetDistance(player)
		If off < nearest
			nearest = off
		EndIf
		If !sawThem && player.IsDetectedBy(beast)
			sawThem = True
			Say(how + ": detects them at " + (off / 70.0) + " m after " + (Utility.GetCurrentRealTime() - began) + " s, in sight " + beast.HasLOS(player))
		EndIf
		If !fights && beast.GetCombatState() == 1
			fights = True
			Say(how + ": fights at " + (off / 70.0) + " m after " + (Utility.GetCurrentRealTime() - began) + " s, its target is the player " + (beast.GetCombatTarget() == player))
		EndIf
		If player.GetActorValue("Health") < health - 1.0
			bitten = True
			Say(how + ": hurts them, " + (health - player.GetActorValue("Health")) + " at " + (off / 70.0) + " m after " + (Utility.GetCurrentRealTime() - began) + " s")
		EndIf
		Utility.Wait(0.25)
	EndWhile
	Say(how + ": over, detected " + sawThem + ", fought " + fights + ", bit " + bitten + ", nearest " + (nearest / 70.0) + " m, swims " + beast.IsSwimming() + ", z " + beast.GetPositionZ())
	beast.StopCombat()
	beast.Disable()
	beast.Delete()
	player.StopCombat()
	player.RestoreActorValue("Health", 100000.0)
	Utility.Wait(2.0)
EndFunction
