import pytest
from playwright.sync_api import expect
from pages.screening.screeningDailyPage import ScreeningDailyPage
from pages.login.loginPage import LoginPage
import os
import re

@pytest.fixture
def daily(page, base_url):
    email, password = os.getenv("TEST_EMAIL"), os.getenv("TEST_PASSWORD")
    if not email or not password:
        pytest.skip("Set TEST_EMAIL and TEST_PASSWORD")
    login = LoginPage(page)
    login.open(base_url)
    login.enter_email(email)
    login.enter_password(password)
    login.click_login()
    expect(page).to_have_url(re.compile(r".*/nolimit/app/home/?$"), timeout=60000)
    obj = ScreeningDailyPage(page)
    obj.open(base_url)
    obj.open_daily()
    return obj

@pytest.mark.ui
class TestExistingDailySearch:
    @pytest.mark.parametrize("mode", ["full_name", "partial_name", "profile_id"])
    @pytest.mark.parametrize("submit", ["enter", "click"])
    @pytest.mark.xfail(
        reason="Known Daily Screening defect: submitted searches do not filter records",
        strict=True
    )
    def test_positive_existing_daily_search(self, daily, mode, submit):
        before = daily.collect_daily_records(refresh=False)
        if len(before) < 2:
            pytest.skip("Need at least two existing records")
        for pid, name in before.items():
            term = pid if mode == "profile_id" else name if mode == "full_name" else name[:max(1, len(name)//2)]
            expected = {k:v for k,v in before.items() if term.casefold() in v.casefold() or term.casefold() in k.casefold()}
            if 0 < len(expected) < len(before):
                break
        else:
            pytest.skip("No selective search term available")
        daily.search_daily_records(term, submit=submit)
        expect(daily.daily_record_rows).to_have_count(len(expected), timeout=15000)
        daily.assert_result_count(len(expected))
        assert daily.collect_daily_records(refresh=False) == expected
        daily.clear_daily_search()
        expect(daily.daily_record_rows).to_have_count(len(before), timeout=15000)
        assert daily.collect_daily_records(refresh=False) == before

    def test_negative_typing_without_submission_does_not_filter(self, daily):
        before = daily.collect_daily_records(refresh=False)
        daily.daily_search_input.fill("ZZZZ999999")
        expect(daily.daily_search_input).to_have_value("ZZZZ999999")
        # Observe across a short interval to detect unintended debounce filtering.
        for _ in range(4):
            daily.page.wait_for_timeout(500)
            assert daily.collect_daily_records(refresh=False) == before

    @pytest.mark.xfail(
        reason="Known Daily Screening defect: submitted searches do not filter records",
        strict=True
    )
    @pytest.mark.parametrize("submit", ["enter", "click"])
    def test_negative_nonexistent_daily_search(self, daily, submit):
        import uuid
        daily.search_daily_records("ZZZZ" + uuid.uuid4().hex, submit=submit)
        expect(daily.daily_record_rows).to_have_count(0, timeout=15000)
        daily.assert_result_count(0)
        expect(daily.daily_empty_state).to_be_visible()
