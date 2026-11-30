"""Find a noun with a second noun butting against it and the joining word left out (ban B25).

"the cow buffalo avoid", "the tree cats climb", "the temple people pray at", "a Hist its people say is asleep",
"the river he escaped through". A noun phrase (determiner, up to three modifiers, a noun) is followed straight away
by a second subject (a determiner or possessive phrase, a name, a pronoun, or a bare plural) and a finite verb, with
no that, which, who, whom or where between: the clause has a gap where the first noun belongs.

`find(text)` returns the hits as (start, end, matched text, tier). Tier "hard" is the shape that is a true hit nearly
every time (a determiner phrase or a pronoun as the second subject, then a finite verb that leaves its object or its
complement out). Tier "soft" is the shape a reader must judge (a name or a bare plural as the second subject).
The guards for the common false hits are listed beside the sets they use.
"""
import re

TOKEN = re.compile(r"[A-Za-z][A-Za-z'’-]*|\d+|[^\sA-Za-z\d]")

DET1 = {"the", "a", "an", "this", "these", "those", "its", "their", "his", "her", "our", "my", "your", "every",
        "each", "no", "another", "some", "any", "one"}
DET2 = {"the", "a", "an", "its", "their", "his", "her", "our", "my", "your", "no", "every", "each", "this", "these",
        "those", "some", "any", "one", "another"}
PRON = {"he", "she", "they", "we", "i", "you", "it"}
OBJ_PRON = {"him", "her", "them", "it", "me", "us", "you"}
PREP = {"in", "on", "at", "by", "for", "with", "from", "of", "to", "into", "onto", "over", "under", "about", "after",
        "before", "between", "through", "toward", "towards", "up", "down", "out", "off", "beyond", "behind", "beside",
        "near", "across", "along", "around", "against", "among", "within", "without", "upon", "above", "below", "past",
        "inside", "outside", "during", "until", "since", "than", "like", "as"}
CONJ = {"and", "or", "but", "so", "nor", "yet", "because", "while", "when", "where", "if", "unless", "whether",
        "although", "though", "once", "whenever", "wherever"}
RELATIVE = {"whoever", "whomever", "whatever", "whichever", "wherever", "whenever", "that", "which", "who", "whom", "whose", "what", "how", "why", "there", "here", "then", "not"}
AUX = {"is", "are", "was", "were", "am", "be", "been", "being", "will", "would", "can", "could", "must", "may",
       "might", "shall", "should", "do", "does", "did", "has", "have", "had", "cannot"}
ADV = {"never", "always", "often", "still", "also", "just", "only", "even", "most", "least", "well", "rarely",
       "seldom", "once", "twice", "again", "now", "later", "soon", "ever", "yet", "already", "too", "all", "both",
       "together", "apart", "away", "back", "home", "alone", "here", "there", "elsewhere", "sometimes", "mostly"}
FUNCTION = (PREP | CONJ | RELATIVE | AUX | PRON | OBJ_PRON | DET1 | DET2 | ADV
            | {"i", "me", "us", "them", "him", "all", "both", "many", "much", "more", "other", "own", "same", "such", "few", "several", "dozen", "half", "couple", "lot", "score",
               "of", "nothing", "nobody", "everyone", "everybody", "anyone", "someone", "something", "everything",
               "anything", "one", "ones", "yes", "no", "not", "if", "than", "very", "so", "too"})
# the noun is a time, manner or reason: "the day he left", "the way she walks", "the reason they came"
TIME_NOUNS = {"day", "days", "time", "times", "moment", "moments", "year", "years", "night", "nights", "morning",
              "mornings", "evening", "week", "weeks", "month", "months", "season", "seasons", "hour", "hours",
              "minute", "minutes", "instant", "while", "way", "ways", "reason", "reasons", "first", "last", "next",
              "second", "century", "decade", "age", "dawn", "dusk", "winter", "summer", "autumn", "spring",
              "extent", "point", "fact", "chance", "idea", "hope", "belief", "notion", "rumour", "rumor", "news",
              "kind", "sort", "matter",
              "rest", "case", "stage", "state", "level", "number", "amount", "size", "sense", "feeling", "trouble",
              "difference", "least", "most", "best", "worst", "same", "one", "ones", "others"}
