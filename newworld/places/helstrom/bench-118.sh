#!/usr/bin/env bash
# Helstrom's first true bench: a still per angle for every #118 item about Helstrom, then every door used
# as a player uses it. Made by the place agent from the place files (stands chosen by the studio's
# `look stand`, a second from the far side for anything with depth). Run on the bench with the place loaded.
set -u
L='python3 -m tools.ingame.look'

# item 33/4/5: every banner and sign of ours: ours, hung plumb, fastened
$L --label i33/4/5-GATEMATS-a -- helstrom -75871,55739 helstrom.GATEMATSIGNBEAM
$L --label i33/4/5-GATEMATS-a -- helstrom -75858,55763 helstrom.GATEMATSIGNCHIME
$L --label i33/4/5-GATEMATS-a -- helstrom -75880,55729 helstrom.GATEMATSIGNDISCA
$L --label i33/4/5-GATEMATS-a -- helstrom -75618,55726 helstrom.GATEMATSIGNDISCB
$L --label i33/4/5-GATEMATS-a -- helstrom -75690,55547 helstrom.GATEMATSIGNPOST
$L --label i33/4/5-GATEMATS-a -- helstrom -75650,55833 helstrom.GATEMATSIGNTIEA
$L --label i33/4/5-GATEMATS-a -- helstrom -75803,55632 helstrom.GATEMATSIGNTIEB
$L --label i33/4/5-GATEPOLE-a -- helstrom -83308,88382 helstrom.GATEPOLE076
$L --label i33/4/5-GATEPOLE-a -- helstrom -83585,89090 helstrom.GATEPOLE078
$L --label i33/4/5-GATEPOLE-a -- helstrom -76287,54491 helstrom.GATEPOLE083
$L --label i33/4/5-GATEPOLE-a -- helstrom -75692,54412 helstrom.GATEPOLE085
$L --label i33/4/5-GATEPOLE-a -- helstrom -65648,73796 helstrom.GATEPOLE090
$L --label i33/4/5-GATEPOLE-a -- helstrom -65648,74436 helstrom.GATEPOLE092
$L --label i33/4/5-LANDINGT-a -- helstrom -63124,47534 helstrom.LANDINGTOTEM
$L --label i33/4/5-LOOK7010-a -- helstrom -76330,56429 helstrom.LOOK7010000
$L --label i33/4/5-LOOK7020-a -- helstrom -76393,56472 helstrom.LOOK7020000
$L --label i33/4/5-LOOK7030-a -- helstrom -76325,56427 helstrom.LOOK7030000
$L --label i33/4/5-LOOK7040-a -- helstrom -76349,56377 helstrom.LOOK7040000
# helstrom.LOOK7050000: no stand the studio could find; look by hand
$L --label i33/4/5-LOOK8120-a -- helstrom -76470,57088 helstrom.LOOK8120000
$L --label i33/4/5-LOOK8130-a -- helstrom -76637,56886 helstrom.LOOK8130000
$L --label i33/4/5-LOOK8140-a -- helstrom -76298,56943 helstrom.LOOK8140000
$L --label i33/4/5-LOOK8150-a -- helstrom -76290,56942 helstrom.LOOK8150000
# helstrom.LOOK8160000: no stand the studio could find; look by hand
$L --label i33/4/5-POLECOUN-a -- helstrom -63422,54729 helstrom.POLECOUNCIL1
$L --label i33/4/5-POLECOUN-a -- helstrom -63521,54157 helstrom.POLECOUNCIL2
$L --label i33/4/5-POLECOUN-a -- helstrom -65055,54061 helstrom.POLECOUNCILW1
# helstrom.POLECOUNCILW2: no stand the studio could find; look by hand
$L --label i33/4/5-POLEHALL-a -- helstrom -70939,53340 helstrom.POLEHALLSPELLS1
$L --label i33/4/5-POLELAND-a -- helstrom -62828,47719 helstrom.POLELANDING1
$L --label i33/4/5-POLELEVY-a -- helstrom -68506,58383 helstrom.POLELEVY1
$L --label i33/4/5-POLESQUA-a -- helstrom -68719,52578 helstrom.POLESQUARE1
$L --label i33/4/5-POLESQUA-a -- helstrom -68082,52688 helstrom.POLESQUARE2
$L --label i33/4/5-POLEWARD-a -- helstrom -65560,54552 helstrom.POLEWARDENS1
$L --label i33/4/5-POLEXANM-a -- helstrom -87602,89908 helstrom.POLEXANMEER1
$L --label i33/4/5-POLEXANM-a -- helstrom -87991,89376 helstrom.POLEXANMEER2
$L --label i33/4/5-ROOTLAND-a -- helstrom -69071,52968 helstrom.ROOTLANDINGTOTEM
$L --label i33/4/5-SIGNBALM-a -- helstrom -85290,70520 helstrom.SIGNBALMDISC
$L --label i33/4/5-SIGNCARV-a -- helstrom -71372,68357 helstrom.SIGNCARVERSDISC
$L --label i33/4/5-SIGNCOUN-a -- helstrom -63367,54739 helstrom.SIGNCOUNCIL1BANNER
$L --label i33/4/5-SIGNCOUN-a -- helstrom -63394,54729 helstrom.SIGNCOUNCIL1ROD
$L --label i33/4/5-SIGNCOUN-a -- helstrom -63386,54779 helstrom.SIGNCOUNCIL1TIEA
$L --label i33/4/5-SIGNCOUN-a -- helstrom -63386,54679 helstrom.SIGNCOUNCIL1TIEB
$L --label i33/4/5-SIGNCOUN-a -- helstrom -63466,54167 helstrom.SIGNCOUNCIL2BANNER
$L --label i33/4/5-SIGNCOUN-a -- helstrom -63493,54157 helstrom.SIGNCOUNCIL2ROD
$L --label i33/4/5-SIGNCOUN-a -- helstrom -63486,54208 helstrom.SIGNCOUNCIL2TIEA
$L --label i33/4/5-SIGNCOUN-a -- helstrom -63486,54107 helstrom.SIGNCOUNCIL2TIEB
$L --label i33/4/5-SIGNCOUN-a -- helstrom -65097,54068 helstrom.SIGNCOUNCILW1BANNER
$L --label i33/4/5-SIGNCOUN-a -- helstrom -65070,53804 helstrom.SIGNCOUNCILW1ROD
$L --label i33/4/5-SIGNCOUN-a -- helstrom -65074,54009 helstrom.SIGNCOUNCILW1TIEA
$L --label i33/4/5-SIGNCOUN-a -- helstrom -65081,54109 helstrom.SIGNCOUNCILW1TIEB
# helstrom.SIGNCOUNCILW2BANNER: no stand the studio could find; look by hand
$L --label i33/4/5-SIGNCOUN-a -- helstrom -65372,54453 helstrom.SIGNCOUNCILW2ROD
$L --label i33/4/5-SIGNCOUN-a -- helstrom -65366,54450 helstrom.SIGNCOUNCILW2TIEA
$L --label i33/4/5-SIGNCOUN-a -- helstrom -65373,54453 helstrom.SIGNCOUNCILW2TIEB
$L --label i33/4/5-SIGNFEAT-a -- helstrom -84064,56542 helstrom.SIGNFEATHERDISC
$L --label i33/4/5-SIGNGATE-a -- helstrom -83122,88295 helstrom.SIGNGATE076BANNER
$L --label i33/4/5-SIGNGATE-a -- helstrom -83331,88382 helstrom.SIGNGATE076ROD
$L --label i33/4/5-SIGNGATE-a -- helstrom -83293,88442 helstrom.SIGNGATE076TIEA
$L --label i33/4/5-SIGNGATE-a -- helstrom -83257,88092 helstrom.SIGNGATE076TIEB
$L --label i33/4/5-SIGNGATE-a -- helstrom -83399,89003 helstrom.SIGNGATE078BANNER
$L --label i33/4/5-SIGNGATE-a -- helstrom -83608,89090 helstrom.SIGNGATE078ROD
$L --label i33/4/5-SIGNGATE-a -- helstrom -83570,89150 helstrom.SIGNGATE078TIEA
$L --label i33/4/5-SIGNGATE-a -- helstrom -83534,88800 helstrom.SIGNGATE078TIEB
$L --label i33/4/5-SIGNGATE-a -- helstrom -76277,54471 helstrom.SIGNGATE083BANNER
$L --label i33/4/5-SIGNGATE-a -- helstrom -76286,54473 helstrom.SIGNGATE083ROD
$L --label i33/4/5-SIGNGATE-a -- helstrom -76236,54467 helstrom.SIGNGATE083TIEA
$L --label i33/4/5-SIGNGATE-a -- helstrom -76336,54464 helstrom.SIGNGATE083TIEB
$L --label i33/4/5-SIGNGATE-a -- helstrom -75683,54392 helstrom.SIGNGATE085BANNER
$L --label i33/4/5-SIGNGATE-a -- helstrom -75724,54394 helstrom.SIGNGATE085ROD
$L --label i33/4/5-SIGNGATE-a -- helstrom -75641,54388 helstrom.SIGNGATE085TIEA
$L --label i33/4/5-SIGNGATE-a -- helstrom -75741,54385 helstrom.SIGNGATE085TIEB
$L --label i33/4/5-SIGNGATE-a -- helstrom -65461,73631 helstrom.SIGNGATE090BANNER
$L --label i33/4/5-SIGNGATE-a -- helstrom -65620,73796 helstrom.SIGNGATE090ROD
$L --label i33/4/5-SIGNGATE-a -- helstrom -65612,73847 helstrom.SIGNGATE090TIEA
$L --label i33/4/5-SIGNGATE-a -- helstrom -65612,73746 helstrom.SIGNGATE090TIEB
$L --label i33/4/5-SIGNGATE-a -- helstrom -65461,74271 helstrom.SIGNGATE092BANNER
$L --label i33/4/5-SIGNGATE-a -- helstrom -65620,74436 helstrom.SIGNGATE092ROD
$L --label i33/4/5-SIGNGATE-a -- helstrom -65612,74487 helstrom.SIGNGATE092TIEA
$L --label i33/4/5-SIGNGATE-a -- helstrom -65612,74386 helstrom.SIGNGATE092TIEB
$L --label i33/4/5-SIGNHALL-a -- helstrom -70810,53734 helstrom.SIGNHALLLBANNER
$L --label i33/4/5-SIGNHALL-a -- helstrom -70997,53622 helstrom.SIGNHALLLROD
$L --label i33/4/5-SIGNHALL-a -- helstrom -71021,53667 helstrom.SIGNHALLLTIEA
$L --label i33/4/5-SIGNHALL-a -- helstrom -70953,53589 helstrom.SIGNHALLLTIEB
$L --label i33/4/5-SIGNHALL-a -- helstrom -70977,53538 helstrom.SIGNHALLRBANNER
$L --label i33/4/5-SIGNHALL-a -- helstrom -70987,53544 helstrom.SIGNHALLRROD
$L --label i33/4/5-SIGNHALL-a -- helstrom -70969,53561 helstrom.SIGNHALLRTIEA
$L --label i33/4/5-SIGNHALL-a -- helstrom -70992,53521 helstrom.SIGNHALLRTIEB
$L --label i33/4/5-SIGNHALL-a -- helstrom -70892,53340 helstrom.SIGNHALLSPELLS1BANNER
$L --label i33/4/5-SIGNHALL-a -- helstrom -70911,53340 helstrom.SIGNHALLSPELLS1ROD
$L --label i33/4/5-SIGNHALL-a -- helstrom -70904,53373 helstrom.SIGNHALLSPELLS1TIEA
$L --label i33/4/5-SIGNHALL-a -- helstrom -70904,53308 helstrom.SIGNHALLSPELLS1TIEB
$L --label i33/4/5-SIGNHIDE-a -- helstrom -83877,58791 helstrom.SIGNHIDEDISC
$L --label i33/4/5-SIGNLAND-a -- helstrom -62857,47729 helstrom.SIGNLANDING1BANNER
$L --label i33/4/5-SIGNLAND-a -- helstrom -62843,47724 helstrom.SIGNLANDING1ROD
$L --label i33/4/5-SIGNLAND-a -- helstrom -62733,47568 helstrom.SIGNLANDING1TIEA
$L --label i33/4/5-SIGNLAND-a -- helstrom -62841,47757 helstrom.SIGNLANDING1TIEB
$L --label i33/4/5-SIGNLEVY-a -- helstrom -68455,58384 helstrom.SIGNLEVY1BANNER
$L --label i33/4/5-SIGNLEVY-a -- helstrom -68478,58383 helstrom.SIGNLEVY1ROD
$L --label i33/4/5-SIGNLEVY-a -- helstrom -68471,58425 helstrom.SIGNLEVY1TIEA
$L --label i33/4/5-SIGNLEVY-a -- helstrom -68471,58342 helstrom.SIGNLEVY1TIEB
$L --label i33/4/5-SIGNLODG-a -- helstrom -64489,48461 helstrom.SIGNLODGEBEAM
$L --label i33/4/5-SIGNLODG-a -- helstrom -64220,48485 helstrom.SIGNLODGECHIME
$L --label i33/4/5-SIGNLODG-a -- helstrom -64370,48579 helstrom.SIGNLODGEDISCA
$L --label i33/4/5-SIGNLODG-a -- helstrom -64236,48448 helstrom.SIGNLODGEDISCB
$L --label i33/4/5-SIGNLODG-a -- helstrom -64268,48555 helstrom.SIGNLODGETIEA
$L --label i33/4/5-SIGNLODG-a -- helstrom -64421,48354 helstrom.SIGNLODGETIEB
$L --label i33/4/5-SIGNMARK-a -- helstrom -82463,70901 helstrom.SIGNMARKETCAVEBEAM
$L --label i33/4/5-SIGNMARK-a -- helstrom -82532,70938 helstrom.SIGNMARKETCAVECHIME
$L --label i33/4/5-SIGNMARK-a -- helstrom -82621,70939 helstrom.SIGNMARKETCAVEDISCA
$L --label i33/4/5-SIGNMARK-a -- helstrom -82629,70939 helstrom.SIGNMARKETCAVEDISCB
$L --label i33/4/5-SIGNMARK-a -- helstrom -82799,70712 helstrom.SIGNMARKETCAVETIEA
$L --label i33/4/5-SIGNMARK-a -- helstrom -82626,70920 helstrom.SIGNMARKETCAVETIEB
$L --label i33/4/5-SIGNMATK-a -- helstrom -76128,55183 helstrom.SIGNMATKEEPERSBANNER
$L --label i33/4/5-SIGNMATK-a -- helstrom -76220,55458 helstrom.SIGNMATKEEPERSPOLE
$L --label i33/4/5-SIGNMATK-a -- helstrom -76041,55304 helstrom.SIGNMATKEEPERSROD
$L --label i33/4/5-SIGNMATK-a -- helstrom -76040,55312 helstrom.SIGNMATKEEPERSTIEA
# helstrom.SIGNMATKEEPERSTIEB: no stand the studio could find; look by hand
$L --label i33/4/5-SIGNOFFE-a -- helstrom -77148,58352 helstrom.SIGNOFFERINGDISC
$L --label i33/4/5-SIGNPILG-a -- helstrom -77351,56602 helstrom.SIGNPILGRIMSDISC
$L --label i33/4/5-SIGNSAPS-a -- helstrom -83126,76834 helstrom.SIGNSAPSELLERBEAM
$L --label i33/4/5-SIGNSAPS-a -- helstrom -82988,76732 helstrom.SIGNSAPSELLERCHIME
$L --label i33/4/5-SIGNSAPS-a -- helstrom -83134,76822 helstrom.SIGNSAPSELLERDISCA
$L --label i33/4/5-SIGNSAPS-a -- helstrom -83000,76692 helstrom.SIGNSAPSELLERDISCB
$L --label i33/4/5-SIGNSAPS-a -- helstrom -83031,76878 helstrom.SIGNSAPSELLERTIEA
$L --label i33/4/5-SIGNSAPS-a -- helstrom -83206,76502 helstrom.SIGNSAPSELLERTIEB
$L --label i33/4/5-SIGNSMIT-a -- helstrom -65500,57056 helstrom.SIGNSMITHYBEAM
$L --label i33/4/5-SIGNSMIT-a -- helstrom -65527,57054 helstrom.SIGNSMITHYCHIME
$L --label i33/4/5-SIGNSMIT-a -- helstrom -65358,56926 helstrom.SIGNSMITHYDISCA
$L --label i33/4/5-SIGNSMIT-a -- helstrom -65487,57061 helstrom.SIGNSMITHYDISCB
$L --label i33/4/5-SIGNSMIT-a -- helstrom -65622,56978 helstrom.SIGNSMITHYTIEA
$L --label i33/4/5-SIGNSMIT-a -- helstrom -65346,56931 helstrom.SIGNSMITHYTIEB
$L --label i33/4/5-SIGNSMOK-a -- helstrom -86247,60583 helstrom.SIGNSMOKEDISC
$L --label i33/4/5-SIGNSQUA-a -- helstrom -68757,52734 helstrom.SIGNSQUARE1BANNER
$L --label i33/4/5-SIGNSQUA-a -- helstrom -68654,52615 helstrom.SIGNSQUARE1ROD
$L --label i33/4/5-SIGNSQUA-a -- helstrom -68768,52613 helstrom.SIGNSQUARE1TIEA
$L --label i33/4/5-SIGNSQUA-a -- helstrom -68667,52608 helstrom.SIGNSQUARE1TIEB
$L --label i33/4/5-SIGNSQUA-a -- helstrom -68120,52844 helstrom.SIGNSQUARE2BANNER
$L --label i33/4/5-SIGNSQUA-a -- helstrom -68017,52725 helstrom.SIGNSQUARE2ROD
$L --label i33/4/5-SIGNSQUA-a -- helstrom -68386,52723 helstrom.SIGNSQUARE2TIEA
$L --label i33/4/5-SIGNSQUA-a -- helstrom -68030,52718 helstrom.SIGNSQUARE2TIEB
$L --label i33/4/5-SIGNSTEW-a -- helstrom -82218,68060 helstrom.SIGNSTEWPOTINN
$L --label i33/4/5-SIGNTRAP-a -- helstrom -74673,74853 helstrom.SIGNTRAPPERSDISC
# helstrom.SIGNWARDENS1BANNER: no stand the studio could find; look by hand
$L --label i33/4/5-SIGNWARD-a -- helstrom -65242,54449 helstrom.SIGNWARDENS1ROD
$L --label i33/4/5-SIGNWARD-a -- helstrom -65244,54442 helstrom.SIGNWARDENS1TIEA
$L --label i33/4/5-SIGNWARD-a -- helstrom -65490,54408 helstrom.SIGNWARDENS1TIEB
$L --label i33/4/5-SIGNWATC-a -- helstrom -66319,73892 helstrom.SIGNWATCHBANNER
$L --label i33/4/5-SIGNWATC-a -- helstrom -66480,73948 helstrom.SIGNWATCHPOLE
$L --label i33/4/5-SIGNWATC-a -- helstrom -66644,73809 helstrom.SIGNWATCHROD
$L --label i33/4/5-SIGNWATC-a -- helstrom -66462,74000 helstrom.SIGNWATCHTIEA
# helstrom.SIGNWATCHTIEB: no stand the studio could find; look by hand
$L --label i33/4/5-SIGNWEAV-a -- helstrom -90066,74955 helstrom.SIGNWEAVERSDISC
$L --label i33/4/5-SIGNXANM-a -- helstrom -87518,89886 helstrom.SIGNXANMEER1BANNER
$L --label i33/4/5-SIGNXANM-a -- helstrom -87490,89856 helstrom.SIGNXANMEER1ROD
$L --label i33/4/5-SIGNXANM-a -- helstrom -87544,89930 helstrom.SIGNXANMEER1TIEA
$L --label i33/4/5-SIGNXANM-a -- helstrom -87603,89592 helstrom.SIGNXANMEER1TIEB
$L --label i33/4/5-SIGNXANM-a -- helstrom -87865,89329 helstrom.SIGNXANMEER2BANNER
$L --label i33/4/5-SIGNXANM-a -- helstrom -87880,89323 helstrom.SIGNXANMEER2ROD
$L --label i33/4/5-SIGNXANM-a -- helstrom -87934,89397 helstrom.SIGNXANMEER2TIEA
$L --label i33/4/5-SIGNXANM-a -- helstrom -87993,89060 helstrom.SIGNXANMEER2TIEB
$L --label i33/4/5-WAYMARKB-a -- helstrom -82661,51598 helstrom.WAYMARKBANNER
$L --label i33/4/5-WAYMARKB-a -- helstrom -82480,51524 helstrom.WAYMARKBRAZIER
$L --label i33/4/5-WAYMARKP-a -- helstrom -82799,51745 helstrom.WAYMARKPOLE
$L --label i33/4/5-WAYMARKR-a -- helstrom -82670,51599 helstrom.WAYMARKROD
$L --label i33/4/5-WAYMARKT-a -- helstrom -82747,51721 helstrom.WAYMARKTIEA
$L --label i33/4/5-WAYMARKT-a -- helstrom -82848,51718 helstrom.WAYMARKTIEB
$L --label i33/4/5-XANMEERG-a -- helstrom -83360,88745 helstrom.XANMEERGATEBRAZIERN
$L --label i33/4/5-XANMEERG-a -- helstrom -83150,88222 helstrom.XANMEERGATEBRAZIERS
$L --label i33/4/5-XANWAYFO-a -- helstrom -76821,57912 helstrom.XANWAYFORKBANNER
$L --label i33/4/5-XANWAYFO-a -- helstrom -76692,57739 helstrom.XANWAYFORKPOLE
$L --label i33/4/5-XANWAYFO-a -- helstrom -76629,57773 helstrom.XANWAYFORKROD
$L --label i33/4/5-XANWAYFO-a -- helstrom -76743,57772 helstrom.XANWAYFORKTIEA
$L --label i33/4/5-XANWAYFO-a -- helstrom -76642,57767 helstrom.XANWAYFORKTIEB

