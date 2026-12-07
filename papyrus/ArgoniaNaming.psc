Scriptname ArgoniaNaming Hidden
{ArgoniaNaming (our SKSE plugin ArgoniaNaming.dll): Skyrim's race menu split in two for the opening. Call one just before Game.ShowRaceMenu().}

; a new game's race, face and body screen: Done closes it with no name prompt
Function Shape() global native

; Okeeh's question: the menu opens on its name entry alone, and the name given closes it
Function NameOnly() global native
