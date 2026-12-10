# Research for the interface: sources

Web research of 2026-12-10, done in four passes by research agents and read by the designer. Every claim carries its
source. UNSOURCED marks what could not be confirmed: Nexus Mods, the STEP wiki and UESP refused automated reading, and
nothing was done to get round that. What the research changed in the design is in `compared.md`; measurements of
the game's own files are in `skyrim-menus-measured.md`.

## What matters most

- Total conversions keep Skyrim's and SkyUI's list interface and change the font, the loading screens, the main menu's
  look, and add a menu only where a system is new (Enderal's skills, Skywind's stats). Part 2, section 1.
- The main menu is three separable parts: the emblem model (`meshes/interface/logo/logo.nif`), the smoke model, and
  `startmenu.swf` (the list, the corner logo). Background art goes on models, not inside the Flash file: a user who
  replaced the picture inside `startmenu.swf` lost every button. Parts 1 and 2.
- Fonts go in through `fontconfig.txt` and a font library file; SkyUI's own repository shows the exact files. Part 2.
- Closed-permission reskins are now shipped as patches applied on the player's machine (Dynamic Interface Patcher):
  the same idea as our rule to ship recipes, not files. Part 2, section 3.
- TrueHUD's Flash sources are public (GPL-3.0 with a modding exception), so its widgets can be redrawn properly. Part 2.
- For agents: tokens in one file, real type, generated art only for plates and materials, a screenshot loop, then a
  person's eye. Part 3.
- Floors: body text 28 px at 1080p, subtitles 46 px with a backing, contrast 4.5 to 1. Part 4, section 11.

## Part 1. How mods change the main menu and the interface (first pass)

Nexus pages and the STEP wiki often refused direct fetches (HTTP 403), so most claims come from search snippets. Anything not confirmed is marked UNSOURCED.