# item 39: the great serpent skull: textured, no water spray, seated
$L --label i39-SKULLSWA-a -- helstrom -71848,68576 helstrom.SKULLSWAP
$L --label i39-SKULLSWA-b -- helstrom -73364,69768 helstrom.SKULLSWAP
$L --label i39-SKULLSWA-c -- helstrom -73638,67859 helstrom.SKULLSWAP

# item 41: the smith's yard, the council house, the Xanmeer: built mud, no stone but the Xanmeer
$L --label i41-TKWH3EDT-a -- helstrom -64214,56614 helstrom.TKWH3EDTCQS7B8HSWB1PX2PF7Z
$L --label i41-TKWH3EDT-b -- helstrom -64214,56124 helstrom.TKWH3EDTCQS7B8HSWB1PX2PF7Z
$L --label i41-COUNCILH-a -- helstrom -64905,52461 helstrom.COUNCILHOUSE
$L --label i41-COUNCILH-b -- helstrom -64368,55956 helstrom.COUNCILHOUSE
$L --label i41-5DVRC31E-a -- helstrom -89957,93173 helstrom.5DVRC31ENVHAKAGY6PHXWYD2ZM
$L --label i41-5DVRC31E-b -- helstrom -89393,89254 helstrom.5DVRC31ENVHAKAGY6PHXWYD2ZM