# a verb before the noun phrase that takes a clause or two objects: "told the elder the guards say"
DITRANS = {"tell", "tells", "told", "telling", "give", "gives", "gave", "show", "shows", "showed", "ask", "asks",
           "asked", "teach", "teaches", "taught", "promise", "promises", "promised", "owe", "owes", "owed", "pay",
           "pays", "paid", "lend", "lends", "lent", "grant", "grants", "granted", "warn", "warns", "warned"}
CLAUSE_VERBS = {"say", "says", "said", "think", "thinks", "thought", "hope", "hopes", "hoped", "believe", "believes",
                "believed", "swear", "swears", "swore", "suppose", "supposes", "reckon", "reckons", "claim", "claims",
                "claimed", "guess", "guessed", "wonder", "wonders", "wondered", "doubt", "doubts", "doubted",
                "prove", "proves", "proved", "admit", "admits", "admitted", "agree", "agrees", "agreed", "report",
                "reports", "reported", "pretend", "pretends", "pretended", "decide", "decides", "decided", "if",
                "that", "whether", "so", "because", "though", "although", "while", "until", "unless", "when", "once"}
# titles and kinds of person that stand before a name: "the merchant Teegya said", "the captain Orsa says"
TITLES = {"merchant", "captain", "elder", "chief", "lord", "lady", "king", "queen", "warden", "thane", "jarl",
          "priest", "priestess", "sister", "brother", "father", "mother", "master", "magister", "trader", "guard",
          "hunter", "fisher", "healer", "shaman", "scout", "ranger", "keeper", "teacher", "clerk", "scribe",
          "boatman", "boatwoman", "ferryman", "smith", "cook", "innkeeper", "steward", "bailiff", "sergeant",
          "commander", "general", "governor", "mayor", "doctor", "judge", "agent", "spy", "thief", "pilot",
          "hist", "tribe", "clan", "house", "company", "lodge", "order", "guild", "fort", "town", "city",
          "village", "camp", "river", "island", "isle", "lake", "mount", "mountain", "hill", "cape", "bay", "port",
          "ship", "boat", "cult", "faction", "branch", "kitchen", "ghost", "spirit", "god", "goddess", "daedra",
          "prince", "emperor", "empress", "count", "countess", "duke", "baron", "baroness", "sir", "dame",
          "young", "old", "senior", "junior", "chieftain", "headman", "headwoman", "witch", "mage", "wizard",
          "orc", "nord", "dunmer", "argonian", "khajiit", "imperial", "breton", "redguard", "altmer", "bosmer",
          "man", "woman", "boy", "girl", "child", "person", "people", "folk", "name", "word", "poet", "singer"}

