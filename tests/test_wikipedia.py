import time
import pytest
from driver.appium_server import start_appium_server, stop_appium_server
from driver.driver_factory import DriverFactory
from pages.home_page import HomePage
from pages.search_page import SearchPage
from pages.settings_page import SettingsPage


@pytest.fixture(scope="function")
def setup():
    server = start_appium_server()
    driver = None
    try:
        driver = DriverFactory.get_driver()
        yield driver
    finally:
        try:
            if driver is not None:
                driver.quit()
        finally:
            stop_appium_server(server)


def test_home_page_navigation(setup):
    page = HomePage(setup)
    page.scroll_and_click_icons()
    time.sleep(5)
    page.scroll_back_up()
    time.sleep(2)


@pytest.mark.parametrize("query", ["New York", "Python", "São Paulo"])
def test_search_functionality(setup, query):
    page = SearchPage(setup)
    page.search_for_text(query)
    page.clear_search()


def test_settings_toggle(setup):
    SettingsPage(setup).toggle_switches()
    time.sleep(5)
