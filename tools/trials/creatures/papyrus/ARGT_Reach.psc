Scriptname ARGT_Reach extends Quest
{A trial, never in the player's game: how far each blow of a creature reaches, and how often one blow lands. The creature can't walk and
has one blow. The player is put in front of it at one distance after another. Started by hand: startquest.}

ActorBase[] Property Kinds Auto
String[] Property Tags Auto
String[] Property Bones Auto
{the bone of each that the blow is made with, whose place is written down as it lands}
Float[] Property Furthest Auto
{units from the creature's middle to the player's, as far as is tried. Below nothing: a whole creature, with all it can do, watched for 40
seconds from that far off, where no blow of its body reaches}
Float Property HomeX Auto
Float Property HomeY Auto
Float Property HomeZ Auto

Actor Beast
Int Swings
Float Hurt
String Landed
Float Began
Int Now

Event OnInit()
	RegisterForSingleUpdate(1.0)
EndEvent

Function Say(String asWhat)
	Debug.Trace("ARGM reach " + asWhat + " @" + Utility.GetCurrentRealTime())
EndFunction

Event OnAnimationEvent(ObjectReference akSource, String asEvent)
	If akSource == Beast && asEvent == "weaponSwing"
		Swings += 1
		Float up = NetImmerse.GetNodeWorldPositionZ(Beast, Bones[Now], False) - Beast.GetPositionZ()
		Float on = NetImmerse.GetNodeWorldPositionX(Beast, Bones[Now], False) - Beast.GetPositionX()
		Float side = NetImmerse.GetNodeWorldPositionY(Beast, Bones[Now], False) - Beast.GetPositionY()
		Landed += " swing " + (Utility.GetCurrentRealTime() - Began) + " bone " + (on as Int) + "," + (side as Int) + "," + (up as Int)
	EndIf
EndEvent

Event OnUpdate()
	Actor player = Game.GetPlayer()
	Say("begins")
	player.SetPosition(HomeX, HomeY, HomeZ)
	Now = 0
	While Now < Kinds.Length
		Blow(player)
		Now += 1
	EndWhile
	Say("ends")
	Debug.Notification("Trial ended")
EndEvent

Function Blow(Actor player)
	Float far = Furthest[Now]
	If far < 0.0
		far = -far
	EndIf
	Beast = player.PlaceAtMe(Kinds[Now], 1, True, True) as Actor
	Beast.SetPosition(HomeX, HomeY, HomeZ)
	Beast.SetAngle(0.0, 0.0, 90.0)
	player.SetPosition(HomeX + far + 200.0, HomeY, HomeZ)
	Beast.Enable()
	Utility.Wait(2.0)
	RegisterForAnimationEvent(Beast, "weaponSwing")
	; it stands where it's put: a speed only takes hold as the weight carried changes
	Beast.SetActorValue("SpeedMult", 0.0)
	Beast.ModActorValue("CarryWeight", 1.0)
	Say(Tags[Now] + ": loaded " + Beast.Is3DLoaded() + ", size " + Beast.GetScale() + ", bone there " + NetImmerse.HasNode(Beast, Bones[Now], False))
	If Furthest[Now] < 0.0
		One(player, far, 40.0, 1000)
	EndIf
	; seven distances from near to far, then four more about the last that hit
	Float hit = 0.0
	Float missed = 0.0
	Int i = 1
	While i <= 7 && Furthest[Now] > 0.0
		Float off = Furthest[Now] * i / 7.0
		If One(player, off)
			hit = off
			missed = 0.0
		ElseIf missed == 0.0
			missed = off
		EndIf
		i += 1
	EndWhile
	i = 0
	While i < 4 && hit > 0.0 && missed > hit
		Float half = (hit + missed) / 2.0
		If One(player, half)
			hit = half
		Else
			missed = half
		EndIf
		i += 1
	EndWhile
	Say(Tags[Now] + ": over, reaches " + hit + ", not " + missed)
	UnregisterForAnimationEvent(Beast, "weaponSwing")
	Beast.StopCombat()
	Beast.Disable()
	Beast.Delete()
	player.StopCombat()
	player.RestoreActorValue("Health", 100000.0)
	Utility.Wait(1.0)
EndFunction

Bool Function One(Actor player, Float afOff, Float afSeconds = 12.0, Int aiBlows = 2)
	; so many seconds at most, or until it has struck so often
	Beast.SetPosition(HomeX, HomeY, HomeZ)
	Beast.SetAngle(0.0, 0.0, 90.0)
	player.SetPosition(HomeX + afOff, HomeY, HomeZ)
	Beast.StartCombat(player)
	Swings = 0
	Hurt = 0.0
	Landed = ""
	Began = Utility.GetCurrentRealTime()
	Float health = player.GetActorValue("Health")
	Int blows = 0
	Int seen = 0
	Float still = 0.0
	While Utility.GetCurrentRealTime() - Began < afSeconds && blows < aiBlows
		Float has = player.GetActorValue("Health")
		If has < health - 0.5
			Landed += " HIT " + (health - has) + " at " + (Utility.GetCurrentRealTime() - Began) + " from " + Beast.GetDistance(player)
			Hurt += health - has
			health = has
		ElseIf has > health
			health = has
		EndIf
		If Swings > seen
			seen = Swings
			still = Utility.GetCurrentRealTime()
		ElseIf still > 0.0 && Utility.GetCurrentRealTime() - still > 1.5
			; the blow is over: both back to where they stood
			blows += 1
			still = 0.0
			Beast.SetPosition(HomeX, HomeY, HomeZ)
			Beast.SetAngle(0.0, 0.0, 90.0)
			player.SetPosition(HomeX + afOff, HomeY, HomeZ)
		EndIf
		Utility.Wait(0.05)
	EndWhile
	Say(Tags[Now] + ": at " + afOff + ", swings " + Swings + ", hurt " + Hurt + ":" + Landed)
	player.RestoreActorValue("Health", 100000.0)
	Return Hurt > 0.0
EndFunction
