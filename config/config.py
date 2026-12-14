import os

DEVICE_NAME = os.environ.get("APPIUM_DEVICE_NAME", "Android")
PLATFORM_NAME = "Android"
APP_ACTIVITY = "org.wikipedia.main.MainActivity"
APP_PACKAGE = "org.wikipedia.alpha"
AUTOMATION_NAME = "UiAutomator2"
APPIUM_SERVER_URL = "http://127.0.0.1:4723"
TIMEOUT = 30
