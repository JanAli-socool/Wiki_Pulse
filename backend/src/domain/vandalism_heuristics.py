import re
from domain.models import EditEvent, HeuristicResult


PROFANITY_PATTERNS = [
    r"\b(fuck|shit|damn|bitch|asshole|bastard|cunt|dick|pussy)\b",
    r"\b(nigger|faggot|retard|kike|spic|chink|gook)\b",
]

REPETITIVE_CHAR_PATTERN = re.compile(r"(.)\1{10,}")
URL_PATTERN = re.compile(r"https?://\S+")
BLANKING_THRESHOLD = 0.8
SINGLE_CHAR_THRESHOLD = 1
KNOWN_BOT_PATTERNS = [
    r"bot$",
    r"^bot",
    r"Bot$",
    r"Auto",
    r"Script",
]


def check_profanity(comment: str) -> list[str]:
    flags = []
    comment_lower = comment.lower()
    for pattern in PROFANITY_PATTERNS:
        if re.search(pattern, comment_lower, re.IGNORECASE):
            flags.append("profanity")
            break
    return flags


def check_repetitive_chars(text: str) -> list[str]:
    if REPETITIVE_CHAR_PATTERN.search(text):
        return ["repetitive_chars"]
    return []


def check_blanking(edit: EditEvent) -> list[str]:
    if edit.length and edit.length.deletion_ratio >= BLANKING_THRESHOLD:
        return ["mass_deletion"]
    return []


def check_single_char_edit(edit: EditEvent) -> list[str]:
    if edit.length and edit.length.new is not None and edit.length.new <= SINGLE_CHAR_THRESHOLD:
        return ["single_char"]
    return []


def check_bot_username(user_name: str) -> list[str]:
    for pattern in KNOWN_BOT_PATTERNS:
        if re.search(pattern, user_name, re.IGNORECASE):
            return ["bot_username"]
    return []


def check_url_spam(comment: str) -> list[str]:
    urls = URL_PATTERN.findall(comment)
    if len(urls) > 2:
        return ["url_spam"]
    return []


def evaluate_heuristics(edit: EditEvent) -> HeuristicResult:
    all_flags = []

    all_flags.extend(check_profanity(edit.comment))
    all_flags.extend(check_repetitive_chars(edit.comment))
    all_flags.extend(check_repetitive_chars(edit.title))
    all_flags.extend(check_blanking(edit))
    all_flags.extend(check_single_char_edit(edit))
    all_flags.extend(check_bot_username(edit.user.name))
    all_flags.extend(check_url_spam(edit.comment))

    unique_flags = list(dict.fromkeys(all_flags))

    if not unique_flags:
        return HeuristicResult(is_suspicious=False, confidence=0.0, flags=[])

    confidence_map = {
        "mass_deletion": 0.9,
        "profanity": 0.8,
        "repetitive_chars": 0.7,
        "single_char": 0.6,
        "bot_username": 0.3,
        "url_spam": 0.5,
    }

    max_confidence = max(confidence_map.get(flag, 0.5) for flag in unique_flags)

    return HeuristicResult(
        is_suspicious=max_confidence >= 0.5,
        confidence=max_confidence,
        flags=unique_flags,
    )