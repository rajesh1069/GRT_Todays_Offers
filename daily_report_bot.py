
# ==========================================
# Project: GRT Daily Offers Capture Bot
# Author: Rajagopal
# Course: Generative AI - Day 3
# ==========================================

import pyautogui as pg
import pyperclip
import time
import json
import sys
import shutil

from datetime import datetime
from pathlib import Path


# Configuration

pg.FAILSAFE = True
pg.PAUSE = 0.5

WEBSITE = "https://www.grtjewels.com"

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
DOWNLOAD_DIR = Path.home() / "Downloads"
CONFIG_FILE = BASE_DIR / "grt_coordinates.json"

OUTPUT_DIR.mkdir(exist_ok=True)


# Function 1: Open Chrome

def open_chrome():

    print("[INFO] Opening GRT Jewellers website...")

    pg.hotkey("win", "r")
    time.sleep(2)

    pg.write(
        f'chrome --new-window "{WEBSITE}"',
        interval=0.03
    )

    pg.press("enter")
    time.sleep(15)

    pg.hotkey("win", "up")
    pg.hotkey("ctrl", "0")
    pg.hotkey("ctrl", "home")

    time.sleep(3)


# Function 2: Calibrate Offers tab

def calibrate():

    print("[INFO] Starting calibration...")

    open_chrome()

    print("[ACTION] Move your mouse over the Offers tab.")
    print("[INFO] You have 15 seconds.")

    time.sleep(15)

    x, y = pg.position()

    config = {
        "offers_x": x,
        "offers_y": y,
        "screen_size": list(pg.size())
    }

    CONFIG_FILE.write_text(
        json.dumps(config, indent=4),
        encoding="utf-8"
    )

    print(f"[SUCCESS] Offers coordinates: {x}, {y}")
    print("[SUCCESS] Calibration completed.")


# Function 3: Navigate to Offers page

def open_offers():

    if not CONFIG_FILE.exists():

        raise RuntimeError(
            "Run daily_report_bot.py --calibrate first."
        )

    config = json.loads(
        CONFIG_FILE.read_text(encoding="utf-8")
    )

    if config["screen_size"] != list(pg.size()):

        raise RuntimeError(
            "Screen resolution changed. Recalibrate."
        )

    print("[INFO] Opening Offers tab...")

    pg.moveTo(
        config["offers_x"],
        config["offers_y"],
        duration=1
    )

    pg.click()
    time.sleep(12)

    # Read the current browser URL

    pg.hotkey("ctrl", "l")
    pg.hotkey("ctrl", "c")

    time.sleep(1)

    page_url = pyperclip.paste().strip()

    pg.press("esc")

    print(f"[INFO] Current page: {page_url}")

    if "grtjewels.com" not in page_url.lower():

        raise RuntimeError(
            "Unexpected website detected."
        )

    # Scroll to load additional page content

    print("[INFO] Loading page content...")

    for i in range(10):

        pg.press("pagedown")
        time.sleep(1)

    pg.hotkey("ctrl", "end")
    time.sleep(3)

    pg.hotkey("ctrl", "home")
    time.sleep(3)


# Function 4: Capture full-page screenshot

def capture_full_page():

    print("[INFO] Capturing full-page screenshot...")

    if not DOWNLOAD_DIR.exists():

        raise RuntimeError(
            "Chrome Downloads folder not found."
        )

    # Record existing PNG files

    existing_files = {
        file.name: file.stat().st_mtime_ns
        for file in DOWNLOAD_DIR.glob("*.png")
    }

    # Open Chrome Developer Tools

    pg.hotkey("ctrl", "shift", "i")
    time.sleep(4)

    # Open Developer Tools command menu

    pg.hotkey("ctrl", "shift", "p")
    time.sleep(2)

    # Execute full-page screenshot command

    pg.write(
        "Capture full size screenshot",
        interval=0.08
    )

    time.sleep(2)
    pg.press("enter")

    # Wait for the screenshot download

    print("[INFO] Waiting for screenshot download...")

    for attempt in range(60):

        new_files = [
            file
            for file in DOWNLOAD_DIR.glob("*.png")
            if file.name not in existing_files
            or file.stat().st_mtime_ns
            != existing_files[file.name]
        ]

        if new_files:

            latest_file = max(
                new_files,
                key=lambda file: file.stat().st_mtime
            )

            time.sleep(2)

            return latest_file

        time.sleep(1)

    raise RuntimeError(
        "Screenshot download not detected."
    )


# Function 5: Save today's offers

def save_screenshot(downloaded_file):

    now = datetime.now()

    current_date = now.strftime("%Y-%m-%d")

    filename = (
        f"GRT_Todays_Offers_{current_date}.png"
    )

    destination = OUTPUT_DIR / filename

    # Avoid overwriting an existing screenshot

    if destination.exists():

        timestamp = now.strftime("%H-%M-%S")

        destination = OUTPUT_DIR / (
            f"GRT_Todays_Offers_"
            f"{current_date}_{timestamp}.png"
        )

    shutil.move(
        str(downloaded_file),
        str(destination)
    )

    print(f"[SUCCESS] Screenshot saved: {destination}")

    return destination


# Main automation

def main():

    print("=" * 50)
    print("GRT DAILY OFFERS CAPTURE BOT")
    print("=" * 50)

    try:

        open_chrome()

        open_offers()

        downloaded_file = capture_full_page()

        saved_file = save_screenshot(downloaded_file)

        print("\n" + "=" * 50)
        print("AUTOMATION COMPLETED SUCCESSFULLY")
        print("=" * 50)

        print(f"Captured at: {datetime.now()}")
        print(f"Output file: {saved_file}")

    except pg.FailSafeException:

        print("[STOPPED] Emergency stop activated.")

    except Exception as error:

        print(f"[ERROR] {error}")
        print("Automation stopped. Check the screen.")


# Program entry point

if __name__ == "__main__":

    if "--calibrate" in sys.argv:

        calibrate()

    else:

        main()
