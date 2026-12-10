from config.tenant_loader import tenant_text, tenant_data
import re
import uuid

from datetime import date, timedelta

import pytest

from playwright.sync_api import expect

from pages.settings.activityLogsPage import (
    ActivityLogsPage,
)

from .settings_test_data import (
    ACTIVITY_LOG_TEST_CLIENT_ID,
    ACTIVITY_LOG_MAX_SEARCH_PAGES,
)


pytestmark = [
    pytest.mark.ui,
    pytest.mark.readonly,
]


# ======================================================
# Fixtures
# ======================================================

@pytest.fixture
def activity(readonly_page, review_origin):

    obj = ActivityLogsPage(
        readonly_page,
        review_origin,
    )

    obj.open()
    obj.require_records()

    return obj


@pytest.fixture
def existing_client_id(activity):

    configured = ACTIVITY_LOG_TEST_CLIENT_ID.strip()

    if configured:
        return configured

    client_id = activity.find_existing_client_id(
        max_pages=ACTIVITY_LOG_MAX_SEARCH_PAGES
    )

    if not client_id:
        pytest.skip(
            "No usable Client ID found."
        )

    activity.open()
    activity.require_records()

    return client_id


@pytest.fixture
def existing_user(activity):

    records = activity.records()

    options = activity.user_options()

    for record in records:

        username = record["actioned_by"]

        if username in options:
            return username

    pytest.skip(
        "No current audit-log user found in the dropdown."
    )


@pytest.fixture
def latest_log_date(activity):

    record = activity.records()[0]

    return activity.parse_datetime(
        record["date_time"]
    ).date()


def unknown_search_value():

    return "QA-NO-MATCH-" + uuid.uuid4().hex

# ======================================================
# 1. Navigation
# ======================================================

# ======================================================
# 1. Navigation
# ======================================================

@pytest.mark.positive
class TestActivityLogsNavigation:

    def test_positive_activity_logs_sidebar_navigation(
        self,
        readonly_page,
        review_origin,
    ):

        obj = ActivityLogsPage(
            readonly_page,
            review_origin,
        )

        obj.open_from_sidebar()
        obj.assert_loaded()

    def test_positive_activity_logs_direct_navigation(
        self,
        readonly_page,
        review_origin,
    ):

        obj = ActivityLogsPage(
            readonly_page,
            review_origin,
        )

        obj.open()
        obj.assert_loaded()

    def test_positive_activity_logs_url(
        self,
        activity,
    ):

        expect(activity.page).to_have_url(
            re.compile(
                tenant_text(r".*/nolimit/app/activity-logs/?"
                r"(?:[?#].*)?$")
            )
        )

    def test_positive_activity_logs_reload(
        self,
        activity,
    ):

        activity.page.reload(
            wait_until="domcontentloaded"
        )

        activity.assert_loaded()
        activity.require_records()

    def test_positive_settings_expands_activity_logs(
        self,
        readonly_page,
        review_origin,
    ):

        obj = ActivityLogsPage(
            readonly_page,
            review_origin,
        )

        obj.collapse_settings()
        obj.expand_settings()

        expect(
            obj.activity_logs_link
        ).to_be_visible()

    def test_positive_settings_collapses_activity_logs(
        self,
        readonly_page,
        review_origin,
    ):

        obj = ActivityLogsPage(
            readonly_page,
            review_origin,
        )

        obj.expand_settings()
        obj.collapse_settings()

        expect(
            obj.activity_logs_link
        ).to_be_hidden()


# ======================================================
# 2. UI elements
# ======================================================