# a finite verb in any of its forms; the stems are listed and the forms made (irregular forms listed in IRREGULAR)
STEMS = """
seal invent value cost crave desire possess inherit abandon desert occupy control seize capture conquer establish obey assign appoint employ pass show imply charge bear need come go imply suggest mark post require avoid climb fear worship hunt cross use eat seek want build trade keep leave bring wear carry call name know
say tell think believe remember swear claim whisper reckon insist find hold take make give pay pray live work
fish farm tend guard watch visit follow serve trust dread shun revere honour honor respect sell buy own rule
lead run stand sit sleep walk travel sail pole row cut dig burn light draw carve weave brew boil cook drink
drain raise grow plant gather harvest trap net catch kill fight raid rob steal hide bury store tie bind
hang lift pull push strike break open close lock seal mark read write sing speak talk ask answer greet meet
join leave enter reach pass approach return flee escape fall die rest stay wait camp lodge settle move
turn cast shoot throw send help teach learn train hire send follow bless curse cleanse mend heal cure
love hate like need lack lose win share spend count weigh measure pick strip skin tan dry smoke salt
patrol defend attack hold claim demand refuse accept allow forbid ban visit haunt roam wander graze
drink bathe dive swim wade drown hatch nest roost breed feed fill empty ship haul load unload land beach
moor anchor drift float sink wreck chart map name rename drain ford bridge guide pilot steer lodge house
board call sleep dream see hear feel smell taste touch meet greet mean matter belong appear seem become
lie lay set put let stake pledge vow owe lend borrow ransom smuggle tax toll levy fine judge sentence
chain cage keep tame ride harness
""".split()
IRREGULAR = {
    "know": "knew known", "say": "said", "tell": "told", "think": "thought", "bring": "brought", "find": "found",
    "hold": "held", "take": "took taken", "make": "made", "give": "gave given", "pay": "paid", "sell": "sold",
    "buy": "bought", "leave": "left", "keep": "kept", "wear": "wore worn", "swear": "swore sworn",
    "stand": "stood", "sit": "sat", "sleep": "slept", "run": "ran", "lead": "led", "build": "built",
    "burn": "burnt", "draw": "drew drawn", "weave": "wove woven", "drink": "drank drunk", "grow": "grew grown",
    "catch": "caught", "fight": "fought", "steal": "stole stolen", "hide": "hid hidden", "bind": "bound",
    "hang": "hung", "strike": "struck", "break": "broke broken", "write": "wrote written", "sing": "sang sung",
    "speak": "spoke spoken", "meet": "met", "fall": "fell fallen", "die": "died", "cast": "cast", "shoot": "shot",
    "throw": "threw thrown", "teach": "taught", "lose": "lost", "win": "won", "spend": "spent", "dig": "dug",
    "see": "saw seen", "hear": "heard", "feel": "felt", "lie": "lay lain", "lay": "laid", "set": "set",
    "put": "put", "let": "let", "ride": "rode ridden", "sink": "sank sunk", "swim": "swam swum", "go": "went gone",
    "come": "came", "get": "got", "do": "did done", "eat": "ate eaten", "forbid": "forbade", "become": "became",
    "seek": "sought", "rise": "rose risen", "drive": "drove driven", "choose": "chose chosen", "feed": "fed",
    "send": "sent", "lend": "lent", "mean": "meant", "learn": "learnt", "flee": "fled", "bear": "bore born",
    "begin": "began begun", "withdraw": "withdrew", "forget": "forgot forgotten", "bury": "buried",
}
EXTRA = "go come get do has have am is are was were be been shall will would can could may might must should".split()


def _forms(stem: str) -> set[str]:
    out = {stem, stem + "s", stem + "ed"}
    if stem.endswith("e"):
        out |= {stem + "d", stem[:-1] + "ing"}
    if stem.endswith("y") and stem[-2] not in "aeiou":
        out |= {stem[:-1] + "ies", stem[:-1] + "ied"}
    if re.search(r"(s|sh|ch|x|z|o)$", stem):
        out.add(stem + "es")
    out.add(stem + "ing")
    out.update(IRREGULAR.get(stem, "").split())
    return out


VERBS = set(EXTRA)
for _s in STEMS:
    VERBS |= _forms(_s)
VERBS |= {"goes", "comes", "gets", "does", "went", "gone", "came", "did", "done", "got", "gotten"}
VERBS -= {"a", "an", "i"}
FINITE = {v for v in VERBS if not v.endswith("ing") or v == "being"}


def is_finite(w: str) -> bool:
    return w in FINITE or bool(PAST_RX.match(w) and w not in FUNCTION)

# a verb that the second subject leaves its object out of, read as a gap: followed by one of these it is a hit
GAP_ADJ = {"open", "cursed", "sacred", "holy", "empty", "dead", "alone", "untouched", "asleep", "safe", "closed",
           "locked", "lost", "haunted", "dying", "poisoned", "unclean", "taboo", "forbidden", "ruined", "sunk",
           "drowned", "burned", "burnt", "wild", "free", "closed", "unguarded", "guarded", "home", "mad", "sick",
           "false", "true", "old", "new", "bad", "good", "wrong", "right", "dangerous", "holy", "evil", "wise",
           "worthless", "worth", "unlucky", "lucky", "cold", "hot", "bare", "idle", "quiet", "silent"}
