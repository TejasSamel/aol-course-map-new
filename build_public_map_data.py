import json
import re
from pathlib import Path

INPUT = Path("courses_for_map_final.json")
OUTPUT = Path("website/courses_for_map_final.json")

# Temporarily keep Ashram-hosted courses out of the public map.
# The complete source dataset remains intact for reintroducing Ashrams later.
INCLUDE_ASHRAM_COURSES = False

ASHRAM_WORD = re.compile(r"\bashram(?:am)?\b", re.IGNORECASE)
INTERNATIONAL_CENTRE = re.compile(r"\binternational cent(?:re|er)\b", re.IGNORECASE)
PROXIMITY_WORDING = re.compile(
    r"\b(near|next\s+to|beside|opposite|behind|in front of)\b.*\bashram",
    re.IGNORECASE,
)
ASHRAM_LOCALITY = re.compile(
    r"\b(?:ashram|ashramam)\s+(?:road|chowk|para)\s*$",
    re.IGNORECASE,
)

# These are the only course fields required by the current map UI:
# marker coordinates, search, popup details, analytics and action links.
PUBLIC_FIELDS = (
    "id",
    "sao_id",
    "course_id",
    "title",
    "start_date",
    "end_date",
    "weekday_timings",
    "weekend_timings",
    "city",
    "center_name",
    "pincode",
    "address",
    "address_short",
    "street_address_1",
    "street_address_2",
    "final_map_latitude",
    "final_map_longitude",
    "teachers",
    "contact_name",
    "phone",
    "course_fee",
    "currency",
    "language",
    "register_url",
    "ctype",
    "mctype",
)

# Fields intentionally excluded from the public map file include email,
# manual location notes, raw API payload metadata and
# pre-rendered popup HTML. They are not needed by the current frontend.


def is_ashram_venue(course):
    """
    Identify a course hosted at an Ashram, not merely near an Ashram landmark.

    Use the first address segment as the venue name. Keep entries where
    Ashram is only a nearby landmark or locality (for example, Ashram Chowk,
    Ashram Road, or 'next to an Ashram').
    The Art of Living International Centre is the Bengaluru Ashram campus.
    """
    address = str(course.get("address") or "").strip()
    if not address:
        return False

    venue = address.split(",", 1)[0].strip()
    if not venue:
        return False

    if INTERNATIONAL_CENTRE.search(venue):
        return True

    if not ASHRAM_WORD.search(venue):
        return False

    if PROXIMITY_WORDING.search(venue):
        return False

    if ASHRAM_LOCALITY.search(venue):
        return False

    return True


def main():
    if not INPUT.exists():
        raise FileNotFoundError(
            f"Missing {INPUT}. Run the fetch, prepare and manual-location steps first."
        )

    with INPUT.open("r", encoding="utf-8") as file:
        courses = json.load(file)

    if not isinstance(courses, list) or not courses:
        raise ValueError("Final course data must be a non-empty JSON array.")

    public_courses = []
    ashram_courses_excluded = 0

    for index, course in enumerate(courses):
        if not isinstance(course, dict):
            raise ValueError(f"Course record {index} is not a JSON object.")

        missing_coordinates = [
            key for key in ("final_map_latitude", "final_map_longitude")
            if key not in course
        ]
        if missing_coordinates:
            raise ValueError(
                f"Course record {index} is missing required map field(s): "
                + ", ".join(missing_coordinates)
            )

        if not INCLUDE_ASHRAM_COURSES and is_ashram_venue(course):
            ashram_courses_excluded += 1
            continue

        public_courses.append({
            key: course[key]
            for key in PUBLIC_FIELDS
            if key in course
        })

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary_output = OUTPUT.with_suffix(OUTPUT.suffix + ".tmp")

    with temporary_output.open("w", encoding="utf-8", newline="\n") as file:
        json.dump(public_courses, file, ensure_ascii=False, separators=(",", ":"))
        file.write("\n")

    temporary_output.replace(OUTPUT)

    size_bytes = OUTPUT.stat().st_size
    print(f"Public courses: {len(public_courses)}")
    if not INCLUDE_ASHRAM_COURSES:
        print(f"Ashram-hosted courses temporarily excluded: {ashram_courses_excluded}")
    print(f"Public fields per course: {len(PUBLIC_FIELDS)}")
    print(f"Public JSON size: {size_bytes:,} bytes")
    print(f"Saved: {OUTPUT}")


if __name__ == "__main__":
    main()
