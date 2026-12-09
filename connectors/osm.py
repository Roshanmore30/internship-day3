# Day 3 - OSM Connector
# Bounding Box = Rectangle for one city (South, West, North, East)
# Category -> OSM Tag mapping

import requests
import time
import json
import os

OVERPASS_URL = "https://overpass.kumi.systems/api/interpreter"
ATTRIBUTION = "© OpenStreetMap contributors"

CITY_BOUNDS = {
    "Pune": (18.40, 73.70, 18.65, 73.95),
    "Goa": (14.80, 73.70, 15.80, 74.30),
}

# amenity = fixed OSM key for facilities, cafe/school = value
CATEGORY_TAGS = {
    "cafe": "amenity=cafe",
    "hospital": "amenity=hospital",
    "school": "amenity=school",
    "restaurant": "amenity=restaurant",
    "pharmacy": "amenity=pharmacy",
}

def load_fixture(city, category):
    # Fixture A = Pune cafe (3), Fixture B = Goa hospital (2)
    # Change city -> correct fixture loads automatically
    if city == "Pune" and category == "cafe":
        path = "data/fixtures/pune_cafe.json"
    elif city == "Goa" and category == "hospital":
        path = "data/fixtures/goa_hospital.json"
    else:
        return []
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return json.load(f)

def fetch(city, category, limit=5):
    # 1. Get box and tag
    south, west, north, east = CITY_BOUNDS[city]
    tag = CATEGORY_TAGS[category]
    key, value = tag.split("=")

    # 2. Build Overpass bounded query
    # nwr = node + way + relation together
    query = f"""
    [out:json][timeout:25];
    nwr["{key}"="{value}"]({south},{west},{north},{east});
    out center;
    """

    # 3. Call API with timeout, handle 429/5xx with 1 controlled retry
    # Python timeout 30 > Overpass timeout 25, so we wait for OSM to finish
    for attempt in range(2):
        try:
            resp = requests.post(OVERPASS_URL, data={"data": query}, timeout=30)
            resp.raise_for_status()
            break
        except requests.exceptions.HTTPError:
            if resp.status_code in (429, 500, 502, 503) and attempt == 0:
                print(f"Got {resp.status_code}, waiting 5 sec before 1 retry...")
                time.sleep(5)
                continue
            print(f"Failed after retry with {resp.status_code}, using saved fixture, no fake data")
            return load_fixture(city, category)

    data = resp.json()
    print("DEBUG raw elements:", len(data.get("elements", [])), "remark:", data.get("remark"))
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