OBJECT_STARTERS = DET1 | DET2 | {"to", "that", "which", "who", "whom", "what"}
# a verb that gets a gapped object and a pronoun beside it: "a name the Dunmer gave it"
DITRANS_VERBS = {"gave", "give", "gives", "sold", "sell", "sells", "paid", "pay", "pays", "left", "leave", "leaves",
                 "brought", "bring", "brings", "showed", "show", "shows", "told", "tell", "tells", "owed", "owe",
                 "owes", "sent", "send", "sends", "taught", "teach", "teaches", "called", "call", "calls", "named",
                 "name", "names", "offered", "offer", "offers", "handed", "hand", "hands"}
# verbs that need an object and are often left at the end of a gap clause beside a bare plural: "the tree cats climb"
GAP_VERBS = {"avoid", "avoids", "climb", "climbs", "fear", "fears", "worship", "worships", "revere", "reveres",
             "cross", "crosses", "shun", "shuns", "dread", "dreads", "haunt", "haunts", "seek", "seeks", "honour",
             "honours", "honor", "honors", "pray", "prays", "gather", "gathers", "hunt", "hunts", "trade", "trades",
             "build", "builds", "carry", "carries", "wear", "wears", "use", "uses", "keep", "keeps", "burn", "burns",
             "visit", "visits", "defend", "defends", "guard", "guards", "tend", "tends"}
PREP_GAP = {"at", "in", "on", "to", "from", "for", "with", "by", "through", "into", "about", "over", "under", "of",
            "near", "toward", "towards", "across", "along", "around", "beside", "behind", "against", "among",
            "within", "without", "upon", "past", "up", "off", "out", "down", "after", "before", "between", "beyond"}
SAYING = {"say", "says", "said", "think", "thinks", "thought", "believe", "believes", "believed", "reckon", "reckons",
          "swear", "swears", "swore", "claim", "claims", "claimed", "insist", "insists", "insisted", "whisper", "whispers",
          "know", "knows", "knew", "fear", "fears", "feared", "hope", "hopes", "hoped", "hold", "holds", "held"}
PAST_FORMS = {f for v in IRREGULAR.values() for f in v.split() if f not in {"set", "put", "cast", "let", "hung", "bound", "born"}}
PAST_FORMS |= {"was", "were", "been", "had", "did", "went", "came", "got"}
NOT_PAST = {"red", "bed", "need", "reed", "seed", "weed", "speed", "creed", "hundred", "sacred", "naked", "wicked",
            "ragged", "rugged", "crooked", "beloved", "kindred", "shed", "bread", "thread", "head", "dead", "lead"}


class _PastRx:
    @staticmethod
    def match(w):
        return w.endswith("ed") and len(w) > 4 and w not in NOT_PAST


PAST_RX = _PastRx()
STRANDED = {"at", "in", "on", "to", "from", "for", "with", "by", "through", "about", "of", "under", "over"}
CAP_ADJ = {"Imperial", "Argonian", "Argonians", "Nord", "Dunmer", "Khajiit", "Orc", "Breton", "Redguard", "Altmer", "Bosmer", "Novice", "Apprentice", "Adept", "Expert", "Master", "Hist", "Legion", "Company", "Third", "Second", "First", "Fourth", "Era", "Tamrielic", "Black", "Marsh", "Skyrim", "Morrowind", "Cyrodiil", "Elder", "Old", "Great", "Lower", "Upper", "North", "South", "East", "West"}

PLURALS = {"people", "folk", "buffalo", "cattle", "sheep", "deer", "fish", "men", "women", "children", "geese", "mice"}
# stems that are also common nouns: their plain and -s forms may be the noun of a phrase ("the guards", "a camp")
STRONG_NOUNS = set("""guard camp pool house land pole ship store post hand board bridge tax toll level feast stake
cage chain judge wreck anchor nest raid trap pilot lodge farm wave net ford map chart skin dream""".split())
NOUNISH = set(STRONG_NOUNS) | set("""guide patrol attack demand ban share train curse talk return drain pick tan burn
sail fight drink ride dive cross turn cast plant harvest set need hide work hold fish light name rest watch mark fear love count cut answer visit rule claim load charge hunt trade salt smoke""".split()) - {"need"}
NOUN_FORMS = set()
for _st in NOUNISH:
    NOUN_FORMS |= {_st, _st + "s", _st + "es", _st + "ing", _st + "ings"}
