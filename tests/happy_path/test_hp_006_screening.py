import os
import re
import pytest
from playwright.sync_api import expect
from pages.screening.screeningPage import ScreeningPage
from pages.homePage import HomePage
pytestmark = [pytest.mark.ui, pytest.mark.happy_path]

def test_hp_006_single_screening(readonly_page, base_url):
    name = os.getenv('SCREENING_TEST_NAME')
    if os.getenv('SCREENING_ALLOW_ANALYZE') != '1' or not name:
        pytest.skip('Approved SCREENING_TEST_NAME and SCREENING_ALLOW_ANALYZE=1 required')
    view = ScreeningPage(readonly_page)
    view.open(base_url)
    view.switch_single()
    view.individual_radio.check()
    view.analyze(name, ongoing=False)
    expect(view.page.get_by_text(re.compile(r'Showing \d+ matches for', re.I))).to_be_visible(timeout=60000)
    for tab in view.RESULT_TABS:
        expect(view.result_tab(tab)).to_be_visible()
    HomePage(view.page).logout()
