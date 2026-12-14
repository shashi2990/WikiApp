import json
import subprocess
import time
from urllib.request import urlopen

from config.config import APPIUM_SERVER_URL


def start_appium_server():
    """Start an isolated loopback Appium server; wait for readiness."""
    process = subprocess.Popen(
        ["appium", "--address", "127.0.0.1", "--port", "4723"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    deadline = time.monotonic() + 30
    try:
        while time.monotonic() < deadline:
            if process.poll() is not None:
                raise RuntimeError("Appium exited during startup")
            try:
                with urlopen(APPIUM_SERVER_URL + "/status", timeout=1) as response:
                    if json.load(response).get("value", {}).get("ready") is True:
                        return process
            except (OSError, ValueError):
                pass
            time.sleep(0.5)
        raise TimeoutError("Appium did not become ready within 30 seconds")
    except BaseException:
        stop_appium_server(process)
        raise


def stop_appium_server(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)
