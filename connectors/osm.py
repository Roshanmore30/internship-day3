# Day 3 - OSM Connector
# Bounding Box = Rectangle for one city (South, West, North, East)
# Category -> OSM Tag mapping

import requests
import time
import json
import os

OVERPASS_URL = "https://overpass.kumi.systems/api/interpreter"
ATTRIBUTION = "© OpenStreetMap contributors"

# Pilot cities - Configured Bounding Boxes [south, west, north, east]
BBOX = {
    "Pune": [18.44, 73.74, 18.60, 73.98],
    "Goa": [15.20, 73.70, 15.70, 74.10],
}

# Category -> Documented OSM Tags
# Docs: https://wiki.openstreetmap.org/wiki/Map_features
CATEGORY_TAGS = {
    "cafe": {"amenity": "cafe"},
    "hospital": {"amenity": "hospital"},
    "restaurant": {"amenity": "restaurant"},
    "pharmacy": {"amenity": "pharmacy"},
}

def load_fixture(city, category):
    # Fixture A = Pune cafe (3), Fixture B = Goa hospital (2)
    if city == "Pune" and category == "cafe":
        path = "data/fixtures/pune_cafe.json"
    elif city == "Goa" and category == "hospital":
        path = "data/fixtures/goa_hospital.json"
    else:
        return []
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def fetch(city, category, limit=5):
    # 1. Get box and tag - FIXED: tag is dict, not string
    south, west, north, east = BBOX.get(city, BBOX["Pune"])
    tag_dict = CATEGORY_TAGS.get(category, {"amenity": category})
    key, value = list(tag_dict.items())[0]

    # 2. Build Overpass bounded query
    query = f"""
    [out:json][timeout:25];
    nwr["{key}"="{value}"]({south},{west},{north},{east});
    out center;
    """

    # 3. Call API with timeout, handle 429/5xx with 1 controlled retry
    resp = None
    for attempt in range(3):
        try:
            resp = requests.post(OVERPASS_URL, data={"data": query}, timeout=20)
            if resp.status_code in (429, 500, 502, 503) and attempt == 0:
                print(f"Got {resp.status_code}, waiting 5 sec before 1 retry...")
                time.sleep(5)
                continue
            if resp.status_code != 200:
                print(f"Failed after retry with {resp.status_code}, using saved fixture, no fake data")
                return load_fixture(city, category)
            break
        except requests.exceptions.Timeout:
            if attempt == 0:
                print("Timeout, waiting 5 sec before 1 retry...")
                time.sleep(5)
                continue
            print("Timeout after retry, using saved fixture, no fake data")
            return load_fixture(city, category)
        except requests.exceptions.RequestException as e:
            print(f"Request failed {e}, using saved fixture, no fake data")
            return load_fixture(city, category)

    # 4. Safe JSON parse - FIXED: empty body crash
    try:
        data = resp.json()
    except Exception:
        print(f"Bad JSON / empty response ({resp.status_code}), using saved fixture, no fake data")
        return load_fixture(city, category)

    results = []
    for el in data.get("elements", [])[:limit]:  # cap at limit
        results.append({
            "source_id": el.get("id"),
            "type": el.get("type"),
            "lat": el.get("lat") or el.get("center", {}).get("lat"),
            "lon": el.get("lon") or el.get("center", {}).get("lon"),
            "tags": el.get("tags", {}),
            "attribution": ATTRIBUTION,
            "city": city,
            "category": category,
        })

    # If live gave 0, still use fixture so demo never empty
    if not results:
        print("Live returned 0, using saved fixture, no fake data")
        return load_fixture(city, category)[:limit]

    return results

if __name__ == "__main__":
    print("=== Demo 1: Pune cafe ===")
    pune = fetch("Pune", "cafe", 3)
    print(f"Count: {len(pune)}")
    for r in pune:
        print(r.get("source_id"), r.get("tags", {}).get("name"), r.get("attribution"))

    print("\n=== Demo 2: Change city to Goa hospital ===")
    goa = fetch("Goa", "hospital", 2)
    print(f"Count: {len(goa)}")
    for r in goa:
        print(r.get("source_id"), r.get("tags", {}).get("name"), r.get("attribution"))