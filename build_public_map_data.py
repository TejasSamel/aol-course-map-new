import json
from ashram_filter import is_ashram_venue
from pathlib import Path

INPUT = Path("courses_for_map_final.json")
OUTPUT = Path("website/courses_for_map_final.json")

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

        if is_ashram_venue(course):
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
    print(f"Ashram-hosted courses excluded: {ashram_courses_excluded}")
    print(f"Public fields per course: {len(PUBLIC_FIELDS)}")
    print(f"Public JSON size: {size_bytes:,} bytes")
    print(f"Saved: {OUTPUT}")


if __name__ == "__main__":
    main()