# item 42: the landing, its pier and boats; the boats drawn up in town
$L --label i42-LOOK002P-a -- helstrom -62949,48160 helstrom.LOOK002PLACE
$L --label i42-LOOK002P-b -- helstrom -61365,46914 helstrom.LOOK002PLACE
$L --label i42-LOOK003P-a -- helstrom -62482,46509 helstrom.LOOK003PLACE
$L --label i42-LOOK003P-b -- helstrom -64197,47858 helstrom.LOOK003PLACE
$L --label i42-3XJKCGK4-a -- helstrom -60166,45442 helstrom.3XJKCGK4SXX2H7N6GHQ3C7PMMM
$L --label i42-3XJKCGK4-b -- helstrom -63718,47273 helstrom.3XJKCGK4SXX2H7N6GHQ3C7PMMM
$L --label i42-LOOK134P-a -- helstrom -77813,73576 helstrom.LOOK134PLACE
$L --label i42-LOOK134P-b -- helstrom -79671,73030 helstrom.LOOK134PLACE
$L --label i42-LOOK717P-a -- helstrom -64946,74235 helstrom.LOOK717PLACE
$L --label i42-LOOK717P-b -- helstrom -65022,72646 helstrom.LOOK717PLACE
$L --label i42-LOOK776P-a -- helstrom -76004,54710 helstrom.LOOK776PLACE
$L --label i42-LOOK776P-b -- helstrom -74861,55800 helstrom.LOOK776PLACE
$L --label i42-LOOK804P-a -- helstrom -84430,78858 helstrom.LOOK804PLACE
$L --label i42-LOOK804P-b -- helstrom -82708,77970 helstrom.LOOK804PLACE
$L --label i42-LOOK706P-a -- helstrom -67186,73871 helstrom.LOOK706PLACE
$L --label i42-LOOK706P-b -- helstrom -68570,75190 helstrom.LOOK706PLACE

