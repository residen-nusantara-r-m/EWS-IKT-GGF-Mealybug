"""
EWS Analytics & Future Trace Projection Engine:
- Filter-synchronized KPIs
- Monthly & Period-over-Period MB Increase/Decrease (Delta)
- Top 10 Hotspot ranking
- Future Trace Risk Forecast (+2 Minggu & +4 Minggu) per location + spillover risk
"""
from collections import defaultdict
from datetime import datetime
from typing import Any, Dict, List
from app.http.requests.observation_request import classify_ews
from app.services.geo_service import google_maps_url


PG_LIST = ("PG 1", "PG 2", "PG 3", "PG 4")
AGE_WEIGHT = {"8 MG": 1.0, "9 MG": 1.12, "10 MG": 1.25}


def _group_locations(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    grouped: Dict[str, Dict[str, Any]] = {}
    for row in rows:
        key = f"{row['pg']}|{row['block'].strip()}"
        if key not in grouped:
            grouped[key] = {
                "key": key,
                "pg": row["pg"],
                "block": row["block"].strip(),
                "peak": row,
                "latest": row,
                "history": [],
                "count": 0,
                "rate_sum": 0.0,
                "regions": set(),
            }
        entry = grouped[key]
        entry["count"] += 1
        entry["rate_sum"] += float(row["rate"])
        entry["history"].append(row)
        if row.get("region") and row["region"] != "#N/A":
            entry["regions"].add(row["region"])
        if row["obs_date"] > entry["latest"]["obs_date"] or (
            row["obs_date"] == entry["latest"]["obs_date"] and row["id"] > entry["latest"]["id"]
        ):
            entry["latest"] = row
        if float(row["rate"]) > float(entry["peak"]["rate"]):
            entry["peak"] = row

    result = list(grouped.values())
    result.sort(key=lambda item: (-float(item["peak"]["rate"]), item["pg"], item["block"]))
    return result


def _compute_location_trace_item(entry: Dict[str, Any], region_critical_counts: Dict[str, int]) -> Dict[str, Any]:
    """Compute chronological trajectory, delta momentum, and future +2w / +4w risk forecast."""
    hist = sorted(entry["history"], key=lambda r: (r["obs_date"], r["id"]))
    rates = [float(r["rate"]) for r in hist]
    latest = hist[-1]
    prev = hist[-2] if len(hist) >= 2 else None
    latest_rate = float(latest["rate"])
    peak_rate = float(entry["peak"]["rate"])
    avg_rate = entry["rate_sum"] / max(entry["count"], 1)

    # Delta vs previous observation in this block
    delta_rate = (latest_rate - float(prev["rate"])) if prev else 0.0

    # Weighted slope over recent up to 6 observations
    recent = hist[-6:]
    if len(recent) >= 2:
        n = len(recent)
        xs = list(range(n))
        ys = [float(r["rate"]) for r in recent]
        mean_x = sum(xs) / n
        mean_y = sum(ys) / n
        denom = sum((x - mean_x) ** 2 for x in xs)
        slope = (sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys)) / denom) if denom > 0 else 0.0
    else:
        # Single point: use age progression risk factor if > 0
        slope = latest_rate * 0.08 if latest_rate > 0 else 0.0

    # Spillover boost if same PG+Wilayah has neighboring critical blocks
    reg_key = f"{entry['pg']}|{latest.get('region_key', 'KOSONG')}"
    neighbors_crit = max(0, region_critical_counts.get(reg_key, 0) - (1 if peak_rate >= 0.05 else 0))
    spillover_bias = min(0.015, neighbors_crit * 0.0025)

    # Age amplification (if observed at 8 MG or 9 MG, infestation typically rises slightly approaching 10 MG)
    age_factor = 1.08 if latest.get("age") == "8 MG" else (1.04 if latest.get("age") == "9 MG" else 1.0)

    proj_2w = max(0.0, min(1.0, (latest_rate + slope * 1.2) * age_factor + spillover_bias * 0.6))
    proj_4w = max(0.0, min(1.0, (latest_rate + slope * 2.4) * age_factor + spillover_bias))

    if slope > 0.003 or delta_rate > 0.005:
        direction = "Naik / Eskalasi"
        direction_code = "up"
    elif slope < -0.003 or delta_rate < -0.005:
        direction = "Turun / Membaik"
        direction_code = "down"
    else:
        direction = "Stabil"
        direction_code = "flat"

    proj_status = classify_ews(proj_4w)

    if proj_status == "Critical" or latest["ews_status"] == "Critical":
        recommendation = "Karantina blok, sanitasi tandan terinfestasi & semprot terarah dalam 48 jam; inspeksi ulang 3 hari."
    elif proj_status == "Mayor" or direction_code == "up":
        recommendation = "Pemantauan intensif mingguan, bersihkan gulma inang & kendalikan semut vektor di pinggir blok."
    else:
        recommendation = "Kondisi terkendali — lanjutkan pengamatan rutin jadwal 8–10 MG."

    lat = float(latest.get("geo_lat") or -4.820)
    lng = float(latest.get("geo_lng") or 105.250)

    return {
        "pg": entry["pg"],
        "block": entry["block"],
        "regions": sorted(entry["regions"]) or ["Wilayah belum tercatat"],
        "region": latest.get("region") or "Wilayah belum tercatat",
        "clone": latest.get("clone") or "—",
        "field_status": latest.get("field_status") or "—",
        "foreman": latest.get("foreman") or "—",
        "observer": latest.get("observer") or "Belum tercatat",
        "count": entry["count"],
        "latest_date": latest["obs_date"],
        "latest_age": latest["age"],
        "latest_rate": round(latest_rate, 6),
        "latest_status": latest["ews_status"],
        "peak_rate": round(peak_rate, 6),
        "peak_status": entry["peak"]["ews_status"],
        "avg_rate": round(avg_rate, 6),
        "delta_rate": round(delta_rate, 6),
        "slope": round(slope, 6),
        "proj_2w_rate": round(proj_2w, 6),
        "proj_4w_rate": round(proj_4w, 6),
        "proj_4w_status": proj_status,
        "direction": direction,
        "direction_code": direction_code,
        "neighbors_critical": neighbors_crit,
        "recommendation": recommendation,
        "lat": lat,
        "lng": lng,
        "coord_source": latest.get("coord_source", "PG-Wilayah Georeferenced"),
        "gmaps_url": google_maps_url(lat, lng),
        "timeline": [
            {
                "date": r["obs_date"],
                "age": r["age"],
                "rate_pct": round(float(r["rate"]) * 100, 3),
                "mb": int(r["mb"]),
                "samples": int(r["samples"]),
                "status": r["ews_status"],
            }
            for r in hist[-12:]
        ],
    }


