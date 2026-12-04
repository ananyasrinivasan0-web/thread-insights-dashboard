"""Rule-based detection of specific product complaints in review text.

Each signal is a small set of regular expressions. A match is ignored when a
negation word appears just before it in the same clause ("not too long",
"didn't shrink"). The rules are deliberately narrow: they favour being right
over catching every wording, so counts should be read as a lower bound.
"""
import re

_DEG = r"(?:(?:a|just a|a tad|a little|a bit|very|really|extremely|slightly|so|quite|super|too|pretty|somewhat|way)\s+){0,3}"

SIGNALS = {
    "runs_small": {
        "label": "Runs small or tight",
        "patterns": [
            rf"\b(?:runs?|ran|running|fits?)\s+{_DEG}(?:small|tight)\b",
            r"\b(?:too|way too)\s+(?:small|tight|snug)\b",
        ],
    },
    "runs_large": {
        "label": "Runs large or loose",
        "patterns": [
            rf"\b(?:runs?|ran|running|fits?)\s+{_DEG}(?:large|big|huge|loose)\b",
            r"\b(?:too|way too)\s+(?:big|large|loose|baggy|wide)\b",
            r"\bhuge on me\b",
        ],
    },
    "shape": {
        "label": "Unflattering shape",
        "patterns": [
            r"\bunflattering\b",
            r"\b(?:not|isn'?t|wasn'?t)\s+(?:(?:very|at all|particularly|the most)\s+)?flattering\b",
            r"\b(?:boxy|shapeless|frumpy)\b",
            r"\blike a (?:tent|sack)\b",
            r"\b(?:looks?|looked)\s+(?:like\s+)?(?:i\s+(?:was|am)\s+)?(?:pregnant|maternity)\b",
        ],
    },
    "too_long": {"label": "Too long", "patterns": [r"\b(?:too|way too)\s+long\b"]},
    "too_short": {
        "label": "Too short",
        # The look-behinds skip reviewers describing their own height.
        "patterns": [r"(?<!i am )(?<!i'm )(?<!i might be )(?<!you are )(?<!you're )\b(?:too|way too)\s+short\b"],
    },
    "thin": {
        "label": "Thin or see-through",
        "patterns": [
            r"\bsee[\s-]?(?:through|thru)\b",
            r"\b(?:too|very|so|extremely|incredibly|really)\s+(?:thin|sheer)\b(?!\s+(?:figure|frame|person|build|wom[ae]n|girls?|legs|arms|straps?))",
            r"\bpaper[\s-]?thin\b",
        ],
    },
    "itchy": {
        "label": "Itchy or scratchy",
        "patterns": [r"\b(?:itchy|scratchy|itches|itched)\b"],
    },
    "cheap": {
        "label": "Looks or feels cheap",
        "patterns": [
            r"\b(?:looks?|looked|looking|feels?|felt|seems?|seemed)\s+(?:(?:very|so|really|a bit|a little|kind of|kinda|extremely|like)\s+){0,2}cheap\b",
            r"\bcheap(?:ly)?[\s-]+(?:made|looking|feeling|fabric|material|quality)\b",
            r"\b(?:poor|low|bad|terrible|horrible)[\s-]+quality\b",
            r"\bquality\s+(?:is|was)\s+(?:(?:very|really|so)\s+)?(?:poor|bad|terrible|horrible|low)\b",
            r"\bpoorly\s+(?:made|constructed|sewn|designed)\b",
            r"\bflimsy\b",
        ],
    },
    "durability": {
        "label": "Shrank, pilled or came apart",
        "patterns": [
            r"\b(?:shrunk|shrank|shrinks|shrinkage)\b",
            r"\b(?:pilled|pilling)\b",
            r"\b(?:fell|falling|came|coming)\s+apart\b",
            r"\bunravel(?:ed|ing|s|led|ling)?\b",
            r"\bripped\b(?!\s+(?:jeans|denim|look|style|details?))",
            r"\b(?:arrived|came|already|got)\s+torn\b",
            r"\b(?:a|small|tiny|several|two)\s+holes?\s+(?:in|after|on)\b",
        ],
    },
    "not_as_pictured": {
        "label": "Differs from the photo",
        "patterns": [
            r"\bnot\s+(?:as|like)\s+(?:pictured|shown|(?:in\s+)?the\s+(?:picture|photo)s?)\b",
            r"\bnothing\s+like\s+(?:the\s+|its\s+)?(?:picture|photo|image)s?\b",
            r"\b(?:looks?|looked)\s+(?:very\s+|so\s+|much\s+|completely\s+|totally\s+)?different\s+(?:in person|than|from|then)\b",
            r"\b(?:different|differs?)\s+(?:than|from)\s+(?:the\s+|what\s+(?:is\s+)?)?(?:picture|photo|image|pictured|shown)",
        ],
    },
}

# Signals whose wording already contains the negation, so "not" must not cancel them.
_KEEP_NEGATED = {"not_as_pictured"}

_NEGATION = re.compile(r"(?:\b(?:not|no|never|without|nor|neither|hardly|rather than|isnt|wasnt|dont|doesnt|didnt|wont|wouldnt|arent)\b|n't\b)")
_CLAUSE_BREAK = re.compile(r"[.,;:!?()]|\bbut\b|\bhowever\b|\bthough\b")

COMPILED = {key: [re.compile(p) for p in spec["patterns"]] for key, spec in SIGNALS.items()}
LABELS = {key: spec["label"] for key, spec in SIGNALS.items()}


_TRUE_TO_SIZE = re.compile(r"\btrue[\s-]+to[\s-]+size\b")


def says_true_to_size(text: str) -> bool:
    return any(not _negated(text, m.start()) for m in _TRUE_TO_SIZE.finditer(text))


def normalise(text: str) -> str:
    return " ".join(text.lower().replace("’", "'").split())


def _negated(text: str, start: int) -> bool:
    clause = _CLAUSE_BREAK.split(text[max(0, start - 40):start])[-1]
    return bool(_NEGATION.search(" ".join(clause.split()[-3:])))


def find_signals(text: str) -> set:
    """Return the keys of every complaint signal present in a lower-cased review."""
    found = set()
    for key, patterns in COMPILED.items():
        for pattern in patterns:
            for match in pattern.finditer(text):
                if key not in _KEEP_NEGATED and _negated(text, match.start()):
                    continue
                found.add(key)
                break
            if key in found:
                break
    return found