@pytest.mark.positive
class TestActivityLogsUI:

    def test_positive_activity_logs_heading(
        self,
        activity,
    ):

        expect(activity.heading).to_be_visible()

    def test_positive_activity_logs_description(
        self,
        activity,
    ):

        expect(activity.description).to_be_visible()

    def test_positive_activity_search_visible(
        self,
        activity,
    ):

        expect(activity.search_input).to_be_visible()

    def test_positive_activity_search_placeholder(
        self,
        activity,
    ):

        expect(
            activity.search_input
        ).to_have_attribute(
            "placeholder",
            activity.SEARCH_PLACEHOLDER,
        )

    def test_positive_activity_search_editable(
        self,
        activity,
    ):

        expect(activity.search_input).to_be_editable()

    def test_positive_activity_search_button(
        self,
        activity,
    ):

        expect(activity.search_button).to_be_visible()
        expect(activity.search_button).to_be_enabled()

    def test_positive_activity_search_icon(
        self,
        activity,
    ):

        expect(
            activity.search_button.locator(".fa-search")
        ).to_be_visible()

    def test_positive_activity_user_filter_placeholder(
        self,
        activity,
    ):

        expect(
            activity.user_filter_placeholder
        ).to_have_text("Filter by action user")

    def test_positive_activity_start_date_placeholder(
        self,
        activity,
    ):

        expect(activity.start_date).to_be_visible()

        expect(
            activity.start_date
        ).to_have_attribute(
            "placeholder",
            "Start Date",
        )

    def test_positive_activity_end_date_placeholder(
        self,
        activity,
    ):

        expect(activity.end_date).to_be_visible()

        expect(
            activity.end_date
        ).to_have_attribute(
            "placeholder",
            "End Date",
        )

    def test_positive_activity_calendar_icon(
        self,
        activity,
    ):

        expect(activity.calendar_icon).to_be_visible()

    def test_positive_activity_extract_button_and_icon(
        self,
        activity,
    ):

        expect(activity.extract_button).to_be_visible()
        expect(activity.extract_button).to_be_enabled()

        expect(
            activity.extract_button.locator(
                "i, svg, img"
            ).first
        ).to_be_visible()


# ======================================================
# 3. Search functionality
# ======================================================

class TestActivityLogsSearch:

    @pytest.mark.positive
    def test_positive_activity_search_by_client_id(
        self,
        activity,
        existing_client_id,
    ):

        activity.search(existing_client_id)

        activity.assert_client_id_results(
            existing_client_id
        )

    @pytest.mark.negative
    def test_negative_activity_unknown_search(
        self,
        activity,
    ):

        activity.search(unknown_search_value())

        activity.assert_empty()

    @pytest.mark.positive
    def test_positive_activity_clear_search_restores_records(
        self,
        activity,
    ):

        activity.search(unknown_search_value())
        activity.assert_empty()

        activity.clear_search()
        activity.require_records()

    @pytest.mark.positive
    def test_positive_activity_clear_search_button_visible(
        self,
        activity,
    ):

        activity.search_input.fill("QA Search")

        expect(
            activity.clear_search_button
        ).to_be_visible()

    @pytest.mark.positive
    def test_positive_activity_clear_search_empties_input(
        self,
        activity,
    ):

        activity.search_input.fill("QA Search")

        activity.clear_search()

        expect(activity.search_input).to_have_value("")

    @pytest.mark.positive
    def test_positive_activity_clear_button_hidden_when_empty(
        self,
        activity,
    ):

        expect(activity.search_input).to_have_value("")

        expect(
            activity.clear_search_button
        ).to_be_hidden()

    @pytest.mark.negative
    def test_negative_activity_empty_search_no_change(
        self,
        activity,
    ):

        before = activity.row_ids()

        activity.search("")

        # Observe the table for an unintended change.

        for _ in range(4):

            activity.page.wait_for_timeout(250)

            assert activity.row_ids() == before

    @pytest.mark.negative
    def test_negative_activity_nonexistent_search_removes_rows(
        self,
        activity,
    ):

        activity.search(unknown_search_value())

        activity.assert_empty()

        expect(activity.rows).to_have_count(0)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "search_text",
        [
            " ",
            "   ",
            "日本語",
            "O'Reilly",
            "<review-not-html>",
            "a" * 256,
        ],
        ids=[
            "single-space",
            "multiple-spaces",
            "unicode",
            "apostrophe",
            "html-like-text",
            "long-input",
        ],
    )
    def test_negative_activity_search_input_plain_text(
        self,
        activity,
        search_text,
    ):

        activity.search_input.fill(search_text)

        expect(
            activity.search_input
        ).to_have_value(search_text)

        expect(
            activity.main.locator("review-not-html")
        ).to_have_count(0)

    @pytest.mark.positive
    def test_positive_activity_repeated_search(
        self,
        activity,
        existing_client_id,
    ):

        activity.search(unknown_search_value())
        activity.assert_empty()

        activity.search(existing_client_id)

        activity.assert_client_id_results(
            existing_client_id
        )

    @pytest.mark.negative
    def test_negative_activity_empty_state_hides_table(
        self,
        activity,
    ):

        activity.search(unknown_search_value())
        activity.assert_empty()

        expect(activity.table).to_be_hidden()

    @pytest.mark.negative
    def test_negative_activity_empty_state_hides_pagination(
        self,
        activity,
    ):

        activity.search(unknown_search_value())
        activity.assert_empty()

        expect(activity.pagination).to_be_hidden()

    @pytest.mark.positive
    def test_positive_activity_search_clear_button_hides_again(
        self,
        activity,
    ):

        activity.search_input.fill("QA Search")

        expect(
            activity.clear_search_button
        ).to_be_visible()

        activity.clear_search()

        expect(
            activity.clear_search_button
        ).to_be_hidden()


