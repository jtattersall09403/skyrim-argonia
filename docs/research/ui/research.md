# Research for the interface: sources

Web research of 2026-12-10 and 2026-12-11, done in seven passes by research agents and read by the designer. Every claim carries its
source. UNSOURCED marks what could not be confirmed: Nexus Mods, the STEP wiki and UESP refused automated reading, and
nothing was done to get round that. What the research changed in the design is in `compared.md`; measurements of
the game's own files are in `skyrim-menus-measured.md`.

## What matters most

- Total conversions stay with Skyrim's and SkyUI's list interface and change the font, the loading screens, the main menu's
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

Lesson for us (as built, a fact about the field): the convention is the same everywhere: stay with the SkyUI/Skyrim list UI, replace font, loading screens, main menu look, and add one custom menu where a system is new (Enderal skills, Skywind stats).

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
- Format: JSON; each token has `$value`, optional `$type`, `$description`, `$extensions`, `$deprecated`. Groups can contain `$root` and use `$extends`. Types: color, dimension (px/rem), fontFamily, fontWeight, duration, cubicBezier, number; composites strokeStyle, border, transition, shadow, gradient, typography. Aliases use `{group.token}`. https://www.designtokens.org/tr/drafts/format/ (the page is a draft that describes 2025.10 as the latest published version)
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
- Note: it is web-oriented. For a game, replace "avoid Inter" with "pick a font that belongs to Black Marsh" and follow the rest.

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
- Treat AI output as a first draft; give explicit references; pick one primary direction and stay with its signature traits; review rough sketches before rendering. https://creativepool.com/bhiorns/articles/how-to-avoid-making-creative-work-that-looks-like-ai.35166 ; https://github.com/Laith0003/ux-skill/wiki/Anti-AI-slop-ban-list
- A style guide gives cohesion; once set, "avoid special cases and exceptions at all costs." https://www.oreilly.com/library/view/practical-game-design/9781787121799/80924693-5248-46d4-85a6-5082e8e15dd6.xhtml
- Same shape language, colours, type for similar actions. https://pixune.com/blog/game-ui-design/
- Typography matters to the theme: period-setting, diegetic, series art direction. https://medium.com/the-space-ape-games-experience/video-game-typography-part-2-art-direction-39b69158a721 ; a Dark Souls-inspired UI chose a serif with a golden touch. https://www.behance.net/gallery/170479815/Tarnished-UI
- Beastieball dev: using one motif for everything hurt readability of info. https://gamedeveloper.com/art/deep-dive-developing-a-clear-and-consistent-visual-language-in-the-ui-of-beastieball
- Metaphor: ReFantazio UI is praised as coming from a designer new to games, i.e. a strong idea carried through. https://www.gamesradar.com/games/jrpg/the-lead-ui-designer-on-metaphor-refantazio-had-never-designed-for-a-game-before-he-just-rolled-up-and-made-some-of-the-best-ui-ive-ever-seen-in-a-jrpg (title only)
- Grids and spacing systems, limited palettes, photographic or in-engine texture sources, vector redraws: no game-specific source found. UNSOURCED; the tokens and Anthropic palette advice above are the closest.

### Recommendations (for the redesign, each from the evidence above)
1. One tokens file (DTCG JSON) for colour, spacing, type scale; build CSS from it. Source: designtokens.org format and spec news.
2. Draw all lettering in real fonts; never ship generated text. Source: SpriteCook "ignore button text"; Ideogram still not exact.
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
- Fan overhauls such as UI Remastered stay with the book-and-scroll look. Source: https://kezyma.github.io/html/uiremastered.html (snippet only).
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
- Game Developer subtitle article: Channel 4 HD subtitles 46 px; black outline minimum, drop shadow alone not recommended; about 38 characters a line; semi-opaque backing about 50 percent; make speaker colours light, since mid red can read as brown to colour-blind players; about a quarter-second gap between subtitles. https://www.gamedeveloper.com/audio/how-to-do-subtitles-well-basics-and-good-practices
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

## Part 5. Deeper pass: designers on their interfaces, the "AI look", accessibility numbers

Date: 2026-12-11. Read-only web research. About 47 pages opened and read through the fetch tool. Every quote below is taken from a page I opened; the url sits beside it. Anything I could not open or confirm is marked UNSOURCED. I did not get past refusals: pages that returned 403 are listed at the end and were left alone.

### Findings first

1. The best primary material I could open is on typography and process: Lettermatic's Pentiment case study, Kurvitz on Disco Elysium, Howard on Skyrim's Apple idea, Bourassa on Darkest Dungeon's rules. The Souls designers have said almost nothing public about their HUD or menus. Treat any "Miyazaki on UI" claim as UNSOURCED.
2. The accessibility numbers are firm and agree with each other: console text 26 px at 1080p, PC 18 px at 1080p, body contrast 4.5:1, large text 3:1, high-contrast mode 7:1, subtitles 46 px at 1080p (two sources), 38 to 40 characters a line, two lines at most, dark box behind subtitles.
3. The "AI look" has a short, repeatable list of tells (below). The strongest named sources are Sam Goree (a researcher who tested Midjourney), Miguel Nogueira (senior concept artist), Kosta Canatselis (UI designer) and Tanya Donska (designer). The game-industry case that is best documented is Call of Duty: Black Ops 6, and it was caught by extra fingers.
4. Gaps: no Natalia Smirnova interview could be opened (UESP refused the fetch). No Morrowind or Oblivion designer account about the parchment look could be opened. Nothing usable on Hollow Knight, Hades or Witcher 3 UI typography from the makers.

### Part 1. Designers' own accounts

### Skyrim

- Todd Howard, Game Informer, 2011: the team asked "What if Apple made a fantasy game? How would this look?" He compared browsing items to iTunes album covers, where the music "becomes tangible", and praised Apple as "very good at getting through lots of data quickly", which he called a constant challenge for Bethesda. He liked 3D item views because players can "explore every single thing you pick up." https://gameinformer.com/games/the_elder_scrolls_v_skyrim/b/xbox360/archive/2011/01/28/skyrim-menu-system-overhaul
  - Principle: tangibility and speed through lots of data. Typography and colour were not discussed on the page.
- Skyrim's dragon script. Pagliarulo (Bethesda): "The visual language was Todd Howard's idea." He wanted "something that could look like it was carved into stone with a dragon's talon." The symbols were "designed and drawn by the late Adam Adamowicz." https://elderscrolls.bethesda.net/en-AU/news/how-bethesda-game-studios-made-skyrims-dragon-language
  - Process lesson: one art director's single image of material (stone, talon) drove the glyph shapes.
