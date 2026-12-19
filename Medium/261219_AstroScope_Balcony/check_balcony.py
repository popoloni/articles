#!/usr/bin/env python3
"""Reproduce the HMSDH conversion and M45 experiment with AstroScope 1.4.2.

Run python check_balcony.py /path/to/astroscope-source with Python 3.10+
and Europe/Rome time-zone data. No additional libraries or downloads.
The example uses a hypothetical opening and ignores personal settings.
"""
import argparse
from datetime import datetime, timedelta
import json
from math import atan, cos, degrees, isclose, radians
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

# Distances in cm relative to the pupil. Heading clockwise from true north.
OPENING = dict(mode="physical", heading=110, left=120, right=120, top=120,
               bottom=-10, margin=0.5, movement=0, roll=0)
# Setback, raw ceiling angle and frame status at 19:45, last clear minute.
CASES = (
    (80, 56.31, ("clear", ""), "19:59"),
    (90, 53.13, ("partial", "Ceiling"), "19:41"),
    (100, 50.19, ("blocked", "Ceiling"), "19:22"),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="AstroScope project folder containing config.json")
    root = parser.parse_args().source.resolve()
    files = ("config.json", "scope_data.json", "astronomy/balcony.py", "catalogs/objects.json")
    if not all((root / p).is_file() for p in files):
        parser.error("Choose the extracted AstroScope 1.4.2 project root.")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(root))
    from astronomy.balcony import Balcony
    from astronomy.calibration import direction
    from astronomy.coordinates import hms_dh
    from config import session, settings

    hours = hms_dh(18, 31, 27)
    print(f"HMSDH(18, 31, 27) = {hours} hours")
    if not isclose(hours, (18 * 3600 + 31 * 60 + 27) / 3600, rel_tol=1e-12):
        raise ValueError("Decimal hours disagree with total seconds divided by 3600.")

    with (root / "catalogs/objects.json").open(encoding="utf-8") as f:
        m45 = next(obj for obj in json.load(f) if obj["id"] == "M45")
    setup = dict(location="milano", scope="vespera_passenger", mount="altaz")
    with session.selection(setup, active=False):
        scope = session.SCOPES[setup["scope"]]
        if ((settings.LATITUDE, settings.LONGITUDE, settings.TIMEZONE) != (45.516667, 9.216667, "Europe/Rome")
                or (scope["aperture_mm"], *scope["native_fov_deg"]) != (50, 2.4, 1.8)
                or (m45["ra"], m45["de"]) != (56.7405, 24.2515)):
            raise ValueError("Site, telescope or catalogue differs from the article.")

        start = datetime(2026, 12, 17, 17, 15, tzinfo=ZoneInfo(settings.TIMEZONE))
        instant = start.replace(hour=19, minute=45)
        times = [start + timedelta(minutes=i) for i in range(330)]  # through 22:44
        track = {t: direction(m45["ra"], m45["de"], t) for t in times}
        alt, az = track[instant]
        print(f"M45 | Milano | {instant:%Y-%m-%d %H:%M %Z} | altitude {alt:.2f}° | azimuth {az:.2f}°")
        if instant.tzname() != "CET" or (round(alt, 2), round(az, 2)) != (51.38, 109.38):
            raise ValueError("M45 direction or local time differs from the article.")

        print("Setback | Raw ceiling | Frame at 19:45 | Clear samples (CET)")
        for depth, angle, status, last in CASES:
            balcony = Balcony(dict(OPENING, depth=depth), settings.DEFAULT_LOCATION, scope, setup["mount"])
            ceiling = balcony.bounds(az)[1]
            geometric = degrees(atan(OPENING["top"] * cos(radians(az - OPENING["heading"])) / depth))
            result = balcony.classify(alt, az)
            clear = [t for t in times if balcony.classify(*track[t])[0] == "clear"]
            if (not isclose(ceiling, geometric) or round(ceiling, 2) != angle or result != status
                    or clear != times[:len(clear)] or not clear or clear[-1].strftime("%H:%M") != last):
                raise ValueError(f"{depth} cm differs from the article. Check the opening and field.")
            print(f"{depth:3} cm  | {ceiling:6.2f}°     | {result[0]:14} | {clear[0]:%H:%M}–{clear[-1]:%H:%M}")
    print("PASS for one-minute model samples. Exact crossing times require separate checks.")


if __name__ == "__main__":
    main()