# ======================================================
# 4. User filtering
# ======================================================

@pytest.mark.positive
class TestActivityLogsUserFilter:

    def test_positive_activity_user_dropdown_opens(
        self,
        activity,
    ):

        activity.open_user_filter()

        expect(activity.dropdown).to_be_visible()

    def test_positive_activity_user_options_available(
        self,
        activity,
    ):

        options = activity.user_options()

        assert options

        assert all(
            option.strip()
            for option in options
        )

    def test_positive_activity_user_selection(
        self,
        activity,
        existing_user,
    ):

        activity.select_user(existing_user)

        expect(
            activity.selected_user
        ).to_have_text(existing_user)

    def test_positive_activity_user_filter_correct_records(
        self,
        activity,
        existing_user,
    ):

        activity.select_user(existing_user)

        activity.assert_user_results(existing_user)

    def test_positive_activity_clear_user_filter(
        self,
        activity,
        existing_user,
    ):

        activity.select_user(existing_user)

        activity.assert_user_results(existing_user)

        activity.clear_user_filter()

        expect(
            activity.user_filter_placeholder
        ).to_have_text("Filter by action user")

        activity.require_records()

    def test_positive_activity_user_filter_single_selection(
        self,
        activity,
        existing_user,
    ):

        activity.select_user(existing_user)

        expect(
            activity.selected_user
        ).to_have_count(1)

    def test_positive_activity_user_dropdown_closes(
        self,
        activity,
    ):

        activity.open_user_filter()

        activity.heading.click()

        expect(activity.dropdown).to_have_count(0)

    def test_positive_activity_user_filter_pagination(
        self,
        activity,
        existing_user,
    ):

        activity.select_user(existing_user)

        activity.assert_user_results(existing_user)

        if activity.next_button.is_disabled():

            pytest.skip(
                "Selected user has only one page of logs."
            )

        activity.go_next()

        activity.assert_user_results(existing_user)


# ======================================================
# 5. Date range
# ======================================================

class TestActivityLogsDateRange:

    @pytest.mark.positive
    def test_positive_activity_date_picker_opens(
        self,
        activity,
    ):

        activity.open_calendar()

        expect(activity.calendar).to_be_visible()

    @pytest.mark.positive
    def test_positive_activity_calendar_two_panels(
        self,
        activity,
    ):

        activity.open_calendar()

        expect(
            activity.calendar.locator(
                ".ant-picker-panel"
            )
        ).to_have_count(2)

    @pytest.mark.positive
    def test_positive_activity_calendar_closes(
        self,
        activity,
    ):

        activity.open_calendar()

        activity.close_calendar()

    @pytest.mark.positive
    def test_positive_activity_start_and_end_dates_editable(
        self,
        activity,
    ):

        expect(activity.start_date).to_be_editable()
        expect(activity.end_date).to_be_editable()

    @pytest.mark.positive
    @pytest.mark.boundary
    def test_positive_activity_same_day_date_range(
        self,
        activity,
        latest_log_date,
    ):

        activity.set_date_range(
            latest_log_date,
            latest_log_date,
        )

        activity.assert_date_results(
            latest_log_date,
            latest_log_date,
        )

    @pytest.mark.positive
    def test_positive_activity_multiple_day_date_range(
        self,
        activity,
        latest_log_date,
    ):

        start = latest_log_date - timedelta(days=7)

        activity.set_date_range(
            start,
            latest_log_date,
        )

        activity.assert_date_results(
            start,
            latest_log_date,
        )

    @pytest.mark.positive
    def test_positive_activity_future_dates_selectable(
        self,
        activity,
    ):

        start = date.today() + timedelta(days=2)

        end = start + timedelta(days=2)

        activity.set_date_range(start, end)

        expect(activity.start_date).to_have_value(
            start.isoformat()
        )

        expect(activity.end_date).to_have_value(
            end.isoformat()
        )

    @pytest.mark.negative
    def test_negative_activity_future_date_range_no_records(
        self,
        activity,
    ):

        start = date.today() + timedelta(days=30)

        end = start + timedelta(days=5)

        activity.set_date_range(start, end)

        activity.assert_empty()

    @pytest.mark.positive
    def test_positive_activity_clear_date_range(
        self,
        activity,
    ):

        start = date.today() + timedelta(days=30)

        end = start + timedelta(days=5)

        activity.set_date_range(start, end)
        activity.assert_empty()

        activity.clear_date_range()
        activity.require_records()

    @pytest.mark.positive
    def test_positive_activity_date_filter_pagination(
        self,
        activity,
        latest_log_date,
    ):

        start = latest_log_date - timedelta(days=30)

        activity.set_date_range(
            start,
            latest_log_date,
        )

        activity.assert_date_results(
            start,
            latest_log_date,
        )

        if activity.next_button.is_disabled():

            pytest.skip(
                "Selected date range has only one page."
            )

        activity.go_next()

        activity.assert_date_results(
            start,
            latest_log_date,
        )


