# Skyrim SE map marker modding (web research, 2026-12-10)
Nexus, Step wiki and forum pages refused automated reading (403 or 404), and that was respected. Their facts below come only from search results.

## 1. How icons are replaced
- SkyUI moved icons out of map.swf into mapmarkerart.swf (Nexus mod pages via search: https://www.nexusmods.com/skyrimspecialedition/mods/64777 and /98867 and skyrim/mods/26822). map.swf still has the bottom bar, search, local map.
- Compass icons live in hudmenu (hudmenu.swf; older hudmenu.gfx in interface/exported).
- Colour/shape mods edit these swf with JPEXS FFDec: right-click shape, Raw Edit fillStyles, or Replace with SVG/image (forum https://forums.nexusmods.com/topic/5343315-custom-map-marker-icons).
- Size: one mod lowers MARKER_BASE_SIZE in SkyUI map.swf script to 50 or 75 percent (https://forums.nexusmods.com/topic/13466003-reduce-marker-size-on-map).
- Atlas Map Markers SE (https://www.nexusmods.com/skyrimspecialedition/mods/24104) resizes icons in map.swf and has an MCM size slider. Colour mods overwrite its map.swf, so they conflict. No export-name list ("NordicRuinMarker") found online; read it from the swf in FFDec.
- Paper Maps markers (/64777): compass variants for VanillaSkyHUD and Less Intrusive HUD II.

## 2. New types or re-drawn only
- Without SKSE: only existing enum indexes can be re-drawn; adding is "harder" (forum above).
- Map Marker Framework (Exit-9B, SKSE plugin): https://github.com/Exit-9B/MapMarkerFramework. Reads Data\MapMarkers\<PluginStem>.json. iconDefinitions: name, source{path, exportNames[2]}, scale, discoveryMusic, hideFromHUD. mapMarkers: refID + iconName. Existing icons edited by index; indexes from decompiled swf or CommonLibSSE source. Claims far more than 256 icons, so not limited by the vanilla enum. Local-map markers by locType, vendorList or location (most specific wins).
- Art: one swf, exactly two exported sprites (discovered, undiscovered). Scale 1.333333 for towns, 0.666667 for minor places.
- CoMAP (https://www.nexusmods.com/skyrimspecialedition/mods/56123): SKSE framework, adds map and compass marker designs, JSON assignments (Skyrim.json), no ESP; DLL ini sets obscured undiscovered markers and marker size; ships 50/75 percent size options; mods ship own marker file (Bruma does).
- Not verified: "Map Markers Plus", "Extended Map Markers", "Infinity UI", "Simple Map Markers" (nothing found).

## 3. Pixel sizes
- Not found in any source. Only scale numbers above. Measure shape bounds in FFDec on mapmarkerart.swf and hudmenu.swf (stage units).
- Undiscovered state: separate sprite per marker (framework doc). Compass Overhaul can show undiscovered as "?" marker; vanilla undiscovered markers vanish on some custom setups.

## 4. Compass Navigation Overhaul
- Page not found by name. Nearest: Compass Overhaul (https://www.nexusmods.com/skyrimspecialedition/mods/74484): hides undiscovered locations or shows a "?"; ini bShowUndiscoveredLocation Markers; supports Atlas SE, Bruma with CoMAP. Keyword/Atlas-based icon decision not confirmed; art replaceability not confirmed (403).