- Skyrim's art lead Matthew Carofano (Inverse): "there's a realism and grittiness" in the reference films; later lighting added "fog and the mist and the god rays and more color." Nothing on UI. https://www.inverse.com/gaming/skyrim-art-interview-exclusive-nintendo-switch-2
- Constellation skill screen: search coverage says Howard wanted the star art to shape how skills relate; Bruce Nesmith pushed for a plain list and later said he was wrong. I read this only in a search summary of the otakukart and PC Gamer pieces; the pages were not opened. UNSOURCED beyond the summary.
- Natalia Smirnova (interface artist, Oblivion/Skyrim): the 2005 UESP interview is the primary source (https://en.m.uesp.net/wiki/General:Natalia_Smirnova_Interview). The fetch returned 403, so I have no quotes. UNSOURCED. I found no interview of her about Skyrim, the main menu smoke or the dragon emblem. Anything said about the emblem's design origin (for example "modelled on Akatosh") came from a brand blog and is UNSOURCED.

### Morrowind

- Ken Rolston, Michael Kirkbride, Todd Howard on the journal and parchment: I could not open any page where they say it. The GamesRadar piece on Rolston and the journal was cut off by the fetch; only its headline was readable. UNSOURCED.

### Oblivion and why Bethesda moved away

- Game Informer's Skyrim feature (above) is the only Bethesda-side reason I could read: the new menu was built from scratch on a "friendlier, Apple" model. A search summary reports the magazine called Oblivion's menus "a cumbersome medieval equivalent to Excel documents." I did not see that sentence on a page I opened. UNSOURCED. A critic's essay (damicat) says Oblivion's menus were built for consoles, with nested tabs and large text showing few items. Opinion, not a developer statement.

### Dark Souls, Bloodborne, Elden Ring

- Miyazaki, Dark Souls design-works interview: nothing on UI. What he says about art direction: "I always tried to maintain a certain level of refinement and elegance in all designs", and he "often told the artists that muddy or messy is definitely not good." He gave artists minimal direction such as "make something you can trust with your life on the battlefield." https://darksouls.wiki.fextralife.com/Dark+Souls+1+-+Design+Works+Interview
- Miyazaki, PlayStation Blog 2022: nothing on UI. He says of a mechanic, "Things like this weren't immediately apparent to players", which is as close to a UI regret as he comes. https://blog.playstation.com/2022/01/28/an-interview-with-fromsoftwares-hidetaka-miyazki/
- The "YOU DIED" banner: no designer account exists in anything I opened. Font-listing sites say Adobe Garamond Bold; the one careful site (madegooddesigns) calls the lettering bespoke and says its own description is "an informed observation." UNSOURCED.
- Outside UI people:
  - Bruno Dias (Failbetter Games designer): "it seems incurious to me to just proclaim that it's bad in a general sense." Also: "I don't think every single decision [FromSoft] makes is perfectly intentional and objectively correct." https://kotaku.com/elden-ring-ui-ux-user-experience-interface-fromsoftware-1848637410
  - Valentine Powell (Blizzard UI engineer), reported not quoted: intrusive UI does not need to be in every game because it works elsewhere.
  - Dark Souls blog critique (wurb): the menu is not full-screen so it does not draw attention to itself, but it does not pause the game and blocks only attacks: "It's the partial disabling that's so confounding." Many deaths came from not realising it was still open. https://www.wurb.com/stack/archives/6774
  - Superjump: markers "share the same green, so they are hard to tell apart"; recommends colour-coding by category. Optional lore through item text: "Players are not forced, although it may be helpful to read a few of the items." https://superjumpmagazine.com/analysing-the-ux-design-of-elden-ring
- Lesson for us: the Souls style (small HUD, no pause, text hidden in item descriptions) draws sharp criticism from UI people. Copy the sparse HUD, not the unclear menu state.

### Enderal

- SureAI told RPGWatch they use "a custom menu coded in flash instead of the beautiful 'star-menu'" because the perk system was overhauled. A Nexus interview says they first tried to alter Skyrim's perk menu but "couldn't find a way to remove the obsolete skill trees." PC Gamer says the class system uses a modified SkyUI. These come from search summaries; the three pages were refused or cut off when I opened them. UNSOURCED beyond the summaries. I found no SureAI post on main menu look.

### Kingdom Come: Deliverance

- Michal Jarolimek (Warhorse UI programmer, Interface In Game): "My job was to elevate and polish the prototype into a full-fledged version." He rewrote the main menu's ActionScript, optimised the HUD, improved inventory and map, and is proud of the map's cloud parallax. Approach: "You don't want to reinvent a wheel." https://interfaceingame.com/articles/interview-with-michal-jarolimek
- A working UI designer's teardown of KCD II (habr, Russian, my reading): beautiful medieval-styled menus, but the HUD "is not contextual", NPC subtitles in a serif face are hard to read on horseback, and a large control-hint popup stays "until you hold Esc." He suggests hiding the compass in duels and cites Zelda's stamina wheel that shows only when changing. https://habr.com/en/articles/925516
- Warhorse design principles on UI: none found. UNSOURCED.

### The Witcher 3

- Nothing from CD Projekt's UI team opened. The RPGSite page on the Blood and Wine menu overhaul only says the aim was "improved functionality and a significant bump in how visually pleasing the menus are." https://www.rpgsite.net/feature/4832-a-look-at-the-witcher-3s-menu-overhaul
- Stan Just interview: refused. UNSOURCED.

### Hollow Knight

- Ari Gibson (Game Informer): the visual goal was "Keep it simple"; for the map, "a visual balance for the map that suggested just enough" so it avoided clutter; the player should feel like "an explorer entering uncharted lands." https://www.gameinformer.com/2018/10/16/the-making-of-hollow-knight
- UI font: Team Cherry has not published it. Fan guides disagree. UNSOURCED.

### Hades

- Supergiant tweet quoted by Kotaku: "Even the simple act of opening a menu screen in a game is an opportunity for that game to draw you into its world." UI and VFX artist kirbyLFO has made the menu animations since Transistor. https://kotaku.com/the-art-of-hades-1845443438
- Fonts: "Supergiant Games has not published a full breakdown of every UI font"; the wordmark and UI lettering were "created specifically for the game." (secondary site) https://madegooddesigns.com/hades-font/
- Principle drawn from the tweet: a menu is part of the world, not a shell around it.

### Pentiment (best primary source)

- Lettermatic case study:
  - Over 2,700 glyphs drawn, "many by hand with paper and ink"; 5 styles; over 50 pages of mood boards.
  - Riley Cran built Humanist Script with curves; it "felt too cold", so he added imperfection. "What I was missing was the imperfection."
  - Danelle Cheney drew with her non-dominant left hand to model a less skilled writer.
  - Humanist Script has 4 versions of every letter, Peasant Script has 3, so type does not repeat as it does in machine type.
  - A "skill axis" lets fonts signal education and social standing, giving characters "a typographic voice" in a game with no spoken dialogue.
  - "Historical forms were modernized where needed so contemporary readers could parse them", and Humanist Script is the readable default in accessibility settings.
  https://lettermatic.com/custom/pentiment
- Art team (Inverse): "they also have different fonts that represent them speaking"; "Then we also had the challenge of adapting that into a usable font"; UI: "you pull it out of the scene and into our menu... You zoom into the margins and see a physical book there"; woodcut landscapes "flattened and abstracted"; a group of historians reviewed the work. https://inverse.com/gaming/pentiment-game-art-interview
- Language at Play analysis: ink colours "chosen somewhat arbitrarily" per Sawyer, though patterns appear. https://languageatplay.de/?p=3624
- Sawyer at GDC 2025 (from a search summary, page not opened): "The control you have with the fonts is unparalleled, it's fantastic"; Microsoft's accessibility teams helped; stroke-by-stroke animated writing was not met with enthusiasm. UNSOURCED beyond the summary.
- Regret or cost: Sawyer says (search summary) no feature took as much time from all departments as text rendering. UNSOURCED beyond the summary.

### Disco Elysium

- Robert Kurvitz (GamerMatters): "If you're using a computer, [the bottom right side of the screen] is where you look 60 percent of the time." "The screen weight is always at the bottom right corner." "Twitter was our, kind of, competition." "We want to build a dialogue engine that as addictive and as snappy as Twitter." https://gamermatters.com/disco-elysiums-text-box-design-is-inspired-by-how-we-use-computers-and-twitter/
- 80.lv: the team "decided to get as innovative as possible"; Kurvitz: "people don't actually read the text of the tweet, they go through and simply get the main idea of it." https://80.lv/articles/disco-elysium-working-on-ui-design
- Rostov, typefaces: UNSOURCED (no page opened).
- Regret: GameSpot (search summary only) says Kurvitz called the Thought Cabinet a "quagmire" that almost sunk the project. UNSOURCED beyond the summary.

### Darkest Dungeon

- Chris Bourassa (Game Developer): "I wanted the game to feel old and worn - like the time and place in which it's set." Palette and style: "Dark pooling blacks, gritty, loose coloring, and a flat overall style." Influences: medieval woodcuts, illuminated manuscripts, Dürer plus modern comics. https://www.gamedeveloper.com/audio/road-to-the-igf-red-hook-studios-i-darkest-dungeon-i-
- 80.lv: "a (horrific) storybook rather than a videogame"; "Hard lines and edges reflect the uncompromising gameplay"; "just a dash of cuteness in the style." https://80.lv/articles/red-hook-studios-talks-about-the-creation-of-darkest-dungeon
- Process: about a year of planning; sketchbooks "packed full of screen layouts, fresh ideas, false starts." Bourassa (search summary): a style with "a set of rules he could externalize" let him art direct himself. UI typography: UNSOURCED.

### General game UI advice

- Dorottya Kollo (Splash Damage): "UI should be guiding the user and not stand between them and the product"; "It has to represent the mood and the message of the game"; the design "must be functional and user friendly before" polish; Gears of War fonts are "chunky, dirty and monochromatic." Mistake: "some companies make the mistake of leaving the UI Design too late." https://80.lv/articles/how-to-build-interfaces-for-video-games/
- Ubisoft's Ivana Randelshofer: "encode information within multiple channels, as much as possible." https://news.ubisoft.com/en-us/article/3FpgxppxEUmS0dciV2vsY7/create-the-unknown-communicating-information-in-games-is-more-complicated-than-you-think

### What the accounts agree on (my reading)

- A single art idea drives the whole UI: the Apple store (Skyrim), the book (Pentiment), the old woodcut storybook (Darkest Dungeon), the Twitter feed (Disco Elysium).
- Letters are drawn with imperfection and variants so they do not repeat (Pentiment).
- A readable default stands beside the styled face (Pentiment's Humanist Script; Xbox rule: offer a plain sans option).
- The HUD should show only what is needed now (Kollo, the KCD II teardown).
- Mistakes they name: UI started too late (Kollo); a menu that stays open without pausing (Dark Souls critique); serif subtitles on a moving screen (KCD II teardown); a complex feature that nearly sank the project (Disco Elysium, UNSOURCED).

### Part 2. The "AI look" in images and UI

Sources: researchers, art directors, designers. Marketing-grade blogs are marked.

### Tells, with the person

| Tell | Who says it | Words |
|---|---|---|
| Too clean | Sam Goree, researcher | "Everything is sleek and almost too perfect. Even the dirt looks clean." https://samgoree.github.io/2025/07/11/Why_does_ai_art_look_like_that.html |
| Texture removed | Goree | "Any small imperfections in the textures of the image are treated as noise and removed by the diffusion model." Midjourney's spectrum shows "very little noise." |
| Lighting does not agree | Goree | Background "lit from all angles while the subject is lit from behind." |
| Centred, thirds | Goree | Images "split the image almost perfectly into thirds." |
| Narrow palette | Goree | "complementary color scheme, composed entirely of muted yellows and blues." |
| Content mismatches | Goree | "there are no Armadillos in Utah." |
| Ornament for flash | Miguel Nogueira, senior concept artist | Adds ornaments "for flash in exchange for realism"; "the bridges it previously built led nowhere." https://80.lv/articles/should-you-hire-an-ai-artist-or-a-concept-artist |
| Misses the brief | Nogueira | Client images "looked great on paper" but tone did not match the sci-fi detective. |
| Consensus look | Nogueira | "an AI database that tries to repeat what other people perceive as good." |
| Basic design errors | Nogueira | About a third of his AI-using clients "have issues with basic design rules." |
| Generic, interchangeable | Tanya Donska, designer | The work "looks like everything, approximately"; "technically correct in the same way that a hotel room is technically furnished." https://builtin.com/articles/ai-design-slop-era |
| Typography almost right | Venngage (vendor blog) | Uneven spacing, inconsistent letter shapes, mismatched weights. https://venngage.com/blog/ai-slop-in-design/ |
| Recycled cues | Venngage | Same "brushstroke banners, circular icons, and dividers" across unrelated designs. |
| Extra fingers | players on Black Ops 6 | Loading screens "depicted hands with extra digits"; a zombie Santa and a black glove with six fingers. https://kotaku.com/black-ops-6-ai-calling-card-loading-screen-blops-6-cod-1851766313 |

### Tells in generated UI specifically (Kosta Canatselis, UI designer)

https://world.hey.com/kostac/spot-the-slop-a-ui-designer-s-guide-to-fixing-ai-defaults-4c448c9c

- Type with no opinion: "Inter paired with a system fallback and nothing else."
- A purple-to-blue gradient; colour used decoratively.
- Generic headlines ("Build the future of work").
- "same 16px radius and 24px padding" everywhere.
- Missing empty, loading and error states.
- Either no motion or the same fade on everything.
- "give them the option to do all of it at all times."
- A left-edge coloured line plus curve on a panel.

Game-UI version of the same, as I would read it (my inference, not a quote): the same rounded panel, the same gradient bar, a stock font, icon sets whose stroke weight and style differ, and text baked into an image.

### Cures, with the person

- Canatselis: choose "one display face for personality and one readable body face, applied consistently"; "Use colour semantically, not decoratively"; "Break the uniformity on purpose"; "Design the unhappy paths deliberately"; use progressive disclosure.
- Venngage: "Treat every AI output as a first draft"; take references from fields the generator does not copy (posters, packaging, album art); set text in real fonts, not inside the image.
- Donska: "the work that ages best will be the work that was actually made by someone with a point of view."
- Nogueira: do research and making apart; "it's a mistake to try to do both at once with AI tools"; a human supplies vision.
- Goree on cause: the look comes from aesthetic-rated training data and prompt steering, "Choice, not necessity", so a different reference and a deliberate palette change the output.
- Search-summary advice from artists (pages not opened, UNSOURCED): paint over the output loosely in Photoshop; fix the post-production not the prompt; avoid symmetry.

### Game-industry cases

- Call of Duty: Black Ops 6. Fans noticed loading screens and calling cards; six-finger hands gave it away; Activision then added a Steam note: "Our team uses generative AI tools to help develop some in game assets." Kotaku page above. Creative Bloq and Windows Central pages were cut off when opened, so details beyond the Kotaku page are UNSOURCED.
- Pragmata: PC Gamer headline says the devs hand-made "AI slop" to mimic "the uncanny feel" of LLM art. Body not readable. UNSOURCED.
- A Destructoid list ("4 times game devs got called out") refused the fetch. UNSOURCED.
- Lesson: the audience scans for hands, text and over-clean surfaces. Our UI should never put words inside an image, never carry a generated figure with hands, and should always be repainted by hand over any generated sketch.

### Part 3. Accessibility: the numbers

Measure text as body height (ascender to descender), per Xbox.

### Text size

- Xbox XAG 101 (Microsoft Learn): minimum default: console 26 px at 1080p, 52 px at 4K; PC/VR 18 px at 1080p, 36 px at 4K; mobile 18 px at 100 DPI, 36 at 200, 72 at 400. Players must be able to scale text to 200 percent. https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101
- Game Accessibility Guidelines: "use 28px as a minimum rather than a target" at 1080p (from Amazon's 10-foot UI guidance); best fix is player-chosen size. https://gameaccessibilityguidelines.com/use-an-easily-readable-default-font-size/
- Friend (Games UR 2015), cited by Game Developer: "the minimum pixel size of text for normal text should be 32px and subtitles at 46px." https://gamedeveloper.com/design/don-t-disable-game-players-enable-players-to-interact-comfortably
- Hitman (2016) subtitle sizes: 22, 28, 34, 40, 48 point, with a preview. https://accessible.games/accessible-player-experiences/access-patterns/clear-text/

### Text style and spacing (XAG 101)

- At least one sans-serif option; a plain font option if the main face is stylised; complete character sets for all languages.
- Line width not more than 80 characters (40 for Chinese, Japanese, Korean).
- Line spacing at least 1.5; paragraph spacing at least 2 times line spacing; letter spacing at least 0.12 of font size; word spacing at least 0.16.
- Sentence case available (no all caps for lines); left or right aligned, not centred or justified.
- Text inside icons must meet the minimum; icons scale with text up to 200 percent.
- Images should carry no text except logotypes (XAG 102).

### Contrast (XAG 102)

- Standard text and key visuals 4.5:1; large text 3:1; inactive element text 3:1; placeholder text 4.5:1; high-contrast mode 7:1.
- "Large" is 52 px at 1080p on console, 36 px at 1080p on PC.
- On a non-solid background, measure against the lowest-contrast area.
- Logotypes and decoration have no contrast requirement.
- Ways to meet it: a solid or adjustable background behind text, colour choices, a high-contrast mode, borders around text.
- Game Accessibility Guidelines: 4.5:1 or higher; "prominent outlines or shadows" if no plain background. https://gameaccessibilityguidelines.com/provide-high-contrast-between-text-and-background/

### Subtitles

- CMF (citing BBC criteria): at least 46 px at 1080p; static interface text can be 32 px; "a limit of 38 characters per line" and two lines at most; a box behind the text with adjustable transparency; speaker names ahead of dialogue. https://cmf-fmc.ca/?p=69949
- Unity: "no more than about 40 characters", two lines. https://unity.com/blog/video-game-accessibility-basics
- Game Developer (Ofcom): white, yellow, cyan or green on solid black; a drop shadow as a last fallback. https://gamedeveloper.com/audio/subtitles-increasing-game-accessibility-comprehension
- Ubisoft: Assassin's Creed Odyssey subtitles on by default, "about 95% of all players kept subtitles on" (Jo Bedard). In Origins, with subtitles off by default, "more than 60% of players used subtitles." Fenyx Rising: two sizes, Regular and Larger; black background optional; speaker names on by default. https://news.ubisoft.com/en-us/article/17eqw8mHg6HAdD8xnmODL9/immortals-fenyx-rising-designing-a-mythic-adventure-for-accessibility and https://www.newsledge.com/?p=10001751 (Division 2: 50 percent had them on; Far Cry New Dawn: 97 percent left them on).
- Naughty Dog, The Last of Us Part II (PlayStation Blog): subtitle size Small, Medium, Large; background Off, Default, Darkened; speaker names with unique colours; direction arrow for off-screen speakers; subtitle colour White, Yellow, Blue, Red, Green; HUD Scale Default or Large; High Contrast Display with 3 settings. Over 60 settings. https://blog.playstation.com/2020/06/09/the-last-of-us-part-ii-accessibility-features-detailed and https://gamedeveloper.com/design/prioritizing-accessibility-early-on-was-vital-for-i-the-last-of-us-part-2-i-s-robust-features (prototypes by end of 2017; first accessibility tests summer 2018).
- AbleGamers Includification: the PDF was too large for the fetch tool. Its checklist (font size and type changeable, high-contrast presentation, readable letterboxed subtitles) comes from a search summary only. UNSOURCED beyond that.
- Game Accessibility Guidelines subtitle page gives no pixel numbers (it points to examples); numbers come from the sources above.
- Note for us: Xbox says screen magnifiers "aren't an appropriate mitigation for small text size."

### Recommendations

1. Set interface text to the PC minimum of 18 px body height at 1080p as a floor, with 26 px for any text read at couch distance, and a 100 to 200 percent scale option. Evidence: XAG 101.
2. Give subtitles and dialogue lines 46 px at 1080p default, 38 to 40 characters, two lines, a dark box, and speaker name. Evidence: CMF, Unity, two sources agree on 46 px.
3. Test every text and background pair for 4.5:1, with 3:1 for large and disabled text and a 7:1 high-contrast option. Evidence: XAG 102.
4. Pick one styled display face and one plain readable body face; give each fantasy font a plain alternative, as Pentiment did with Humanist Script. Evidence: Lettermatic, XAG 101.
5. Anchor the whole interface on one image, the way Skyrim used an Apple store and Pentiment used a book. Evidence: Game Informer, Inverse.
6. If a generator is used: never ship its pixels; paint over, redraw icons in one stroke weight, set all text as live text, vary radius and spacing on purpose, and run a six-tell check (too clean, lighting, thirds, narrow palette, hands, baked-in text). Evidence: Goree, Canatselis, Nogueira, Kotaku.
7. Do not copy the Souls menu behaviour (open without pause, partial lock). Evidence: wurb.
8. Fill the UNSOURCED gaps by asking the owner for a legitimate copy of the UESP Smirnova interview, or by reading it by hand. Evidence: the fetch refused it.

### Sources not opened or refused (not bypassed)

403: UESP Smirnova interview; GameBanshee Pentiment interviews and Oblivion interview; NME Naughty Dog; UX Collective Elden Ring; Medium (Skyrim UI, Kisser); Prima Stan Just; Nexus news and forum; Destructoid; Fast Company; uxdesign.cc de-slopify; RPGWatch.
Cut off by the fetch (headline only): PC Gamer (Pentiment fonts, accessibility, Skyrim Howard interview, Nightreign UI, Enderal, metroidvania map), GamesRadar (several), Creative Bloq (several), Windows Central, Pragmata.
Too large or errors: AbleGamers PDF; Time Techland (certificate error).

Covered: Skyrim, Morrowind, Oblivion, Souls, Enderal, KCD, Witcher 3, Hollow Knight, Hades, Pentiment, Disco Elysium, Darkest Dungeon; AI tells and cures; Xbox, GAG, Ubisoft, Naughty Dog, CMF accessibility. Skipped: Morrowind makers' accounts and Smirnova (refused), Rostov, Witcher UI team (nothing found).

## Part 6. Deeper pass: generators and coding agents in practice, game design systems, image models compared

Date: 2026-12-11. Read-only. Another agent covers designers' accounts of Skyrim, Morrowind and Souls UI and accessibility; this does not repeat that.

How to read it. Quotes are the authors' own words, taken from pages I opened. Where a page refused a fetch (403, 404, truncated) I did not work round it; I list those at the end. Search-result pages are not counted as opened. Claims I could not source are marked UNSOURCED. Most of the logo and model-comparison material is vendor or blog writing, so weight it low.

### Findings first

1. No studio account of how the Hades, Hollow Knight, Elden Ring, Witcher, Baldur's Gate 3, Disco Elysium or Tunic logos were made turned up in two searches each. Every "this is the font" page was a font-identification blog. All seven logo processes are UNSOURCED. The one real logo write-up is Folk Tale's, on Game Developer. The one real custom-lettering write-up is Pentiment's in-game fonts by Lettermatic.
2. The workflow that works in every source: the model draws the picture, a person sets the type with a real typeface, and the finished piece is checked small. Every account of an AI-drawn lettering or a whole generated UI that shipped as-is ended in a replacement or a backlash.
3. Image models now render text well. The IMG.LY benchmark has eleven models exact on every string, and Ideogram, once the text specialist, ranks 23 of 26. So "preserves letterforms" is no longer a reason to pick one model. Tiling and vector are where models differ.
4. For game UI, the practices that carry are the unglamorous ones: a small indexed palette, one shape motif, a short list of widgets, a written art bible, and legibility measured against the worst spot of a textured background.
5. The tells working artists list are about thoughtless fullness, recycled motifs and unstable letterforms more than hands. Hands are fading as a tell.

### 1. Making UI and logos with generators and coding agents

### What shipped or helped

- Playkot (Spring Valley) trained Stable Diffusion on their own icons with Dreambooth, made options with img2img, then fixed them by hand in Photoshop. Source: [Game World Observer, Playkot](https://gameworldobserver.com/2023/06/05/playkot-ui-meets-ai-stable-diffusion-models-spring-valley). Organic subjects (flowers, food) gained most: a bouquet icon took about four hours against an estimated 8 to 10 by hand. The hand fixes were ribbons, patties and "excess visual noise". Consistency came from the dataset, not the prompt.
- Nexters (Hero Wars) used Midjourney for "GUI icons and 2D trees", "fully by AI". But a 10-image pack took "around 400 prompts and variations", sketches cannot be traced, and "Adapting and slicing UI" stays hard. Source: [Nexters, via WN Hub](https://wnhub.io/news/programming/item-41377).
- A solo dev made title screen art with AI over 30+ hours, chaining tools. Small edits worked best: asking for small edits to existing work "is what it excels at". It failed on split compositions, and "things you explicitly tell it to ignore or exclude become all the AI can focus on". Source: [itch.io devlog on title-screen art](https://itch.io/devlog/810243/devlog-using-ai-to-create-title-screen-artwork-graphics.amp).
- Logo makers: a developer who tried 50 AI logos writes "Most AI image generators don't understand what a logo is" and "The sweet spot is generative AI for the icon, plus programmatic rendering for the text and layout." Tight prompts that ask for flat vector, minimal shapes, no text, solid background gave usable icons. A logo must hold at 16 by 16 and at billboard size. Source: [DEV, 50 logos with AI](https://dev.to/member_ce2645ea/what-i-learned-designing-50-logos-with-ai-and-when-it-actually-works-50j0).
- Venngage gives the same cure for typography: "Set text in a real typeface instead of letting the image generator draw it." Source: [Venngage, AI slop in design](https://venngage.com/blog/ai-slop-in-design/). The Linearity model test says the same: add text "as a text layer in the design instead of asking the image model to draw it". Source: [Linearity](https://www.linearity.io/blog/ai-image-models-compared.md).

### What failed

- Square Enix, in a search summary only (not opened): Midjourney icons were "about 0.01% or even less" of Foamstars. UNSOURCED beyond that summary.
- Playkot: Midjourney "could not match the game's style". Straight lines and precise forms such as bottles "the odds increase that you'll waste your time". Mislabelled training captions made the model repeat wrong shapes. Datasets of seven or eight images did poorly.
- A solo dev dropped AI UI because it did not fit; HUD was the hardest part to make cohesive; fonts, spacing and padding were "hopeless". This comes only from a search-result summary of itch.io posts (the page itself 404'd). UNSOURCED beyond the summary.
- Logo design in AI: a research paper on logo tools quotes a designer: "Each time I intricately design a prompt in anticipation of the generated result, it prompts me to open Illustrator again." Regenerating to fix a colour loses the parts that worked. Source: [Hackernoon on the TypeDance study](https://hackernoon.com/why-your-ai-generated-logos-still-feel-off).

### Coding agents making interface

All web or app, little for games. What carries over:

- The agent designs blind. "Claude writes clean, accessible, responsive CSS. It just designs blind." Generic output is "the statistical center of its training data". Cures: give a real reference, lock a design system in CLAUDE.md, name the defaults to avoid, iterate from a screenshot, "stop prompting it like an engineer and start prompting it like an art director". Source: [SuperDesign](https://www.superdesign.dev/blog/how-to-make-claude-code-ui-look-good).
- Closing the loop: the agent changes code, screenshots, checks, fixes. The author notes the human was the bottleneck before ("I usually don't make it past step 5") and that "Reward hacking is a real problem with LLMs". Source: [DEV, The eyes have it](https://dev.to/ashmortar/the-eyes-have-it-closing-the-agentic-design-loop-3819).
- A DESIGN.md with YAML tokens plus prose rationale, referenced from CLAUDE.md. A commenter warns that full-page screenshots get scaled down and small spacing errors vanish; check exact values by code instead. Source: [DEV, before Claude Code touches design](https://dev.to/kent-tokyo/what-i-do-before-letting-claude-code-touch-web-app-design-53n0).
- Game case: a Godot UI built wholly by Claude Code from text scene files. What worked: a step-based test runner that reads trace and screenshots; a dev-only grid overlay as a shared spatial language ("Without a shared spatial language, I'd have been constantly fighting imprecise descriptions"); shaders such as frosted glass and Voronoi. What did not: describing positions in words. Source: [Claude Code as a Godot editor](https://vivecuervo7.github.io/dev-blog/p/claude-code-godot).
- Beastieball's UI dev writes small reusable helper functions and shaders for shared shapes. That is the kind of reuse an agent does well. Source: [Game Developer, Beastieball](https://gamedeveloper.com/art/deep-dive-developing-a-clear-and-consistent-visual-language-in-the-ui-of-beastieball).

### Game logo process write-ups

- Folk Tale (Simon Dean, Game Developer). A brief with "must" and "should" goals; one must was "reproducible at different scales from large posters to small web banners". Fonts were chosen and tested on a black-and-white board; weight raised so text "wouldn't vanish at small sizes", spacing tightened. Lighting, shadow, outline and colour came late. "Detail was left extra-sharp so that it would be retained during the smoothing that happens when scaling down." Three weeks; a final scaling and background test. Source: [Designing game logos](https://gamedeveloper.com/art/designing-game-logos). This confirms flat-first in spirit (type on black and white before effects) but the article does not use that phrase.
- Pentiment's in-game lettering (Lettermatic, Obsidian). Over 2,700 glyphs, many inked by hand. A mood-board library of manuscript hands. Overly geometric first drafts "felt cold", so imperfection was added on purpose; four inked variants per letter so software can vary them; capitals moved toward Roman forms so modern readers can follow; the most readable script is selectable in accessibility settings. Source: [Lettermatic, Pentiment](https://lettermatic.com/custom/pentiment). Sawyer on Fraktur: "Whether or not you know German, that font is difficult to read today" (a search summary of an RPS mirror; the original pages refused). PARTIAL.
- Tunic. Not a logo account. Shouldice on the unreadable script: it removes "one of the player's most valuable tools" so players "feel a little adrift"; hints go into the manual instead of tutorial popups he finds "deeply invasive". The art started "no textures; extremely low poly; highly cubist", then noise, occlusion and hand-authored texture were added, and balance "sometimes came down to agonizing between 9% and 10% opacity on a Photoshop layer". Source: [Game Developer, Tunic](https://www.gamedeveloper.com/road-to-igf-2023/how-tunic-weaves-wondrous-unknowable-worlds-inspired-by-inscrutable-nes-manuals). Billingsley: "If you go too detailed, it doesn't look like Tunic anymore." Source: [Game Informer, Tracing Threads](https://www.gameinformer.com/2022/05/30/tracing-threads-the-making-of-tunic).
- Hades, Hollow Knight, Elden Ring, Witcher, Baldur's Gate 3, Disco Elysium: logo process UNSOURCED. Font blogs call the Hades, Hollow Knight, BG3 and Disco Elysium marks custom lettering and give look-alike suggestions (Cinzel, Cormorant, Marcellus, Mantinia, Dobra Black Italic); none is confirmed, and they disagree.

### 2. The AI look: tells and cures

### Tells listed by people who work with images

- Peter Chiykowski's illustrated guide, as relayed by 80.lv: "weird text", "warped outlines", "lack of consistency across a scene", "repetitive patterns", and trouble with "internal logic". No cures. Source: [80.lv](https://80.lv/articles/here-s-how-you-can-spot-ai-generated-images).
- Mika Reyes on posters: "AI fills every pixel because it has nothing telling it to stop." Too much small text; mismatched fonts ("A real brand uses two, maybe three fonts on purpose"); clashing styles ("A designer picks one visual language and commits"); generic identity. Cures: more space, cut copy, fewer fonts, one style, one palette that belongs together. Source: [Mika Reyes](https://mikareyes.com/ai/how-to-spot-ai-made-graphic-design-and-posters.md).
- Venngage: type "uncanny valley" from small errors in kerning, baselines, stroke weight; the same percent sign drawn differently across stats; recycled motifs ("brushstroke banners, circular icons, divider lines"). "the same visual elements keep showing up across unrelated designs." Cures: a real typeface, a curated icon library, references from "magazine covers, museum posters, food packaging, and album art". Source: [Venngage](https://venngage.com/blog/ai-slop-in-design/).
- Search summaries (pages not opened, so UNSOURCED beyond them): poor contrast in shading so no clear light source; "too smooth or too busy" with no sense of where detail goes; airbrushed surfaces; over-saturated neon; and that hands "are no longer much of a problem".
- Textures and patterns that warp are said to be a stronger tell than backgrounds (iTech Post, search summary only). UNSOURCED beyond that.

### Cures people actually use

- Real type, set by a person (Venngage, DEV logos, Linearity, all above).
- Deliberate imperfection: Pentiment's non-dominant-hand inking and four variants per letter (Lettermatic). Tunic's opacity agonising. Both fight the over-clean look.
- Hand finishing of generated output: Playkot's Photoshop passes; the title-screen dev's small edits.
- Training on your own art, with captions checked (Playkot). Case-study blogs on LoRAs of 150 hand-painted images exist (search summary; UNSOURCED beyond that).
- A written art direction and a reference that is not the model's default: SuperDesign, Mika Reyes, Venngage.
- Edit regions, never regenerate the whole: the logo study and the title-screen dev agree.

### Cases called out

- Battlefield 6: fans noticed a storefront icon whose weapon had two barrels, plus "a missing index finger on the shooter". The article's own author called the barrels "the most obvious hint". The art was a community portal mode's thumbnail that "doesn't match the more realistic look of other artwork". Source: [Notebookcheck](https://www.notebookcheck.net/Battlefield-6-art-shows-signs-of-generative-AI-breaking-pledge-made-by-shooter-game-s-devs.1190486.0.html).
- Crimson Desert: a painting of centaurs and half-human figures with people "that merge into rocks" that "looks so absurd it's hard to believe it wasn't sloppified". The studio did not comment. Source: [Kotaku](https://kotaku.com/crimson-desert-painting-gen-ai-art-2000680661).
- False positive: Rain World merch. Fans cited "a number of details"; the artist (Thanuki) walked through a step-by-step process, the publisher denied AI, and fans later called it a misunderstanding. Source: [Kotaku](https://kotaku.com/rain-world-dev-addresses-complaints-about-ai-use-in-official-merch-2001006227). Lesson: a human can be judged "AI" on a few details, so show process.
- Style break: a commenter on one itch.io game said an AI logo stood out because "The rest of the game had a beautiful consistent art style so the logo really threw me off guard" (search summary). One team replaced AI cover art with handmade art "very fast" after the reaction (search summary). UNSOURCED beyond those.

### 3. Design systems for games

Not found as open talks: Guerrilla (Horizon) UI style guide, Ubisoft, Blizzard, a Riot design system. UNSOURCED. The free talks I could find are:

- DICE LA, Omer Younas, GDC 2018, "consistent, engaging UI art for triple-A games". Only the abstract was readable (the page says it is on the GDC YouTube channel). Source: [Game Developer](https://gamedeveloper.com/art/video-art-direction-advice-for-crafting-triple-a-game-ui). Thin.
- Turtle Rock, Joel Gonzales, GDC 2023, "UI Engineering Patterns from Marvel's Midnight Suns": UI architecture that let the team "create the breadth of screens" while sharing functionality. Members-only. Source: [GDC Vault](https://gdcvault.com/play/1028880/UI-Engineering-Patterns-from-Marvel).
- Riot, Valorant interface task force: "reevaluating UX/UI standards, assessing art fidelity, and introducing motion design", looking at "where we can build consistency in design choices"; the lobby redesign raised contrast and simplified shape language "to improve the overall readability". No style guide is described. Source: [Riot](https://playvalorant.com/en-us/news/game-updates/preview-the-future-of-valorant-s-interface/).
- Diablo IV UI artist Fernando Forero: explores "aesthetic look and style" with the UI lead, art lead and art director; then screen designs, iconography, type design, final assets. Treats letter shapes as images that "carry meaning before a word is read". Nothing on materials or consistency. Source: [Interface In Game](https://interfaceingame.com/articles/interview-with-fernando-forero). A player on the Blizzard forum argues earlier games used stone panels with metal trim and Diablo III added leather for the grid; this is a fan's opinion (search summary).

Practitioner rules from pages I read:

- A style guide has colour, buttons, fonts, iconography; use "5-6 flexible widgets"; "70% of the studios worldwide do not invest in a dedicated UX style guide". Source: [Game Developer, UX style guide](https://www.gamedeveloper.com/disciplines/game-ux-style-guide-why-do-you-need-one-).
- A UI art bible, in this order: ethos and pillars (accessibility usually one), inspiration and one-sentence aesthetic, theme or lore with motifs, then colour, type, shape and form ("Common shapes in the UI, and any meanings associated with these shapes"), iconography, states, motion, spacing, and "Beautiful Corners" showcase screens. "Be comfortable making something mediocre, mildly contradictory and long to begin with." Source: [Caitlin, How to write a UI art bible](https://designcaitlin.substack.com/p/how-to-write-a-ui-art-bible).
- Beastieball: art direction first, then UI; skewed parallelograms as the one motif; looping patterns; a small indexed palette so every element references colours by number and a theme can be swapped. Using motifs everywhere "sometimes made it harder to convey information" and he used them anyway. Source: [Game Developer](https://gamedeveloper.com/art/deep-dive-developing-a-clear-and-consistent-visual-language-in-the-ui-of-beastieball).
- Dorottya Kollo: "It has to represent the mood and the message of the game"; "If none exists, create one"; small icons are hard; build icons from common metaphors and add art on top; make it work first then polish. Source: [80.lv](https://80.lv/articles/how-to-build-interfaces-for-video-games/).
- Roblox: "It's more important for your UI to be legible than aesthetically pleasing"; sort elements by function; limit colours to key information; stylised text only for titles and alerts; give text "a contrasting background or a stroke". Source: [Roblox](https://create.roblox.com/docs/tutorials/curriculums/user-interface-design/choose-an-art-style).
- Unity: "The same button should confirm everywhere, and each icon should keep one meaning." Source: [Unity](https://unity.com/blog/video-game-ui-ux-basics).
- Disco Elysium (80.lv): the chat UI was modelled on Twitter, since people skim for the gist. Thin. Source: [80.lv](https://80.lv/articles/disco-elysium-working-on-ui-design).

Materials in panels, when texture hurts. The only measured rule I found is Xbox's: when text sits on a non-solid background, "the text contrast ratio should be measured between the text and the lowest contrasting area of the background" (Sea of Thieves' two-tone fish pattern is the worked case). Minimums: 4.5:1 normal, 3:1 large, 7:1 high-contrast mode; logotypes are exempt; decoration is exempt; "Images shouldn't contain text except for Logotypes". Players should be able to put a solid backing behind text. Source: [Xbox XAG 102](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102). Tunic's team found the same by feel: noise and texture were added late and tuned by percent of opacity. No source on the game UIs of Skyrim or Diablo materials beyond the fan post. The rule that follows is: texture the frame and the ground; make the text field flat or near flat.

### 4. Image-model comparisons for game assets

None of these is a head-to-head on seamless game textures. Treat as pointers.

- Text. IMG.LY's 26-model text benchmark: eleven models exact on every string, including FLUX.2 [pro], GPT Image 1.5 and 2, Nano Banana Pro and 2.1, and Recraft V4.1. Nano Banana 2 and Gemini 2.5 Flash Image scored 4.96 of 5. "Ideogram, the model known for text rendering, lands at #23 of 26" (4.71). Errors lower down are "dropped words, stray characters and invented punctuation". Source: [IMG.LY](https://img.ly/ai-benchmarks/findings/text-reliability/).
- Ten-prompt hand test by a writer: Nano Banana Pro won 7, ChatGPT Images won 3, none else won. Nano Banana Pro had the strongest logo; ChatGPT Images the best handwriting. Ideogram "niche winner for typography" in the logo test. Recraft "recommended for SVGs" but its logo "leaned toward kebab-shop-menu styling". Midjourney mangled logo text. Source: [Dan Taylor-Watt](https://dantaylorwatt.substack.com/p/which-ai-image-generator-should-i).
- Poster text, one run each: GPT Image 2.6 Flare and Seedream 5.5 spelled both lines correctly; Nano Banana returned no text on that run. Source: [Linearity](https://www.linearity.io/blog/ai-image-models-compared.md). One attempt each, so a snapshot.
- Keeping existing lettering through an edit. Replicate's note test: FLUX.1 Kontext [pro] and Nano Banana won (Nano Banana "Even the paper-like texture of the note is preserved"); SeedEdit 3.0 and Qwen Image Edit showed the edit; GPT-image-1 "did not maintain the original note"; Seedream 4 "did produce an artifact". Source: [Replicate](https://replicate.com/blog/compare-image-editing-models). Tigris agrees: Kontext pro and Nano Banana have "very high image preservation"; gpt-image-1 better at counting objects. Source: [Tigris](https://www.tigrisdata.com/blog/flux-kontext-vs-nano-banana/). These are 2025 versions.
- Vector. Recraft V3 outputs real SVG with editable paths ("I opened the SVG in Pixelmator and could select and modify individual paths"), also PNG, JPEG, Lottie, via API for 8 cents. Source: [Simon Willison](https://simonwillison.net/2024/Nov/15/recraft-v3). A promotional post by a vendor says fonts "looked like real fonts" (one sample each, first result). Source: [Addison Best](https://addisonbest.substack.com/p/ai-logo-generator-recraft-v3-svg). Recraft V4.1 Vector is said to be better (search summary). No other model in these sources produces true vector.
- Seamless textures. No source tests FLUX, Nano Banana, GPT-image, Seedream, Recraft or Ideogram for tiling. What I found: a guide calling most "seamless" tools an edge blend, not continuous generation; the advice to tile a 3 by 3 grid and look for seams and repeating blotches; "Cinevva tiles 'most of the time' when prompted but outputs albedo only". Source: [Cinevva](https://app.cinevva.com/guides/ai-texture-generators). A ComfyUI extension page says the circular-padding trick only works on conv U-Nets (SD1.5, SDXL) and offers circular VAE decode for FLUX; the FLUX seamless-texture LoRA has two discussions, one titled "noticeable seams on ALL generations" (titles only, no replies read). Sources: search results plus [Hugging Face](https://huggingface.co/gokaygokay/Flux-Seamless-Texture-LoRA/discussions). Conclusion: no model is proven for seams; test by offsetting the image by half and looking.
- Imagen: no source found. UNSOURCED.

### What this implies for Argonia (grounded only in the above)

- Draw art with the model; set all type with a real or custom typeface in code; never ask the model to draw the title.
- Prove a logo on a flat black-and-white board first, then at small size, as Folk Tale did.
- Write a UI art bible with the Caitlin headings, a DESIGN.md of tokens with prose, and a short list of widgets and one indexed palette.
- Give agents a screenshot loop, a grid overlay, and exact-value checks, not screenshots alone.
- Texture panels' frames; put text on a flat field; measure against the worst spot.
- Test any generated texture by offset-tiling, not by a vendor's word.

### Not opened or refused (not worked round)

403: ArtStation Magazine Blizzard UI blast and BG3 art blast, UX Planet slop article, Android Authority Claude logo story, Medium Kisser piece, Mighty Bear UI theme post, Spazio Games Elden Ring logo page, Pentiment on GameBanshee. Truncated or empty: Creative Bloq (the four best generators; AI accusations; Hades II; photography logo), PC Gamer Pentiment fonts, Paradox Victoria 3 post, itch.io "UI question" (404). Reddit r/gamedev and r/IndieDev threads were not opened: I did not find a thread URL through search and did not try to get around it, so first-hand Reddit accounts are UNSOURCED beyond search-result summaries.

### Sources opened with content (count 40)

Game Developer logos; itch title devlog; Game Developer UX guide; Beastieball; DICE page; 80.lv Disco; Game Developer Tunic; Cinevva; IMG.LY text; Willison; Godot/Claude blog; Riot Valorant; Interface In Game Forero; SuperDesign; DEV eyes; Taylor-Watt; Linearity; Addison Best; GDC Vault Marvel; 80.lv interfaces; Playkot; Nexters; Mika Reyes; Xbox XAG 102; Hackernoon logos; DEV 50 logos; Kotaku Rain World; Notebookcheck BF6; Lettermatic; Caitlin art bible; Tigris; Hugging Face discussions; Venngage; Replicate; Roblox; Game Informer Tunic; DEV kent-tokyo; Unity UI basics; 80.lv spot AI; Kotaku Crimson Desert.

## Part 7. Third pass: the makers of Skyrim's, Morrowind's and FromSoftware's interfaces, and game logotypes

Status: a thin harvest. Many pages refused automated fetch (403, or the tool denied it). I did not work round any refusal. Quotes below are either read on the page by me (marked READ) or seen only in a search-tool summary (marked SNIPPET, not opened). Anything not confirmed is UNSOURCED.

### 1. Natalia Smirnova

Findings:
- SNIPPET (search summary of the 2005 ElderScrolls.Net interview, hosted by UESP, which I did not open; the same page was refused to us before). Url: https://en.m.uesp.net/wiki/General:Natalia_Smirnova_Interview
  - "I made the entire interface for Oblivion - the artistic part of it - everything from the style creation to the very last tiny button. Besides that, I did a lot of illustrations on the paper."
  - "I had two main goals while working on the interface - to make it looking good and to make it easy to use. Interface graphics should never be 'pushing' the user or distract him."
  - On influences: "we have an interesting stratagem of different styles - starting with medieval European style and going all the way to the Russian art-deco of the beginning of the 20th century."
  - "It's my first game project at Bethesda Softworks."
  - She says the Arena-like look of the interface was deliberate ("it's not a coincidence").
  - These are paraphrase-grade: I have not read them in context. Treat as plausible, to be checked against the UESP page by a fetch that works.
- READ: DTF article on her joining DTF. Url: https://dtf.ru/1156683-vy-ne-poverite-hudozhnica-interfeisa-oblivion-teper-na-dtf
  - Her own comment: "Я там же, в Бетезде, но концепт в основном + немножко UI" (I am still at Bethesda, mainly concept art, a little UI).
  - The article says she did the artistic design of Oblivion's interface. No process, fonts or style detail. Nothing on Morrowind or Skyrim.
- Morrowind: UNSOURCED that she worked on it. Nothing I found links her to Morrowind's UI. (The brief's premise should be checked.)
- Skyrim: UNSOURCED beyond the UESP summary line that she did Fallout 3 and Skyrim interfaces (SNIPPET).
- No portfolio, LinkedIn, or Bethesda blog page found.
- Not reachable: https://gamebanshee.com/hw9a (403, an Oblivion interview).

### 2. Morrowind's makers on the UI

Findings:
- SNIPPET, Imperial Library transcripts of "Filmdeg's Oral History of Morrowind" (Ken Rolston page, Mark Nelson page, Michael Kirkbride page). All three fetches returned 403, so no quotes read. Urls:
  - https://www.imperial-library.info/content/filmdegs-oral-history-of-morrowind-ken-roslton
  - https://www.imperial-library.info/content/filmdegs-oral-history-of-morrowind-mark-nelson
  - https://www.imperial-library.info/content/filmdegs-oral-history-of-morrowind-michael-kirkbride
  - Summary seen in search: Rolston wanted hypertext on significant words so the player could jump back through dialogue; the shipped journal still has "a largely useless hypertext linking feature" as a leftover. Not verified.
- Polygon oral history "Morrowind: An oral history": the fetch tool is blocked for polygon.com; the gwern copy came back as a title only. A mirror exists (https://gamezone.zapto.org/2019/3/27/18281082/elder-scrolls-morrowind-oral-history-bethesda) and a Resetera thread; I did not open them. Search summary says one developer in it describes early UI work before moving to collision. UNSOURCED who.
- READ: DTF oral history part two (Russian rework of the same material). Url: https://dtf.ru/games/44912-morrowind-ustnaya-istoriya-chast-vtoraya. No UI or journal text. Only Todd Howard: "Я создал основу для редактора" (I made the base of the editor) and a mention of Deluxe Paint II.
- GamesRadar piece on Rolston and the journal: headline only came through ("Morrowind lead explains origin behind the third Elder Scrolls RPG's journal and how his initial concepts could've been the foundation of something cool..."). Url: https://www.gamesradar.com/games/the-elder-scrolls/morrowind-lead-explains-origin-behind-the-third-elder-scrolls-rpgs-journal-and-how-his-initial-concepts-couldve-been-the-foundation-of-something-cool-but-never-got-made-and-shouldnt-have-been-made . Body not read. Worth a retry via another tool.
- UESP lists Rolston interviews (2000-2001: GAME.EXE, RPGVault, PC Gamer, Voodoo Extreme, Wiwiland, Morrowind Italia, Coreyfro). Not opened. Parchment look, window design: UNSOURCED.
- Nothing found from Rolston's own blog, the Prima guide, or an art book.

### 3. FromSoftware UI

Findings:
- READ: Fextralife copy of the Famitsu Dark Souls Design Works interview (Miyazaki and artists). Url: https://darksouls.wiki.fextralife.com/Dark+Souls+1+-+Design+Works+Interview . Nothing on UI, fonts, menus or YOU DIED in the portion returned.
- Giant Bomb translation of Design Works (part 22, "creating the world"): 403. Url: https://giantbomb.com/dark-souls/3030-32697/forums/dark-souls-design-works-translation-creating-the-world-part-22-567717/ . Other parts may cover UI; not checked.
- Type of YOU DIED: SNIPPET only. A font-ID blog (https://madegooddesigns.com/dark-souls-font/) says the logo face is Adobe Garamond Pro Bold; another page says that cannot be confirmed and suggests Optimus Princeps as a near match. Low authority. For the death-screen lettering itself: UNSOURCED. No FromSoftware staff statement found.
- Localisation: SNIPPET. Ryan Morris (Frognation) led English text for the Souls games and Elden Ring: https://www.gamegrin.com/articles/translating-dark-souls-a-chat-with-ryan-morris/ (403) and https://pcgamer.com/its-a-tier-above-how-a-giant-cryptic-rpg-like-elden-ring-gets-translated (body missing from fetch). Search summary: he says much of the story must be gleaned from item descriptions. Not read in full.
- Teardown: https://uxdesign.cc/the-ux-and-ui-of-elden-ring-42036ad0e24c (403). Search summary says it notes the menu does not pause the game. Author unknown. Not usable as a quote.
- No FromSoftware UI designer interview, GDC talk or Elden Ring art-book note found. Say UNSOURCED.

### 4. Logo and lettering processes

Findings, strongest first:
- READ, Sayonara Wild Hearts, by its designer Åsa Wallander. Url: https://simogo.com/?p=10519
  - "I started designing the Sayonara Wild Hearts logotype quite early."
  - "I always start sketching logotypes on paper."
  - "Using a gridded paper, it's also easy to compare sizes and harmonize the different parts of a logo."
  - It had to be angular for retro-futurism and read as blackletter (motorcycle-club feel).
  - She built a full alphabet from it for the score counter and cards (SNIPPET).
  Lesson for us: sketch on paper, compare on a grid, drive the whole UI type from the logo.
- READ, Pentiment, Lettermatic case study. Url: https://lettermatic.com/custom/pentiment
  - Riley Cran: "My process originally began with much too strong of a digital emphasis."
  - Danelle Cheney drew a "skill axis": letters drawn to follow or depart from a template by degrees (so a writer's skill shows).
  - "we were delighted to see these star shapes had found their way into the promotional materials as well."
  - Team named: Riley Cran, Heather Cran, Dave Bailey, Danelle Cheney; Hannah Kennedy (art director).
  - SNIPPET: over 2,700 glyphs, inked by hand; Cran: "It was someone sitting there actually drawing it by hand." Whether the Pentiment title logo was drawn by them: UNSOURCED.
- READ, Psychonauts 2, Lettermatic. Url: https://lettermatic.basement.studio/custom/psychonauts-2 . Three custom faces (Chia, Savannah, Arundo); "So I built a software tool that we nicknamed The Wonkerator" to add flaws to outlines. Not the logo.
- READ, type.today journal on game type. Url: https://type.today/en/journal/games . Warhammer III (custom serif "Chaos" in three optical sizes, Nan.xyz), Psychonauts 2, Minecraft (Bold Scandinavia, built on the pixel grid), Pentiment (Lettermatic studied calligraphic scripts and metal-type manuscripts), Spore (Type Together, built from the existing logo shape).
- READ, Folk Tale logo redesign, Simon Dean (Game Developer, 25 April 2013). Url: https://gamedeveloper.com/art/designing-game-logos . "Kerning, line spacing, and weight all needed consideration before arriving at the final font face." "A black outline was added to text to help readability." "We didn't want a lightweight font that was too thin because it would get lost at small scale."
- READ, Hamagami/Carroll on game logos (Game Developer). Url: https://gamedeveloper.com/game-platforms/game-logos-a-go-go-hamagami-carroll-on-memorable-game-branding . Justin Carroll on Warcraft: "the only real requirement was that we had to maintain the legacy of the original Warcraft lettering". On retail boxes: "it's really like a billboard. A tiny billboard, and you have a split second to communicate something to someone."
- READ, Tunic, Andrew Shouldice (Game Developer). Url: https://www.gamedeveloper.com/business/how-tunic-weaves-wondrous-unknowable-worlds-inspired-by-inscrutable-nes-manuals . "The glyphs aren't just in the manual, but extend into the game world, and even the UI." He studied NES manuals (Zelda, Final Fantasy) for texture and line weight. Logo: nothing said.
- READ, Disco Elysium UI, Robert Kurvitz. Url: https://80.lv/articles/disco-elysium-working-on-ui-design . The team used Twitter as a reference for the in-game chat; the text "tumbles up" as a column. No logo.
- Hades, Hollow Knight, Elden Ring, Witcher 3, Baldur's Gate 3, Darkest Dungeon, Disco Elysium logos: no designer's own process found. Only font-ID blogs (madegooddesigns.com) that say each is custom lettering with no release; low authority, UNSOURCED as process. Witcher 3: GamesBeat reports the "3" was turned into three claw marks so newcomers did not feel they needed the earlier games (SNIPPET, https://gamesbeat.com/dont-see-the-3-in-the-witcher-3-wild-hunts-logo-theres-a-good-reason-for-that/). Baldur's Gate 3: the teaser file name was "BaldursGate_logo_III_retouched.png" (SNIPPET, Shacknews). Hades: Supergiant tweet, "Even the simple act of opening a menu screen in a game is an opportunity for that game to draw you into its world." (READ, on the Kotaku page, https://kotaku.com/the-art-of-hades-1845443438).
- Leads not opened: Lettermatic fonts for Pentiment on PC Gamer (https://www.pcgamer.com/how-pentiments-hand-crafted-fonts-give-pen-and-ink-a-voice, body missing), Josh Sawyer on Pentiment fonts (https://gamebanshee.com/96xr8), Edge and PC Gamer print features on Pentiment type.

### 5. Skyrim main menu and loading screens

Findings:
- Designer of the dragon emblem and smoke menu: UNSOURCED. Fabrik Brands page has nothing on Skyrim (READ, https://fabrikbrands.com/branding-matters/logofile/skyrim-logo-history-skyrim-symbol-evolution/ returned only an index). A search summary attributes it to "Bethesda internal team" with no named person; low reliability.
- Loading screens: SNIPPET. UESP and Fandom describe a rotating 3D model of a game-world object beside a tip. No Bethesda statement on the design. Pages: https://en.uesp.net/wiki/Skyrim:Loading_Screens , https://elderscrolls.fandom.com/wiki/Loading_Screens_(Skyrim).
- SNIPPET: a fan Q&A with Bethesda staff says the Skyrim UI looks the same on all platforms with different controls, and packs more information with "less oversized" type than Oblivion. Page: https://elderscrolls.fandom.com/wiki/User_blog:Kacj321/Skyrim_Fan_Interview (402, not read). UESP "Meet the Devs of Skyrim" lists a UI programmer, Ricardo Gonzales (SNIPPET).
- Lead artist Matt Carofano is the Skyrim art credit; no statement from him on the menu found.

### Verdict
Mostly gaps. Best real material: Wallander (logotype process), Lettermatic (type with a story), Carroll (logo as a small billboard), Dean (weight at small size), Shouldice (invented glyphs extend into UI). The Smirnova and Morrowind items need a working copy of UESP or Imperial Library text; both refused here.

Covered: web search plus 17 page fetches that returned content, about 24 search runs. Skipped: UESP, GameBanshee, Imperial Library, Polygon, Giant Bomb, uxdesign.cc (refused; not worked round).
