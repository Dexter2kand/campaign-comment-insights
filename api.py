from fastapi import FastAPI
from pathlib import Path
from threading import Lock
from datetime import datetime
import subprocess
import shutil
import sys

app = FastAPI(
    title="Campaign Intelligence API",
    version="1.1.0"
)

BASE_DIR = Path(__file__).resolve().parent

INCOMING = BASE_DIR / "incoming"
PROCESSED = BASE_DIR / "processed"
FAILED = BASE_DIR / "failed"

PROCESS_LOCK = Lock()

REQUIRED_FILES = {
    "products.csv",
    "campaigns.csv",
    "posts.csv",
    "comments.csv"
}

for folder in [INCOMING, PROCESSED, FAILED]:
    folder.mkdir(exist_ok=True)


@app.get("/health")
def health():
    return {
        "status": "online",
        "service": "Campaign Intelligence API"
    }


@app.post("/process")
def process_campaign():

    with PROCESS_LOCK:

        deliveries = sorted([
            folder for folder in INCOMING.iterdir()
            if folder.is_dir()
            and REQUIRED_FILES.issubset({
                f.name for f in folder.iterdir()
                if f.is_file()
            })
        ])

        if not deliveries:
            return {
                "status": "no_new_data",
                "exit_code": 0,
                "message": "No new deliveries found",
                "output": "",
                "errors": ""
            }

        results = []
        outputs = []
        errors = []

        for delivery in deliveries:

            result = subprocess.run(
                [
                    sys.executable,
                    str(BASE_DIR / "main.py"),
                    "--delivery",
                    str(delivery)
                ],
                cwd=BASE_DIR,
                capture_output=True,
                text=True
            )

            success = result.returncode == 0

            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S_%f"
            )

            destination = (
                PROCESSED if success else FAILED
            )

            shutil.move(
                str(delivery),
                str(
                    destination /
                    f"{delivery.name}_{timestamp}"
                )
            )

            results.append({
                "delivery": delivery.name,
                "status": "success" if success else "error",
                "exit_code": result.returncode
            })

            outputs.append(result.stdout)
            errors.append(result.stderr)

        all_success = all(
            item["exit_code"] == 0
            for item in results
        )

        return {
            "status": "success" if all_success else "error",
            "exit_code": 0 if all_success else 1,
            "deliveries_processed": len(results),
            "results": results,
            "output": "\n".join(outputs),
            "errors": "\n".join(errors)
        }