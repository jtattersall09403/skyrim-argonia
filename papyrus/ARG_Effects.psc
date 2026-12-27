Scriptname ARG_Effects Hidden
{The quest form's results, carried out row by row (docs/design/quest-form.md, "How a form becomes records").
A row is one entry of three parallel arrays: Op (what to do), What (the form it acts on) and Num (its number).
Run does the rows from index From up to, not including, To, in order. Every operation is short and safe to repeat:
a row that has already happened does nothing again. Nothing here polls or keeps a state beyond one run; only a
fade, the character menu and a choice wait (for the screen or the player).
The operation numbers are QuestForm.cs's (tools/ArgoniaPlugin); a number not listed is never written.}

; ---- the quest's own steps
;  1 SetStage           Num: a stage of this quest, set unless it is already done
;  2 ShowObjective      Num: an objective of this quest, shown unless it is completed
;  3 CompleteObjective  Num: completed, if it is shown
;  4 FailObjective      Num: failed, if it is shown and not completed
;  5 SetActive          this quest becomes the tracked one
;  6 StopQuest          this quest stops (the last row of an ending)
;  7 IncSideQuests      What: Skyrim.esm's AchievementsQuest; "Side Quests Completed" on the Stats page
;  8 FailIfDead         What: a person who must live; Num: the failed ending, set if they are dead (the other rows are skipped)
;  9 SetStageIfRunning  What: a quest; Num: its stage, set only while that quest runs and has not done it
; 10 IfStageDone        What: a quest; Num: a stage; guards the next row: it runs only if that stage is done
; 11 IfQuestOpen        What: a quest; guards the next row: it runs only if that quest has not ended
; 13 IfStageAtMost      What: a quest; Num: a stage; guards the next row: it runs only if the quest's stage is at most that
; 14 IfHolds            What: an item; Num: a count; guards the next row: it runs only if the player holds that many
; 15 CompleteAll        Num: the highest objective; every objective up to it that is shown and open is completed, in order
; 16 FailAll            Num: the highest objective; every objective up to it that is shown and open is failed, in order
;                       (guards stand in a row before the one row they guard: one that fails skips the rest and that row)
; 12 StartOnStage       What: a quest started by this stage; Num: the stage it starts at
; ---- the form's results
; 20 GiveItem  21 TakeItem   What: the item; Num: how many
; 22 GiveGold  23 TakeGold   What: Gold001; Num: how much
; 24 SetNumber 25 AddNumber  What: the number's global; Num: the value
; 26 JoinFaction             What: the faction
; 27 SetRank                 What: the faction; Num: the rank (joining it first)
; 28 ChangeRegard            What: the person; Num: by how much (their relationship rank with the player, -4 to 4)
; 29 SwitchOn  30 SwitchOff  What: the reference
; 31 LockDoor  32 UnlockDoor What: the door
; 33 ShowMessage             What: the message box
; 34 SpeakerHostile          the person speaking the line attacks the player
; 35 StartQuest              What: the quest; Num: the stage it is set to
; 36 GiveOwnership           What: the reference (a container another owns); it and what it holds become the player's
; 37 TeachSpell  38 ForgetSpell  What: the spell (a spell, power or ability); the player learns or loses it
; 39 MakeEnemy   40 MakePeace    What: the faction; its people attack the player on sight, or no longer do
; 41 LeaveFaction               What: the faction; the player is no longer of it
; 42 AddPerk  43 RemovePerk     What: the perk; the player gains or loses it
; 44 MarkOnMap                  What: the map marker reference; it is shown on the map (fast travel once visited)
; 45 SetBounty                  What: the faction (a crime faction); Num: the bounty the player carries there, 0 clears it
; 46 OwnRoom                    What: the interior cell; the room and the unowned things in it become the player's
; 47 RaiseSkill                 Num: by + 100 * the skill's index in the form's skill list (see SkillName); the skill rises by `by`
; 48 OpenRecipe                 What: the recipe (a ConstructibleObject of ours); nothing to do here: its condition (this quest's stage done) opens it
; 49 LearnIngredient            What: the ingredient; the player learns every effect of it
; 50 Kill                       What: the person; killed if alive (their death triggers fire as for any death)
; 51 Fade                       Num: 1 the screen fades to black and holds (the rows after it run behind the black), 0 it fades back in;
;                               Skyrim's own hold (FadeToBlackImod, then FadeToBlackHoldImod, back by FadeToBlackBackImod), and
;                               a black still held when the rows end, or when the quest stops, always fades back in
; 52 CharacterMenu              the character menu (looks and name), as a new game's; returns once it closes
; 53 ShowChoice                 What: the message box with its buttons; waits for the press and keeps the pressed button's number
; 54 IfChoice                   Num: a button's number; guards the next row: it runs only if that button was pressed
; 55 StartFight                 What: the fight quest (its alias 0 the person, Essential while it runs); started, and the person
;                               set fighting the player
; 56 EndFight                   What: the person; the combat stops (their bleedout was the yield)
; 59 StopOther                  What: a quest (a fight quest); stopped, which clears its alias
; 57 PlayShader                 What: the effect shader; Num: seconds; played on the player (the Greybeards' word-giving)
; 58 PlaySound                  What: the sound descriptor; played at the player (the word wall's sound)
; 60 BringToPlayer              What: the person; switched on and moved a few steps in front of the player, facing them
; 61 SendHome                   What: the person; moved back to where the plugin places them
; 62 StartOther                 What: a quest (an ally's follow quest); started if it is not running
; 63 StartTimer                 What: this quest; Num: the timer alias's id; its game-hours clock starts (ARG_AliasEffects On 8)
; 64 IfMadePotion               What: the magic effect; Num: 1 a poison, 0 a potion; guards the next row: it runs only if the
;                               player holds a potion they made (a created form, id FF......) of that kind with that effect,
;                               and then one such is taken (the first the inventory lists); a bought potion is never taken
; 65 PlayScene                  What: the scene; started (it waits for its actors if they are in another scene)
; 66 IfAlive                    What: the person; Num: 1 alive, 0 dead; guards the next row: it runs only if that holds
; 67 EvaluatePackage            What: the person; chooses her package again now (a stage that frees or posts her)
; 68 Into                       What: a reference of the world (a merchant chest, a house's chest, a mark); the next row
;                               puts in or takes from it, or moves a person to it
; 71 IfHourIn                   Num: a mask of the day's 24 hours (bit h for the hour from h); guards the next row: it runs
;                               only in one of those hours
; 72 MoveTo                     What: the person; Num: steps of 80 units to the side; moved to the reference the row before
;                               named (Into), and chooses her package again (a party brought to her mark)
; 73 IfNumberIs                What: a number's global; Num: a value; guards the next row: it runs only if the number is that value
; 74 IfNumberNot               What: a number's global; Num: a value; guards the next row: it runs only if the number is not it
;                               (a sequence: each of its pieces, struck, counts on in order or resets the count, as the
;                               Arkngthamz resonators of Dawnguard's DLC01dunDBChimeMasterSCRIPT are struck in an order)
; 75 IfSeenBy                   What: a person; guards the next row: it runs only if that person is alive and has detected the player
;                               (Actor.IsDetectedBy, as Riften's jail reads its guards in dunRiftenJailSetStageOnOpen)
; 69 PutItem                    What: the item; Num: how many; put into the container the row before named
; 70 TakeFromIt                 What: the item; Num: how many; taken from the container the row before named
;                       (Fade and ShowChoice wait for the screen or the player: the only rows that do)

Function Run(Int[] op, Form[] what, Float[] num, Int from, Int to, Quest q, ObjectReference speaker = None) Global
	Actor player = Game.GetPlayer()
	Quest x
	Actor a
	Int r
	Int choice = -1
	Bool black = False
	ObjectReference into
	Int i = from
	While i < to
		Int o = op[i]
		Form w = what[i]
		Int n = num[i] as Int
		If o == 1
			If !q.GetStageDone(n)
				q.SetStage(n)
			EndIf
		ElseIf o == 2
			If !q.IsObjectiveCompleted(n)
				q.SetObjectiveDisplayed(n)
			EndIf
		ElseIf o == 3
			If q.IsObjectiveDisplayed(n) && !q.IsObjectiveCompleted(n)
				q.SetObjectiveCompleted(n)
			EndIf
		ElseIf o == 15 || o == 16
			r = 0
			While r <= n
				If q.IsObjectiveDisplayed(r) && !q.IsObjectiveCompleted(r) && !q.IsObjectiveFailed(r)
					If o == 15
						q.SetObjectiveCompleted(r)
					Else
						q.SetObjectiveFailed(r)
					EndIf
				EndIf
				r += 1
			EndWhile
		ElseIf o == 4
			If q.IsObjectiveDisplayed(n) && !q.IsObjectiveCompleted(n) && !q.IsObjectiveFailed(n)
				q.SetObjectiveFailed(n)
			EndIf
		ElseIf o == 5
			q.SetActive()
		ElseIf o == 6
			If black
				FadeBack()
				black = False
			EndIf
			q.Stop()
		ElseIf o == 7
			(w as AchievementsScript).IncSideQuests()
		ElseIf o == 8
			If (w as Actor).IsDead()
				If !q.GetStageDone(n)
					q.SetStage(n)
				EndIf
				Return
			EndIf
		ElseIf o == 9
			x = w as Quest
			If x.IsRunning() && !x.GetStageDone(n)
				x.SetStage(n)
			EndIf
		ElseIf o == 10 || o == 11 || o == 13 || o == 14
			x = w as Quest
			If (o == 10 && !x.GetStageDone(n)) || (o == 11 && (x.IsCompleted() || (x.IsStopped() && x.GetStage() > 0))) || (o == 13 && x.GetStage() > n) || (o == 14 && player.GetItemCount(w) < n)
				i += 1
				While i < to && (op[i] == 10 || op[i] == 11 || op[i] == 13 || op[i] == 14 || op[i] == 71 || op[i] == 73 || op[i] == 74 || op[i] == 75)
					i += 1
				EndWhile
			EndIf
		ElseIf o == 12 || o == 35
			x = w as Quest
			If !x.GetStageDone(n)
				x.SetStage(n)
			EndIf
		ElseIf o == 20
			player.AddItem(w, n)
		ElseIf o == 21 || o == 23
			player.RemoveItem(w, n)
		ElseIf o == 22
			player.AddItem(w, n)
		ElseIf o == 24
			(w as GlobalVariable).SetValue(num[i])
		ElseIf o == 25
			(w as GlobalVariable).Mod(num[i])
		ElseIf o == 26
			If !player.IsInFaction(w as Faction)
				player.AddToFaction(w as Faction)
			EndIf
		ElseIf o == 27
			If !player.IsInFaction(w as Faction)
				player.AddToFaction(w as Faction)
			EndIf
			player.SetFactionRank(w as Faction, n)
		ElseIf o == 28
			a = w as Actor
			r = a.GetRelationshipRank(player) + n
			If r > 4
				r = 4
			ElseIf r < -4
				r = -4
			EndIf
			a.SetRelationshipRank(player, r)
		ElseIf o == 29
			(w as ObjectReference).Enable()
		ElseIf o == 30
			(w as ObjectReference).Disable()
		ElseIf o == 31
			(w as ObjectReference).Lock(true)
		ElseIf o == 32
			(w as ObjectReference).Lock(false)
		ElseIf o == 33
			(w as Message).Show()
		ElseIf o == 36
			(w as ObjectReference).SetActorOwner(player.GetActorBase())
		ElseIf o == 37
			player.AddSpell(w as Spell)
		ElseIf o == 38
			player.RemoveSpell(w as Spell)
		ElseIf o == 39 || o == 40
			(w as Faction).SetPlayerEnemy(o == 39)
		ElseIf o == 41
			player.RemoveFromFaction(w as Faction)
		ElseIf o == 42
			player.AddPerk(w as Perk)
		ElseIf o == 43
			player.RemovePerk(w as Perk)
		ElseIf o == 44
			(w as ObjectReference).AddToMap(false)
		ElseIf o == 45
			(w as Faction).SetCrimeGold(n)
		ElseIf o == 46
			(w as Cell).SetActorOwner(player.GetActorBase())
		ElseIf o == 47
			Game.IncrementSkillBy(SkillName(n / 100), n % 100)
		ElseIf o == 49
			(w as Ingredient).LearnAllEffects()
		ElseIf o == 50
			a = w as Actor
			If a && !a.IsDead()
				a.Kill()
			EndIf
		ElseIf o == 51
			If n == 1 && !black
				FadeHold()
				black = True
			ElseIf n == 0 && black
				FadeBack()
				black = False
			EndIf
		ElseIf o == 52
			ArgoniaNaming.NameOnly() ; the race menu's name entry alone: the face and body were made at the new game
			Game.ShowRaceMenu()
			Utility.Wait(0.1)
		ElseIf o == 53
			choice = (w as Message).Show()
		ElseIf o == 54
			If choice != n
				i += 1
			EndIf
		ElseIf o == 55
			x = w as Quest
			If !x.IsRunning()
				x.Start()
			EndIf
			a = (x.GetAlias(0) as ReferenceAlias).GetActorReference()
			If a && !a.IsDead()
				a.StartCombat(player)
			EndIf
		ElseIf o == 56
			a = w as Actor
			If a
				a.StopCombat()
				player.StopCombatAlarm()
			EndIf
		ElseIf o == 59
			(w as Quest).Stop()
		ElseIf o == 57
			(w as EffectShader).Play(player, n)
		ElseIf o == 58
			(w as Sound).Play(player)
		ElseIf o == 60
			a = w as Actor
			Float ang = player.GetAngleZ()
			a.MoveTo(player, 120.0 * Math.Sin(ang), 120.0 * Math.Cos(ang), 0.0)
			a.SetAngle(0.0, 0.0, ang + 180.0)
			a.Enable()
		ElseIf o == 61
			(w as ObjectReference).MoveToMyEditorLocation()
		ElseIf o == 62
			x = w as Quest
			If !x.IsRunning()
				x.Start()
			EndIf
		ElseIf o == 63
			(q.GetAlias(n) as ARG_AliasEffects).Arm()
		ElseIf o == 64
			If !TakeMadePotion(w as MagicEffect, n == 1)
				i += 1
			EndIf
		ElseIf o == 65
			(w as Scene).Start()
		ElseIf o == 66
			If (w as Actor).IsDead() == (n == 1)
				i += 1
			EndIf
		ElseIf o == 67
			(w as Actor).EvaluatePackage()
		ElseIf o == 68
			into = w as ObjectReference
		ElseIf o == 69
			into.AddItem(w, n, True)
		ElseIf o == 70
			into.RemoveItem(w, n, True)
		ElseIf o == 71
			; the hour of the day, as a bit of the 24-hour mask Num
			Float t = Utility.GetCurrentGameTime()
			Int h = ((t - Math.Floor(t)) * 24.0) as Int
			If Math.LogicalAnd(n, Math.LeftShift(1, h)) == 0
				i += 1
				While i < to && (op[i] == 10 || op[i] == 11 || op[i] == 13 || op[i] == 14 || op[i] == 71 || op[i] == 73 || op[i] == 74 || op[i] == 75)
					i += 1
				EndWhile
			EndIf
		ElseIf o == 72
			; the person moved to the reference the row before named, Num steps of 80 units to its side (a party to its mark)
			a = w as Actor
			If a && !a.IsDead()
				a.MoveTo(into, 0.0, 80.0 * n, 0.0, True)
				a.EvaluatePackage()
			EndIf
		ElseIf o == 73 || o == 74
			If ((w as GlobalVariable).GetValue() == num[i]) != (o == 73)
				i += 1
			EndIf
		ElseIf o == 75
			a = w as Actor
			If !a || a.IsDead() || !player.IsDetectedBy(a)
				i += 1
			EndIf
		ElseIf o == 34
			a = speaker as Actor
			If a && !a.IsDead()
				a.StartCombat(player)
			EndIf
		EndIf
		i += 1
	EndWhile
	If black
		FadeBack()
	EndIf
EndFunction

; Skyrim's hold of the black screen: FadeToBlackImod fades the screen out over a second, FadeToBlackHoldImod holds it
; black (FadeOutGame fades back in by itself); FadeToBlackBackImod fades it back in from the hold.
Function FadeHold() Global
	ImageSpaceModifier fade = Game.GetFormFromFile(0x0F756D, "Skyrim.esm") as ImageSpaceModifier
	fade.Apply()
	Utility.Wait(1.0)
	fade.PopTo(Game.GetFormFromFile(0x0F756E, "Skyrim.esm") as ImageSpaceModifier)
EndFunction

Function FadeBack() Global
	(Game.GetFormFromFile(0x0F756E, "Skyrim.esm") as ImageSpaceModifier).PopTo(Game.GetFormFromFile(0x0F756F, "Skyrim.esm") as ImageSpaceModifier)
EndFunction

; One potion the player made (a created form: its id's top byte FF) of the kind asked (a poison or not) carrying the
; effect, taken from the player; false if they hold none. A bought or found potion of the same effect is never taken.
; SKSE's own Papyrus (GetNumItems, GetNthForm, the potion's effects), no plugin of ours.
Bool Function TakeMadePotion(MagicEffect eff, Bool poison) Global
	Actor player = Game.GetPlayer()
	Int k = player.GetNumItems()
	While k > 0
		k -= 1
		Potion p = player.GetNthForm(k) as Potion
		If p && Math.RightShift(p.GetFormID(), 24) == 255 && p.IsPoison() == poison
			Int e = p.GetNumEffects()
			While e > 0
				e -= 1
				If p.GetNthEffectMagicEffect(e) == eff
					player.RemoveItem(p, 1)
					Return True
				EndIf
			EndWhile
		EndIf
	EndWhile
	Return False
EndFunction

; The skill a RaiseSkill row names, as Skyrim's skill functions call it: the form's skill list, in its order.
String Function SkillName(Int i) Global
	If i == 0
		Return "Speechcraft"
	ElseIf i == 1
		Return "Sneak"
	ElseIf i == 2
		Return "Lockpicking"
	ElseIf i == 3
		Return "Pickpocket"
	ElseIf i == 4
		Return "Alchemy"
	ElseIf i == 5
		Return "OneHanded"
	ElseIf i == 6
		Return "TwoHanded"
	ElseIf i == 7
		Return "Marksman"
	ElseIf i == 8
		Return "Block"
	ElseIf i == 9
		Return "HeavyArmor"
	ElseIf i == 10
		Return "LightArmor"
	ElseIf i == 11
		Return "Smithing"
	ElseIf i == 12
		Return "Enchanting"
	ElseIf i == 13
		Return "Alteration"
	ElseIf i == 14
		Return "Conjuration"
	ElseIf i == 15
		Return "Destruction"
	ElseIf i == 16
		Return "Illusion"
	EndIf
	Return "Restoration"
EndFunction
