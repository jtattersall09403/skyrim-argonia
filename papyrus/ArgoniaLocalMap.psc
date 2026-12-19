Scriptname ArgoniaLocalMap Hidden
{ArgoniaLocalMap (our SKSE plugin ArgoniaLocalMap.dll): the map's markers.}

; Hides a map marker again that a save still shows and the player never found: its ExtraMapMarker is visible and cannot
; be travelled to. A save keeps a marker's visible flag, so a marker an older list showed stays on the map until this
; is called. Returns true when it hid the marker, false when it left it (found, already hidden, or not a marker).
bool Function HideIfUnfound(ObjectReference akMarker) global native