# item 43: the bend stall and its banner, the trade things at the trades' doors
$L --label i43-LOOK222S-a -- helstrom -76535,56205 helstrom.LOOK222SWAP
$L --label i43-LOOK222S-b -- helstrom -77238,57192 helstrom.LOOK222SWAP
$L --label i43-LOOK8120-a -- helstrom -76470,57088 helstrom.LOOK8120000
$L --label i43-LOOK8120-b -- helstrom -76342,56960 helstrom.LOOK8120000
$L --label i43-LOOK129P-a -- helstrom -83538,58390 helstrom.LOOK129PLACE
$L --label i43-LOOK129P-b -- helstrom -83948,58342 helstrom.LOOK129PLACE
$L --label i43-LOOK130P-a -- helstrom -74809,75316 helstrom.LOOK130PLACE
$L --label i43-LOOK130P-b -- helstrom -75085,74903 helstrom.LOOK130PLACE
$L --label i43-LOOK131P-a -- helstrom -82718,62813 helstrom.LOOK131PLACE
$L --label i43-LOOK131P-b -- helstrom -83710,63451 helstrom.LOOK131PLACE
$L --label i43-LOOK135P-a -- helstrom -71513,68473 helstrom.LOOK135PLACE
$L --label i43-LOOK135P-b -- helstrom -71867,68378 helstrom.LOOK135PLACE
$L --label i43-LOOK138P-a -- helstrom -81719,62616 helstrom.LOOK138PLACE
$L --label i43-LOOK138P-b -- helstrom -81625,62266 helstrom.LOOK138PLACE
$L --label i43-LOOK143P-a -- helstrom -75784,76814 helstrom.LOOK143PLACE
$L --label i43-LOOK143P-b -- helstrom -75784,76558 helstrom.LOOK143PLACE
$L --label i43-LOOK148P-a -- helstrom -85066,63860 helstrom.LOOK148PLACE
$L --label i43-LOOK148P-b -- helstrom -85388,64000 helstrom.LOOK148PLACE

