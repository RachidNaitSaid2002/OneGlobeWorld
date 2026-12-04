#!/usr/bin/env python3
"""Make a tracked link to the ONE GLOBE page, so Google Analytics shows which reel/story/reply sent each visitor.

Usage:
  python3 tools/utm_link.py <day> <place> [country]

  day      Day number of the reel or story (e.g. 10)
  place    where the link goes: bio, story, reply, pinned, dm, caption (any short word works)
  country  optional: opens the page on that country (e.g. "South Africa")

Examples:
  python3 tools/utm_link.py 10 bio
  python3 tools/utm_link.py 10 story Kenya
  python3 tools/utm_link.py 10 reply "United States"

In GA4: Reports > Acquisition > Traffic acquisition, then pick
"Session campaign" (day10) or "Session manual ad content" (story, reply...).
"""
import re
import sys
import unicodedata
from urllib.parse import urlencode

BASE = "https://oneglobe-world.vercel.app/"


def slug(name: str) -> str:
    # same rule as slug() in index.html
    s = unicodedata.normalize("NFD", name.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    day, place = sys.argv[1], slug(sys.argv[2])
    if not day.isdigit():
        sys.exit("day must be a number, e.g. 10")
    q = {
        "utm_source": "ig",  # same source/medium as the current bio link, so old and new numbers add up
        "utm_medium": "social",
        "utm_campaign": f"day{int(day)}",
        "utm_content": place,
    }
    country = " ".join(sys.argv[3:]).strip()
    if country:
        q["utm_term"] = slug(country)
    # the query must come before the #country part, or GA does not see it
    print(BASE + "?" + urlencode(q) + (f"#{slug(country)}" if country else ""))


if __name__ == "__main__":
    main()
