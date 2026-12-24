# Places of wonder: how other games made them, and what Black Marsh gives us to make them from

Written 2026-12-24 for the owner's order (chat): "research how breath of the wild did this as well. The reviewing agent must read
the research verbatim (botw, totk, Morrowind)". It is evidence. The rules made from it are
[places of wonder](../design/places-of-wonder.md); read this page whole before you judge a place, and that one before you write
one.

Part 1 is Breath of the Wild and Tears of the Kingdom, Part 2 is Morrowind, Part 3 is what the lore documents about Black Marsh,
and Part 4 is what the first two agree on. Related research that is not repeated here:
[late-game dangerous places](world/late-game-dangerous-places.md) (Ghostgate, the citadels, places paid with named things) and
[early-game places](early-game-places.md) (what a first place gives a player).

## Part 1. Breath of the Wild and Tears of the Kingdom

Sources fetched 2026-12-24. "Official EN" = Nintendo's own English. "Press EN" = English printed by a news site. "My translation" = mine from the Japanese given above it. Japanese press reports are a journalist's write-up: in the CEDEC quotes (Q1 to Q4) only the text inside 「」 is the speaker's words; the interview quotes (Q11 to Q16, Q18, Q30 to Q32) are printed there as the speaker's own lines.

### A. CEDEC 2017, "Field level design in BotW" (31 August 2017)

Speakers: Hidemaro Fujibayashi (director) and Makoto Yonezu (senior lead artist). Dohta and Takizawa did not give this talk.

**Q1** Fujibayashi, gravity. Nintendo DREAM WEB, "CEDEC2017 開発スタッフから学ぶ『BotW』の設計", https://www.ndw.jp/post-1121/
> 「辞書によると“引力”とは“物質が互いに引っ張り合う力”だそうですが、いまは光に吸い寄せられる昆虫をイメージしてください。まぶしい光に引っ張られるように、プレイヤーが能動的につい惹かれてしまう“お得な場所”で誘導をデザインできれば、今回目指すコンセプトの実現には非常に具合がよさそうだと思ったわけです」

My translation: "The dictionary says gravity is the force by which matter pulls on matter; picture instead an insect drawn to light. If we could design guidance with 'worthwhile places' that the player is drawn to of their own accord, as to a bright light, that looked very well suited to our concept."

**Q2** Fujibayashi, the failed first try (roads between towers). Same source.
> 「誘導には成功したので失敗とまでは言えませんが、モニター結果はかんばしくなく、街道沿いに歩いた人たちからは“やらされている感が強い”とか、“一本道感が否めない”という感想でしたし、運よくゲームイベントに遭遇した人は“面白かった”という意見になり、運悪くイベント類にまったく遭遇しない人からは“何もなくて退屈だった”という評価でした。人によって、体験が悪い意味でバラバラになってしまいました」

My translation: "The guidance worked, so I can't quite call it a failure, but the test results were poor. Those who walked the roads said they felt made to do it, that it felt like one straight path. Those lucky enough to run into events said it was fun; those who ran into none said there was nothing and it was boring. Experiences differed in a bad way."

