#!/usr/bin/env python3
"""Compare four AstroScope 1.4.2 target entries with Astropy on a desktop.

Run python check_clock.py /path/to/astroscope-source in a Python environment
with Astropy (reference run 8.0.3) and Europe/Rome time-zone data installed.
The site and targets come from tests/test_astronomy_accuracy.py. This script
never opens the personal observatory store or downloads reference tables.
"""
import argparse
from datetime import date, timedelta, timezone
from math import ceil
from pathlib import Path
import sys
from unittest.mock import patch

from astropy import __version__, units as u
from astropy.coordinates import AltAz, EarthLocation, SkyCoord, get_sun
from astropy.time import Time
from astropy.utils import data, iers

# Local evening, target, ICRS right ascension in hours, declination in degrees.
CASES = (
    ("2026-03-28", "M39", 21.535, 48.433),
    ("2026-06-21", "M31", 0.712, 41.269),
    ("2026-10-24", "M81", 9.926, 69.067),
    ("2026-12-17", "M51", 13.497, 47.195),
)
LAT, LON = 43.521567, 11.486436  # Cavriglia test fixture, height 0 m
UTC = timezone.utc


def reference_entry(site, dusk, dawn, ra, dec):
    """Find a rising 35-degree crossing using Astropy alone, sampled in UTC."""
    first, last = dusk.astimezone(UTC), dawn.astimezone(UTC)
    # Check civil twilight separately using the geometric Sun, no refraction.
    side = timedelta(seconds=15)
    ends = Time([first - side, first + side, last - side, last + side])
    sun = get_sun(ends).transform_to(AltAz(obstime=ends, location=site)).alt.deg
    if not (sun[0] > -6 > sun[1] and sun[2] < -6 < sun[3]):
        raise ValueError(f"{dusk.date()} civil twilight outside 15-second bracket")

    minutes = ceil((last - first).total_seconds() / 60)
    times = Time(first) + u.Quantity(range(minutes), u.min)
    frame = AltAz(obstime=times, location=site, pressure=1010*u.hPa,
                  temperature=15*u.deg_C, obswl=0.55*u.micron)
    coords = SkyCoord(ra=ra*u.hourangle, dec=dec*u.deg, frame="icrs").transform_to(frame)
    alt, az = coords.alt.deg, coords.az.deg
    visible = (alt >= 35) & (alt <= 85) & ((az >= 315) | (az <= 90))
    i = int(visible.argmax())
    if not (i > 0 and alt[i-1] < 35 <= alt[i] and visible[i:].all()):
        raise ValueError(f"{dusk.date()} expected one crossing followed by visibility to dawn")
    fraction = (35 - alt[i-1]) / (alt[i] - alt[i-1])
    return first + timedelta(minutes=float(i - 1 + fraction))


def local(t):
    return t.strftime("%Y-%m-%d %H:%M:%S.%f %Z")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="AstroScope project folder containing config.json")
    root = parser.parse_args().source.resolve()
    if not all((root / p).is_file() for p in ("config.json", "astronomy/visibility.py", "scope_data.json")):
        parser.error("Choose the extracted AstroScope 1.4.2 project root.")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(root))
    from astronomy import calculate_visibility_duration, find_configured_twilight, find_visibility_window
    from config import settings
    from models import CelestialObject, Observer

    print(f"Astropy {__version__} | Cavriglia | Europe/Rome | target centre, no frame margin")
    site = EarthLocation(lat=LAT*u.deg, lon=LON*u.deg, height=0*u.m)
    with (data.conf.set_temp("allow_internet", False), iers.conf.set_temp("auto_download", False),
          patch.multiple(settings, OBSERVER=Observer(LAT, LON), TIMEZONE="Europe/Rome",
                         TWILIGHT_TYPE="civil", BALCONY=None, MIN_ALT=35, MAX_ALT=85,
                         MIN_AZ=315, MAX_AZ=90)):
        for day, name, ra, dec in CASES:
            evening = date.fromisoformat(day)
            dusk, dawn = find_configured_twilight(evening)
            obj = CelestialObject(name, ra, dec)
            periods = find_visibility_window(obj, dusk, dawn, use_margins=False)
            if len(periods) != 1 or periods[0][1] != dawn or periods[0][0].date() != evening + timedelta(days=1):
                raise ValueError(f"{name} expected one after-midnight window ending at dawn")
            start, end = periods[0]
            ref = reference_entry(site, dusk, dawn, ra, dec)
            delta = abs((start.astimezone(UTC) - ref).total_seconds())
            elapsed = calculate_visibility_duration(periods) * 3600
            # The duration comparison shares the planner's independently bracketed dawn.
            expected = (dawn.astimezone(UTC) - ref).total_seconds()
            print(f"{day}  {name}  entry {local(start)}  reference {local(ref.astimezone(start.tzinfo))}")
            print(f"  |difference| {delta:.3f} s  dawn {local(end)}  elapsed {timedelta(seconds=round(elapsed))}")
            if name == "M81":
                wall = end.replace(tzinfo=None) - start.replace(tzinfo=None)
                print(f"  Naive clock subtraction {timedelta(seconds=round(wall.total_seconds()))}")
                if abs(elapsed - wall.total_seconds() - 3600) > 0.001:
                    raise ValueError("The repeated hour was lost.")
            if not (delta < 5 and abs(elapsed - expected) < 5):
                raise ValueError(f"{name} entry or duration differs by at least five seconds")
    print("PASS for four sample windows. Telescope pointing needs a separate field check.")


if __name__ == "__main__":
    main()