# item F006: the Causeway Watch's lookout
$L --label iF006-LOOK150P-a -- helstrom -65990,74001 helstrom.LOOK150PLACE
$L --label iF006-LOOK150P-b -- helstrom -66056,72604 helstrom.LOOK150PLACE

# item 36: building size against the player: third person at the biggest doors
$L --third --label i36-RPOUTSTE -- helstrom stand helstrom.RPOUTSTEWPOT
$L --third --label i36-RPOUTCAU -- helstrom stand helstrom.RPOUTCAUSEWAYWATCH
$L --third --label i36-ZT4SFG9C -- helstrom stand helstrom.ZT4SFG9CY8Z8RHT7Q5WHN4VTXM
$L --third --label i36-9TYZ8CS8 -- helstrom stand helstrom.9TYZ8CS88C0JHGPEF4SJDRJJCS

# item 15: routines out of step: the Hist Square at dawn and at bedtime
$L --hour 6 --label i15-dawn -- helstrom -69400,52200 helstrom.LOOK001PLACE
$L --hour 21 --label i15-bed -- helstrom -69400,52200 helstrom.LOOK001PLACE

# item 8: wildlife at the arrival and in the country
python3 -m tools.ingame.wildlife helstrom
python3 -m tools.ingame.wildlife helstrom --spot country

