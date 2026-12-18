from unittest.mock import Mock
import pytest
from pages.search_page import SearchPage

@pytest.mark.parametrize("query", ["New York", "Python", "São Paulo"])
def test_search_replaces_existing_text(query):
    page = SearchPage(Mock())
    page.click_element = Mock()
    page.get_element = Mock()
    page.wait_for_query = Mock()
    field = page.get_element.return_value
    page.search_for_text(query)
    page.click_element.assert_called_once_with(*page.SEARCH)
    field.clear.assert_called_once_with()
    field.send_keys.assert_called_once_with(query)
    page.wait_for_query.assert_called_once_with(query)

def test_clear_search_checks_empty_query():
    page = SearchPage(Mock())
    page.click_element = Mock()
    page.wait_for_query = Mock()
    page.clear_search()
    page.click_element.assert_called_once_with(*page.CLEAR)
    page.wait_for_query.assert_called_once_with("")