The test data was footstep heat maps from hundreds of testers (same source and Famitsu). Before the change about 8 in 10 kept to roads and 2 in 10 wandered at random (NDW's account).

**Q3** Yonezu, the three sizes. Same source.
> 「大・中・小の順に数を多く図形をフィールド上に配置することで、どこからどういうルートを通っても、必ず遠くの大きい三角形と、近くの小さい三角形が画面内に同居しているという構造を成り立たせることができます」

My translation: "By placing shapes on the field in rising number from large to medium to small, whatever route you take from wherever, a large triangle far off and a small triangle near by are always on screen together."

**Q4** Yonezu, approach from any side. Same source.
> 「『BotW』は、オープンワールド型のゲームですので、全方向からの侵入ルートを考えないといけません。ですが、全ルートを計算して配置するのは実質不可能です」

My translation: "BotW is open world, so we have to think of routes in from every direction. Calculating every route and placing for it is in practice impossible."

**Reported content, not quotes** (Famitsu https://www.famitsu.com/news/201708/31140870.html ; 4Gamer https://www.4gamer.net/games/341/G034168/20170901120/ ; Game Watch https://game.watch.impress.co.jp/docs/news/1078569.html ; NDW):
- Roles: large triangles are landmarks; medium ones hide what lies behind and split the route; small ones set the tempo of stick and button input. A hill gives a choice, over or round; the far thing comes into view gradually. The eye goes to the tip, so a reward can sit there, or deliberately not.
- Rectangles hide completely, then surprise. Trapezoids hide and lead the eye to a flat top.
- Gravity ranks by size (bigger and more visible pulls harder), by the player's need (shrines for hearts, enemy camps for gear) and by time (glowing things at night).
- Stables were first only horse registration; beds, news and shopping were added to raise their pull. Shrines were made to stand out by day. Some pulls work only at middle or close range (an odd rock; mushrooms in woods, ore on cliffs).
- Rupees, weapons and food were made scarce so that a found thing has value.
- Pull places were set to be seen from towers, and new ones to appear on the glide or walk there (a chain).
- Three rulers: distance (a Google map of Kyoto pasted into the game), density (compared with convenience stores and postboxes; shrines planned at 116, shipped at 120), time (minutes per dungeon).
- Korok hunting spots get small triangles so that finding one takes several inputs.
- Terrain is walked in play, never by debug teleport, and a tower that stays visible the whole way is treated as a fault and hidden by a new cliff.

Fan translation of the talks (built on 4Gamer, not official): https://gist.github.com/idbrii/e39fe96279aa1670319bfa521d907399 (Matt Walker).

### B. GDC 2017, "Change and Constant" (Fujibayashi, Takizawa, Dohta), press EN

**Q5** Fujibayashi. Thumbsticks, 2 March 2017, https://www.thumbsticks.com/gdc-17-breaking-conventions-breath-of-the-wild
> "Our first approach was to remove those impassable walls, by transforming them and allowing the user to climb them."

**Q6** Fujibayashi, same source.
> "And when the players' diverse actions, items, landscape, and objects that react in various ways, are multiplied together using this simple rule, an active game was created where countless different events occurred for which the user can freely create solutions."

**Q7** Dohta. Thumbsticks, 2 March 2017, https://www.thumbsticks.com/gdc-17-breath-of-the-wild-science-lies
> "In our various experiments there was one thing that we noticed: if you unify your game world with a set of consistent physics rules, the player will come up with ideas all sorts of things they want to try"

**Q8** Dohta, same source.
> "Creating puzzles with solutions that reference the way the real world works can help players solve them instinctively," ... "And so, we decided to develop a chemistry engine."

The same article reports his "clever lies": physics may be false where that serves play, and players accept a game's rules while they are consistent.

**Q9** Takizawa. Thumbsticks, 10 March 2017, https://www.thumbsticks.com/gdc17-designing-zelda-breath-of-the-wild/
> "One of our goals was to have the art intuitively suggest possible physics and chemistry gameplay based on the player's own experiences in the real world."

**Q10** Takizawa, Nintendo Everything, 12 March 2017, https://nintendoeverything.com/zelda-breath-of-the-wild-art-director-on-how-the-wind-waker-hd-shaped-the-games-art-style/
> "The problem with The Wind Waker art style is the lies it told were too big."
> "Above and beyond that, we needed to suggest things anyone could do in the real world, so we needed a certain level of realism, and we needed an information-dense, mature art style."

### C. Interviews on the field, towers, villages, reasons

Source for Q11 to Q16: Nintendo DREAM, May 2017 issue, "発売直後の『BotW』開発者インタビュー" (Fujibayashi, Dohta, Takizawa), https://www.ndw.jp/post-1433/ . All my translation.

**Q11** Fujibayashi. The most useful line for "why is that there".
> ただ、今回は置いてあることに意味がないものは排除していく形をとっていましたので、フィールド上に置いてあるもので説明できないものは何もないんです。
"This time we threw out anything whose being there had no meaning, so there is nothing placed on the field that can't be explained."

**Q12** Fujibayashi, how terrain was briefed.
> それを地形担当に「ここに道がある理由」や「ここを登るとこれが見えるのがポイント」といったふうに伝え
"We told the terrain people things like 'the reason there is a road here' and 'the point is that climbing here lets you see this'."

**Q13** Dohta, towers.
> シーカータワーについては、遠くからも見える目的地をつくろうという話になったのがはじまりでした。登ってみたら見晴らしが良く、他の場所にも行きたくなる場所ということで、タワーになっていったんです。
"The Sheikah Towers began with the idea of a goal visible from far off. A place with a good view once climbed, making you want to go elsewhere: so it became a tower."

**Q14** Dohta, roads.
> 人ってちゃんとした道を引いておくと、ちゃんとしてない道に行きたくなるんですよね。
"Lay a proper road and people want to go the improper way."

**Q15** Takizawa, variety over nature.
> 広大な世界があったとしてもすべて同じような景色だとおもしろみがないので、ある種のテーマパークのような、てんこもりな世界をつくりたいと思いました。もちろん自然の摂理で考えると、雪山の近くに荒野があるとかの矛盾は出るんですけど、そういったシチュエーションの違いが遊びになるということが前提にありました。
"A vast world with all the same scenery is dull, so I wanted a heaped-full world, a kind of theme park. By nature's logic there are contradictions, such as wasteland beside snow mountains, but the premise was that those differences of situation become play."

**Q16** Takizawa and Fujibayashi, Jomon, Sheikah, Kakariko.
> 滝澤　古代遺跡や神獣、祠のデザインなどは、日本の縄文時代のものをイメージしているんです。その流れから、それを造ってきたシーカー族がそのまま文明を発展させたら？　と、シーカー族が住んでいる村やシーカー族のデザインが決まっていった経緯があります。
> 藤林　カカリコ村は追いやられた隠れ里という設定なんですね。そう考えると、デザインも自ずと方向が決まっていきました。
Takizawa: "The ancient ruins, Divine Beasts and shrines draw on Japan's Jomon period. From there: what if the Sheikah who built them had carried that civilisation on? That settled the design of their village and people." Fujibayashi: "Kakariko's setting is a hidden village of people driven out. Once you think that, the design's direction follows by itself."

**Q17** Fujibayashi, Great Plateau (IGN interview as quoted by Nintendo Everything, 26 March 2017, press EN) https://nintendoeverything.com/zelda-breath-of-the-wild-devs-on-starting-out-with-10-people-showing-miyamoto-the-2d-prototype-great-plateau-made-first-more/
> "The Great Plateau ended up being a culmination of what we wanted to include in the game to see if it's really going to pan out. Different cultures within the game and the NPCs were added in later, so we removed anything that isn't wild because it's really was the essence of this game."

**Q18** Fujibayashi, shrines and puzzles (Famitsu, April 2017, https://www.famitsu.com/news/201704/21130695.html ; my translation)
> 藤林　“解法がひとつだけ”というのはやめようと思っていたので、ダンジョンや試練の祠を作るときに、プランナーに｢解法は絶対に3つ作ってね｣とお願いしました。
"We meant to stop doing single solutions, so we asked planners to make three solutions for every dungeon and shrine."

#### Creating a Champion (art book, Dark Horse 2018)
Official EN, but **second-hand**: quoted by fan essays on architectureofzelda.com with page numbers; I did not see the book, and the individual designer is not named.

**Q19** p.305, Rito (https://www.architectureofzelda.com/rito-village-and-the-wilds-frontier.html)
> "Airy abodes and shops constructed from lumber are affixed to the side of the column and connected by a spiraling staircase. The upward construction of their village is unique to the flight-capable Rito, and there are many other aspects of Rito Village that are inconvenient to the other races of Hyrule, so they get few visitors."

**Q20** p.313, Rito (same page)
> "One of the Rito's most useful qualities is that their bodies are completely covered in soft feathers which retain heat. That is particularly helpful since they dwell in a chilly climate ... The Rito have developed a thriving industry based on their feathers. Each individual's feathers have unique coloration, and the Rito aesthetic draws on a wide palette as well."

**Q21** Gerudo (https://www.architectureofzelda.com/gerudo-town-and-the-great-desert.html)
> "Water was a key design element. Controlling the source of the water in the desert is symbolic of authority. We thought about the relationship between the city's layout and its water, which led to deciding to place the water source, which was likely discovered by the ancestors of the Gerudo, behind the throne and have it flow into the city as a symbol of the ruler's authority."

**Q22** Gerudo palace (same page)
> "is both symbolically and literally a landmark. In terms of game design, having this visual landmark and enclosing the town within walls was necessary to differentiate it from the surrounding desert."

**Q23** p.273, Zora's Domain (https://www.architectureofzelda.com/zoras-domain.html)
> "Zora's Domain features a massive fish-shaped monument at its heart. Water bubbles up below it and runs through the village via beautifully crafted waterways. The settlement is a sight to behold, appearing to have been carved from a single stone."

**Q24** p.207, Divine Beasts (https://www.architectureofzelda.com/ancient-sheikah-art-and-architecture.html)
> "We used Jōmon pottery and the look of the already established Guardians as a base but also referenced ceremonial masks from Southeast Asia, children's drawings, and other things. I wanted to explore a different aesthetic than that found in Western art."

### D. Tears of the Kingdom

Source Q25 to Q29: Nintendo, "Ask the Developer Vol. 9", May 2023, official EN (translated from Japanese), https://www.nintendo.com/sg/interview/totk/ (pages 02.html to 05.html).

**Q25** Takizawa, part 1
> "Although it is the same world, we want to make sure players experience it with a new sense of wonder. So to achieve that, we had to take a world originally made up of things we'd designed to fit it perfectly, and then bolt a new layer of surprises on top of it, designed from a different perspective. And we had to do so without erasing the familiar world."

**Q26** Takizawa, part 3, cliff caves
> "I think that players who find a cliffside cave in this game might start wondering, "Is there one in the cliffs over there too?" When a place – even one that's already familiar – is augmented with something of worth, you begin to see the world in a different light."

**Q27** Fujibayashi, part 3
> "Although the walls in the last game gave "height," I thought the gameplay was largely two-dimensional. This time, we added "verticality" – in other words, gameplay that utilizes height."

**Q28** Aonuma (part 4), legibility of the fantastic
> "If players are shown something they've never seen in real life, they'll have no idea how to use it. But if it looks similar to an everyday item, they'll understand how it should be used intuitively."

**Q29** Fujibayashi, part 5
> "for any objects we don't want players to move, our designers have put ropes around them or covered them with a cloth to symbolize that they can't be moved."

**Q30** Fujibayashi, Nintendo DREAM, 26 October 2023, https://www.ndw.jp/totk-interview-231026/ (my translation). Landmarks promise something above and below.
> 前作『ブレス』のころからゾナウ関連の遺跡がたくさん集まっている場所の上には、必ず空島があるようにしています。あと、これはなかなか気付いていただけないのですが、雨が降ると空島から水が落ちて滝ができるので、その上に空島があるとわかりますし
> 地上にある特徴的なランドマークの下には、必ず何かがあるようにしています。
"Above places where many Zonai ruins from the last game cluster, there is always a sky island. Few notice, but in rain water falls from the island as a waterfall, so you can tell one is up there." / "Beneath the distinctive landmarks on the surface there is always something."

**Q31** Fujibayashi, the Depths, same source
> そこまでしてなぜ地底に潜るのかというと、そこにしかないちょっとイイものが見つけられるからです。
"Why go to such lengths to dive into the Depths? Because you can find rather good things there that exist nowhere else."

**Q32** Fujibayashi, Famitsu, 6 September 2023, https://www.famitsu.com/news/202309/06314767.html (my translation), keeping the Depths secret
> 地下世界があることをゲーム内で知ることも、『ゼルダの伝説』の“発見”と“探索”の“遊び”なのかな、と思ったんです。
"Learning inside the game that there is an underground is itself part of Zelda's play of discovery and exploration."

**Q33** Fujibayashi, TotK art book, fan-translated by Nintendo Everything (22 September 2024), https://nintendoeverything.com/zelda-tears-of-the-kingdom-depths-origins-interview/
> "if we used the rules of reversing the rivers to make high walls and dropping the high points of the map to low points in the underground, switching the whole map, not only would it be interesting, it would also be creatable with a realistic cost."

**GDC 2024 "Tunes of the Kingdom"** (Dohta, Takayama, Osada) is about physics and sound, not places. Coverage: https://www.gamedeveloper.com/programming/how-nintendo-did-the-impossible-with-tears-of-the-kingdom-s-physics-system . Nothing there is needed for place rules.

### E. Places as evidence

Facts from zeldawiki.wiki/wiki/<page> and the quests' own log lines quoted there. "Shape" and "idea" are my reading; where the wiki text did not describe the silhouette, I say so.

1. **Thundra Plateau** (pages Thundra_Plateau, Trial_of_Thunder). Afar: a plateau under a permanent thunderstorm, visible from a distance. Idea: the storm. Thing to do: fetch four coloured orbs from pillars and statues to matching basins; a shrine rises. World rule: lightning strikes metal and electricity is a chemistry element (Q8).
2. **Thyphlo Ruins** (Thyphlo_Ruins, Shrouded_Shrine). Afar: overcast ruins in a bog. Idea: darkness you cannot see through. Thing to do: find the shrine by light, following bird-shaped torches whose direction is the clue. Rule: fire and light.
3. **Eventide Island** (Eventide_Island, Stranded_on_Eventide). Afar: a lone small island offshore, reached by boat or raft. Idea: you are stripped of everything on landing. Thing to do: carry three orbs to three altars using only what the island gives. Rule: all the game's systems, with no inventory.
4. **Rito Village** (Rito_Village; Q19, Q20). Afar: one tall stone pillar in a lake with houses hung round it. Idea: a village built upward by people who fly. Rule: wind and updrafts.
5. **Dueling Peaks** (Dueling_Peaks). Afar: one mountain split in two, river and road through the gap. Idea: the split; an in-world legend says a dragon god cut it. Thing to do: climb either half (chests, shrines, ore, Koroks). In TotK its memories show it whole in the past.
6. **Tarrey Town** (Tarrey_Town, From_the_Ground_Up). Starts as an empty circular rock island in a lake with one goddess statue. Idea: a town that you cause. Thing to do: bring wood and recruit settlers; it grows house by house round the statue and ends in a wedding. Reward: shops and rare armour.

Also in the wiki, thinner: Zora's Domain (a carved fish-shaped city on water, Q23), Gerudo Town (walled oasis, Q21, Q22), Hebra Great Skeleton (a giant leviathan fossil in an ice cave, photographed for a side quest), Satori Mountain (sometimes glows green; creatures gather at its cherry tree), Lomei Labyrinth Island (a walled maze offshore).

### F. Principles the quotes support

1. Draw by worth, not by orders: a place pulls because something is to be had there (Q1, Q2, Q31).
2. Different places pull harder for different wants and hours; pull is ranked (reported under Q1; Q13).
3. Far thing, middle screen, near detail on screen together, from any approach (Q3, Q4).
4. Hide and reveal: the goal appears gradually; a goal always in view is a fault (reported in A; Q12).
5. Every placed thing has a reason; remove what cannot be explained (Q11, Q12).
6. A people's body, climate, material and history fix the shape of their town (Q16, Q19, Q20, Q21).
7. One source of difference per place, readable from afar, even at some cost to natural realism (Q15, Q22; section E).
8. The wonder obeys consistent world rules the player can guess from real life; small lies are fine, large ones are not (Q7 to Q10, Q28, Q29).
9. Let players answer in their own way: climb any wall, more than one solution (Q5, Q6, Q18).
10. A visible landmark keeps its promise, above and below (Q30); a found hint teaches the player to look for the same elsewhere (Q26).
11. Keep one layer secret so that finding it is the reward (Q32); add surprise on top of the familiar without erasing it (Q25).

For a people who breathe water, a custom of holding the breath fails Q11, Q16 and Q28 together: an oddity has to follow from
what the people and the world already are.

### G. Commonly attributed, NOT confirmed here

- "Something at every suspicious place" / "if you think something is there, it is" as a developer quote on Koroks: not found. The nearest real statements are Q11, Q30 and the report that hilltops carry rewards. The wiki counts show Korok density, not a stated rule.
- The "triangle rule" being about three landmarks forming a triangle on the map: the sources say it is the triangular silhouette of terrain.
- Dohta or Takizawa giving the CEDEC field talk: they did not.
- "Believable lies" as an exact phrase, and "rich, dense information that needs to feel appropriate": neither found. The real wording is "clever little lies" (Thumbsticks' headline and Dohta's "clever lies") and Q10.
- "Great Plateau is a miniature of Hyrule" as a developer quote: not found (Q17 is the nearest).
- The Fujibayashi "multiplication versus addition" definitions seen on fan pages: not confirmed.
- Takizawa's Jomon "little known to the world" remarks from the making-of video: seen only second-hand; use Q16 and Q24.

### Not reached

- GDC Vault / YouTube recording of the 2017 talk (no transcript read; B is press reporting).
- The Creating a Champion and TotK Master Works books themselves (Q19 to Q24 and Q33 are second-hand).
- CEDEC slides (withdrawn at Nintendo's request, per Game Watch and 4Gamer). No CEDEC 2024 talk on places was searched for beyond GDC 2024.
- zeldadungeon.net pages, Zelda Universe, NPR, Eurogamer, Game Informer, GameSpot, gamer.ne.jp, Niche Gamer: fetch refused (403/404). Automaton and Denfaminicogamer were not searched separately.
- A developer statement on why Koroks or stables are spaced as they are, beyond the above.

## Part 2. Morrowind

How far each quotation can be trusted: **[F]** means I read the page itself. **[S]** means the page refused the fetch
(UESP, the Imperial Library, RPG Codex, VideoGamer and GameBanshee all answered 403) and the words are as the web
search returned them from that page. Check an [S] quotation on the page before printing it anywhere public. I did not
use mirrors to get round a refusal. Polygon's oral history could not be fetched at all, so nothing here rests on it.

### What made Vvardenfell feel alien

**The pitch was strangeness, on purpose.** Kirkbride's first pitch was "*Mad Max* meets *Star Wars* meets *The Dark
Crystal*" [S, [UESP Kirkbride](https://en.uesp.net/wiki/General:Michael_Kirkbride)]. He said he and Kurt Kuhlmann loved
weird fantasy, Dune, Gene Wolfe and Moorcock, and wanted to move past Daggerfall's medieval take and "get really
weird" [S, [Filmdeg interview](https://www.imperial-library.info/content/filmdegs-oral-history-of-morrowind-michael-kirkbride)].
He drew two versions of each monster in case the stranger one was refused [F,
[Wikipedia](https://en.wikipedia.org/wiki/Michael_Kirkbride)]. The cultures were drawn from Africa, ancient Egypt,
early Japan and the Middle East instead of medieval Europe [F,
[Wikipedia](https://en.wikipedia.org/wiki/The_Elder_Scrolls_III:_Morrowind)].

**Architecture comes from living things, dead giants and the ground.** Telvanni towers are grown from the stems, caps
and root-like holdfasts of native giant mushrooms, with smaller hollow pods for common folk. Redoran houses are shaped
on shellfish and crabs, and their council sits inside the shell of an extinct giant crab at Ald'ruhn. Hlaalu houses are
ash made into a hard stuccoed stone, on several levels joined by stairs and ramps. Velothi stone marks tombs, old
towers and the Temple. Daedric and Dwemer ruins stand everywhere. [S,
[UESP Lore:Morrowind](https://en.uesp.net/wiki/Lore:Morrowind),
[Great Houses](https://en.uesp.net/wiki/Lore:Great_Houses_of_Morrowind); F for the crab,
[Fantasy Faction](https://fantasy-faction.com/2017/exploring-vvardenfell-how-tes-iv-morrowind-created-an-immersive-secondary-world)]

**How the artist worked.** Mark Bullock, who built the Telvanni set, wrote that for a design problem he first examines
or constructs "the culture, history, social morays [sic], economics, and climatic conditions of a community". His brief
asked for a strong organic element, and the set came out as sinuous roots and vines, horned growths, spikes and a
malevolent mood [S, [Bullock's diary](https://en.uesp.net/wiki/General:Mark_Bullock:_Telvanni_Architecture)]. A form and
a mood, not a material swap.

**How many sets.** Sources disagree on the count. One list gives eight (Western, Redoran, Hlaalu, Telvanni, Dwemer,
Velothi, Daedric, Common) [S, [StateMaster](http://www.statemaster.com/encyclopedia/Morrowind-Architecture)], and
Ashlander camps, strongholds and the Vivec cantons are often counted apart. The point for us: a small number of very
different sets, each owned by one people or one dead age.

**Where each is.** Great House culture is mostly on the kinder south-west coast and the Ashlanders hold the harsh rest,
with "a completely different physical and social culture" (Rolston) [S,
[Rolston's posts](https://en.uesp.net/wiki/General:Ken_Rolston%27s_Posts),
[interview](https://en.uesp.net/wiki/General:Morrowind_Italia_Interview_with_Ken_Rolston)]. Ald'ruhn is the Redoran
seat, south-west of Red Mountain; Sadrith Mora is the Telvanni seat, on the far east coast; Vivec is a city of named
cantons in the water, each with its own holder [S, [UESP Places](https://en.uesp.net/wiki/Morrowind:Places)]. So the
ground, the people and the architecture change together. My reading, not a maker's statement: that is how a player
knows from afar whose land he is in.

**Daily life is made of the same creatures.** Travel is by giant insect, floating netch are raised for leather, and the
economy rests on kwama eggs, saltrice, mining and smuggling [F, Fantasy Faction;
[Occult Triangle Lab](https://occulttrianglelab.com/worldbuilding-morrowind/)]. The second writes that the strange
things had "such a strong internal logic that it made the mushroom trees and jellyfish leather seem natural".

**The land itself.** Ash badlands round the mountain, wet country on the west coast, lava canyons with white-out ash
storms, mushroom trees, and the Ghostfence sealing off the worst ground [F, Occult Triangle Lab; held report section 2].

### How the small places were made memorable

The dungeons were built by hand so as not to repeat Daggerfall's (Rolston) [S,
[Voodoo Extreme interview](https://en.uesp.net/wiki/General:Voodoo_Extreme_Morrowind_Interview)], with each item placed
individually [F, Wikipedia]. Rolston and Howard both answered that the wild would hold things worth finding with no
quest attached [S, [team chat, November 2000](https://content1.uesp.net/wiki/General:Morrowind_Team_IRC_Interview/November_2000)].
The kinds of thing that made one place differ from the next:

| Device | Example | Source |
|---|---|---|
| An event that happens in front of you | A wizard, Tarhiel, falls out of the sky near the starting village; his jump scrolls are there to take. | [S, [UESP](https://en.uesp.net/wiki/Morrowind:A_Falling_Wizard)] |
| A way in that is itself the find | Mudan Grotto hides a Dwemer ruin under the water off Ebonheart. | [S, [UESP](https://en.uesp.net/wiki/Morrowind:Mudan_Grotto)] |
| A second layer reached only by skill | Ledges and hideouts that need levitation, in Sargon and Tukushapal. | [S, [UESP](https://en.uesp.net/wiki/Morrowind:Places)] |
| A working place with one thing gone wrong | The Gnisis egg mine feeds the town and its queen has the Blight. | [S, [UESP Gnisis](https://en.uesp.net/wiki/Morrowind:Gnisis)] |
| One named thing, fixed where it belongs | Each citadel boss holds a named amulet; two hold Sunder and Keening. | held report, section 2.2 |
| Each sibling a different plan | A short direct citadel beside a four-part maze with a library. | held report, section 2.2 |
| A detail somebody set by hand | A House symbol laid out in gold coins on a vault floor. | held report, section 2.3 |

Not every tomb was good. A modder complains of "another two room vanilla dungeon" and of one tomb's plan repeated in
another [S, [Tombs Extended](https://www.nexusmods.com/morrowind/mods/59110)]. That is the failure to avoid at every
minor place.

### What the makers said, and what later games lost

- Howard: "We wanted Morrowind to feel alien, like you were a stranger in a strange land" [S,
  [GameBanshee](https://www.gamebanshee.com/f39)].
- Howard on Oblivion: "we sacrificed some of what made Morrowind special: the wonder of discovery" [F,
  [PC Gamer](https://pcgamer.com/bethesdas-todd-howard-oblivion-sacrificed-what-made-morrowind-special)]. For Skyrim he
  wanted it alien again, "with familiar looking elements only rooting you early in the game" [S, same page].
- Rolston: Glorantha, the RuneQuest world of myth-bound cultures, was the team's model, "not Dungeons & Dragons" [S,
  [Filmdeg](https://www.imperial-library.info/content/filmdegs-oral-history-of-morrowind-ken-roslton)]. Oblivion, he said,
  "turned its back on Glorantha's eccentricity and graphic elegance" for standard Tolkien and D&D fare (a French
  interview retranslated) [S, [Wiwiland](https://en.uesp.net/wiki/General:Ken_Rolstone_Interview)].
- Kuhlmann: he would have put more of the weird into Oblivion if he could; The Lord of the Rings was hugely popular and
  the team played safer. Skyrim was not "all that weird" either [S,
  [GamesRadar](https://www.gamesradar.com/games/the-elder-scrolls/bethesda-lore-master-of-29-years-wouldve-made-the-elder-scrolls-oblivion-weirder-like-morrowind-but-the-lord-of-the-rings-was-king-and-todd-howard-gravitates-not-towards-the-weird-stuff)].
- Goodall: "Everything in Morrowind was designed top-down" [S,
  [interview](https://en.uesp.net/wiki/General:Douglas_Goodall_Interview)]. The world's idea came first and places served it.
- Player and press contrast, weaker evidence: Oblivion's places "looked pretty much the same"; Skyrim's loss of
  hand-placed finds is the common complaint, while others call its layouts more varied [S, Steam threads].

### Read on the page itself through UESP's interface, 2026-12-24 [F]

- **Mark Bullock, who built the Telvanni set** ([diary, 13 July 2001](https://en.uesp.net/wiki/General:Mark_Bullock:_Telvanni_Architecture)):
  "Whenever I approach a design issue such as this, I prefer to examine or construct the culture, history, social morays,
  economics, and climatic conditions of a community (Aha! All those anthropology and history courses pay off!). You never
  know which bit of insight might create the key element, which pulls a design together and provides a cohesive style."
- "I developed the basic character of the Telvanni style: Nature Derailed. The wizard-lords of House Telvanni -- being the
  megalomaniac, manipulative, xenophobic, power-freaks that they are -- appear instinctively disposed to the flagrant twisting
  and manipulation of nature."
- "With these notions in my mind, I created a series of simple sketches, focusing on silhouette and form. I wanted to avoid
  simply creating 'large' plants. I brushed up on my Mycology."
- He then gave the towers a way to have been made: a wizard plants a prepared spore, the trunk grows from it, runners snake out
  from the trunk, and "from these would bud the pods and growths used by the general population as homes and businesses. Through
  this organic connection to the community, a wizard-tower could easily dominate" it.
- **The mushrooms are real in that world.** "These fungi take a thousand years to grow and have a special ecology of their own",
  and some mages "can grow giant mushrooms into any shape they desire" ([Lore:Telvanni](https://en.uesp.net/wiki/Lore:Telvanni)).
- **Ald'ruhn.** Skar was an emperor crab that ravaged the Ashlands, and the united tribes killed it. They met in front of its
  shell, a town grew south of it, and the Redoran put their council and their mansions inside: "The entire manor district is
  built inside the hollowed shell of an ancient Emperor land-crab" ([Lore:Ald'ruhn](https://en.uesp.net/wiki/Lore:Ald%27ruhn),
  [Morrowind:Ald'ruhn](https://en.uesp.net/wiki/Morrowind:Ald%27ruhn)). One beast, one death, one shell, and each later use of it
  follows from the last.
- **Vivec.** The god lived in a palace in a bay. Pilgrims came, so a canton was built to receive them; they wanted to trade, so
  more were built, the last of them for foreigners who were allowed nowhere else. Each canton is the same form: a plaza over a
  waistworks over a canalworks where the tombs and the poor are ([Lore:Vivec (city)](https://en.uesp.net/wiki/Lore:Vivec_(city))).
- **The Ghostfence** is made with "the bones of many Dunmeri ancestors", because the Temple discouraged private burial
  ([Lore:Ghostfence](https://en.uesp.net/wiki/Lore:Ghostfence)).
- **The silt strider** has "a compartment carved out from the creature's shell", and its driver steers it by "manipulating exposed
  organs and tissues with special hooks" ([Lore:Silt Strider](https://en.uesp.net/wiki/Lore:Silt_Strider)).
- **An egg mine** is a kwama nest that people work: the queen is too fat to move, the workers dig and tend, and the miners pass
  because the kwama know their smell ([Lore:Kwama](https://en.uesp.net/wiki/Lore:Kwama)).

What these six share: each starts from one thing that is true of the land or the people (a beast that died, a fungus that grows
large, a god with pilgrims, a duty to the dead, a tame insect, an edible egg). Somebody then used that one thing for a plain
purpose. Nothing in them is there because it would be odd, and nobody who lives there finds it odd.

No maker's statement was found about silhouettes in Morrowind beyond Bullock's (below), nor about one odd thing in each small
place. The claim that Morrowind's designers were on drugs is a joke and was not used.

## Part 3. Black Marsh's own strangeness

This is the well that a place is drawn from. Every row is documented; the file is under `story/lore/` and its own sources are
listed in it. The last column says what kind of place it can honestly become.

### What grows

| Documented | Where | What it can become |
|---|---|---|
| Hist are vast spore trees with red flowers that glow; the Naga-Kur's has blue ones. All Hist are joined at the root and are one mind | `topics/hist-and-sap.md` | a night light seen across a marsh; roots as walls, bridges and roofs |
| Bright-Throat seed dolls (xeech'kis) are grown "from a nurtured seed whose roots are pared into shape", show local animals or small Argonians, and are prized as talismans | `topics/material-culture.md`, `fact.bright-throat-xeechki`, `fact.bright-throat-seed-dolls` | grown sculpture, at any size that the growers had years for |
| Murkmire's mangroves stand "like thousands of giant spiders with their legs interlocked"; folklore says they were spiders once | `regions/murkmire.md` | houses above storm water on the backs of the roots |
| Flint vine grows in caves and dark xanmeers and is strong enough for a rope ladder | `topics/material-culture.md` | ways up and down inside a ruin |
| Hist amber; amber veins in a marked person's skin; amber plasm that bleeds from the mad Hist of Mazzatun and drives people mad | `topics/hist-and-sap.md` | amber as a building stone, or a place given up because of what it weeps |
| Sacred Lily grows in the pools of the Path of the Lily and is sacred to the Naga-Kur; lotus and canna lilies grow in the province | UESP Lore:Flora S, Lore:Flora C, Lore:Blackwood | a pool that a tribe guards; a lotus stand whose leaves are held clear of the water, as a lotus holds them |

### What lives and dies there

| Documented | Where | What it can become |
|---|---|---|
| Wamasu bones are black and hold a charge for years; the eggs give off lightning until they are ready to hatch; the beast electrifies the water round it | `topics/fauna-hazards.md` | a cave lit by its eggs; masts of bone that draw the lightning |
| Swamp leviathan: "a mountain of spines, lying on nine-foot-long claws"; large skeletons lie in Deepmire; rats hollow out the carcass | `topics/fauna-hazards.md`, `fact.deepmire-leviathan-bones` | a camp or a hall in the ribs |
| Miregaunts are made of plants, mud, stone and "pieces of ancient architecture", have a hollow in the middle with something in it, and come back after they are killed | `topics/fauna-hazards.md` | a place that is always dangerous, with a relic to be reached |
| Giant snakes as long as "a dozen cattle laid end to end"; crocodiles two men long; wasps the size of ponies; butcher eels that swallow a haj mota | `topics/fauna-hazards.md` | sheds, nests, skins and skeletons at those sizes and no larger |
| Fleshflies in clouds that leave the garrison of Slough Point without ears or noses; a green slime (voriplasm) that leaves small bones behind it | `topics/fauna-hazards.md` | a place whose whole plan is a defence against an insect |
| The Hist make behemoths, "often created for a reason", by giving an Argonian sap | `topics/fauna-hazards.md` | one guard, made for one duty, never an old man who grew |

### What people build and do

| Documented | Where | What it can become |
|---|---|---|
| Argonians build to be replaced and hold that stone is a moral error; they keep the old xanmeers as warnings | `topics/material-culture.md` | bright new reed beside black old stone |
| Murkmire's reed settlements on stilts have platforms that "sometimes extend high into the air"; Imperial houses on the same soil sank | `topics/material-culture.md` | tall platform villages; a sunken Imperial house with a new one on its roof |
| Xanmeers are mazes with trapdoors, pulley puzzles, sun-stone defences, and a chamber for the people's Hist; Beela-Kaar's stood a siege of thirty-three days and nights | `topics/material-culture.md`, `fact.beela-kaar-siege` | the inside of a ruin, and what its people had to protect |
| On Solstice a necropolis stands over "a great wellspring", and its water "is directed through hand-carved tunnels, and controlled by a series of water gates" | UESP Lore:Argonian (Xul-Haj) | a pyramid that is a waterworks |
| Border tribes live in sunken xanmeers and Ayleid ruins that "lie underwater for significant periods of the year" | `fact.pf-border-ruin-housing` | rooms used wet and dry by people who breathe both |
| The dead are pinned with grave-stakes that tell their lives; a body whose stake comes loose rises as a bog blight | `topics/fauna-hazards.md`, `topics/sithis-nisswo-shadowscales.md` | a field of carved stakes, and one that has been pulled |
| Nisswo make art and destroy it, sit with onyx stones, and read a ruin's collapse as the god's own sermon | `topics/sithis-nisswo-shadowscales.md` | a temple that is a ruin on purpose |
| Totems of wood, mud and plumage; at Hutan-Tzel they carry runes that draw or turn beasts | `topics/material-culture.md`, `tribes.md` | a line of totems that is a fence |
| The frog-pipe, vossa-satl, in sizes up to a great organ; courts for the hip-and-tail ball game | `topics/material-culture.md` | a hall built round an instrument; a court with its stands |
| The Naga-Kur make arms and armour from their own dead; Black-Tongue alchemists mark their ground with flasks; the Agaceph looted Mara's library at Umpholo; the Xit-Xaht never stopped building in stone | `tribes.md` | a place told apart by whose it is |
| Kothringi: round stone huts under domed thatch, the three-armed sign cut on boulders, chimes hung by the hundred, cairns with glass beads; all dead since the Knahaten Flu of 2E 560 | `topics/kothringi.md` | a village that still rings in the wind with nobody in it |
| Lilmothiit: nomads who built light and low, founded Lilmoth and Blackrose, flew kites with a fox's tail; dead of the same Flu | `topics/lost-peoples.md` | traces only: a hearth, a kite, a low doorway |
| Barsaebic Ayleids: white halls, wells of light, the Fenlords whose undead still serve; Zuuk and Stormhold and Gideon stand on them | `topics/lost-peoples.md`, `topics/kothringi.md` | another people's house on an Ayleid floor |

### What the land does

| Documented | Where | What it can become |
|---|---|---|
| "Rivers in Black Marsh flood several feet each season" | `fact.seasonal-floods` | everything built to a flood line, with the line on it |
| The Great Burn of 1E 2828: the peat burned underfoot for over three years, with "choking fumes and vents of burning swamp gas"; peat fire is still a western hazard | `topics/fauna-hazards.md`, UESP Lore:Argonian | baked clay, smoking vents, a village that cooks on the ground |
| Mountains in the interior "that seemed sturdy but suddenly fell apart at the slightest ripple" | `topics/fauna-hazards.md` | a crag that is half fallen |
| The old Hist lands lie drowned in the south and east; Ixtaxh had only its topmost chamber above the silt | `regions/murkmire.md`, `regions/waters.md` | a small stone room in a marsh with a pyramid under it |
| Silyanorn, under Stormhold, was built round a waterfall | `fact.stormhold-waterfall` | falling water inside a ruin |

### What the ground and the lore give for forms

| Documented | Where | The form it bears |
|---|---|---|
| The Hist's roots run beneath "the soil and soft white limestone of Black Marsh" | UESP Lore:Argonian | rock that is easily cut, and that falls in: cliff homes and sinkholes |
| "The Swallowed Grove is a subterranean jungle formed from a sinkhole", with a ritual chamber deep in it; the Argonians call it Ree-An-Wo, a place "where dreams walk" | `fact.swallowed-grove-sinkhole`, `fact.swallowed-grove-dreams` | a place met at the rim and gone down into |
| Mazzatun's nests "hung along the cliffs at the summit"; Bright-Throat and Root-Whisper stood on rocky cliffs over Oliis Bay | `fact.mazzatun-uxith`, `regions/murkmire.md` | homes on and in a face |
| "Some strange and reclusive Argonians take on troglophile lifestyles, living in underground caves" | UESP Lore:Argonian | a people in the rock |
| The Red-Dream people have "Flood Homes" and move to the ruins in dry times, since the ruins "are underwater for significant periods of the year" | UESP Lore:Tribes of Blackwood: Red-Dream People | a settlement with a wet and a dry part |
| Archon's children play tag and fight under water; Lakemire xanmeer is under water and was an Argonian water mage's | `fact.archon-marsh-tag`, `fact.archon-jaw-beetle-fight`, `fact.lakemire-xanmeer` | rooms under the surface that people use as a matter of course |
| Cypress, bog willow and mangrove grow in the marsh; the Kothringi made drums as large as a wamasu from hollow logs | UESP Lore:Black Marsh; `topics/kothringi.md` | a hall in a trunk. No source has a village in one: that step is ours |

Real places of the same forms, from Wikipedia: Vardzia ("excavated from the slopes" of a mountain, "some five hundred meters and in up to
nineteen tiers"); Uçhisar (a "60-metre-high 'castle' which is actually a rock formation", "crisscrossed by numerous underground
passageways and rooms", perhaps a thousand people); the Bandiagara cliffs, whose villages stand along the foot and whose caves were cut to
bury the dead above the floods; cenotes ("a collapse of limestone bedrock exposes groundwater"); Chand Baori (3,500 steps down thirteen
storeys, about thirty metres, to a tank).

### Hard facts

A place that contradicts one of these is wrong however good it is.

| Fact | Where |
|---|---|
| Argonians breathe water through gills, without limit. No Argonian drowns, holds a breath, needs air or finds a flooded room a hardship | UESP Lore:Argonian; `topics/ecology-encounters-loot.md` |
| Argonians are immune to disease and resist or shrug off poison, so neither ever killed an Argonian village; the Knahaten Flu killed everyone else | UESP Lore:Argonian; `topics/ecology-encounters-loot.md`, `fact.half-swim-sniffles` |
| Argonians hatch from eggs that the tribe tends together at its Hist, and look like the tribe whose Hist hatched them, not like their parents | UESP Lore:Argonian; `topics/hist-and-sap.md` |
| An Argonian does not grow with age. The largest people are the Naga, "usually seven to eight feet tall". A larger one is a behemoth, made by a Hist with sap for a purpose | `fact.naga`; `topics/fauna-hazards.md` |
| The Hist change a body, a tribe or a season through sap and egg. They are old, shared and not understood, and speak in visions, through a tree-minder or a sap-speaker. No Hist is a child, a pupil, a joker or a friend | `topics/hist-and-sap.md` |
| Since the Duskfall most Argonians do not build in stone: they believe it foolish, because it comes of the fear of death and forgetting, and "stone is a moral error". It is a belief and not a law. The Xit-Xaht never stopped; the Stone-Nest of Solstice still "live within and actively maintain stone xanmeers" and "are renowned for their stonework"; border tribes of Blackwood live in sunken xanmeers and Ayleid ruins. Stone in living hands needs one of the reasons in [the rules](../design/places-of-wonder.md), "Stone" | UESP Lore:Argonian, Lore:Xanmeer, Lore:Xit-Xaht, Lore:Stone-Nest; `topics/material-culture.md`, `fact.pf-border-ruin-housing` |
| Metal made since the Duskfall is very rare | `topics/material-culture.md` |
| No Kothringi, Lilmothiit or Cantemiric Velothi has lived since the Flu of 2E 560; Stillrise's dead are the documented exception | `topics/kothringi.md`, `topics/lost-peoples.md` |
| Nothing Dwemer is documented in Black Marsh | [place-names](place-names.md), section 2 |
| The province is tropical. No snow or ice lies in it, and foreign crops fail | `black-marsh-province.md` |
| Everybody but an Argonian needs air, falls ill of the water and is hunted by the insects | `topics/fauna-hazards.md` |
| It is 4E 201. The Empire has gone, the An-Xileel's day is over, the slave trade is dead law, and Shadowscales are no longer raised | `extrapolation/argonia-4e201-state.md`, `topics/sithis-nisswo-shadowscales.md` |

## Part 4. What the two agree on, and what our first attempt did instead

| | Breath of the Wild and Tears of the Kingdom | Morrowind |
|---|---|---|
| Where a place starts | the shape of the land and what draws the eye (Q1 to Q4) | a people's history, trade and climate (Bullock) |
| What makes it strange | the setting carried through to the building (Q16, Q19 to Q23) | the same: shell, fungus, ash, bone |
| How much is explained | nothing is placed that cannot be explained (Q11) | everything has a use to the people there, who find it ordinary |
| What the player does | climbs, crosses, finds; something is there (Q30, Q31) | enters, finds a second layer, takes a named thing |
| What they avoided | roads that push, sameness, a lie that is too large (Q2, Q10, Q15) | a plant that is only large (Bullock); the tomb that repeats |

Our 259 designs of 2026-12-24 were read against this. The physical forms are often good. Three things went wrong in the ideas:

1. **The citation stood beside the marvel and not under it.** The design of Khariton cites Kothringi chimes and the Knahaten Flu,
   and its idea is trees that bear small ships as fruit. Neither citation has anything to do with that. The row says so itself:
   "Extrapolation: masts that rooted and bore ships".
2. **The strangeness was a conceit put on top of the people** and not something that they do because of where and what they are. A
   breath is held by people who breathe water; a village marries a river; a letter is so large that its reader lives in it.
3. **Nearly every place had a marvel**, so none could stand out, and many had two or three. Vvardenfell's
   marvels stand among farms, mines and tombs that are only good places.

The rules made from all of this are [places of wonder](../design/places-of-wonder.md). How places are named is
[place names](place-names.md).
