import json
import subprocess
import socket
import time
from urllib.request import urlopen

from config.config import APPIUM_SERVER_URL


def start_appium_server():
    """Start an isolated loopback Appium server; wait for readiness."""
    # Refuse to attach to a server owned by another local process.
    # This preflight reduces port-collision risk; the child is still checked
    # during readiness polling because it cannot eliminate startup races.
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            listener.bind(("127.0.0.1", 4723))
    except OSError as error:
        raise RuntimeError("Cannot start isolated Appium server on port 4723") from error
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
                    payload = json.load(response)
                    value = payload.get("value") if isinstance(payload, dict) else None
                    if isinstance(value, dict) and value.get("ready") is True:
                        if process.poll() is not None:
                            raise RuntimeError("Appium exited during startup")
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