# ======================================================
# 6. Combined filters
# ======================================================

class TestActivityLogsCombinedFilters:

    @pytest.mark.positive
    def test_positive_activity_user_and_date_filters(
        self,
        activity,
        existing_user,
    ):

        activity.select_user(existing_user)

        activity.assert_user_results(existing_user)

        record = activity.records()[0]

        log_date = activity.parse_datetime(
            record["date_time"]
        ).date()

        activity.set_date_range(
            log_date,
            log_date,
        )

        activity.assert_user_results(existing_user)

        activity.assert_date_results(
            log_date,
            log_date,
        )

    @pytest.mark.positive
    def test_positive_activity_client_id_and_user_filters(
        self,
        activity,
        existing_client_id,
    ):

        activity.search(existing_client_id)

        activity.assert_client_id_results(
            existing_client_id
        )

        username = activity.records()[0]["actioned_by"]

        if username not in activity.user_options():

            pytest.skip(
                "Audit user is not available in the filter."
            )

        activity.select_user(username)

        activity.assert_user_results(username)

        activity.assert_client_id_results(
            existing_client_id
        )

    @pytest.mark.positive
    def test_positive_activity_client_id_and_date_filters(
        self,
        activity,
        existing_client_id,
    ):

        activity.search(existing_client_id)

        activity.assert_client_id_results(
            existing_client_id
        )

        log_date = activity.parse_datetime(
            activity.records()[0]["date_time"]
        ).date()

        activity.set_date_range(
            log_date,
            log_date,
        )

        activity.assert_client_id_and_date_results(
            existing_client_id,
            log_date,
            log_date,
        )

    @pytest.mark.positive
    def test_positive_activity_all_filters_combined(
        self,
        activity,
        existing_client_id,
    ):

        activity.search(existing_client_id)

        activity.assert_client_id_results(
            existing_client_id
        )

        record = activity.records()[0]

        username = record["actioned_by"]

        if username not in activity.user_options():

            pytest.skip(
                "Audit user is not available in the filter."
            )

        log_date = activity.parse_datetime(
            record["date_time"]
        ).date()

        activity.select_user(username)

        activity.assert_user_results(username)

        activity.set_date_range(
            log_date,
            log_date,
        )

        activity.assert_client_id_results(
            existing_client_id
        )

        activity.assert_user_results(username)

        activity.assert_date_results(
            log_date,
            log_date,
        )

    @pytest.mark.negative
    def test_negative_activity_combined_filters_no_match(
        self,
        activity,
        existing_user,
    ):

        activity.select_user(existing_user)

        activity.assert_user_results(existing_user)

        activity.search(unknown_search_value())

        activity.assert_empty()


# ======================================================
# 7. Table and record validation
# ======================================================