VERB_ONLY = VERBS - NOUN_FORMS


def _tokens(text: str):
    return [(m.start(), m.end(), m.group(0)) for m in TOKEN.finditer(text)]


def _is_word(t: str) -> bool:
    return t[0].isalpha()


def _gap_after(toks, i) -> bool:
    """True when the verb at toks[i] leaves its object or complement out, so the clause has a gap."""
    if i + 1 >= len(toks):
        return True
    low = toks[i + 1][2].lower()
    if not _is_word(toks[i + 1][2]):
        return True
    verb = toks[i][2].lower()
    if low in PREP_GAP or low in AUX or low in CONJ or low in ADV or low in {"to", "that", "as", "which", "who"}:
        return low not in {"to", "that"} or low == "to"
    if low in OBJ_PRON and verb in DITRANS_VERBS:
        return True
    if verb in AUX and (low in FINITE or low in VERBS):
        return True
    if verb in SAYING and low not in OBJECT_STARTERS and low not in OBJ_PRON:
        return True
    if low in GAP_ADJ or low.endswith("ing") or low.endswith("ly") or low in VERBS - OBJECT_STARTERS - OBJ_PRON and low not in GAP_VERBS | {"guard", "guards", "hold", "camp", "work", "works", "fish", "pool", "house", "land", "light", "pole", "name", "names"}:
        return True
    return False


def find(text: str):
    """The hits of text as (start, end, matched text, tier)."""
    toks = _tokens(text)
    hits = []
    n = len(toks)
    # a run is a stretch of words with no punctuation between; a clause boundary is any punctuation token
    run_start = 0
    run_starts = []
    for k, (_, _, t) in enumerate(toks):
        if not _is_word(t):
            run_start = k + 1
        run_starts.append(run_start)
    for i, (s0, e0, t0) in enumerate(toks):
        if not _is_word(t0) or t0.lower() not in DET1:
            continue
        if t0.lower() == "one" and i + 1 < n and toks[i + 1][2].lower() in {"of", "who", "that"}:
            continue
        rs = run_starts[i]
        # the noun phrase: up to three modifiers then the noun, none of them a function word or a past form
        j = i + 1
        mods = 0
        while j < n and _is_word(toks[j][2]) and mods <= 3:
            w = toks[j][2]
            wl = w.lower()
            if wl in FUNCTION or wl in PAST_FORMS or PAST_RX.match(wl) or wl in VERB_ONLY:
                break
            mods += 1
            j += 1
        # j is now one past the last word that may be the noun; try each prefix as the noun (longest last)
        cands = list(range(i + 1, j))
        if not cands:
            continue
        for nj in reversed(cands):
            n1 = toks[nj][2]
            n1l = n1.lower()
            if n1l in TIME_NOUNS or n1l in VERB_ONLY:
                continue
            if nj > i + 1 and n1l.endswith("s") and not n1l.endswith("ss") and i == rs:
                continue
            if nj > i + 1 and n1l.endswith("s") and n1l in NOUN_FORMS and n1l[:-1] not in STRONG_NOUNS and n1l[:-2] not in STRONG_NOUNS:
                continue
            hit = _second_subject(toks, nj, i, rs, n1)
            if hit:
                end_idx, tier = hit
                hits.append((s0, toks[end_idx][1], text[s0:toks[end_idx][1]], tier))
                break
    # keep the first hit of overlapping ones
    out = []
    for h in hits:
        if out and h[0] < out[-1][1]:
            continue
        out.append(h)
    return out