def compute_dashboard_analytics(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    locations = _group_locations(rows)
    total_obs = len(rows)
    total_locations = len(locations)
    total_samples = sum(int(r["samples"]) for r in rows)
    total_mb = sum(int(r["mb"]) for r in rows)
    avg_rate = (sum(float(r["rate"]) for r in rows) / total_obs) if total_obs else 0.0
    critical_obs = sum(1 for r in rows if r["ews_status"] == "Critical")
    mayor_obs = sum(1 for r in rows if r["ews_status"] == "Mayor")
    minor_obs = sum(1 for r in rows if r["ews_status"] == "Minor")
    critical_locs = [loc for loc in locations if loc["peak"]["ews_status"] == "Critical"]
    mayor_locs = [loc for loc in locations if loc["peak"]["ews_status"] == "Mayor"]
    minor_locs = [loc for loc in locations if loc["peak"]["ews_status"] == "Minor"]
    missing_obs = sum(1 for r in rows if not (r.get("observer") or "").strip() or r.get("observer") in ("#N/A", "0"))

    # Monthly trend per PG & overall monthly Delta (Kenaikan / Penurunan % MB)
    month_pg_buckets: Dict[tuple, List[float]] = defaultdict(list)
    month_all_buckets: Dict[str, List[float]] = defaultdict(list)
    for r in rows:
        ym = r["obs_date"][:7]
        month_pg_buckets[(ym, r["pg"])].append(float(r["rate"]))
        month_all_buckets[ym].append(float(r["rate"]))

    sorted_months = sorted(month_all_buckets.keys())
    month_labels = []
    for ym in sorted_months:
        dt = datetime.strptime(ym + "-01", "%Y-%m-%d")
        month_labels.append(dt.strftime("%b %y"))

    pg_series = {}
    for pg in PG_LIST:
        vals = []
        for ym in sorted_months:
            arr = month_pg_buckets.get((ym, pg))
            vals.append(round(sum(arr) * 100 / len(arr), 3) if arr else None)
        pg_series[pg] = vals

    overall_monthly_pct = []
    delta_monthly_pp = []  # percentage-point delta vs previous month
    for idx, ym in enumerate(sorted_months):
        arr = month_all_buckets[ym]
        avg_pct = round(sum(arr) * 100 / len(arr), 3)
        overall_monthly_pct.append(avg_pct)
        if idx == 0:
            delta_monthly_pp.append(0.0)
        else:
            delta_monthly_pp.append(round(avg_pct - overall_monthly_pct[idx - 1], 3))

    latest_delta_pp = delta_monthly_pp[-1] if len(delta_monthly_pp) >= 2 else 0.0
    if latest_delta_pp > 0.01:
        trend_direction = "Naik"
    elif latest_delta_pp < -0.01:
        trend_direction = "Turun"
    else:
        trend_direction = "Stabil"

    # Region critical counts for trace spillover
    region_critical_counts: Dict[str, int] = defaultdict(int)
    for loc in critical_locs:
        reg_key = f"{loc['pg']}|{loc['latest'].get('region_key', 'KOSONG')}"
        region_critical_counts[reg_key] += 1

    # Compute trace for top 30 highest risk + recent locations
    trace_items = [_compute_location_trace_item(loc, region_critical_counts) for loc in locations]

    # Top 10 bars
    top10 = [
        {
            "label": f"{loc['pg']} · {loc['block']}",
            "pg": loc["pg"],
            "block": loc["block"],
            "region": loc["latest"].get("region") or "—",
            "peak_pct": round(float(loc["peak"]["rate"]) * 100, 3),
            "status": loc["peak"]["ews_status"],
        }
        for loc in locations[:10]
    ]

    # PG Summary
    pg_summary = []
    for pg in PG_LIST:
        pg_rows = [r for r in rows if r["pg"] == pg]
        pg_locs = [loc for loc in locations if loc["pg"] == pg]
        pg_crit = sum(1 for loc in pg_locs if loc["peak"]["ews_status"] == "Critical")
        pg_mayor = sum(1 for loc in pg_locs if loc["peak"]["ews_status"] == "Mayor")
        pg_avg = (sum(float(r["rate"]) for r in pg_rows) * 100 / len(pg_rows)) if pg_rows else 0.0
        pg_summary.append({
            "pg": pg,
            "observations": len(pg_rows),
            "locations": len(pg_locs),
            "critical_locations": pg_crit,
            "mayor_locations": pg_mayor,
            "avg_pct": round(pg_avg, 2),
        })

    # Map markers (all filtered locations with coordinates & trace summary)
    map_markers = [
        {
            "pg": t["pg"],
            "block": t["block"],
            "region": t["region"],
            "lat": t["lat"],
            "lng": t["lng"],
            "coord_source": t["coord_source"],
            "gmaps_url": t["gmaps_url"],
            "peak_pct": round(t["peak_rate"] * 100, 2),
            "latest_pct": round(t["latest_rate"] * 100, 2),
            "proj_4w_pct": round(t["proj_4w_rate"] * 100, 2),
            "status": t["peak_status"],
            "latest_status": t["latest_status"],
            "direction": t["direction"],
            "direction_code": t["direction_code"],
            "count": t["count"],
            "latest_date": t["latest_date"],
            "observer": t["observer"],
            "recommendation": t["recommendation"],
        }
        for t in trace_items
    ]

    escalating_count = sum(1 for t in trace_items if t["direction_code"] == "up")

    return {
        "kpis": {
            "total_locations": total_locations,
            "total_samples": total_samples,
            "avg_rate_pct": round(avg_rate * 100, 2),
            "total_mb": total_mb,
            "critical_locations": len(critical_locs),
            "mayor_locations": len(mayor_locs),
            "minor_locations": len(minor_locs),
            "critical_observations": critical_obs,
            "mayor_observations": mayor_obs,
            "minor_observations": minor_obs,
            "total_observations": total_obs,
            "missing_observer": missing_obs,
            "latest_delta_pp": latest_delta_pp,
            "trend_direction": trend_direction,
            "escalating_locations": escalating_count,
        },
        "trend": {
            "months": sorted_months,
            "labels": month_labels,
            "pg_series": pg_series,
            "overall_pct": overall_monthly_pct,
            "delta_pp": delta_monthly_pp,
        },
        "top10": top10,
        "pg_summary": pg_summary,
        "trace_locations": trace_items,
        "map_markers": map_markers,
    }
