from appium.webdriver.common.appiumby import AppiumBy
from pages.base_page import BasePage

class SearchPage(BasePage):
    SEARCH = (AppiumBy.ID, "org.wikipedia.alpha:id/search_src_text")
    CLEAR = (AppiumBy.ACCESSIBILITY_ID, "Clear query")

    def search_for_text(self, text):
        self.click_element(*self.SEARCH)
        field = self.get_element(*self.SEARCH)
        field.clear()
        field.send_keys(text)
        self.wait_for_query(text)

    def clear_search(self):
        self.click_element(*self.CLEAR)
        self.wait_for_query("")

    def wait_for_query(self, expected):
        self.wait.until(lambda driver: driver.find_element(*self.SEARCH).get_attribute("text") == expected,
                        message=f"Search field did not show expected query: {expected!r}")
