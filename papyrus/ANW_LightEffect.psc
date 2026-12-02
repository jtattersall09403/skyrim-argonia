Scriptname ANW_LightEffect extends ActiveMagicEffect
{The effect of the lesser power "Argonia Light": the region's light moves to the next of the three looks (A, B, C, then A again) and a notification names the look now on. Looks are parallel lists of our weathers (atmosphere.json "looks"), so the region's weather of the same kind in the next look sits at the same index. Looks other than the first hold until the next cast; back on the first, the region's own weathers run again.}

FormList[] Property Looks Auto
String[] Property Names Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Weather now = Weather.GetCurrentWeather()
	Int look = 0
	Int i = -1
	While look < Looks.Length && i < 0
		i = Looks[look].Find(now)
		If i < 0
			look += 1
		EndIf
	EndWhile
	If i < 0
		Debug.Notification("Argonia Light: this weather is not one of the new world's looks")
		Return
	EndIf
	Int nextLook = (look + 1) % Looks.Length
	Weather w = Looks[nextLook].GetAt(i) as Weather
	If nextLook == 0
		Weather.ReleaseOverride()
		w.ForceActive(False)
	Else
		w.ForceActive(True)
	EndIf
	Debug.Notification("Argonia Light: look " + Names[nextLook])
EndEvent