def _second_subject(toks, nj, i, rs, n1):
    n = len(toks)
    k = nj + 1
    if k >= n or not _is_word(toks[k][2]):
        return None
    # the guards: a fronted adverbial opens the clause ("In the morning the guards left")
    first = toks[rs][2].lower()
    j0 = rs
    while j0 < i and toks[j0][2].lower() in CONJ:
        j0 += 1
    if j0 < i and toks[j0][2].lower() in PREP | {"then", "now", "later", "soon", "once", "when", "while", "if",
                                                  "after", "before", "until", "since"}:
        if not any(toks[m][2].lower() in VERBS and toks[m][2].lower() not in DET1 | FUNCTION for m in range(j0, i)):
            return None
    # a verb before the phrase that takes a clause or two objects
    if i > rs:
        prev = toks[i - 1][2].lower()
        w_ = toks[k][2]
        namelike = w_[0].isupper() and w_.lower() not in PRON
        if prev in DITRANS or (prev in CLAUSE_VERBS and not namelike):
            return None
        if i - 2 >= rs and toks[i - 2][2].lower() in DITRANS | CLAUSE_VERBS and prev in {"me", "you", "him", "her", "us", "them"}:
            return None
    w = toks[k][2]
    wl = w.lower()
    # a pronoun or a determiner phrase as the second subject, then a finite verb
    if wl == "no" and k + 1 < n and toks[k + 1][2].lower() == "one":
        k += 1
        wl = "he"
    if wl in PRON:
        v = k + 1
        if v < n and toks[v][2].lower() in ADV | {"never", "always", "often"} and v + 1 < n:
            v += 1
        if v < n and _is_word(toks[v][2]) and is_finite(toks[v][2].lower()) and (wl != "it" or toks[v][2].lower() not in {"is", "was", "are", "were"}):
            if _gap_after(toks, v):
                return v, "hard"
        return None
    if wl == "no" and k + 1 < n and toks[k + 1][2].lower() in {"longer", "more", "less", "doubt", "matter"}:
        return None
    if wl in DET2 and wl not in {"one"}:
        for mods in range(3, -1, -1):
            h = k + 1 + mods  # the head noun
            v = h + 1
            if v >= n:
                continue
            if not all(_is_word(toks[m][2]) and toks[m][2].lower() not in FUNCTION for m in range(k + 1, h + 1)):
                continue
            vt = toks[v][2].lower()
            if toks[v][2][0].isupper() or toks[h][2].lower().endswith(("'s", "’s")):
                continue
            if vt in {"walk", "swim", "sail", "ride", "row", "climb", "hike"} and wl in {"a", "an"}:
                continue
            if _is_word(toks[v][2]) and is_finite(vt) and toks[h][2].lower() not in {"is", "are", "was", "were"}:
                if _gap_after(toks, v):
                    return v, "hard"
        return None
    if wl in {"no"}:
        return None
    # a name as the second subject: "a tree Heem-Jasa believes is dying"
    if w[0].isupper() and n1[0].islower() and n1.lower() not in TITLES and w not in CAP_ADJ and nj == i + 1 + 0 * k:
        v = k + 1
        while v < n and _is_word(toks[v][2]) and toks[v][2][0].isupper() and v - k < 3:
            v += 1
        if v < n and _is_word(toks[v][2]) and is_finite(toks[v][2].lower()) and _gap_after(toks, v) \
                and not any(toks[m][2] in CAP_ADJ for m in range(k, v)) and (toks[v][2].lower() in SAYING or v + 1 >= n or not _is_word(toks[v + 1][2])):
            return v, "soft"
    # a bare plural as the second subject: "the tree cats climb", "the temple people pray at"
    if wl not in FUNCTION and n1.lower() not in TITLES and (wl.endswith("s") and not wl.endswith(("ss", "us", "is")) or wl in PLURALS):
        v = k + 1
        if v < n and _is_word(toks[v][2]) and toks[v][2].lower() in GAP_VERBS and v + 1 <= n:
            nxt = toks[v + 1][2].lower() if v + 1 < n else ""
            after = toks[v + 2][2] if v + 2 < n else "."
            if v + 1 >= n or not _is_word(toks[v + 1][2]) or (nxt in STRANDED and not _is_word(after)):
                return v, "soft"
    return None
