import requests
import os
import json
import time

API_KEY = os.environ.get("KNMI_API_KEY")
if not API_KEY:
    raise ValueError("Please set the KNMI_API_KEY environment variable")

BASE_URL = "https://api.dataplatform.knmi.nl/open-data/v1"
dataset_name = "Rd1"
dataset_version = "5"

headers = {"Authorization": API_KEY}

all_files = []
next_token = None
page_counter = 0

while True:
    page_counter += 1
    print(f"Fetching page {page_counter}...")

    params = {
        "maxKeys": 1000,
        "sorting": "asc",
        "orderBy": "filename",
        "begin": "INTER_OPER_R___RD1_____L3__20000101",
        "end":   "INTER_OPER_R___RD1_____L3__20251231"
    }



    if next_token:
        params["nextPageToken"] = next_token

    resp = requests.get(
        f"{BASE_URL}/datasets/{dataset_name}/versions/{dataset_version}/files",
        headers=headers,
        params=params
    )

    if resp.status_code == 429:
        print("Quota exceeded — sleeping 10 minutes...")
        time.sleep(600)
        continue

    if resp.status_code != 200:
        print(f"Error: {resp.status_code} - {resp.text}")
        break

    data = resp.json()
    files = data.get("files", [])
    all_files.extend(files)

    print(f"Total collected so far: {len(all_files)}")

    next_token = data.get("nextPageToken")
    if not next_token:
        break


print(f"\nFINAL TOTAL FILES: {len(all_files)}")

with open("knmi_all_files(new).json", "w") as f:
    json.dump(all_files, f, indent=2)

print("Saved to knmi_all_files(new).json")

print(all_files[0]["filename"])
print(all_files[-1]["filename"])
