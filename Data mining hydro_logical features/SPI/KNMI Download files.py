# i want to downloda 10k fils, there is a limit of 1k per hour on my api calls, so i need to do it in a loop with a sleep timer
# The file that has the list of files is knmi_all_files.json
import json
import os
import time
import requests
import logging
from datetime import timedelta

# ---------------- CONFIG ---------------- #

API_KEY = os.environ.get("KNMI_API_KEY")
if not API_KEY:
    raise ValueError("Set KNMI_API_KEY environment variable")

BASE_URL = "https://api.dataplatform.knmi.nl/open-data/v1"
DATASET_NAME = "Rd1"
DATASET_VERSION = "5"

DOWNLOAD_DIR = "downloads"
SLEEP_SECONDS = 2.2
RETRIES = 3

HEADERS = {"Authorization": API_KEY}

os.makedirs(DOWNLOAD_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s — %(levelname)s — %(message)s"
)
logger = logging.getLogger(__name__)

FAILED_LOG = "failed_downloads.txt"

# ---------------- FUNCTIONS ---------------- #

def get_download_url(filename):
    url = (
        f"{BASE_URL}/datasets/{DATASET_NAME}/versions/"
        f"{DATASET_VERSION}/files/{filename}/url"
    )

    for attempt in range(RETRIES):
        try:
            resp = requests.get(url, headers=HEADERS)
            resp.raise_for_status()
            return resp.json()["temporaryDownloadUrl"]

        except Exception as e:
            logger.warning(f"Retry {attempt+1}/{RETRIES} getting URL: {e}")
            time.sleep(10)

    raise RuntimeError("Could not retrieve download URL")


def download_file(download_url, out_path):
    for attempt in range(RETRIES):
        try:
            with requests.get(download_url, stream=True) as r:
                r.raise_for_status()

                with open(out_path, "wb") as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
            return

        except Exception as e:
            logger.warning(f"Retry {attempt+1}/{RETRIES} downloading file: {e}")
            time.sleep(10)

    raise RuntimeError("Download failed")


# ---------------- MAIN ---------------- #

def main():

    with open("knmi_all_files.json") as f:
        files = json.load(f)

    total_files = len(files)
    logger.info(f"Starting download of {total_files} files")

    start_time = time.time()
    downloaded = 0

    for i, file_info in enumerate(files, start=1):

        filename = file_info["filename"]
        out_path = os.path.join(DOWNLOAD_DIR, filename)

        if os.path.exists(out_path):
            continue

        try:
            download_url = get_download_url(filename)
            download_file(download_url, out_path)

            downloaded += 1

        except Exception as e:
            logger.error(f"[{i}/{total_files}] FAILED: {filename} — {e}")

            with open(FAILED_LOG, "a") as fail_file:
                fail_file.write(filename + "\n")

            continue  # <-- VERY important

        # -------- Progress Tracking -------- #

        elapsed = time.time() - start_time
        avg_time = elapsed / max(downloaded, 1)

        remaining_files = total_files - i
        eta_seconds = remaining_files * avg_time
        eta = str(timedelta(seconds=int(eta_seconds)))

        logger.info(
            f"[{i}/{total_files}] Downloaded | "
            f"Avg/file: {avg_time:.2f}s | ETA: {eta}"
        )

        time.sleep(SLEEP_SECONDS)

    total_runtime = str(timedelta(seconds=int(time.time() - start_time)))

    logger.info("----------- DONE -----------")
    logger.info(f"Downloaded: {downloaded}")
    logger.info(f"Runtime: {total_runtime}")
    logger.info(f"Failed files logged to: {FAILED_LOG}")


if __name__ == "__main__":
    main()