# items 31/35/37/38: every load door used as a player uses it (five stills each: door and prompt, inside,
# turned round, the room's door back out, outside again); F039's prompt is read on each
tools/ingame/hand.sh door helstrom helstrom.1TS7A5V3QWCH5CNQ90WDJE5874
tools/ingame/hand.sh door helstrom helstrom.1Z5V73MWGV0Y3KDG5R2WM6QV5S
tools/ingame/hand.sh door helstrom helstrom.2KSGTS01ARA3FSRPQ9GASVGDVE
tools/ingame/hand.sh door helstrom helstrom.2SF3W82D9VQGKQN0WTNN1F1EQK
tools/ingame/hand.sh door helstrom helstrom.3XV2F6MD1B7PKBSFVGK00RNE9Y
tools/ingame/hand.sh door helstrom helstrom.58A9FSWFKT7PG833QGNKH9A6AF
tools/ingame/hand.sh door helstrom helstrom.5JTQ5FPWGNNAYJ2TJ5XZNT5H26
tools/ingame/hand.sh door helstrom helstrom.72YEQTBMVHZ08SMRWYTEEE6VWW
tools/ingame/hand.sh door helstrom helstrom.7GVCZB56TBJC683HT92Z03T7RT
tools/ingame/hand.sh door helstrom helstrom.82D8KB7P3HT6XHBGSQN3CC1HGK
tools/ingame/hand.sh door helstrom helstrom.8EZ5SNQWGX7N0ECPQB2ED2H9G6
tools/ingame/hand.sh door helstrom helstrom.99QZN4EEVST75HMD6JRZ3X8B4T
tools/ingame/hand.sh door helstrom helstrom.9BXBRRTP76A38FDH8AMHE5MJC2
tools/ingame/hand.sh door helstrom helstrom.9G97K75RF0DTW6V4C2Q3V4826H
tools/ingame/hand.sh door helstrom helstrom.9TYZ8CS88C0JHGPEF4SJDRJJCS
tools/ingame/hand.sh door helstrom helstrom.BEYD4B38BPBT4FQSB7KS4W1SW4
tools/ingame/hand.sh door helstrom helstrom.BV38VWG4CT14SYRVG42CHRYFP2
tools/ingame/hand.sh door helstrom helstrom.C5ERQGNG5JT9XZYQATVVRZ2QEY
tools/ingame/hand.sh door helstrom helstrom.C9KJC9MNXATB4EYGRRW711GR3E
tools/ingame/hand.sh door helstrom helstrom.CSQRG2ANC6DDW2S7SPG3EKJ4ZN
tools/ingame/hand.sh door helstrom helstrom.CXXX1XT5NDP6E76T932ZDN93N1
tools/ingame/hand.sh door helstrom helstrom.HQZ4KBZM0F9QCV0GW8Q4PKS7PW
tools/ingame/hand.sh door helstrom helstrom.JMJN4SBHFB65J8HBCVPK9P5PC2
tools/ingame/hand.sh door helstrom helstrom.JNQXAEFXMG6MGDTVYRGSH3JPJ3
tools/ingame/hand.sh door helstrom helstrom.JWD2FXF2XBHP13DNV5D2CT1DE1
tools/ingame/hand.sh door helstrom helstrom.KFCV3N0M262X54MC8ATTT3QNTJ
tools/ingame/hand.sh door helstrom helstrom.KRFMGHRBE44WZEW2AACHM18WXD
tools/ingame/hand.sh door helstrom helstrom.M5Z4A01FB2NX358B14XAJR4ZEB
tools/ingame/hand.sh door helstrom helstrom.MVK3WWE2X046Y8B82GA7986EWG
tools/ingame/hand.sh door helstrom helstrom.N1X3QZGZD9FMG8TAPZXVBBEKDZ
tools/ingame/hand.sh door helstrom helstrom.PGD7Z5K8MH88AG3F491RZW76WX
tools/ingame/hand.sh door helstrom helstrom.PHTF1EGF6EXCCZBWPS706G3HR4
tools/ingame/hand.sh door helstrom helstrom.PJAB81V6GANARBBQNZ6H23Y39G
tools/ingame/hand.sh door helstrom helstrom.PQWZQVN6QW2ZV1GSDP19XSGMEE
tools/ingame/hand.sh door helstrom helstrom.R1AVNGCFCTCG3J1BQ8SKK6715S
tools/ingame/hand.sh door helstrom helstrom.RPOUTBALMHOUSE
tools/ingame/hand.sh door helstrom helstrom.RPOUTCARVERSHALL
tools/ingame/hand.sh door helstrom helstrom.RPOUTCAUSEWAYWATCH
tools/ingame/hand.sh door helstrom helstrom.RPOUTSITHISHUT
tools/ingame/hand.sh door helstrom helstrom.RPOUTSTEWPOT
tools/ingame/hand.sh door helstrom helstrom.SPXR35NGE7XF7BGVQ6BPPM306H
tools/ingame/hand.sh door helstrom helstrom.TCX0KT533TTYPRVFM7WA3QN5CB
tools/ingame/hand.sh door helstrom helstrom.TJD70AZ04VHV29TM3BQ4MV1QST
tools/ingame/hand.sh door helstrom helstrom.TP78Z1NVDQ8JRJP893FR8G52S8
tools/ingame/hand.sh door helstrom helstrom.V5KWV2X7EAXHGH9ETVJ9HT6TY3
tools/ingame/hand.sh door helstrom helstrom.VE03RAVKW4J54PQPFH4YHB5KVW
tools/ingame/hand.sh door helstrom helstrom.WAEXC2DP3KNA8GWK9GFVDBGD07
tools/ingame/hand.sh door helstrom helstrom.WE70CCQDKMX08WGEB3VTV01566
tools/ingame/hand.sh door helstrom helstrom.WWK4GDJY7NYS7DR716CP2GD2S4
tools/ingame/hand.sh door helstrom helstrom.XKHJ93YW8ZB365DSNR4X49RCY5
tools/ingame/hand.sh door helstrom helstrom.Y9TQ5C9ZZBRRM3HH0Z1PQ2A36D
tools/ingame/hand.sh door helstrom helstrom.ZQSM5RAZ89BNVPM4V8W447AY13
tools/ingame/hand.sh door helstrom helstrom.ZT4SFG9CY8Z8RHT7Q5WHN4VTXM

# open walk rows: a still from each stand they were judged from
python3 -m tools.ingame.faults retakes helstrom