@pytest.mark.positive
class TestActivityLogsTable:

    def test_positive_activity_table_visible(
        self,
        activity,
    ):

        expect(activity.table).to_be_visible()

    def test_positive_activity_table_headers(
        self,
        activity,
    ):

        activity.assert_headers()

    def test_positive_activity_table_has_records(
        self,
        activity,
    ):

        assert activity.row_count() > 0

    def test_positive_activity_unique_row_ids(
        self,
        activity,
    ):

        ids = activity.row_ids()

        assert all(ids)

        assert len(ids) == len(set(ids))

    def test_positive_activity_date_time_format(
        self,
        activity,
    ):

        for record in activity.records():

            parsed = activity.parse_datetime(
                record["date_time"]
            )

            assert parsed is not None

    def test_positive_activity_descending_date_order(
        self,
        activity,
    ):

        activity.assert_descending_dates()

    def test_positive_activity_client_id_displayed(
        self,
        activity,
    ):

        for record in activity.records():

            assert record["client_id"], (
                "Client ID should contain a value or N/A."
            )

    def test_positive_activity_actioned_by_displayed(
        self,
        activity,
    ):

        for record in activity.records():

            assert record["actioned_by"]

    def test_positive_activity_description_displayed(
        self,
        activity,
    ):

        for record in activity.records():

            assert record["description"]

    def test_positive_activity_type_displayed(
        self,
        activity,
    ):

        for record in activity.records():

            assert record["activity"]

    @pytest.mark.parametrize(
        "action,icon_class",
        [
            ("Create", "fa-file-plus"),
            ("Edit", "fa-file-edit"),
        ],
        ids=["create", "edit"],
    )
    def test_positive_activity_type_icon(
        self,
        activity,
        action,
        icon_class,
    ):

        matching_rows = [
            row
            for row in activity.rows.all()
            if activity.row_values(row)["activity"] == action
        ]

        if not matching_rows:

            pytest.skip(
                f"No {action} activities on the current page."
            )

        for row in matching_rows:

            expect(
                row.locator(f"i.{icon_class}")
            ).to_be_visible()

    def test_positive_activity_details_icons(
        self,
        activity,
    ):

        for row in activity.rows.all():

            expect(
                row.locator(
                    "button.action-btn .fa-eye"
                )
            ).to_be_visible()


# ======================================================
# 8. Details modal
# ======================================================

class TestActivityLogsDetails:

    @pytest.mark.positive
    def test_positive_activity_details_button_enabled(
        self,
        activity,
    ):

        expect(
            activity.rows.first.locator(
                "button.action-btn"
            )
        ).to_be_enabled()

    @pytest.mark.positive
    def test_positive_activity_details_modal_opens(
        self,
        activity,
    ):

        activity.open_details(activity.rows.first)

        expect(
            activity.details_modal
        ).to_be_visible()

    @pytest.mark.positive
    def test_positive_activity_details_header_icon(
        self,
        activity,
    ):

        activity.open_details(activity.rows.first)

        expect(
            activity.details_modal.locator(
                ".fa-file-search"
            )
        ).to_be_visible()

    @pytest.mark.positive
    def test_positive_activity_modal_description_label(
        self,
        activity,
    ):

        activity.open_details(activity.rows.first)

        expect(
            activity.modal_body.get_by_text(
                "Description",
                exact=True,
            )
        ).to_be_visible()

    @pytest.mark.positive
    def test_positive_activity_modal_details_label(
        self,
        activity,
    ):

        activity.open_details(activity.rows.first)

        expect(
            activity.modal_body.get_by_text(
                "Details",
                exact=True,
            )
        ).to_be_visible()

    @pytest.mark.positive
    def test_positive_activity_modal_description_matches_row(
        self,
        activity,
    ):

        row = activity.rows.first

        record = activity.row_values(row)

        activity.open_details(row)

        expect(
            activity.modal_description
        ).to_have_text(record["description"])

    @pytest.mark.positive
    def test_positive_activity_screening_resolution_details(
        self,
        activity,
    ):

        rows = activity.rows.filter(
            has_text="updated the match status."
        )

        if rows.count() == 0:

            pytest.skip(
                "No single screening resolution "
                "update on the current page."
            )

        activity.open_details(rows.first)

        expect(
            activity.modal_details.first
        ).to_be_visible()

        text = " ".join(
            activity.details_text()
        )

        assert "Search ID:" in text
        assert "Report ID:" in text

        assert any(
            resolution in text
            for resolution in [
                "Positive Hits",
                "False Hits",
                "Possible Hits",
            ]
        )

    @pytest.mark.positive
    def test_positive_activity_modal_close_button(
        self,
        activity,
    ):

        activity.open_details(activity.rows.first)

        expect(activity.modal_close).to_be_visible()

        activity.close_details()

    @pytest.mark.positive
    def test_positive_activity_open_different_record_details(
        self,
        activity,
    ):

        rows = activity.rows.all()

        first = rows[0]

        first_record = activity.row_values(first)

        second = next(
            (
                row
                for row in rows[1:]
                if activity.row_values(row)["description"]
                != first_record["description"]
            ),
            None,
        )

        if second is None:

            pytest.skip(
                "Two distinguishable activity "
                "descriptions are required."
            )

        second_record = activity.row_values(second)

        activity.open_details(first)

        expect(
            activity.modal_description
        ).to_have_text(
            first_record["description"]
        )

        activity.close_details()

        activity.open_details(second)

        expect(
            activity.modal_description
        ).to_have_text(
            second_record["description"]
        )

    @pytest.mark.negative
    def test_negative_activity_details_are_read_only(
        self,
        activity,
    ):

        activity.open_details(activity.rows.first)

        expect(
            activity.modal_body.locator(
                "input, textarea, select, "
                "[contenteditable='true']"
            )
        ).to_have_count(0)

        expect(
            activity.details_modal.get_by_role(
                "button",
                name=re.compile(
                    r"^(Save|Update|Edit|Delete)$",
                    re.I,
                ),
            )
        ).to_have_count(0)


