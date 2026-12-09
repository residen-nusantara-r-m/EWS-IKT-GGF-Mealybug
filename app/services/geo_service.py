"""
Geospatial mapping service for PT Great Giant Pineapple (PG 1 - PG 4):
- PG 1: Terbanggi Besar Central/West, Lampung Tengah (-4.828, 105.218)
- PG 2: Terbanggi Besar North, Lampung Tengah (-4.792, 105.242)
- PG 3: Terbanggi Besar East, Lampung Tengah (-4.822, 105.298)
- PG 4: Way Kambas / Labuhan Ratu (ex-NTF), Lampung Timur (-5.135, 105.735)
"""
import hashlib
from typing import Dict, Tuple


WILAYAH_ANCHORS: Dict[Tuple[str, str], Tuple[float, float]] = {
    ("PG 1", "Wil 1"): (-4.832, 105.206),
    ("PG 1", "Wil 2"): (-4.818, 105.220),
    ("PG 1", "Wil 3"): (-4.842, 105.232),
    ("PG 2", "Wil 4"): (-4.796, 105.228),
    ("PG 2", "Wil 5"): (-4.782, 105.248),
    ("PG 2", "Wil 6"): (-4.802, 105.262),
    ("PG 3", "Wil 7"): (-4.810, 105.284),
    ("PG 3", "Wil 8"): (-4.828, 105.298),
    ("PG 3", "Wil 9"): (-4.812, 105.314),
    ("PG 3", "Wil 10"): (-4.842, 105.308),
    ("PG 4", "Wil 11"): (-5.128, 105.724),
    ("PG 4", "Wil 12"): (-5.144, 105.748),
}

PG_DEFAULT_ANCHORS: Dict[str, Tuple[float, float]] = {
    "PG 1": (-4.828, 105.218),
    "PG 2": (-4.794, 105.245),
    "PG 3": (-4.822, 105.298),
    "PG 4": (-5.136, 105.736),
}

PG_ZONES = [
    {
        "pg": "PG 1",
        "name": "PG 1 — Terbanggi Besar Central (Wil 1–3)",
        "kabupaten": "Lampung Tengah",
        "center": [-4.828, 105.218],
        "bounds": [[-4.855, 105.190], [-4.855, 105.246], [-4.802, 105.246], [-4.802, 105.190]],
        "color": "#059669",
    },
    {
        "pg": "PG 2",
        "name": "PG 2 — Terbanggi Besar Utara (Wil 4–6)",
        "kabupaten": "Lampung Tengah",
        "center": [-4.794, 105.245],
        "bounds": [[-4.815, 105.212], [-4.815, 105.276], [-4.768, 105.276], [-4.768, 105.212]],
        "color": "#0d9488",
    },
    {
        "pg": "PG 3",
        "name": "PG 3 — Terbanggi Besar Timur (Wil 7–10)",
        "kabupaten": "Lampung Tengah",
        "center": [-4.822, 105.298],
        "bounds": [[-4.856, 105.270], [-4.856, 105.332], [-4.795, 105.332], [-4.795, 105.270]],
        "color": "#d97706",
    },
    {
        "pg": "PG 4",
        "name": "PG 4 — Way Kambas / Labuhan Ratu (Wil 11–12)",
        "kabupaten": "Lampung Timur",
        "center": [-5.136, 105.736],
        "bounds": [[-5.162, 105.706], [-5.162, 105.768], [-5.110, 105.768], [-5.110, 105.706]],
        "color": "#7c3aed",
    },
]


def deterministic_block_coords(pg: str, region: str, block: str) -> Tuple[float, float]:
    """Generate stable, non-overlapping plantation block coordinates inside the matching PG & Wilayah."""
    base_lat, base_lng = WILAYAH_ANCHORS.get((pg, region.strip()), PG_DEFAULT_ANCHORS.get(pg, (-4.820, 105.250)))
    digest = hashlib.sha256(f"{pg}|{block.strip().upper()}".encode("utf-8")).digest()
    # Grid of 12x12 offsets (~ +/- 0.013 deg = ~1.4 km around wilayah center)
    gx = digest[0] % 13 - 6
    gy = digest[1] % 13 - 6
    jitter_lat = ((digest[2] % 100) - 50) * 0.000035
    jitter_lng = ((digest[3] % 100) - 50) * 0.000035
    lat = round(base_lat + gy * 0.0021 + jitter_lat, 6)
    lng = round(base_lng + gx * 0.0023 + jitter_lng, 6)
    return lat, lng


def google_maps_url(lat: float, lng: float) -> str:
    return f"https://www.google.com/maps/search/?api=1&query={lat:.6f},{lng:.6f}"
