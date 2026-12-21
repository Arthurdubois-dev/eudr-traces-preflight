import json
import math
import sys
import os
from datetime import datetime, timezone

CHECKOUT_URL = "https://lemonsqueezy.com"
PARTNER_CONTACT = "arthurdubois.work@gmail.com"

def ring_signed_area(coords):
    area = 0.0
    n = len(coords)
    for i in range(n - 1):
        x1, y1 = coords[i][0], coords[i][1]
        x2, y2 = coords[i + 1][0], coords[i + 1][1]
        area += (x1 * y2) - (x2 * y1)
    return area / 2.0

def approx_hectares(coords):
    if len(coords) < 4:
        return 0.0
    lat_avg = sum(c[1] for c in coords[:-1]) / (len(coords) - 1)
    m_per_deg_lat = 111132.92
    m_per_deg_lon = 111412.84 * math.cos(math.radians(lat_avg))
    scaled = [(c[0] * m_per_deg_lon, c[1] * m_per_deg_lat) for c in coords]
    sq_meters = abs(ring_signed_area(scaled))
    return sq_meters / 10000.0

def check_precision(coords):
    low_prec = 0
    for c in coords:
        lon_str = str(c[0]).split(".")
        lat_str = str(c[1]).split(".")
        if len(lon_str) < 2 or len(lon_str[1]) < 6 or len(lat_str) < 2 or len(lat_str[1]) < 6:
            low_prec += 1
    return low_prec

def segments_intersect(p1, p2, p3, p4):
    def ccw(a, b, c):
        return (c[1] - a[1]) * (b[0] - a[0]) > (b[1] - a[1]) * (c[0] - a[0])
    if p1 == p3 or p1 == p4 or p2 == p3 or p2 == p4:
        return False
    return (ccw(p1, p3, p4) != ccw(p2, p3, p4)) and (ccw(p1, p2, p3) != ccw(p1, p2, p4))

def has_self_intersection(coords):
    n = len(coords) - 1
    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            if segments_intersect(coords[i], coords[i + 1], coords[j], coords[j + 1]):
                return True
    return False

def validate_geojson(filepath):
    with open(filepath, "r", encoding="utf-8-sig") as f:
        data = json.load(f)

    issues = []
    warnings = []
    features = data.get("features", []) if data.get("type") == "FeatureCollection" else [data]

    if "crs" in data:
        issues.append("CRITICAL [RFC-7946]: Explicit 'crs' member found. EU TRACES NT rejects non-WGS84/CRS84 explicit headers.")

    for idx, feat in enumerate(features, 1):
        geom = feat.get("geometry", {})
        gtype = geom.get("type")
        coords = geom.get("coordinates", [])

        if gtype == "Point":
            if len(coords) < 2 or not (-180 <= coords[0] <= 180 and -90 <= coords[1] <= 90):
                issues.append(f"Feature #{idx}: Invalid WGS84 Point coordinates.")
            if check_precision([coords]) > 0:
                warnings.append(f"Feature #{idx}: Point has <6 decimal places (~11cm EU precision standard).")
            warnings.append(f"Feature #{idx}: Point geometry permitted ONLY if plot area <= 4.0 hectares.")

        elif gtype in ("Polygon", "MultiPolygon"):
            polys = [coords] if gtype == "Polygon" else coords
            for p_i, poly in enumerate(polys, 1):
                exterior = poly[0]
                if exterior[0] != exterior[-1]:
                    issues.append(f"Feature #{idx} Poly #{p_i}: Unclosed linear ring (first != last coordinate).")
                if ring_signed_area(exterior) <= 0:
                    issues.append(f"Feature #{idx} Poly #{p_i}: Clockwise winding detected. TRACES NT requires Counter-Clockwise (RFC 7946).")
                if has_self_intersection(exterior):
                    issues.append(f"Feature #{idx} Poly #{p_i}: Self-intersecting bowtie topology (will trigger TRACES NT HTTP 400 error).")
                ha = approx_hectares(exterior)
                if ha <= 4.0:
                    warnings.append(f"Feature #{idx} Poly #{p_i}: Area is ~{ha:.2f} ha (<=4ha allows Point simplification).")
                if check_precision(exterior) > 0:
                    warnings.append(f"Feature #{idx} Poly #{p_i}: Coordinates contain <6 decimal places.")
        else:
            issues.append(f"Feature #{idx}: Unsupported geometry type '{gtype}' for EUDR.")

    print("=" * 64)
    print(f"EUDR / TRACES NT GEOJSON PRE-FLIGHT REPORT | {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
    print(f"File: {os.path.basename(filepath)} | Features Checked: {len(features)}")
    print("=" * 64)

    if not issues and not warnings:
        print("[PASS] Zero TRACES NT schema or topology blockers detected.")
    else:
        for err in issues:
            print(f"[BLOCKER] {err}")
        for warn in warnings:
            print(f"[NOTICE]  {warn}")

    print("-" * 64)
    if issues:
        print("AUTOMATED TOPOLOGY REPAIR & EUDR DUE DILIGENCE DOSSIER:")
        print(f"-> Auto-fix winding, strip self-intersections & generate PDF certificate:")
        print(f"   {CHECKOUT_URL}")
        print(f"-> Freight Forwarder / SVLK Batch API (>20 plots): {PARTNER_CONTACT}")
    print("=" * 64)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python eudr_preflight.py <path_to_file.geojson>")
        sys.exit(1)
    validate_geojson(sys.argv[1])