# ======================================================
# 9. Pagination
# ======================================================

class TestActivityLogsPagination:

    @pytest.mark.positive
    def test_positive_activity_default_page_size(
        self,
        activity,
    ):

        assert activity.current_page_size() == 10

    @pytest.mark.positive
    def test_positive_activity_default_first_page(
        self,
        activity,
    ):

        assert activity.current_page() == 1

    @pytest.mark.positive
    def test_positive_activity_default_record_limit(
        self,
        activity,
    ):

        assert 1 <= activity.row_count() <= 10

    @pytest.mark.negative
    @pytest.mark.boundary
    def test_negative_activity_previous_disabled_first_page(
        self,
        activity,
    ):

        expect(
            activity.previous_button
        ).to_be_disabled()

    @pytest.mark.positive
    def test_positive_activity_next_page(
        self,
        activity,
    ):

        if activity.next_button.is_disabled():

            pytest.skip(
                "Multiple pages are required."
            )

        activity.go_next()

        assert activity.current_page() == 2

    @pytest.mark.positive
    def test_positive_activity_previous_page(
        self,
        activity,
    ):

        if activity.next_button.is_disabled():

            pytest.skip(
                "Multiple pages are required."
            )

        activity.go_next()
        activity.go_previous()

        assert activity.current_page() == 1

    @pytest.mark.positive
    def test_positive_activity_next_page_changes_records(
        self,
        activity,
    ):

        if activity.next_button.is_disabled():

            pytest.skip(
                "Multiple pages are required."
            )

        before = activity.row_ids()

        activity.go_next()

        assert activity.row_ids() != before

    @pytest.mark.positive
    def test_positive_activity_page_number_navigation(
        self,
        activity,
    ):

        if activity.last_page() < 2:

            pytest.skip(
                "Multiple pages are required."
            )

        activity.go_to_page(2)

        assert activity.current_page() == 2

    @pytest.mark.positive
    def test_positive_activity_last_page_navigation(
        self,
        activity,
    ):

        last = activity.last_page()

        if last < 2:

            pytest.skip(
                "Multiple pages are required."
            )

        activity.go_to_page(last)

        assert activity.current_page() == last

    @pytest.mark.negative
    @pytest.mark.boundary
    def test_negative_activity_next_disabled_last_page(
        self,
        activity,
    ):

        activity.go_to_page(
            activity.last_page()
        )

        expect(
            activity.next_button
        ).to_be_disabled()

    @pytest.mark.positive
    def test_positive_activity_page_size_options(
        self,
        activity,
    ):

        assert activity.page_size_options() == [
            10,
            20,
            50,
            100,
        ]

    @pytest.mark.positive
    @pytest.mark.parametrize(
        "size",
        [10, 20, 50, 100],
    )
    def test_positive_activity_change_page_size(
        self,
        activity,
        size,
    ):

        activity.change_page_size(size)

        assert activity.current_page_size() == size

        assert activity.row_count() <= size

        if activity.last_page() > 1:

            assert activity.row_count() == size

    @pytest.mark.positive
    def test_positive_activity_pagination_round_trip(
        self,
        activity,
    ):

        if activity.next_button.is_disabled():

            pytest.skip(
                "Multiple pages are required."
            )

        activity.go_next()

        assert activity.current_page() == 2

        activity.go_previous()

        assert activity.current_page() == 1

        activity.require_records()

    @pytest.mark.positive
    def test_positive_activity_date_order_across_pages(
        self,
        activity,
    ):

        if activity.next_button.is_disabled():

            pytest.skip(
                "Multiple pages are required."
            )

        first_page = activity.records()

        last_date = activity.parse_datetime(
            first_page[-1]["date_time"]
        )

        activity.go_next()

        second_page = activity.records()

        first_date = activity.parse_datetime(
            second_page[0]["date_time"]
        )

        assert last_date >= first_date


