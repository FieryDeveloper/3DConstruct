"""Download Google Scanned Objects from Gazebo Fuel into data/raw/gso/<name>/."""
import json
import os
import sys
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

API = "https://fuel.gazebosim.org/1.0"
OWNER = "GoogleResearch"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "raw", "gso")


def list_models():
    names, page = [], 1
    while True:
        url = f"{API}/{OWNER}/models?page={page}&per_page=100"
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                batch = json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                break
            raise
        if not batch:
            break
        names += [m["name"] for m in batch]
        page += 1
    return sorted(set(names))


def fetch(name):
    dest = os.path.join(OUT, name)
    if os.path.exists(os.path.join(dest, ".done")):
        return name, "skip"
    url = f"{API}/{OWNER}/models/{urllib.parse.quote(name)}.zip"
    tmp = dest + ".zip"
    for attempt in range(3):
        try:
            urllib.request.urlretrieve(url, tmp)
            os.makedirs(dest, exist_ok=True)
            with zipfile.ZipFile(tmp) as z:
                z.extractall(dest)
            os.remove(tmp)
            open(os.path.join(dest, ".done"), "w").close()
            return name, "ok"
        except Exception as e:  # noqa: BLE001
            err = e
    return name, f"FAIL {err}"


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    names = list_models()
    print(f"{len(names)} models listed", flush=True)
    with open(os.path.join(OUT, "_all_ids.txt"), "w") as f:
        f.write("\n".join(names) + "\n")
    if "--ids" in sys.argv:
        names = open(sys.argv[sys.argv.index("--ids") + 1]).read().split()
    with ThreadPoolExecutor(8) as ex:
        for i, (n, s) in enumerate(ex.map(fetch, names)):
            print(i, n, s, flush=True)
    print("GSO_DONE", flush=True)