### 1. Main menu
- Logo mesh: a replacer places `meshes/interface/logo/logo.nif` (and its textures) as a loose file. Anniversary Edition reads `logo01ae.nif` in the same folder, so copy and rename. Source: https://www.nexusmods.com/skyrimspecialedition/articles/3610
- Menu fog/smoke is a particle mesh, `meshes/interface/intmenufogparticles.nif`. Removers delete or edit it, or set its scale to 0. Another mod (for example a particle patch for ENB) can overwrite it. Source: https://www.nexusmods.com/skyrimspecialedition/mods/24187?tab=posts and https://www.nexusmods.com/skyrim/mods/100224
- Fog removers are described as needed for background-image replacers. Source: same pages.
- Bethesda logo (bottom left): a cleaned `startmenu.swf` ("ReCleaned Menu") removes it. So the logo in the corner is in the SWF; the big logo is the NIF. Source: https://www.nexusmods.com/skyrimspecialedition/mods/86506
- Background wallpaper replacers also ship a wallpaper texture beside the logo mesh (uninstall notes list both). Source: https://www.nexusmods.com/skyrimspecialedition/mods/33574
- Whether a background needs the SWF: the sources show backgrounds done with mesh + texture (no SWF). Moving the menu list or logo needs a SWF edit: UNSOURCED beyond the ReCleaned example.
- Menu music record (MUSMain or similar in Skyrim.esm): UNSOURCED. Enderal mods swap menu music (https://www.nexusmods.com/skyrimspecialedition/mods/74017 lists music swaps; not verified for record type).
- Loading screen logo: UNSOURCED.
- Total conversions: Enderal SE own logo UNSOURCED (only background and music replacers found, https://www.nexusmods.com/enderalspecialedition/mods/703). Bruma, Skyblivion, Vigilant, Apotheosis main menus: UNSOURCED. Skyblivion has 50 unique loading screens and a list-style UI per a developer diary: https://wccftech.com/skyblivion-looks-gorgeous-in-the-latest-developer-diary/amp/
- Main Menu Redone / Randomizer / Design Replacer / Simple Replacer: names not confirmed by any page found: UNSOURCED.

### 2. Full UI reskins
- SkyUI 6 was built with JPEXS, which the announcement says is needed to edit Skyrim UI SWFs. SkyUI also needs SKSE64. Source: https://www.nexusmods.com/franbow/news/15472
- Source for the vanilla and SkyUI UI: Mardoxx's "Unofficial Skyrim UI SDK" contains decompiled/reconstructed vanilla files. Its README lets mod authors use them without asking but they must credit the SkyUI team. Source: https://github.com/Mardoxx/skyrimui
- SkyUI's own repo (schlangster/skyui) has `build`, `dist`, `misc`, `src` and an MIT-style disclaimer. Its build method (.fla, Flash version) is NOT stated on its page: UNSOURCED. Source: https://github.com/schlangster/skyui
- Dear Diary Dark Mode: a HUD and menu overhaul needing SkyUI and SkyHUD; settings in `interface/deardiary_dm/config.txt`; warm and white text variants. Source: https://stepmodifications.org/wiki/SkyrimSE:Dear_Diary_Dark_Mode_-_SkyUI_Menus_Replacer_SE
- Untarnished UI, Dragonbreaker UI, Immortal UI, New Horizons are all skins built on Dear Diary Dark Mode (Immortal also on TrueHUD). One of them states it used JPEXS and Paint.net. Source: same search, https://www.nexusmods.com/skyrimspecialedition/mods/60837
- Nordic UI: tools listed are JPEXS, Inkscape, FL Studio; it edits `hudmenu.swf`; needs SkyUI and SkyHUD; designed for the Sovngarde font; text must be converted to shapes before import to JPEXS. Its button art file `buttonart.swf` overrides other mods' by load order. Source: https://www.nexusmods.com/skyrim/mods/118641 and https://www.nexusmods.com/skyrimspecialedition/mods/51634
- Edge UI, Enderal's UI, Outlander UI, Wind UI (ImGui): UNSOURCED.
- Known conflict pattern: any mod editing `hudmenu.swf` or `buttonart.swf` conflicts with HUD replacers; TrueHUD skins are separate from hudmenu mods. Source: pages above.
- Loose edited SWFs work in `Interface/` when the ini allows loose files. Source: https://forums.nexusmods.com/topic/571485-opening-skyrim-interface-graphics-in-photoshopflash

### 3. Fonts
- Guide: STEP "Understanding Fonts" (403 to fetch; summary from search): https://wiki.step-project.com/Guide:UnderstandingFonts
- `fontconfig.txt`: lines starting `fontlib` list font swf libraries; lines starting `map` bind an alias (like "$SkyrimBooks") to a font name found in a declared library; a last section sets valid characters (validNameChars). Source: STEP link above.
- Three routes: edit the existing font SWFs, add a new `fonts_something.swf` and a `fontlib` line, or make menus embed fonts. The second is usual. Source: same.
- Building a font SWF: embed the font in a SWF in Adobe Flash Pro (text box, select font, "Embed Font"), then set the name in fontconfig. Source: https://www.nexusmods.com/skyrimspecialedition/mods/34182/ (as quoted by search; page refused fetch).
- Scaleform's own font config reference: https://help.autodesk.com/cloudhelp/ENU/ScaleformStudio-Help/scaleform_studio_help/getting_started/using_fonts/configuration_files.html
- To learn font names, read the fontconfig.txt of the font mod. Source: Typography for Skyrim SE page above.
- Default glyph coverage, vanilla alias list and HUD/menu sizes: UNSOURCED.

### 4. HUD pieces
- Compass lives inside `hudmenu` (core HUD parts are in .gfx; compass has no separate SWF). Sources: https://forums.nexusmods.com/topic/474495-compass-swf-or-dds-location and https://forums.nexusmods.com/topic/905371-the-great-mountain-that-is-the-skyrim-hud
- Core files said to be GFX: quest_journal, hudmenu, racesex_menu, safezone, textentry, tutorialmenu. Others are SWF. Source: https://forums.nexusmods.com/topic/715552-interface-modding
- Map file appears to be `Interface/map.swf`, not mapmenu.swf. Source: SkyUI-related page https://www.nexusmods.com/skyrimspecialedition/mods/74483/
- TrueHUD: widgets in `TrueHUD_widgets.swf`; shout outline art in `truehud_shoutoutline.swf` (export image in JPEXS Images tab, edit, reimport). Skins are separate mods. Source: https://www.nexusmods.com/skyrimspecialedition/mods/63212 (via search)
- moreHUD, loadingmenu, dialoguemenu, messagebox, cursormenu, SkyUI inventory and journal file details: UNSOURCED for Skyrim (a Fallout 4 list exists: https://scrivener07.github.io/BGS-Handbook/wiki/fo4/interface/reference/menus).
- Loading screen LSCR models: UNSOURCED.

### 5. Font licences
- OFL FAQ: fonts may be bundled in games and software, original or modified, and the software sold; fonts cannot be sold alone; modified fonts with a Reserved Font Name must be renamed; include copyright and licence text. Source: https://openfontlicense.org/ofl-faq/
- Cinzel: OFL (https://www.fontsquirrel.com/fonts/cinzel). EB Garamond: OFL 1.1 (https://www.fontsquirrel.com/fonts/eb-garamond). Cormorant: OFL (https://github.com/CatharsisFonts/Cormorant).
- Almendra, Uncial Antiqua: UNSOURCED here (both are on Google Fonts; check their specimen pages).
- Sovngarde font (used by Nordic UI): licence UNSOURCED.
- Whether Scaleform font embedding counts as OFL "embedding": UNSOURCED; the FAQ permits bundling in software.

## Part 2. How mods change the main menu and the interface (second pass)

Nexus, STEP, UESP refused fetches and were not retried. Search-result snippets from the search tool are cited as "search snippet". Anything not confirmed is UNSOURCED.

### 1. Total conversions

**Enderal (SureAI), Skyrim SE**
- SkyUI is built in; a user is told not to install it separately (search snippet, Nexus Enderal SE pages, e.g. https://www.nexusmods.com/skyrimspecialedition/mods/2004). Not fetched.
- The Enderal UI font is Dumbledor 3 Thin. A Nexus mod ports it to Skyrim SE (https://www.nexusmods.com/skyrimspecialedition/mods/14356, search snippet). So Enderal has its own font; the file name inside Enderal is UNSOURCED.
- SkyUI's own repo has a folder `src/Enderal` with a skill-tree menu: SkillMenu.fla, SkillMenu.as, SkillTreeView.as, ButtonGrid.as, DataLoader.as, SkillMenuData.txt (https://api.github.com/repos/schlangster/skyui/contents/src/Enderal). Shows Enderal's own menu was built as an extra SWF on the SkyUI base. Who made it: UNSOURCED.
- Main menu, background, music, loading screens of Enderal: UNSOURCED. Only fan add-ons seen: a "Dragonbreaker UI" Enderal addon covering Hero menu, Tween menu, Main menu, Loading screen frame, Text entry (search snippet, Nexus Enderal SE category https://www.nexusmods.com/enderalspecialedition/mods/categories/13/). Shows these are the menus a total conversion reskins.
- SureAI forum thread surfaced but not read: https://forum.sureai.net/viewtopic.php?p=102765

**Skyblivion**
- Previews show redesigned birthsign and class menus, "more colourful", plus redesigned loading screens with layered art and combined old/new tips (https://www.tweaktown.com/news/107458/new-skyblivion-gameplay-video-shows-off-upgraded-lockpicking-new-colorful-menus-remade-gear/index.html, https://www.gamer.org/skyblivion-remake-adds-interactive-menus-and-improved-prologue-footage/ ; search snippets).
- Core inventory, map, magic stay Skyrim list style, per the same reports.
- Main menu: UNSOURCED. Files changed: UNSOURCED.

**Beyond Skyrim: Bruma**
- Has its own loading screens (UESP lists 106 files: https://en.uesp.net/wiki/Beyond_Skyrim:Cyrodiil/Loading_Screens, search snippet). They are LSCR records inside the mod, so loading-screen mods conflict with them (Nexus note, search snippet).
- Main menu and UI changes: UNSOURCED, likely none.

**Skywind**
- FAQ: UI, combat and graphics are based on Skyrim SE, not Morrowind. The constellation skill menu is replaced with a mix of Fallout 3/NV and the Morrowind stats menu (https://tesrskywind.com/faq/, search snippet).
- Main menu: UNSOURCED.

**Vigilant, Apotheosis, The Forgotten City:** no reachable page describes their menus. UNSOURCED. (Vigilant and Apotheosis are quest/gameplay mods; no evidence of UI work.)

Lesson for us (as built, a fact about the field): the convention is the same everywhere: keep the SkyUI/Skyrim list UI, replace font, loading screens, main menu look, and add one custom menu where a system is new (Enderal skills, Skywind stats).

### 2. SkyUI source and the SDK

**schlangster/skyui** (https://github.com/schlangster/skyui; API listing).
- Top level: `build`, `dist`, `misc`, `src`, `README.md`. 1,397 commits on master (GitHub page). API says last push 2023-05-11.
- `src/` folders: CLIK, Common, CraftingMenu, Enderal, FavoritesMenu, HUDWidgets, ItemMenus, MapMenu, MessageBox, ModConfigPanel, PauseMenu, Resources, version.as. Menus are .fla files with .as ActionScript 3 beside them (e.g. `src/PauseMenu/quest_journal.fla` plus Quest_Journal.as, SystemPage.as).
- `src/Resources` has fonts_en_snk.fla, gfxfontlib.fla, button art, icon .fla themes (celtic, curved, psychosteve, straight), mapMarkerArt.fla, mcm.psd.
- `build/` has fontconfig.txt, fonts_console.swf, fonts_en.swf, gfxfontlib.swf, and `build/skyui/config.txt` (key bindings, search box settings).
- fontconfig.txt content: `fontlib "fonts_console.swf"`, `fontlib "fonts_en.swf"`, then `map "$EverywhereFont" = "Futura CondensedLight" Normal`, `$StartMenuFont`, `$DialogueFont`, `$SkyrimBooks`, `$DragonFont` etc. (https://raw.githubusercontent.com/schlangster/skyui/master/build/fontconfig.txt). This is the exact mechanism to swap fonts.
- No build script found (no Makefile/ant). Flash version for SkyUI itself: UNSOURCED. The sister SDK says Flash Professional.
- Licence: no LICENSE file (API `license` is null, /license 404). README has only an "AS IS" MIT-style disclaimer, thanks to Bethesda, and a link to the SDK. No grant of reuse is stated. Treat as unlicensed: do not copy its code or art into shipped work. Permission is UNSOURCED (the SkyUI Nexus page may say; not reachable).

**Mardoxx/skyrimui, "Unofficial Skyrim UI SDK"** (https://github.com/Mardoxx/skyrimui)
- Contents: `src/` with the decompiled and reconstructed vanilla .fla and .as for nearly every menu: startmenu, loadingmenu, hudmenu, inventorymenu, map, quest_journal, console, lockpickingmenu, racesex_menu, creditsmenu, textentry, levelupmenu, messagebox, CLIK, gfxfontlib.fla etc. `bin/` build output, `_extras/fonts` (fonts used in the flas), `_extras/translates`.
- INSTRUCTIONS file: "Builds with: Adobe Flash Professional v10.0.2, v11.5.1.349. Copy ./bin/* to <Skyrim Dir>/Data/Interface." Note: racesex_menu depends on textentry (https://raw.githubusercontent.com/Mardoxx/skyrimui/master/INSTRUCTIONS).
- Terms (README): "You may use the decompiled/reconstructed vanilla source files in your mod without explicit permission. You must give us, the SkyUI team, credit." Plus the AS IS disclaimer. No LICENSE file (API 404).
- Caution for us: these are Bethesda's decompiled files. Our rule 0003 says never commit game files or decompiles. So use them as reading, never commit. Policy call is the lead's.
- startmenu has only MainSaveLoadList.as and StartMenu.as in src; loadingmenu has only LoadingMenu.as (API listing).

### 3. Reskin methods

**FFDec**
- The reachable write-up is Fallout 4's BGS Handbook (same Scaleform/Flash): open the SWF in FFDec, File > Export to FLA (Flash CS6 format), edit in Adobe Animate, publish with Flash Player 11.2, ActionScript 3.0, only .swf output, disable "Automatically declare stage instances"; text fields must link to the shared fonts_en.swf or they render as rectangles; hot reload works for non-persistent menus, the HUD needs a restart (https://scrivener07.github.io/BGS-Handbook/wiki/fo4/interface/guides/menu-replace/restore). It says FFDec direct patching is "not the conventional way".
- It gives no steps for replacing shapes, images or colours. A Skyrim step-by-step for those: UNSOURCED. Search snippets say STEP's "Understanding Fonts" guide and UESP "General:Fonts" cover fonts_en.swf in FFDec (https://stepmodifications.org/wiki/Guide:UnderstandingFonts, https://uesp.net/wiki/General:Fonts), not read.
- Fonts: normal route is build a font SWF, put it in Data\Interface, add a `fontlib` line and `map` lines in fontconfig_*.txt (Nexus forum topic, search snippet: https://forums.nexusmods.com/topic/475351-change-book-font; A7 Fonts ships fonts_a7.swf). Matches SkyUI's fontconfig above. How to embed glyphs: gfxfontlib.fla and fonts_en_snk.fla in SkyUI `src/Resources` are working examples. "gfxexport"/"FontGen" write-ups: UNSOURCED. Autodesk Scaleform font help exists (https://help.autodesk.com/cloudhelp/ENU/Scaleform-Help/scaleform_help/font/part_2.html), not read.
- Dynamic Interface Patcher (https://github.com/Cutleast/Dynamic-Interface-Patcher, docs https://moddingforge.com/docs/dip): patches closed-permission UI mods locally. Its steps: copy mod to temp, patch shapes, convert SWF to XML, patch XML, convert back to SWF. Patches are JSON/XML diffs, no files redistributed. Official patch list includes Nordic UI and Untarnished UI (Nexus page 96891, search snippet). A good model for shipping a reskin without shipping Bethesda's SWF: ship the diff, not the file.

**Main menu logo**
- Logo is a 3D mesh `meshes/interface/logo/logo.nif`. AE needs copies `logo01ae.nif` and `logo01aeanimated.nif`. Textures include `textures/interface/objects/logo02_d.dds`, `logo01_n.dds` (Nexus pages, search snippets: https://www.nexusmods.com/skyrim/mods/100224, https://www.nexusmods.com/skyrimspecialedition/mods/101818).
- Bethesda logo (bottom left) is in startmenu.swf. One SE mod ships an edited startmenu.swf, made by extracting with BAE and decompile/recompile with JPEXS (https://www.nexusmods.com/skyrimspecialedition/mods/86506, search snippet; the exact edit steps UNSOURCED).
- Background: a forum user who replaced the image inside startmenu.swf lost all buttons (https://forums.nexusmods.com/topic/474794-help-replacing-the-main-menu-background, snippet). Another thread: the main menu is the player in a blank cell with the swf as overlay, so the background is not the cell. So replace nif/textures, and take care editing the SWF.
- Main menu replacer by name from snippets: an SE mod that sets layout, logo, background and cursor (Nexus 145863 "File information"); one inspired by Edge UI. Not described further.

**TrueHUD skins**
- TrueHUD source (https://github.com/Ersh1/TrueHUD, GPL-3.0 with modding exception, per its README) has `swf/` with TrueHUD.fla, TrueHUD_Assets0-2.fla, TrueHUD_Widgets.fla, `swf/HUD/TrueHUD.as`, `swf/Widgets`. So the skin art lives in the flas; the HUD swf is `TrueHUD.swf`.
- A skin on Nexus is installed over TrueHUD (needs 1.1+) and overwrites four of its files (Nexus 65752, snippet). Which four files: UNSOURCED. A how-to to make skins: UNSOURCED.

### 4. Loading screens
- UESP LSCR page (search snippet, not fetched; fetch denied): a loading screen is a fully rendered 3D scene about one object. The LSCR record has a NIF field pointing to a Static, plus initial scale and rotation values. https://en.uesp.net/wiki/Skyrim_Mod:Mod_File_Format/LSCR
- Picture-only screens: make a plane in Blender, put the picture on it as texture (Nexus forum reply, snippet: https://forums.nexusmods.com/topic/1559373-creating-custom-loading-screen-models). Transform may need adjusting.
- Tools: Jampi0n's Easy Loading Screen Generator; a tutorial mod 61059 with Photoshop file and three DDS (snippets). Not read.
- Mod conflicts: UI mods can override loading screens; reinstall and decline their loading-screen option (snippet). Mods such as Bruma carry their own screens.
- loadingmenu.swf edits (frame, tips): UNSOURCED beyond SDK's `src/loadingmenu`. Enderal addon above restyles a "loading screen frame".
- Our ruling (docs/owner-rulings.md:306): loading-screen facts are changed to fit our world.

### 5. Wind UI, Edge UI, Untarnished UI, Nordic UI
- Wind UI (196534): no reachable page found. UNSOURCED.
- Edge UI by Eugene: a base overhaul; a community add-on recolours and reshapes it and its maintainer says they will maintain it; compatibility fixes are separate downloads, e.g. a TrueHUD patch (Nexus 143678 / 63879, snippets). Patches must win the load order.
- Untarnished UI: includes compatibility patches, a main font replacer, redone button art (snippet). Nordic UI: patch ecosystem (e.g. SkyUI AIO Survival patch); art permissions open at release (snippet). Using Nordic UI beside a separate widescreen fix breaks; use the combined mod (snippet).
- Both Nordic and Untarnished have closed permissions for skins, which DIP was written to get around (snippet, Nexus 96891).
- SkyUI 6 news: mods that override SkyUI menus must be updated for new aspect ratios; JPEXS FFDec is credited as the tool that made editing SWFs possible (https://www.nexusmods.com/silverchains/news/15472 mirror, snippet).
- Methods in detail (files per mod): UNSOURCED. Mechanism evident: each overhaul replaces SkyUI's swf files and icons, fonts, and textures in Data\Interface, so two overhauls conflict file by file.

### Gaps
Enderal main menu and loading screens; Skyblivion main menu; Vigilant, Apotheosis, Forgotten City; Wind UI; TrueHUD skin file list; shape/colour FFDec guide for Skyrim; SkyUI's licence permission and Flash version.

## Part 3. Coding agents, image generators, and not looking made by AI

Date: 2026-12-10. Read-only web research. Every claim has a url. UNSOURCED marks what I could not confirm. Several sites refused or truncated fetches (uxdesign.cc 403; PC Gamer body cut; styledictionary.com/getting-started 404); I did not work around them.

### Findings first

1. Tokens: the W3C Design Tokens Community Group format reached its first stable version (2025.10) in Oct 2025. Style Dictionary reads it. Use it as the one source of colours, spacing, type.
2. The loop that works for coding agents is render, screenshot, look, fix. Anthropic's own playbook says two or three rounds is normal.
3. Anthropic's frontend-design skill exists to stop "distributional convergence" (Inter, purple gradients). Its advice transfers: one distinctive type choice, a dominant palette with sharp accents, defined as variables.
4. Image generators are good at whole-screen concepts, textures and ornaments. They are bad at lettering, matching sets from separate prompts, and nine-slice parts. Draw all text in the engine or in real type.
5. On fal: Recraft V3 for vector styles (and a separate vectorize endpoint that returns real SVG), Ideogram V3 for lettering and style references, FLUX Kontext for edits from your own art, BiRefNet for alpha.
6. Not looking AI is mostly restraint: few motifs from the setting, real fonts, a tight palette, a grid, and hand finishing.

### (a) Coding agents making game UI and design systems

### Design tokens
- The Design Tokens Community Group (W3C community group, not a W3C Standard) published its first stable spec, Design Tokens Format Module 2025.10, on 2025-10-28. https://w3.org/community/design-tokens/2025/10/28/design-tokens-specification-reaches-first-stable-version/ and https://www.w3.org/community/reports/design-tokens/CG-FINAL-format-20251028/
- Format: JSON; each token has `$value`, optional `$type`, `$description`, `$extensions`, `$deprecated`. Groups can hold `$root` and use `$extends`. Types: color, dimension (px/rem), fontFamily, fontWeight, duration, cubicBezier, number; composites strokeStyle, border, transition, shadow, gradient, typography. Aliases use `{group.token}`. https://www.designtokens.org/tr/drafts/format/ (the page is a draft that describes 2025.10 as the latest published version)
- Style Dictionary supports DTCG input (`$value`, `$type`, `$description`); v5 is current; one third-party repo shows DTCG JSON turned into CSS custom properties. The DTCG FAQ lists Style Dictionary as supporting the format. https://www.designtokens.org/faq/ ; example pipeline: https://raw.githubusercontent.com/uncinq/design-tokens/HEAD/docs/STYLE-DICTIONARY.md . I did not read the official Style Dictionary docs (a docs URL gave 404); official site is styledictionary.com (UNSOURCED beyond the search listing).
- For us (inference, UNSOURCED): one tokens JSON could feed the HTML mock-ups as CSS variables and also the Scaleform/SWF or texture-export steps through a small custom transform.

### Building screens in HTML/SVG/CSS, then exporting
- SpriteCook's guide describes a pipeline: make the whole-screen concept, make components from it on transparency, split into PNGs, mark nine-slice borders, hand the PNGs, manifest and concept to a coding agent as the layout target. It is vendor marketing and one author's process. https://www.spritecook.ai/blog/generate-game-ui-with-ai
- The same guide says nine-slice: corners fixed, edges stretch one way, middle both ways; icons and decorations need none. https://www.spritecook.ai/blog/generate-game-ui-with-ai
- Unity's UI Generator pairs a texture generator (panel fills, backgrounds) with an assistant; framed as prototyping. https://unity.com/blog/unity-ai-ui-generator
- HTML/SVG-to-game export specifically for Skyrim: UNSOURCED in this research (not searched; belongs to the project's own tooling).

### Iterate-by-screenshot loops
- Anthropic's academy course "Give Claude a feedback loop" recommends: give Claude a browser or screenshot tool and the mock, then implement, screenshot, compare, adjust; two or three rounds is normal. https://academy.claude.com/courses/ai-native-sdlc-playbook/give-claude-a-feedback-loop (as summarised by search; I did not open the page)
- Practitioner write-up with Claude Code and a browser: "LLMs work well when they can verify their own output"; "what it looks like is the most valuable UI context there is"; the agent caught a double border it had made; warns agents reach for hacks like `!important`. https://dev.to/ashmortar/the-eyes-have-it-closing-the-agentic-design-loop-3819
- Playwright MCP is the common route; screenshot only after the page is ready (networkidle); no design skill gets visuals right every time, so human review still matters. Summary of community sources: https://qaskills.sh/blog/claude-code-screenshot-frontend-verification-mcp , https://argos-ci.com/blog/playwright-mcp-visual-testing , https://raw.githubusercontent.com/Ludenox-GIT/portable-agent-skills/main/skills/ui-preview-loop/SKILL.md
- A critic notes the main beneficiary of the preview loop is the AI, not the team (UNSOURCED beyond a search snippet).
- Fit to us: our rule already says screenshots must be looked at cold and questioned; this matches.

### Anthropic's guidance on frontend design
- Anthropic blog: models sample from the most common patterns, which it calls distributional convergence; "Safe design choices ... dominate web training data." The skill tells Claude to: avoid Inter, Roboto, Arial, system fonts; "Pick one distinctive font, use it decisively"; use extreme weight and size contrast; commit to one cohesive aesthetic with CSS variables; "Dominant colors with sharp accents outperform timid, evenly-distributed palettes"; build atmosphere with layered gradients and patterns; one orchestrated load animation, not scattered effects; vary themes, and avoid recurring defaults such as Space Grotesk. https://claude.com/blog/improving-frontend-design-through-skills
- Skill text mirrors: https://www.mintlify.com/anthropics/skills/reference/frontend-design , https://skills.sh/anthropics/claude-plugins-official/frontend-design
- A reviewer found the skill has filler motivation and no code examples or templates. https://tessl.io/registry/skills/github/anthropics/skills/frontend-design/review (snippet only)
- Practitioner pieces: https://medium.com/@porter.nicholas/anthropic-skills-marketplace-the-anti-ai-slop-ui-design-skill-a572d0cfef4f ; https://dev.to/recca0120/from-functional-to-stunning-a-walkthrough-of-web-design-skill-23f7 (titles only; not read).
- Note: it is web-oriented. For a game, replace "avoid Inter" with "pick a font that belongs to Black Marsh" and keep the rest.

### Practitioner write-ups on game UI with Claude/GPT/Cursor
- Not found as a distinct body of practitioner work. The nearest are the vendor and community items above. UNSOURCED for Cursor or GPT game-UI case studies.

### (b) Image generators for game UI

### Good at / bad at
- Good: one cohesive whole-screen concept, because the model draws everything in one pass; components made from the same concept reference match; scoped gap-filling. https://www.spritecook.ai/blog/generate-game-ui-with-ai
- Good: textures and panel fills as backgrounds. https://unity.com/blog/unity-ai-ui-generator
- Bad: button and other text is "often garbled"; elements from separate prompts drift in lighting, palette and border weight; wrong counts of buttons; slicing a mockup leaves overlaps. https://www.spritecook.ai/blog/generate-game-ui-with-ai
- Bad: lettering is a known giveaway ("uneven lettering or strange-looking characters"). https://www.destructoid.com/4-times-game-devs-got-called-out-for-leaving-ai-assets-in-a-game/ (snippet-level)
- Pixel-exact frames and alpha edges: the generator returns raster with no true alpha; use a segmentation model for alpha (below). Nine-slice must be marked by hand (SpriteCook above). The claim "bad at pixel-exact frames" is my inference; UNSOURCED directly.

### Workflows
- Concept first, three or four edit passes, then components referencing that one concept, same reference every batch; generate the concept at high resolution. https://www.spritecook.ai/blog/generate-game-ui-with-ai
- Vectorise: Potrace turns black-and-white bitmaps (PBM/PGM/PPM/BMP) into SVG, PDF, EPS, DXF and more; Mkbitmap pre-processes grey or colour. https://potrace.sourceforge.net/
- VTracer (open source) traces colour raster to SVG, with CLI and Python/JS/Rust; says it is more compact than Illustrator Image Trace and handles colour unlike Potrace. https://github.com/visioncortex/vtracer
- Recraft vectorize on fal returns image/svg+xml at $0.01 per image. https://fal.ai/models/fal-ai/recraft/vectorize
- Assemble by hand, finish by hand: "generate ornaments and materials, assemble" is the common advice, but I found no 80.lv or Reddit thread confirming it. UNSOURCED for a named designer's workflow. A CapCut guide only says base looks then a manual pass. https://www.capcut.com/ideas/ai-image/ai-image-for-game-design
- Upscaling and edge cleaning: no source read. UNSOURCED (fal has upscalers, not opened).

### fal.ai models by job (pages read)
- Recraft V3 (`fal-ai/recraft/v3/text-to-image`): styles realistic_image, digital_illustration, vector_illustration with sub-styles (engraving, linocut, pixel art); `colors` input for a preferred palette; `style_id` for a custom style; $0.04 per image, $0.08 for vector styles. The page says nothing of SVG; output was a .webp, so use the vectorize endpoint for SVG. https://fal.ai/models/fal-ai/recraft-v3/llms.txt . Good for ornaments, emblems, flat icons.
- Recraft V4 Pro (`fal-ai/recraft/v4/pro/text-to-image`) listed as design-focused. https://fal.ai/explore/best-image-models (not opened separately)
- Ideogram V3 (`fal-ai/ideogram/v3`): "exceptional typography handling"; up to 10 MB of style reference images in `image_urls`; style codes; palette by preset or RGB with weights; ~70 style presets; negative prompt, seed. No price on the page. https://fal.ai/models/fal-ai/ideogram/v3/api . Good for emblem lettering, but still draw real type for anything that must be exact.
- FLUX.1 Kontext [pro] (`fal-ai/flux-pro/kontext`): edit from text plus a reference image; preserves character consistency, edits text in images, style transfer; $0.04 per image. https://fal.ai/models/fal-ai/flux-pro/kontext . Good for "make this panel in the style of our own art".
- Nano Banana Pro (`fal-ai/nano-banana-pro`): up to 14 reference images; listed for typography and photoreal. GPT Image 2: "best-in-class text rendering" per fal's page. https://fal.ai/explore/best-image-models
- BiRefNet (`fal-ai/birefnet`): background removal to transparent PNG; light/heavy variants; 1024 or 2048 working size; optional foreground refine and mask export. https://fal.ai/models/fal-ai/birefnet . Use for alpha.
- Imagen 4, Seedream, Qwen-image: not read. UNSOURCED. FLUX Krea LoRA stream is listed for brand consistency via LoRA. https://fal.ai/explore/best-image-models
- Suggested mapping (inference from the pages): concept and texture plates with Nano Banana Pro or FLUX; ornaments and emblems with Recraft vector styles then vectorize; lettering ideas with Ideogram; edits from our own art with Kontext; alpha with BiRefNet; final type in engine fonts.

### (c) Not looking AI

### The tells practitioners list
- Still-image hallmarks: oversaturation, plastic skin, perfectly even lighting, heavy bokeh, near-symmetrical framing, no grain. https://kompozy.io/guides/the-ai-design-aesthetic
- Glossy as the house style (Fast Company). https://fastcompany.com/91001568/one-year-in-the-gen-ai-aesthetic-is-already-a-tired-trope
- "Everything feels art-directed even when nobody has actually art-directed anything." https://creativepool.com/bhiorns/articles/how-to-avoid-making-creative-work-that-looks-like-ai.35166
- Excess: more gradients, glow, shadow, motion; "restraint is harder to fake and reads as confidence"; cut effects that serve no purpose. https://github.com/Laith0003/ux-skill/wiki/Anti-AI-slop-ban-list
- Inconsistency and garbled lettering; Pragmata's director recreated "AI errors" on purpose, including inconsistency (headline and snippet only; article body would not load). https://www.pcgamer.com/games/action/pragmatas-devs-created-human-made-ai-slop-to-mimic-the-uncanny-feel-of-llm-art
- Gold, border, ornament is the stock look of AI "fantasy game UI frames" on Adobe Stock (keyword evidence only). https://stock.adobe.com/images/fantasy-game-ui-frames/975429117
- Purple gradients and Inter. https://claude.com/blog/improving-frontend-design-through-skills
- Over-rendered gloss, filigree soup, mushy detail, inconsistent line weight and light direction, centred glowing objects: named in the brief; I found no art-director source stating them in those words. UNSOURCED.

### What designers do
- Treat AI output as a first draft; give explicit references; pick one primary direction and keep its signature traits; review rough sketches before rendering. https://creativepool.com/bhiorns/articles/how-to-avoid-making-creative-work-that-looks-like-ai.35166 ; https://github.com/Laith0003/ux-skill/wiki/Anti-AI-slop-ban-list
- A style guide gives cohesion; once set, "avoid special cases and exceptions at all costs." https://www.oreilly.com/library/view/practical-game-design/9781787121799/80924693-5248-46d4-85a6-5082e8e15dd6.xhtml
- Same shape language, colours, type for similar actions. https://pixune.com/blog/game-ui-design/
- Typography matters to the theme: period-setting, diegetic, series art direction. https://medium.com/the-space-ape-games-experience/video-game-typography-part-2-art-direction-39b69158a721 ; a Dark Souls-inspired UI chose a serif with a golden touch. https://www.behance.net/gallery/170479815/Tarnished-UI
- Beastieball dev: using one motif for everything hurt readability of info. https://gamedeveloper.com/art/deep-dive-developing-a-clear-and-consistent-visual-language-in-the-ui-of-beastieball
- Metaphor: ReFantazio UI is praised as coming from a designer new to games, i.e. a strong idea carried through. https://www.gamesradar.com/games/jrpg/the-lead-ui-designer-on-metaphor-refantazio-had-never-designed-for-a-game-before-he-just-rolled-up-and-made-some-of-the-best-ui-ive-ever-seen-in-a-jrpg (title only)
- Grids and spacing systems, limited palettes, photographic or in-engine texture sources, vector redraws: no game-specific source found. UNSOURCED; the tokens and Anthropic palette advice above are the closest.

### Recommendations (for the redesign, each from the evidence above)
1. One tokens file (DTCG JSON) for colour, spacing, type scale; build CSS from it. Source: designtokens.org format and spec news.
2. Draw all lettering in real fonts; never keep generated text. Source: SpriteCook "ignore button text"; Ideogram still not exact.
3. Make one concept per screen, then generate components only against that concept, on transparency; BiRefNet for alpha; mark nine-slice by hand. Source: SpriteCook, BiRefNet page.
4. Use Recraft vector styles with a fixed `colors` palette for ornaments, then Recraft vectorize or VTracer to get clean SVG you can redraw. Source: Recraft V3 and vectorize pages, VTracer.
5. Pick two or three motifs from Black Marsh (reeds, scales, silt) and one typeface; cut all other ornament. Source: Anthropic blog (one font, dominant palette), anti-slop wiki (restraint).
6. Screenshot loop with Playwright, two or three rounds, then a cold human look. Source: Anthropic academy, dev.to write-up.

Covered: fal model pages (Recraft V3, vectorize, Ideogram V3, Kontext, BiRefNet, best-image-models), DTCG spec, Potrace, VTracer, Anthropic blog, SpriteCook, searches on slop tells and game UI · Skipped: Imagen 4, Seedream, Qwen-image, GPT-image pages, 80.lv and Reddit threads (search returned none), uxdesign.cc (403), official Style Dictionary docs (404), PC Gamer body (truncated).

## Part 4. How the best interfaces of this kind were designed

Purpose: lessons for the Black Marsh interface (Skyrim SE conversion, Argonian swamp, Hist religion, stepped-pyramid xanmeer ruins, souls-like combat).
Rule used: each claim has a source url. UNSOURCED means I could not confirm it. Several sites refused automated fetches (UESP 403, Rock Paper Shotgun mirrors, gamebanshee 403, Fextralife partial). I did not work around them. Where only a search summary exists, I say so.

### Findings first

1. Skyrim's own designers chose the look from a brief, not from the setting. Todd Howard: "What if Apple made a fantasy game?" The goal was browsing lots of data fast. One critic says it never says "medieval gothic". Source: https://www.gameinformer.com/games/the_elder_scrolls_v_skyrim/b/xbox360/archive/2011/01/28/skyrim-menu-system-overhaul.aspx and https://gamedeveloper.com/design/thematic-storytelling-through-menu-design
2. The best fantasy interfaces tie the menu to the fiction (Killer7's menus, Pentiment's fonts as characters, Hades's classical headers). The one generic-menu example cited as the worst offender is Skyrim itself. Same Game Developer article.
3. FromSoftware publishes none of its UI type choices. Every claim that Elden Ring uses Optima or Trajan is unconfirmed. Do not copy a font name from a blog. Source: https://madegooddesigns.com/elden-ring-font/
4. The numbers that matter for our play machine (a streamed 1080p picture): console body text at least 26 px at 1080p (Xbox), 28 px floor (Amazon 10-foot, via Game Accessibility Guidelines), subtitles 46 px, contrast 4.5:1 for normal text, 3:1 for large, 7:1 in a high-contrast mode. Sources below.
5. Compression harms text first. Thin strokes, coloured text and small sizes fail first. White text with a dark outline survives best. Sources below.

### 1. Morrowind

- Morrowind was the first Elder Scrolls built for consoles. A UI-design blog says contextual buttons were needed, and the journal's tabs with sub-tabs suited controller navigation. Some PC players disliked losing one-click access. Source: https://trialsanderrorsux.blogspot.com/2016/12 (secondary, a blog, not a developer).
- Ken Rolston (lead designer) is reported to have called the journal a big step up from Daggerfall's, and its hypertext links "a completely useless hypertext linking thing". Only a headline and snippet were readable. Source: https://www.gamesradar.com/games/the-elder-scrolls/morrowind-lead-explains-origin-behind-the-third-elder-scrolls-rpgs-journal-and-how-his-initial-concepts-couldve-been-the-foundation-of-something-cool-but-never-got-made-and-shouldnt-have-been-made (full text not read).
- Fan overhauls such as UI Remastered keep the book-and-scroll look. Source: https://kezyma.github.io/html/uiremastered.html (snippet only).
- No Bethesda statement on the visual source of the journal was found. UNSOURCED.
- Lesson: windows that look like objects in the world (book, scroll, journal) were the Morrowind identity. Oblivion and Skyrim moved to a streamlined console look. Our Black Marsh interface can return to "objects in the world", with a swamp material in place of parchment.

### 2. Skyrim vanilla

Principles, from the Game Informer feature (Jan 2011), https://www.gameinformer.com/games/the_elder_scrolls_v_skyrim/b/xbox360/archive/2011/01/28/skyrim-menu-system-overhaul.aspx:
- Bethesda dropped the Oblivion and Fallout 3 menu system and built a new streamlined one.
- Howard: "What if Apple made a fantasy game? How would this look?" Goal: browse items tangibly, like cover art in iTunes. "It's very good at getting through lots of data quickly, which is always a struggle with our stuff."
- The compass hub: the menu button opens four directions (inventory/magic/map/skills) instead of returning to the last page.
- Items are full 3D models you rotate. Howard: "It becomes an interesting time sink."
- The skills menu is a night sky of constellations. Three nebulae (thief, warrior, mage), six constellations each, 18 skills. Perks light stars. Howard: each player's sky differs.
- Favourites open on D-pad up; the list sorts alphabetically and cannot be reordered (the cause of much player complaint, see SkyUI).
- Constellations were a fight. Todd Howard wanted the sky to show how skills relate. Bruce Nesmith (lead designer) preferred a plain list and objected throughout production. Source: https://pcgamer.com/games/the-elder-scrolls/todd-howards-game-design-power-is-knowing-when-to-make-things-simple-and-digestible-according-to-skyrims-lead-designer and https://everythingedinburgh.com/games/news/todd-howard-simple-digestible-design-nesmith/ (search summary; read the originals before quoting).
- Type: Futura Condensed Light and Medium, compiled into SWF files in Interface.bsa. A modder notes the whole UI was laid out around the narrow, space-efficient face. Sources: https://en.uesp.net/wiki/General:Fonts and https://www.fontsinuse.com/uses/6493/the-elder-scrolls-v-skyrim. No Nordic typeface in vanilla (search summary of the same sources).
- Technology: Scaleform Flash, close to ActionScript 2 (community source: https://forums.nexusmods.com/topic/715552-interface-modding; BGS handbook https://scrivener07.github.io/BGS-Handbook/wiki/fo4/interface, secondary).
- Console first: PC Gamer headline "consoles are our lead skew" (E3 2011). Body text did not load. Source: https://www.pcgamer.com/e3-2011-the-elder-scrolls-v-skyrim-interview-consoles-are-our-lead-skew. Consequence: a PC guide says the vanilla UI "is aimed more at consoles than keyboard and mouse". Source: https://www.gamepressure.com/theelderscrollsvskyrim/skyui/z6a0da
- Criticism: "beautifully streamlined" but does not "exactly communicate the medieval gothic that pervades the rest of the game". Source: https://gamedeveloper.com/design/thematic-storytelling-through-menu-design
- UI designer: Natalia Smirnova developed the interfaces for Oblivion, Fallout 3 and Skyrim (UESP interview page, 403 to my fetch; found by search at https://en.m.uesp.net/wiki/General:Natalia_Smirnova_Interview). Her own words were not read. UNSOURCED beyond the credit.
- The smoke main menu (dragon smoke / title screen) and the "compass" naming: no designer interview found. UNSOURCED.

### 3. SkyUI

- Authors' own stated goals: not found. The GitHub repo lists snakster, T3T and Mardoxx; Psychosteve appears as a contributor. https://www.github.com/fabd/skyrimui (search summary). UNSOURCED for their words.
- What it did: rebuilt the inventory, magic, alchemy, enchanting and smithing menus for mouse use; adds the MCM and SkyUILib for modders. Sources: https://www.gamepressure.com/theelderscrollsvskyrim/skyui/z6a0da and https://sourceforge.net/projects/skyui.mirror/
- Lesson: the thing players ask of Skyrim's UI is lists they can sort, columns, search and mouse. A conversion that drops this will be compared with SkyUI whether we like it or not. Inference.

### 4. Dark Souls and Elden Ring

- Fonts: FromSoftware does not publish them. Elden Ring's wordmark is "often reported" to start from Agmena with Mantinia-like engraved capitals, spacing customised; the in-game UI is "readable serif and sans-serif faces", names are "best guesses". Source: https://madegooddesigns.com/elden-ring-font/ (secondary; the page itself marks these unconfirmed). A claim that Dark Souls's logo is Adobe Garamond Pro Bold (https://designbeep.com/?p=110305) has no source. Optima and Trajan claims: UNSOURCED.
- The YOU DIED and bonfire-lit banners: no designer statement found; no serious typographic analysis found. UNSOURCED. (A UX write-up at https://uxdesign.cc/the-ux-and-ui-of-elden-ring-42036ad0e24c returned 403; not read.)
- Minimal HUD: a player-critic finds the Dark Souls UI "serviceable" on a controller. The one real fault is the start menu: it does not pause, and it swallows attack and interaction presses while open, so players die with a menu open. Source: https://www.wurb.com/stack/archives/6774. Lesson: a menu in a real-time combat game must be unmistakably open or closed.
- Item descriptions are the lore channel. FromSoftware translator Ryan Morris: much of the lore comes from reading item descriptions and other side material; a lot of the information has to be gleaned from them. Source: https://gamesradar.com/games/action-rpg/long-time-dark-souls-and-elden-ring-dev-thinks-miyazaki-stores-the-entire-lore-in-his-head
- Direction: Miyazaki asked artists for "a certain level of refinement and elegance"; "muddy or messy is definitely not good". Blighttown was to carry "a deep sadness" and be "bitterly cold". Source: https://darksouls.wiki.fextralife.com/Dark+Souls+1+-+Design+Works+Interview. That page says nothing on UI, fonts or HUD.
- Lessons: few, small, quiet elements; type that is plain where it must be read fast; lore voice lives in item text, which is our writing job, not a font job.

### 5. Enderal (SureAI)

- UI type: SureAI used the font Dumbledor 3 Thin; a Nexus mod ports it to Skyrim. Source: https://www.nexusmods.com/skyrimspecialedition/mods/2004/? (search summary). Enderal's class system uses a modified SkyUI (PC Gamer making-of: https://www.pcgamer.com/the-making-of-the-biggest-skyrim-mod-ever).
- SureAI's own UI goals or HUD design notes: not found. UNSOURCED.
- Community reskins of Enderal's Hero, Tween, Main menu and loading frame show the full Skyrim UI can be replaced: https://www.nexusmods.com/enderalspecialedition/mods/446 (search summary).
- Lesson: a Skyrim total conversion that wants a different feel can skin menus, loading frame and fonts. The SWF route is proven.
- Caution: thin fonts are a hazard on streamed video (section 12).

### 6. Disco Elysium

- Dialogue is the interface. Robert Kurvitz: the team used Twitter's feed as the model for chat because "people don't actually read the text of the tweet; they ... get the main idea". Text scrolls up in a column. Source: https://80.lv/articles/disco-elysium-working-on-ui-design
- Skill checks show the skill, its attribute and the roll in the option itself; red checks are one-time, white checks can be retried. Source: https://awkwardmixture.blogspot.com/2020/03/disco-elysium-skill-checks.html (search summary).
- The Thought Cabinet nearly sank the project ("quagmire"). Source: https://gamespot.com/articles/how-the-feature-that-almost-sunk-disco-elysium-was/1100-6472676/ (search summary).
- Logo is a bespoke painted logotype; UI font unconfirmed. Source: https://madegooddesigns.com/disco-elysium-font/. A later patch added dyslexia-friendly fonts: https://pcgamer.com/disco-elysium-has-dyslexia-friendly-fonts-now
- Art director Aleksander Rostov: "if the writers put so much effort into bringing people to life, the artists should try to match it" (search summary, https://www.gamesradar.com/the-making-of-disco-elysium-how-zaum-created-one-of-the-most-original-rpgs-of-the-decade/).
- Lessons: colour-code and label the kind of check or reply; make skim reading possible; give a plain font option.

### 7. Hades

- Supergiant has not published the UI fonts; the wordmark and lettering are custom. A fan page calls the UI a "hand-illustrated interface" with ornamental borders and painterly portraits, with clean readable faces for body text and classical stylised faces for headers. Source: https://madegooddesigns.com/hades-font/ (secondary; font names unconfirmed). Cinzel is only a free stand-in suggested by that site.
- Credit: Josh Barnett handled FX art, UI design and animations (MCV, search summary: https://mcvuk.com/?p=216051).
- Interviews checked cover design philosophy, not typography. UNSOURCED for Supergiant's own words on UI.
- Lesson: one rule for the whole game: ornament lives in headers and borders, plain faces carry body text.

### 8. Pentiment

- Obsidian and the lettering firm Lettermatic made six fonts, over 2,700 glyphs, some inked by hand with period tools. Fonts signal a character's education and class; a scribe full of mistakes may be an impostor. Source: https://lettermatic.com/custom/pentiment
- Josh Sawyer: "It's not an exaggeration to say that no feature set took as much time from all departments as the text rendering." Fraktur had to be adapted to stay faithful and readable. A mid-line font switch in the animated writing confused testers. Source: https://gamebanshee.com/96xr8 (403 to my fetch; quotes from search summary, which cites a Rock Paper Shotgun mirror; unverified wording).
- Text is written out before the player's eyes, with spelling mistakes and ink splatters. There is an easy-reading mode that replaces the stylised fonts; the fonts only ever add redundant information. Source: https://pcgamer.com/how-pentiments-hand-crafted-fonts-give-pen-and-ink-a-voice (page body did not load; from search summary).
- Lessons: type can carry who is speaking (class, learning, species); budget heavily for text rendering; always offer a plain reading mode. For Argonians: a Hist-taught hand, a Marsh trader hand and a Cyrodiilic imperial hand could differ the same way. Inference.

### 9. Hollow Knight, Blasphemous, Darkest Dungeon

- Hollow Knight: health as masks top left, soul as a round vessel beside it. A blog argues the HUD is subtle to suit the art style (https://medium.com/@brdelfino.work/ux-and-ui-in-game-design-exploring-hud-inventory-and-menus-5d8c189deb65, commentary, not a developer). Perpetua or any Team Cherry type choice: UNSOURCED. Facts: https://hollowknight.wiki/w/Knight
- Darkest Dungeon: creative director Chris Bourassa draws the UI art himself, and crafted the art style to reinforce tone and design. Source: https://pcgamer.com/interview-darkest-dungeon-2s-new-3d-look-monsters-the-narrator-and-its-surprising-aspirational-spirit. Its typeface and UI process: UNSOURCED.
- Blasphemous (The Game Kitchen): nothing found. UNSOURCED.
- Lesson (inference): meters as in-world objects (masks, eyes, vessels) read faster than bars and need no text. For us: shell, egg, reed or Hist-sap vessel in place of bars.

### 10. Thematic principles (from sources)

- Treat the menu as part of the game, not a neutral conduit. Source: https://gamedeveloper.com/design/thematic-storytelling-through-menu-design
- Killer7 is the positive example: a health eye that closes (tied to its third-eye fiction), saves tied to surveillance tapes. Same article.
- The same author is "not an enemy of usability": challenge in a menu is fine only if it fits the world.
- Reference sources for visual research: Game UI Database (Edd Coates), 55,000+ screenshots and 1,700 videos from 1,341 games, filterable by screen type, colour, texture and pattern (https://80.lv/articles/game-ui-database-2-0-has-been-released and https://www.creativebloq.com/3d/video-game-design/game-ui-database-20-is-the-ultimate-free-reference-tool-for-game-designers). I did not browse the database itself. Check usage rights before reusing imagery.

### 11. Accessibility numbers (use these as the floor)

Xbox Accessibility Guidelines, 101 Text display, https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101 (read in full):
- Size is measured as body height: lowest descender to highest ascender, outline pixels count only if above 2:1 contrast.
- Console minimum default: 26 px at 1080p, 52 px at 4K. PC/VR: 18 px at 1080p. These are defaults, not ceilings.
- Players can scale text to 200 percent without loss; icons and glyphs scale with it; text inside icons meets the same minimum.
- Offer at least one sans-serif face. If a stylised face is used, offer a plain option. Complete character sets for every supported language.
- Blocks over two lines: line width at most 80 characters, line spacing at least 1.5, paragraph spacing at least 2 times line spacing, letter spacing at least 0.12 of the font size, word spacing at least 0.16.
- Offer sentence case, not all caps, for lines of text (one or two word labels excepted). Left align, not centred or justified.
- Settings that raise text size carry into error boxes and notifications.

XAG 102 Contrast, https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102 (read in full):
- Normal text and important elements 4.5:1. Large text 3:1 (console large = 52 px at 1080p). Inactive text 3:1. High-contrast mode 7:1.
- Over a non-flat background, measure against the lowest-contrast area.
- Methods: solid or adjustable background behind text, borders and outlines, colour choice, no important text baked into images (logos and pure decoration exempt).

Game Accessibility Guidelines:
- Default font size: 28 px minimum at 1080p, from Amazon's 10-foot UI guideline, a floor to exceed. Players with dyslexia find small letters harder. https://gameaccessibilityguidelines.com/?p=3285
- Subtitles: at least 46 px at 1080p, solid or semi-opaque backing, outline or shadow, at most 40 characters per line and two lines, mixed case. "Art direction should not take precedence over readability." https://gameaccessibilityguidelines.com/?p=3272
- Game Developer subtitle article: Channel 4 HD subtitles 46 px; black outline minimum, drop shadow alone not recommended; about 38 characters a line; semi-opaque backing about 50 percent; keep speaker colours light, since mid red can read as brown to colour-blind players; about a quarter-second gap between subtitles. https://www.gamedeveloper.com/audio/how-to-do-subtitles-well-basics-and-good-practices
- Both the Game Developer and GAG pages say 28 px is a floor; the XAG console figure (26 px) is slightly lower because it counts body height, not nominal size. Treat 28 px at 1080p as the working minimum for body text, 46 px for subtitles.

### 12. Readability on compressed video streams

Sources are thin; no study of game UI on a game stream was found. UNSOURCED for game-specific numbers.
- Text is high-frequency data and degrades at lower bitrate or resolution. Source: patent text at https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10455259 and a paper at https://www.jstage.jst.go.jp/article/ipsjjip/24/2/24_330/_article (blurs characters at low bitrate).
- Chroma subsampling: Parsec's engineers found that on a 4:2:0 display black and white text stayed fully readable, while red and blue text lost colour resolution. Source: https://blog.parsecgaming.com/an-introduction-to-video-compression-c5061a5d075e
- Remote desktop and game streaming: more compression blurs edges without sharp contrast, and sub-pixel anti-aliasing adds colour fringes. Source: https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12106527
- A UCL study found small sizes and low bitrates make text illegible and that text quality sways perceived quality overall: https://discovery.ucl.ac.uk/id/eprint/10060423/1/Sasse_sp66-knoche-prepub.pdf
- XAG's contrast page shows low-sharpness simulation: higher-contrast text stays legible when blurred. https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102
- Practical rules that follow (inference from the above): body text at least 28 px at 1080p, medium or regular weight not thin; no strokes thinner than about 2 px; light text with a dark outline or backing; coloured text only large, paired with a luminance difference as well as hue; avoid text on busy foliage; test every screen as a screenshot of the stream, not the game window.

### 13. What to learn for Black Marsh (inference, tied to the findings above)

Everything here is my reasoning from the sources, not a sourced claim.
- Do not repeat vanilla's "generic fantasy" (Game Developer critique). Give the menu a world: the Hist, reed-weaving, swamp-wood, bone and shell, in place of Nordic or Imperial stone. This matches CLAUDE.md's rule that nothing we add is Nordic.
- Material, not ornament: Morrowind's parchment, Pentiment's ink, Hades's painted borders each use one material. Pick one for the Marsh (woven reed and wet wood with resin, or carved shell) and use it everywhere.
- One display face, one reading face, one plain accessibility face. Display (headers, banners) can be distinctive; the reading face is plain and heavy enough for streamed video.
- Xanmeer stepped pyramids give a shape language: stepped edges, terraces, ziggurat frames for the skill or level screen, in the way Skyrim's constellations came from sky. Argonian script-like glyph ornaments are decoration only and need no contrast, but never carry meaning (XAG 102 exempts decoration).
- Hist: a leaf or sap motif for healing and progress. Hades and Hollow Knight show meters as objects; an in-world vessel avoids small text on a stream.
- Banners (death, area, kill): large text, so contrast 3:1 is enough, but add an outline for streams. YOU DIED's typography has no sourced analysis; do not claim to copy it.
- Item descriptions are where the voice lives (FromSoftware). Short, concrete, an oblique line of lore, never a stat dump.
- Menu while fighting: make open state unmistakable; consider pausing or showing a clear frame (the Dark Souls start-menu fault).
- Offer a plain font toggle, text scale to 200 percent, and a high-contrast mode (XAG).
- Speakers by hand (Pentiment) is expensive: Sawyer said text rendering took more time than any other feature. If we attempt it, budget for it or limit it to book and note titles.

### Gaps (honest list)
- No interview found with Skyrim's UI artists beyond the Game Informer feature; Natalia Smirnova's interview not read (403).
- No SkyUI author statement; no SureAI UI statement.
- No Dark Souls/Elden Ring UI designer statement; "YOU DIED" typography unanalysed.
- Hades, Hollow Knight, Darkest Dungeon, Blasphemous UI fonts unconfirmed.
- Pentiment quotes came through search summaries of pages my fetch could not open; re-read before quoting.
- Streaming readability: no game-specific measurement.

Covered: web searches (Skyrim, SkyUI, Morrowind, Enderal, FromSoftware, Disco Elysium, Hades, Pentiment, Hollow Knight, Darkest Dungeon, accessibility, compression); fetched Game Informer, Xbox XAG 101 and 102, GAG pages, Game Developer pages, 80.lv, wurb · Skipped: repo docs and plan_find (web-only brief), Game UI Database browsing, YouTube/GDC video talks (no transcripts reachable), sites that refused automated fetches.