# ======================================================
# 10. Excel export
# ======================================================

@pytest.mark.positive
@pytest.mark.functional
class TestActivityLogsExcelExport:

    def test_positive_activity_excel_download(
        self,
        activity,
        tmp_path,
    ):

        path = activity.download_excel(tmp_path)

        assert path.exists()

    def test_positive_activity_excel_filename(
        self,
        activity,
        tmp_path,
    ):

        path = activity.download_excel(tmp_path)

        assert re.fullmatch(
            r"activity_logs(?:\s*\(\d+\))?\.xlsx",
            path.name,
            re.I,
        )

    def test_positive_activity_excel_valid_workbook(
        self,
        activity,
        tmp_path,
    ):

        path = activity.download_excel(tmp_path)

        excel = activity.read_excel(path)

        assert excel["records"]

    def test_positive_activity_excel_sheet_name(
        self,
        activity,
        tmp_path,
    ):

        path = activity.download_excel(tmp_path)

        excel = activity.read_excel(path)

        assert excel["sheet_name"] == "data"

    def test_positive_activity_excel_headers(
        self,
        activity,
        tmp_path,
    ):

        path = activity.download_excel(tmp_path)

        excel = activity.read_excel(path)

        assert excel["headers"] == activity.HEADERS

    def test_positive_activity_excel_default_record_count(
        self,
        activity,
        tmp_path,
    ):

        expected = activity.row_count()

        path = activity.download_excel(tmp_path)

        excel = activity.read_excel(path)

        assert len(excel["records"]) == expected

    def test_positive_activity_excel_matches_current_page(
        self,
        activity,
        tmp_path,
    ):

        expected = activity.records()

        path = activity.download_excel(tmp_path)

        excel = activity.read_excel(path)

        activity.assert_excel_matches_records(
            excel,
            expected,
        )

    @pytest.mark.parametrize(
        "size",
        [20, 50, 100],
    )
    def test_positive_activity_excel_page_size(
        self,
        activity,
        tmp_path,
        size,
    ):

        activity.change_page_size(size)

        expected = activity.records()

        path = activity.download_excel(tmp_path)

        excel = activity.read_excel(path)

        activity.assert_excel_matches_records(
            excel,
            expected,
        )

    def test_positive_activity_excel_second_page(
        self,
        activity,
        tmp_path,
    ):

        if activity.next_button.is_disabled():

            pytest.skip(
                "Multiple pages are required."
            )

        activity.go_next()

        expected = activity.records()

        path = activity.download_excel(tmp_path)

        excel = activity.read_excel(path)

        activity.assert_excel_matches_records(
            excel,
            expected,
        )

    def test_positive_activity_excel_user_filter(
        self,
        activity,
        existing_user,
        tmp_path,
    ):

        activity.select_user(existing_user)

        activity.assert_user_results(existing_user)

        expected = activity.records()

        path = activity.download_excel(tmp_path)

        excel = activity.read_excel(path)

        activity.assert_excel_matches_records(
            excel,
            expected,
        )

        assert all(
            activity.normalize_text(row[3])
            == existing_user
            for row in excel["records"]
        )

    def test_positive_activity_excel_client_id_filter(
        self,
        activity,
        existing_client_id,
        tmp_path,
    ):

        activity.search(existing_client_id)

        activity.assert_client_id_results(
            existing_client_id
        )

        expected = activity.records()

        path = activity.download_excel(tmp_path)

        excel = activity.read_excel(path)

        activity.assert_excel_matches_records(
            excel,
            expected,
        )

    def test_positive_activity_excel_date_filter(
        self,
        activity,
        latest_log_date,
        tmp_path,
    ):

        activity.set_date_range(
            latest_log_date,
            latest_log_date,
        )

        activity.assert_date_results(
            latest_log_date,
            latest_log_date,
        )

        expected = activity.records()

        path = activity.download_excel(tmp_path)

        excel = activity.read_excel(path)

        activity.assert_excel_matches_records(
            excel,
            expected,
        )

    def test_positive_activity_excel_combined_filters(
        self,
        activity,
        existing_user,
        tmp_path,
    ):

        activity.select_user(existing_user)

        activity.assert_user_results(existing_user)

        log_date = activity.parse_datetime(
            activity.records()[0]["date_time"]
        ).date()

        activity.set_date_range(
            log_date,
            log_date,
        )

        activity.assert_user_results(existing_user)

        activity.assert_date_results(
            log_date,
            log_date,
        )

        expected = activity.records()

        path = activity.download_excel(tmp_path)

        excel = activity.read_excel(path)

        activity.assert_excel_matches_records(
            excel,
            expected,
        )


