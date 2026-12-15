import re

ASHRAM_WORD = re.compile(r"\\bashram(?:am)?\\b", re.IGNORECASE)
INTERNATIONAL_CENTRE = re.compile(r"\\binternational cent(?:re|er)\\b", re.IGNORECASE)
PROXIMITY_WORDING = re.compile(
    r"\\b(near|next\\s+to|beside|opposite|behind|in front of)\\b.*\\bashram",
    re.IGNORECASE,
)
ASHRAM_LOCALITY = re.compile(
    r"\\b(?:ashram|ashramam)\\s+(?:road|chowk|para)\\s*$",
    re.IGNORECASE,
)


def is_ashram_venue(course):
    """Return True when the course venue itself is an Ashram campus."""
    if not isinstance(course, dict):
        return False

    candidates = []
    address = str(course.get("address") or "").strip()
    if address:
        candidates.append(address.split(",", 1)[0].strip())

    address_short = str(course.get("address_short") or "").strip()
    if address_short:
        candidates.append(address_short.split(",", 1)[0].strip())

    center_name = str(course.get("center_name") or "").strip()
    if center_name:
        candidates.append(center_name)

    for venue in candidates:
        if not venue:
            continue
        if INTERNATIONAL_CENTRE.search(venue):
            return True
        if not ASHRAM_WORD.search(venue):
            continue
        if PROXIMITY_WORDING.search(venue):
            continue
        if ASHRAM_LOCALITY.search(venue):
            continue
        return True

    return False