# ======================================================
# 11. Security
# ======================================================

def assert_login_required(page):

    expect(page).to_have_url(
        re.compile(
            tenant_text(r".*/nolimit/login(?:[/?#].*)?$")
        ),
        timeout=30000,
    )

    expect(
        page.get_by_role(
            "heading",
            name="Log in",
            exact=True,
        )
    ).to_be_visible(timeout=30000)

    expect(
        page.get_by_role(
            "heading",
            name="Activity Logs",
            exact=True,
        )
    ).not_to_be_visible()


def logout(page):

    logout_button = page.locator(
        'button[title="Logout"]'
    )

    expect(logout_button).to_be_visible(
        timeout=30000
    )

    logout_button.click()

    dialog = page.get_by_role(
        "dialog",
        name="Confirm Logout",
    )

    expect(dialog).to_be_visible()

    confirm = dialog.get_by_role(
        "button",
        name="Yes, Logout",
        exact=True,
    )

    confirm.click()

    assert_login_required(page)

    expect(dialog).not_to_be_visible()


@pytest.mark.negative
class TestActivityLogsSecurity:

    def test_negative_activity_direct_access_without_login(
        self,
        browser,
        review_origin,
    ):

        # Create a fresh context to ensure there is
        # no authenticated browser storage.

        context = browser.new_context()

        try:

            page = context.new_page()

            page.goto(
                review_origin + ActivityLogsPage.PATH,
                wait_until="domcontentloaded",
            )

            assert_login_required(page)

        finally:

            context.close()

    def test_negative_activity_direct_access_after_logout(
        self,
        activity,
    ):

        page = activity.page

        logout(page)

        page.goto(
            activity.origin + ActivityLogsPage.PATH,
            wait_until="domcontentloaded",
        )

        assert_login_required(page)

    @pytest.mark.xfail(
        reason=(
                "Known issue: Browser back after logout restores "
                "an incomplete Home page instead of redirecting "
                "to Login in headless mode"
        ),
        strict=True,
        condition="not config.getoption('--headed')",
        raises=AssertionError,
    )
    def test_negative_activity_browser_back_after_logout(
            self,
            readonly_page,
            review_origin,
    ):

        page = readonly_page

        activity = ActivityLogsPage(
            page,
            review_origin,
        )

        activity.open()

        activity.assert_loaded()

        # Complete logout and verify the login page.
        logout(page)

        assert_login_required(page)

        print("Logout completed successfully.")

        # Attempt to return to the previous page.
        page.go_back(
            wait_until="domcontentloaded"
        )

        print(f"URL after browser back: {page.url}")

        # Verify that authenticated content is inaccessible.
        assert_login_required(page)

        expect(
            page.get_by_role(
                "heading",
                name="Activity Logs",
                exact=True,
            )
        ).to_have_count(0)

        expect(
            page.get_by_role(
                "heading",
                name="Welcome",
                exact=True,
            )
        ).to_have_count(0)

        print("Browser-back unauthorized access blocked.")