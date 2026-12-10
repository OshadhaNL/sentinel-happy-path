from config.tenant_loader import tenant_text, tenant_data
import re
from datetime import datetime

import pytest

from playwright.sync_api import expect
from pages.homePage import HomePage

from pages.settings.accessControlPage import (
    AccessControlPage,
)

from tests.ui.settings.access_control_test_data import (
    ACCESS_CONTROL_TITLE,
    ACCESS_CONTROL_DESCRIPTION,
    ACCESS_CONTROL_ROUTE,
    USER_MANAGEMENT_HEADERS,
    INVITE_CLIENT_HEADERS,
    USER_ROLES,
    TEST_FIRST_NAME,
    TEST_LAST_NAME,
    TEST_EDIT_FIRST_NAME,
    TEST_EDIT_LAST_NAME,
    TEST_EMAIL,
    TEST_ROLE,
    VALID_EMAILS,
    INVALID_EMAILS,
    VALID_NAMES,
    PLAIN_TEXT_INPUTS,
    REQUIRED_USER_FIELDS,
    INVITATION_DATE_FORMAT,
    KNOWN_INVITATION_STATES,
    generate_test_email,
)


pytestmark = [
    pytest.mark.ui,
    pytest.mark.readonly,
]


# ==============================================
# FIXTURES
# ==============================================

@pytest.fixture
def access(readonly_page, review_origin):

    obj = AccessControlPage(
        readonly_page,
        review_origin,
    )

    obj.open()

    return obj


@pytest.fixture
def users(access):

    access.open_user_management()
    access.require_rows()

    return access


@pytest.fixture
def add_user(users):

    users.open_add_user()

    return users


@pytest.fixture
def edit_user(users):

    record = users.open_edit_user()

    return users, record


@pytest.fixture
def invites(access):

    access.open_invite_client()
    access.require_rows()

    return access


@pytest.fixture
def invite_form(invites):

    invites.open_invite_form()

    return invites


# ==============================================
# 1. NAVIGATION
# ==============================================

@pytest.mark.positive
class TestAccessControlNavigation:

    def test_positive_access_control_sidebar_navigation(
        self,
        readonly_page,
        review_origin,
    ):

        obj = AccessControlPage(
            readonly_page,
            review_origin,
        )

        obj.open_from_sidebar()

        expect(obj.heading).to_be_visible()

    def test_positive_access_control_direct_navigation(
        self,
        access,
    ):

        expect(access.page).to_have_url(
            re.compile(
                rf".*{re.escape(ACCESS_CONTROL_ROUTE)}"
                r"/?(?:[?#].*)?$"
            )
        )

    def test_positive_access_control_page_reload(
        self,
        access,
    ):

        access.page.reload(
            wait_until="domcontentloaded"
        )

        access.verify_page_loaded()

    def test_positive_access_control_heading(
        self,
        access,
    ):

        expect(access.heading).to_have_text(
            ACCESS_CONTROL_TITLE
        )

    def test_positive_access_control_description(
        self,
        access,
    ):

        expect(access.description).to_have_text(
            ACCESS_CONTROL_DESCRIPTION
        )

    def test_positive_user_management_default_tab(
        self,
        access,
    ):

        expect(
            access.user_management_tab
        ).to_have_class(
            re.compile(r"\bactive\b")
        )

    def test_positive_user_management_tab_visible(
        self,
        access,
    ):

        expect(
            access.user_management_tab
        ).to_be_visible()

    def test_positive_invite_client_tab_visible(
        self,
        access,
    ):

        expect(
            access.invite_client_tab
        ).to_be_visible()

    def test_positive_user_management_tab_icon(
        self,
        access,
    ):

        expect(
            access.user_management_icon
        ).to_be_visible()

    def test_positive_invite_client_tab_icon(
        self,
        access,
    ):

        expect(
            access.invite_client_icon
        ).to_be_visible()

    def test_positive_switch_to_invite_client(
        self,
        access,
    ):

        access.open_invite_client()

        expect(
            access.invite_client_heading
        ).to_be_visible()

    def test_positive_switch_back_to_user_management(
        self,
        access,
    ):

        access.open_invite_client()
        access.open_user_management()

        expect(
            access.user_management_heading
        ).to_be_visible()

    def test_positive_only_one_tab_is_active(
        self,
        access,
    ):

        active_tabs = access.main.locator(
            ".tab-z-option.active"
        )

        expect(active_tabs).to_have_count(1)

        access.open_invite_client()

        expect(active_tabs).to_have_count(1)

    def test_positive_invite_tab_survives_reload(
        self,
        invites,
    ):

        expect(invites.page).to_have_url(
            re.compile(r"[?&]tab=invite(?:&|$)")
        )

        invites.page.reload(
            wait_until="domcontentloaded"
        )

        expect(
            invites.invite_client_heading
        ).to_be_visible(
            timeout=30000
        )


# ==============================================
# 2. USER MANAGEMENT TABLE
# ==============================================

@pytest.mark.positive
class TestUserManagementTable:

    def test_positive_user_management_heading(
        self,
        users,
    ):

        expect(
            users.user_management_heading
        ).to_be_visible()

    def test_positive_add_user_button_visible(
        self,
        users,
    ):

        expect(
            users.add_user_button
        ).to_be_visible()

    def test_positive_add_user_button_enabled(
        self,
        users,
    ):

        expect(
            users.add_user_button
        ).to_be_enabled()

    def test_positive_user_table_visible(
        self,
        users,
    ):

        expect(users.table).to_be_visible()

    def test_positive_user_table_headers(
        self,
        users,
    ):

        assert (
            users.headers()
            == USER_MANAGEMENT_HEADERS
        )

    @pytest.mark.parametrize(
        "header",
        USER_MANAGEMENT_HEADERS,
    )
    def test_positive_individual_user_table_header(
        self,
        users,
        header,
    ):

        expect(
            users.table_headers.filter(
                has_text=re.compile(
                    rf"^{re.escape(header)}$"
                )
            )
        ).to_be_visible()

    def test_positive_user_records_displayed(
        self,
        users,
    ):

        assert users.rows.count() > 0

    def test_positive_user_table_column_count(
        self,
        users,
    ):

        for row in users.rows.all():

            expect(
                row.locator("td")
            ).to_have_count(6)

    def test_positive_user_names_not_empty(
        self,
        users,
    ):

        for name in users.get_column_values(1):

            assert name

    def test_positive_usernames_not_empty(
        self,
        users,
    ):

        for username in users.get_column_values(2):

            assert username

    def test_positive_user_email_format(
        self,
        users,
    ):

        for email in users.get_column_values(3):

            assert re.fullmatch(
                r"[^@\s]+@[^@\s]+\.[^@\s]+",
                email,
            ), f"Invalid displayed email: {email}"

    def test_positive_user_status_not_empty(
        self,
        users,
    ):

        for status in users.get_column_values(4):

            assert status

    def test_positive_user_access_types_are_valid(
        self,
        users,
    ):

        for role in users.get_column_values(5):

            assert role in USER_ROLES

    def test_positive_user_status_icons_visible(
        self,
        users,
    ):

        for row in users.rows.all():

            expect(
                row.locator(
                    "td:nth-child(5) .tag-z img"
                )
            ).to_be_visible()

    def test_positive_user_name_elements_clickable(
        self,
        users,
    ):

        assert (
            users.user_name_links.count()
            == users.rows.count()
        )

        for link in users.user_name_links.all():

            expect(link).to_be_visible()

            # Actionability check without clicking.
            link.click(trial=True)

    def test_positive_user_access_type_sorter_visible(
        self,
        users,
    ):

        expect(
            users.access_type_header
        ).to_be_visible()

    @pytest.mark.xfail(
        reason="Known issue: Access Type sorting icons are hidden",
        strict=True,
    )
    def test_positive_user_access_type_sort_icons(
            self,
            users,
    ):

        users.access_type_header.hover()

        expect(users.sort_up_icon).to_be_visible()
        expect(users.sort_down_icon).to_be_visible()


# ==============================================
# 3. USER TABLE SORTING
# ==============================================

@pytest.mark.positive
class TestUserManagementSorting:

    @pytest.mark.xfail(
        reason="Known issue: Access Type ascending sorting is not working",
        strict=True,
    )
    def test_positive_access_type_ascending_sort(
            self,
            users,
    ):
        users.sort_access_type()

        expect(
            users.access_type_header
        ).to_have_attribute(
            "aria-sort",
            "ascending",
        )

        roles = users.get_column_values(5)

        expected_roles = sorted(
            roles,
            key=str.casefold,
        )

        expect(
            users.rows.locator("td:nth-child(6)")
        ).to_have_text(
            expected_roles,
            timeout=15000,
        )

    @pytest.mark.xfail(
        reason="Known issue: Access Type descending sorting is not working",
        strict=True,
    )
    def test_positive_access_type_descending_sort(
            self,
            users,
    ):
        users.sort_access_type()
        users.sort_access_type()

        expect(
            users.access_type_header
        ).to_have_attribute(
            "aria-sort",
            "descending",
        )

        roles = users.get_column_values(5)

        expected_roles = sorted(
            roles,
            key=str.casefold,
            reverse=True,
        )

        expect(
            users.rows.locator("td:nth-child(6)")
        ).to_have_text(
            expected_roles,
            timeout=15000,
        )

    def test_positive_sorting_preserves_visible_records(
        self,
        users,
    ):

        if users.next_page.is_enabled():

            pytest.skip(
                "Single-page dataset required "
                "for exact record comparison."
            )

        before = sorted(
            users.get_column_values(3)
        )

        users.sort_access_type()

        after = sorted(
            users.get_column_values(3)
        )

        assert before == after


# ==============================================
# 4. ADD USER MODAL
# ==============================================

@pytest.mark.positive
class TestAddUserModal:

    def test_positive_add_user_modal_opens(
        self,
        add_user,
    ):

        expect(
            add_user.add_user_modal
        ).to_be_visible()

    def test_positive_add_user_modal_title(
            self,
            add_user,
    ):
        expect(
            add_user.add_user_modal.locator(
                ":scope > .modal-z-title"
            )
        ).to_have_text("Add User")

    @pytest.mark.parametrize(
        "field",
        REQUIRED_USER_FIELDS,
    )
    def test_positive_add_user_fields_visible(
        self,
        add_user,
        field,
    ):

        expect(
            add_user.add_user_modal.locator(
                f'input[name="{field}"]'
            )
        ).to_be_visible()

    @pytest.mark.parametrize(
        "field",
        REQUIRED_USER_FIELDS,
    )
    def test_positive_add_user_fields_editable(
        self,
        add_user,
        field,
    ):

        expect(
            add_user.add_user_modal.locator(
                f'input[name="{field}"]'
            )
        ).to_be_editable()

    @pytest.mark.parametrize(
        "field,placeholder",
        [
            ("firstName", "Enter first name"),
            ("lastName", "Enter last name"),
            ("email", "Enter email address"),
        ],
    )
    def test_positive_add_user_field_placeholders(
        self,
        add_user,
        field,
        placeholder,
    ):

        expect(
            add_user.add_user_modal.locator(
                f'input[name="{field}"]'
            )
        ).to_have_attribute(
            "placeholder",
            placeholder,
        )

    @pytest.mark.parametrize(
        "field",
        REQUIRED_USER_FIELDS,
    )
    def test_positive_add_user_required_field_indicator(
        self,
        add_user,
        field,
    ):

        wrapper = add_user.add_user_modal.locator(
            ".input-box.req"
        ).filter(
            has=add_user.page.locator(
                f'input[name="{field}"]'
            )
        )

        expect(wrapper).to_have_count(1)

    def test_positive_add_user_email_input_type(
        self,
        add_user,
    ):

        expect(
            add_user.add_email
        ).to_have_attribute(
            "type",
            "email",
        )

    def test_positive_add_user_initial_fields_empty(
        self,
        add_user,
    ):

        expect(add_user.add_first_name).to_have_value("")
        expect(add_user.add_last_name).to_have_value("")
        expect(add_user.add_email).to_have_value("")

    def test_positive_add_user_access_type_heading(
        self,
        add_user,
    ):

        expect(
            add_user.add_user_modal.get_by_role(
                "heading",
                name="Access Type",
                exact=True,
            )
        ).to_be_visible()

    def test_positive_add_user_access_type_description(
        self,
        add_user,
    ):

        expect(
            add_user.add_user_modal.get_by_text(
                "Define user roles by choosing any group.",
                exact=True,
            )
        ).to_be_visible()

    def test_positive_add_user_role_placeholder(
        self,
        add_user,
    ):

        expect(
            add_user.add_role_placeholder
        ).to_have_text(
            "Select user role"
        )

    def test_positive_add_user_role_dropdown_visible(
        self,
        add_user,
    ):

        expect(
            add_user.add_role_dropdown
        ).to_be_visible()

    def test_positive_add_user_submit_button_visible(
        self,
        add_user,
    ):

        expect(
            add_user.add_user_submit
        ).to_be_visible()

    def test_positive_add_user_cancel_button_visible(
        self,
        add_user,
    ):

        expect(
            add_user.add_user_cancel
        ).to_be_visible()

    def test_positive_add_user_close_button_visible(
        self,
        add_user,
    ):

        expect(
            add_user.add_user_close
        ).to_be_visible()

    def test_positive_add_user_cancel_closes_modal(
        self,
        add_user,
    ):

        add_user.cancel_add_user()

    def test_positive_add_user_close_icon_closes_modal(
        self,
        add_user,
    ):

        add_user.close_add_user()

    def test_positive_add_user_cancel_discards_draft(
        self,
        add_user,
    ):

        add_user.fill_add_user_form(
            TEST_FIRST_NAME,
            TEST_LAST_NAME,
            generate_test_email(),
            TEST_ROLE,
        )

        add_user.cancel_add_user()
        add_user.open_add_user()

        expect(add_user.add_first_name).to_have_value("")
        expect(add_user.add_last_name).to_have_value("")
        expect(add_user.add_email).to_have_value("")

        expect(
            add_user.add_role_placeholder
        ).to_have_text(
            "Select user role"
        )

    def test_positive_add_user_close_discards_draft(
        self,
        add_user,
    ):

        add_user.fill_add_user_form(
            TEST_FIRST_NAME,
            TEST_LAST_NAME,
            TEST_EMAIL,
            TEST_ROLE,
        )

        add_user.close_add_user()
        add_user.open_add_user()

        expect(add_user.add_first_name).to_have_value("")
        expect(add_user.add_last_name).to_have_value("")
        expect(add_user.add_email).to_have_value("")

    def test_positive_add_user_complete_form_input(
        self,
        add_user,
    ):

        email = generate_test_email()

        add_user.fill_add_user_form(
            TEST_FIRST_NAME,
            TEST_LAST_NAME,
            email,
            TEST_ROLE,
        )

        expect(
            add_user.add_first_name
        ).to_have_value(TEST_FIRST_NAME)

        expect(
            add_user.add_last_name
        ).to_have_value(TEST_LAST_NAME)

        expect(
            add_user.add_email
        ).to_have_value(email)

        expect(
            add_user.add_selected_role
        ).to_have_text(TEST_ROLE)

        add_user.cancel_add_user()


# ==============================================
# 5. ADD USER ROLE SELECTION
# ==============================================

@pytest.mark.positive
class TestAddUserRoles:

    def test_positive_add_user_all_roles_available(
        self,
        add_user,
    ):

        assert (
            add_user.get_available_roles("add")
            == USER_ROLES
        )

    def test_positive_add_user_role_count(
        self,
        add_user,
    ):

        roles = add_user.get_available_roles("add")

        assert len(roles) == 5

    @pytest.mark.parametrize(
        "role",
        USER_ROLES,
    )
    def test_positive_add_user_select_role(
        self,
        add_user,
        role,
    ):

        add_user.select_add_role(role)

        expect(
            add_user.add_selected_role
        ).to_have_text(role)

    def test_positive_add_user_change_selected_role(
        self,
        add_user,
    ):

        add_user.select_add_role("Analyst")
        add_user.select_add_role("MLRO")

        expect(
            add_user.add_selected_role
        ).to_have_text("MLRO")

    def test_positive_add_user_role_selection_is_single(
        self,
        add_user,
    ):

        add_user.select_add_role("Admin")
        add_user.select_add_role("Client")

        expect(
            add_user.add_selected_role
        ).to_have_count(1)

        expect(
            add_user.add_selected_role
        ).to_have_text("Client")


# ==============================================
# 6. POSITIVE ADD USER INPUTS
# ==============================================

@pytest.mark.positive
class TestAddUserInput:

    @pytest.mark.parametrize(
        "name",
        VALID_NAMES,
    )
    def test_positive_add_user_first_name_input(
        self,
        add_user,
        name,
    ):

        add_user.add_first_name.fill(name)

        expect(
            add_user.add_first_name
        ).to_have_value(name)

    @pytest.mark.parametrize(
        "name",
        VALID_NAMES,
    )
    def test_positive_add_user_last_name_input(
        self,
        add_user,
        name,
    ):

        add_user.add_last_name.fill(name)

        expect(
            add_user.add_last_name
        ).to_have_value(name)

    @pytest.mark.parametrize(
        "email",
        VALID_EMAILS,
    )
    def test_positive_add_user_valid_email_input(
        self,
        add_user,
        email,
    ):

        add_user.add_email.fill(email)
        add_user.add_email.blur()

        expect(
            add_user.add_email
        ).to_have_value(email)

        assert add_user.add_email.evaluate(
            "(element) => element.validity.valid"
        )

        expect(
            add_user.get_field_error(
                add_user.add_user_modal,
                "email",
            )
        ).to_have_count(0)


# ==============================================
# 7. NEGATIVE ADD USER VALIDATION
# ==============================================

@pytest.mark.negative
class TestAddUserValidation:

    def test_negative_add_user_empty_form(
        self,
        add_user,
    ):

        # No valid data is provided.
        add_user.add_user_submit.click()

        expect(
            add_user.add_user_modal
        ).to_be_visible()

        expect(
            add_user.add_user_modal.locator(
                ".err-meg:visible"
            ).first
        ).to_be_visible()

    @pytest.mark.parametrize(
        "field",
        REQUIRED_USER_FIELDS,
    )
    def test_negative_add_user_required_field_empty(
        self,
        add_user,
        field,
    ):

        # Keep role unselected as an additional
        # safeguard against accidental creation.

        add_user.fill_add_user_form(
            TEST_FIRST_NAME,
            TEST_LAST_NAME,
            generate_test_email(),
        )

        add_user.add_user_modal.locator(
            f'input[name="{field}"]'
        ).fill("")

        add_user.add_user_submit.click()

        expect(
            add_user.add_user_modal
        ).to_be_visible()

        expect(
            add_user.get_field_error(
                add_user.add_user_modal,
                field,
            ).first
        ).to_be_visible()

    @pytest.mark.parametrize(
        "email",
        INVALID_EMAILS,
    )
    def test_negative_add_user_invalid_email(
        self,
        add_user,
        email,
    ):

        add_user.add_email.fill(email)
        add_user.add_email.blur()

        expect(
            add_user.add_email
        ).to_have_value(email)

        browser_rejected = not (
            add_user.add_email.evaluate(
                "(element) => element.validity.valid"
            )
        )

        application_rejected = (
            add_user.get_field_error(
                add_user.add_user_modal,
                "email",
            ).count() > 0
        )

        assert (
            browser_rejected or application_rejected
        ), f"Invalid email was not flagged: {email}"

    @pytest.mark.parametrize(
        "value",
        PLAIN_TEXT_INPUTS,
    )
    def test_negative_add_user_first_name_html_not_rendered(
        self,
        add_user,
        value,
    ):

        add_user.add_first_name.fill(value)

        expect(
            add_user.add_first_name
        ).to_have_value(value)

        expect(
            add_user.add_user_modal.locator(
                "qa-review-not-html"
            )
        ).to_have_count(0)

        expect(
            add_user.add_user_modal.locator("b").filter(
                has_text=re.compile(r"^Automation$")
            )
        ).to_have_count(0)

    @pytest.mark.parametrize(
        "value",
        PLAIN_TEXT_INPUTS,
    )
    def test_negative_add_user_last_name_html_not_rendered(
        self,
        add_user,
        value,
    ):

        add_user.add_last_name.fill(value)

        expect(
            add_user.add_last_name
        ).to_have_value(value)

        expect(
            add_user.add_user_modal.locator(
                "qa-review-not-html"
            )
        ).to_have_count(0)

        expect(
            add_user.add_user_modal.locator("b").filter(
                has_text=re.compile(r"^Automation$")
            )
        ).to_have_count(0)

    def test_negative_cancelled_user_not_added_to_table(
        self,
        add_user,
    ):

        email = generate_test_email()

        add_user.fill_add_user_form(
            TEST_FIRST_NAME,
            TEST_LAST_NAME,
            email,
            TEST_ROLE,
        )

        add_user.cancel_add_user()

        expect(
            add_user.rows.filter(has_text=email)
        ).to_have_count(0)

        add_user.page.reload(
            wait_until="domcontentloaded"
        )

        add_user.require_rows()

        expect(
            add_user.rows.filter(has_text=email)
        ).to_have_count(0)


# ==============================================
# 8. EDIT USER MODAL
# ==============================================

@pytest.mark.positive
class TestEditUserModal:

    def test_positive_edit_user_modal_opens(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        expect(
            obj.edit_user_modal
        ).to_be_visible()

    def test_positive_edit_user_modal_title(
            self,
            edit_user,
    ):
        obj, _ = edit_user

        expect(
            obj.edit_user_modal.locator(
                ":scope > .modal-z-title"
            )
        ).to_have_text("Edit User")

    def test_positive_edit_user_first_name_visible(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        expect(
            obj.edit_first_name
        ).to_be_visible()

    def test_positive_edit_user_last_name_visible(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        expect(
            obj.edit_last_name
        ).to_be_visible()

    def test_positive_edit_user_email_visible(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        expect(
            obj.edit_email
        ).to_be_visible()

    def test_positive_edit_user_first_name_editable(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        expect(
            obj.edit_first_name
        ).to_be_editable()

    def test_positive_edit_user_last_name_editable(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        expect(
            obj.edit_last_name
        ).to_be_editable()

    def test_positive_edit_user_name_matches_table(
        self,
        edit_user,
    ):

        obj, record = edit_user

        first_name = obj.edit_first_name.input_value()
        last_name = obj.edit_last_name.input_value()

        full_name = " ".join(
            f"{first_name} {last_name}".split()
        )

        assert full_name == record["name"]

    def test_positive_edit_user_email_matches_table(
        self,
        edit_user,
    ):

        obj, record = edit_user

        expect(
            obj.edit_email
        ).to_have_value(
            record["email"]
        )

    def test_positive_edit_user_role_matches_table(
        self,
        edit_user,
    ):

        obj, record = edit_user

        expect(
            obj.edit_selected_role
        ).to_have_text(
            record["role"]
        )

    def test_positive_edit_user_access_type_heading(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        expect(
            obj.edit_user_modal.get_by_role(
                "heading",
                name="Access Type",
                exact=True,
            )
        ).to_be_visible()

    def test_positive_edit_user_access_description(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        expect(
            obj.edit_user_modal.get_by_text(
                "Change user roles by choosing any group.",
                exact=True,
            )
        ).to_be_visible()

    def test_positive_edit_user_reset_password_heading(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        expect(
            obj.edit_user_modal.get_by_role(
                "heading",
                name="Reset Password",
                exact=True,
            )
        ).to_be_visible()

    def test_positive_edit_user_reset_password_description(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        expect(
            obj.edit_user_modal.get_by_text(
                "If a user has forgotten their password "
                "or needs a reset due to security protocols.",
                exact=True,
            )
        ).to_be_visible()

    @pytest.mark.parametrize(
        "button_name",
        [
            "Revoke Access",
            "Change Access",
            "Reset password",
            "Save changes",
            "Cancel",
        ],
    )
    def test_positive_edit_user_action_buttons_visible(
        self,
        edit_user,
        button_name,
    ):

        obj, _ = edit_user

        expect(
            obj.edit_user_modal.get_by_role(
                "button",
                name=button_name,
                exact=True,
            )
        ).to_be_visible()

    def test_positive_edit_user_close_button_visible(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        expect(
            obj.edit_user_close
        ).to_be_visible()

    def test_positive_edit_user_cancel_closes_modal(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        obj.cancel_edit_user()

    def test_positive_edit_user_close_icon_closes_modal(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        obj.close_edit_user()

    def test_positive_edit_user_draft_name_input(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        obj.edit_first_name.fill(
            TEST_EDIT_FIRST_NAME
        )

        obj.edit_last_name.fill(
            TEST_EDIT_LAST_NAME
        )

        expect(
            obj.edit_first_name
        ).to_have_value(
            TEST_EDIT_FIRST_NAME
        )

        expect(
            obj.edit_last_name
        ).to_have_value(
            TEST_EDIT_LAST_NAME
        )

        obj.cancel_edit_user()


# ==============================================
# 9. EDIT USER ROLE SELECTION
# ==============================================

@pytest.mark.positive
class TestEditUserRoles:

    def test_positive_edit_user_all_roles_available(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        assert (
            obj.get_available_roles("edit")
            == USER_ROLES
        )

    @pytest.mark.parametrize(
        "role",
        USER_ROLES,
    )
    def test_positive_edit_user_select_role_without_saving(
        self,
        edit_user,
        role,
    ):

        obj, _ = edit_user

        obj.select_edit_role(role)

        expect(
            obj.edit_selected_role
        ).to_have_text(role)

        # Do not click Change Access.
        obj.cancel_edit_user()

    def test_positive_edit_user_role_selection_is_single(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        obj.select_edit_role("Analyst")
        obj.select_edit_role("Client")

        expect(
            obj.edit_selected_role
        ).to_have_count(1)

        expect(
            obj.edit_selected_role
        ).to_have_text("Client")

        obj.cancel_edit_user()


# ==============================================
# 10. NEGATIVE EDIT USER TESTS
# ==============================================

@pytest.mark.negative
class TestEditUserValidation:

    def test_negative_edit_user_email_disabled(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        expect(
            obj.edit_email
        ).to_be_disabled()

    def test_negative_edit_user_email_not_editable(
        self,
        edit_user,
    ):

        obj, _ = edit_user

        expect(
            obj.edit_email
        ).not_to_be_editable()

    def test_negative_edit_user_cancelled_name_not_saved(
        self,
        edit_user,
    ):

        obj, record = edit_user

        original_first_name = (
            obj.edit_first_name.input_value()
        )

        original_last_name = (
            obj.edit_last_name.input_value()
        )

        obj.edit_first_name.fill(
            TEST_EDIT_FIRST_NAME
        )

        obj.edit_last_name.fill(
            TEST_EDIT_LAST_NAME
        )

        obj.cancel_edit_user()

        row = obj.rows.filter(
            has=obj.page.get_by_text(
                record["email"],
                exact=True,
            )
        )

        expect(row).to_have_count(1)

        row.locator("span.table-link").click()

        expect(
            obj.edit_first_name
        ).to_have_value(
            original_first_name
        )

        expect(
            obj.edit_last_name
        ).to_have_value(
            original_last_name
        )

    def test_negative_edit_user_closed_draft_not_saved(
        self,
        edit_user,
    ):

        obj, record = edit_user

        original_first_name = (
            obj.edit_first_name.input_value()
        )

        obj.edit_first_name.fill(
            TEST_EDIT_FIRST_NAME
        )

        obj.close_edit_user()

        row = obj.rows.filter(
            has=obj.page.get_by_text(
                record["email"],
                exact=True,
            )
        )

        row.locator("span.table-link").click()

        expect(
            obj.edit_first_name
        ).to_have_value(
            original_first_name
        )

    def test_negative_edit_user_unsaved_role_not_persisted(
        self,
        edit_user,
    ):

        obj, record = edit_user

        original_role = record["role"]

        new_role = next(
            role
            for role in USER_ROLES
            if role != original_role
        )

        obj.select_edit_role(new_role)

        obj.cancel_edit_user()

        row = obj.rows.filter(
            has=obj.page.get_by_text(
                record["email"],
                exact=True,
            )
        )

        expect(
            row.locator("td").nth(5)
        ).to_have_text(
            original_role
        )

        row.locator("span.table-link").click()

        expect(
            obj.edit_selected_role
        ).to_have_text(
            original_role
        )


# ==============================================
# 11. USER MANAGEMENT PAGINATION
# ==============================================

@pytest.mark.positive
class TestUserManagementPagination:

    def test_positive_user_pagination_visible(
        self,
        users,
    ):

        expect(
            users.pagination
        ).to_be_visible()

    def test_positive_user_pagination_default_page(
        self,
        users,
    ):

        assert users.current_page_number() == 1

    def test_positive_user_previous_page_button_visible(
        self,
        users,
    ):

        expect(
            users.previous_page
        ).to_be_visible()

    def test_positive_user_next_page_button_visible(
        self,
        users,
    ):

        expect(
            users.next_page
        ).to_be_visible()

    def test_positive_user_pagination_round_trip(
        self,
        users,
    ):

        if users.next_page.is_disabled():

            pytest.skip(
                "Only one user management page available."
            )

        users.go_to_next_page()

        assert users.current_page_number() == 2

        users.go_to_previous_page()

        assert users.current_page_number() == 1


@pytest.mark.negative
class TestUserPaginationNegative:

    def test_negative_user_previous_disabled_on_first_page(
        self,
        users,
    ):

        expect(
            users.previous_page
        ).to_be_disabled()

    def test_negative_user_next_disabled_on_single_page(
        self,
        users,
    ):

        pages = users.pagination.locator(
            ".ant-pagination-item"
        )

        if pages.count() != 1:

            pytest.skip(
                "More than one user page available."
            )

        expect(
            users.next_page
        ).to_be_disabled()


# ==============================================
# 12. INVITE CLIENT TABLE
# ==============================================

@pytest.mark.positive
class TestInviteClientTable:

    def test_positive_invite_client_heading(
        self,
        invites,
    ):

        expect(
            invites.invite_client_heading
        ).to_be_visible()

    def test_positive_invite_new_client_button_visible(
        self,
        invites,
    ):

        expect(
            invites.invite_new_client_button
        ).to_be_visible()

    def test_positive_invite_new_client_button_enabled(
        self,
        invites,
    ):

        expect(
            invites.invite_new_client_button
        ).to_be_enabled()

    def test_positive_invite_client_table_visible(
        self,
        invites,
    ):

        expect(invites.table).to_be_visible()

    def test_positive_invite_client_table_headers(
        self,
        invites,
    ):

        assert (
            invites.headers()
            == INVITE_CLIENT_HEADERS
        )

    @pytest.mark.parametrize(
        "header",
        INVITE_CLIENT_HEADERS,
    )
    def test_positive_individual_invite_table_header(
        self,
        invites,
        header,
    ):

        expect(
            invites.table_headers.filter(
                has_text=re.compile(
                    rf"^{re.escape(header)}$"
                )
            )
        ).to_be_visible()

    def test_positive_invitation_records_displayed(
        self,
        invites,
    ):

        assert invites.rows.count() > 0

    def test_positive_invitation_table_column_count(
        self,
        invites,
    ):

        for row in invites.rows.all():

            expect(
                row.locator("td")
            ).to_have_count(7)

    def test_positive_invitation_client_names_not_empty(
        self,
        invites,
    ):

        for name in invites.get_column_values(0):

            assert name

    def test_positive_invitation_client_type_not_empty(
        self,
        invites,
    ):

        for client_type in invites.get_column_values(1):

            assert client_type

    def test_positive_invitation_email_format(
        self,
        invites,
    ):

        for email in invites.get_column_values(2):

            assert re.fullmatch(
                r"[^@\s]+@[^@\s]+\.[^@\s]+",
                email,
            )

    def test_positive_invitation_status_not_empty(
        self,
        invites,
    ):

        for status in invites.get_column_values(3):

            assert status

    def test_positive_invitation_expiry_date_format(
        self,
        invites,
    ):

        for value in invites.get_column_values(4):

            normalized = " ".join(value.split())

            parsed = datetime.strptime(
                normalized,
                INVITATION_DATE_FORMAT,
            )

            assert isinstance(parsed, datetime)

    def test_positive_invitation_state_valid(
        self,
        invites,
    ):

        for state in invites.get_column_values(5):

            assert state in KNOWN_INVITATION_STATES

    def test_positive_invitation_status_icons(
        self,
        invites,
    ):

        for row in invites.rows.all():

            expect(
                row.locator(
                    "td:nth-child(4) .tag-z img"
                )
            ).to_be_visible()

    def test_positive_invitation_state_icons(
        self,
        invites,
    ):

        for row in invites.rows.all():

            expect(
                row.locator(
                    "td:nth-child(6) .tag-z img"
                )
            ).to_be_visible()

    def test_positive_invitation_row_keys_unique(
        self,
        invites,
    ):

        keys = [
            row.get_attribute("data-row-key")
            for row in invites.rows.all()
        ]

        assert all(keys)

        assert len(keys) == len(set(keys))


# ==============================================
# 13. INVITE NEW CLIENT MODAL
# ==============================================

@pytest.mark.positive
class TestInviteNewClientModal:

    def test_positive_invite_new_client_modal_opens(
        self,
        invite_form,
    ):

        expect(
            invite_form.invite_new_client_modal
        ).to_be_visible()

    def test_positive_invite_new_client_modal_title(
        self,
        invite_form,
    ):

        expect(
            invite_form.invite_new_client_modal.locator(
                ".modal-z-title"
            )
        ).to_have_text(
            "Invite New Client"
        )

    def test_positive_invite_new_client_close_icon(
        self,
        invite_form,
    ):

        expect(
            invite_form.invite_modal_close
        ).to_be_visible()

    def test_positive_invite_new_client_close_modal(
        self,
        invite_form,
    ):

        invite_form.close_invite_form()

    def test_positive_invite_new_client_modal_reopens(
        self,
        invite_form,
    ):

        invite_form.close_invite_form()
        invite_form.open_invite_form()

        expect(
            invite_form.invite_new_client_modal
        ).to_be_visible()


# ==============================================
# 14. INVITATION ACTION BUTTONS
# ==============================================

@pytest.mark.positive
class TestInvitationActions:

    def test_positive_reset_login_button_per_row(
        self,
        invites,
    ):

        assert (
            invites.reset_login_buttons.count()
            == invites.rows.count()
        )

    def test_positive_reset_login_buttons_visible(
        self,
        invites,
    ):

        for button in invites.reset_login_buttons.all():

            expect(button).to_be_visible()

    def test_positive_copy_invitation_button_per_row(
        self,
        invites,
    ):

        assert (
            invites.copy_invitation_buttons.count()
            == invites.rows.count()
        )

    def test_positive_copy_invitation_buttons_visible(
        self,
        invites,
    ):

        for button in invites.copy_invitation_buttons.all():

            expect(button).to_be_visible()

    def test_positive_delete_invitation_button_per_row(
        self,
        invites,
    ):

        assert (
            invites.delete_invitation_buttons.count()
            == invites.rows.count()
        )

    def test_positive_delete_invitation_buttons_visible(
        self,
        invites,
    ):

        for button in invites.delete_invitation_buttons.all():

            expect(button).to_be_visible()

    def test_positive_active_invitation_copy_enabled(
        self,
        invites,
    ):

        active_rows = invites.get_active_invitation_rows()

        if active_rows.count() == 0:

            pytest.skip(
                "No active invitations on current page."
            )

        for row in active_rows.all():

            expect(
                row.locator(
                    "button:has(i.fa-copy)"
                )
            ).to_be_enabled()

    def test_positive_active_invitation_copy_actionable(
        self,
        invites,
    ):

        active_rows = invites.get_active_invitation_rows()

        if active_rows.count() == 0:

            pytest.skip(
                "No active invitations on current page."
            )

        active_rows.first.locator(
            "button:has(i.fa-copy)"
        ).click(trial=True)


# ==============================================
# 15. NEGATIVE INVITATION ACTIONS
# ==============================================

@pytest.mark.negative
class TestInvitationNegativeActions:

    def test_negative_expired_invitation_copy_disabled(
        self,
        invites,
    ):

        expired_rows = invites.get_expired_invitation_rows()

        if expired_rows.count() == 0:

            pytest.skip(
                "No expired invitations on current page."
            )

        for row in expired_rows.all():

            expect(
                row.locator(
                    "button:has(i.fa-copy)"
                )
            ).to_be_disabled()

    def test_negative_expired_invitation_not_actionable(
        self,
        invites,
    ):

        expired_rows = invites.get_expired_invitation_rows()

        if expired_rows.count() == 0:

            pytest.skip(
                "No expired invitations on current page."
            )

        button = expired_rows.first.locator(
            "button:has(i.fa-copy)"
        )

        expect(button).to_be_disabled()

        assert not button.is_enabled()


# ==============================================
# 16. INVITATION DELETE CONFIRMATION
# ==============================================

@pytest.mark.positive
class TestDeleteInvitationConfirmation:

    def test_positive_delete_invitation_confirmation_opens(
        self,
        invites,
    ):

        invites.open_delete_invitation()

        expect(
            invites.delete_invite_modal
        ).to_be_visible()

        invites.cancel_delete_invitation()

    def test_positive_delete_invitation_confirmation_title(
        self,
        invites,
    ):

        invites.open_delete_invitation()

        expect(
            invites.delete_invite_modal.locator(
                ".modal-z-title"
            )
        ).to_have_text("Delete Invite")

        invites.cancel_delete_invitation()

    def test_positive_delete_invitation_warning_message(
        self,
        invites,
    ):

        invites.open_delete_invitation()

        expect(
            invites.delete_invite_modal.get_by_text(
                "Are you sure you want to delete this invite? "
                "This will permanently remove the record "
                "and free up the email address for reuse.",
                exact=True,
            )
        ).to_be_visible()

        invites.cancel_delete_invitation()

    def test_positive_delete_invitation_confirm_button_visible(
        self,
        invites,
    ):

        invites.open_delete_invitation()

        expect(
            invites.delete_invite_modal.get_by_role(
                "button",
                name="Delete",
                exact=True,
            )
        ).to_be_visible()

        invites.cancel_delete_invitation()

    def test_positive_delete_invitation_cancel_button_visible(
        self,
        invites,
    ):

        invites.open_delete_invitation()

        expect(
            invites.delete_invite_modal.get_by_role(
                "button",
                name="Cancel",
                exact=True,
            )
        ).to_be_visible()

        invites.cancel_delete_invitation()

    def test_positive_delete_invitation_cancel_closes_modal(
        self,
        invites,
    ):

        invites.open_delete_invitation()

        invites.cancel_delete_invitation()

    def test_positive_delete_invitation_close_icon(
        self,
        invites,
    ):

        invites.open_delete_invitation()

        invites.close_delete_invitation()


@pytest.mark.negative
class TestDeleteInvitationNegative:

    def test_negative_cancelled_invitation_delete_preserves_record(
        self,
        invites,
    ):

        invites.require_rows()
        row = invites.rows.first
        cells = row.locator("td").all_inner_texts()
        assert len(cells) >= 6, "Invitation identity columns missing"
        identity = [value.strip() for value in cells[:6]]
        assert identity[0] and identity[2], "Invitation name/email missing"
        matching = invites.rows
        for value in identity[:3]:
            matching = matching.filter(has=invites.page.get_by_role("cell", name=value, exact=True))
        expect(matching).to_have_count(1)
        invites.open_delete_invitation(target_row=matching)
        invites.cancel_delete_invitation()
        invites.wait_for_table()
        expect(matching).to_have_count(1, timeout=15000)
        expect(matching).to_be_visible()
        assert [v.strip() for v in matching.locator("td").all_inner_texts()[:6]] == identity


    def test_negative_closed_invitation_delete_preserves_record(
            self,
            invites,
    ):
        invites.require_rows()

        row = invites.rows.first

        values = invites.get_row_values(row)

        client_name = values[0]
        client_email = values[2]

        target_row = invites.rows.filter(
            has=invites.page.get_by_role(
                "cell",
                name=client_email,
                exact=True,
            )
        ).filter(
            has=invites.page.get_by_role(
                "cell",
                name=client_name,
                exact=True,
            )
        )

        expect(target_row).to_have_count(1)

        print(f"\nTarget invitation: {client_name}")
        print(f"Target email: {client_email}")

        print("\nRecords before closing:")
        print(invites.get_column_values(2))

        invites.open_delete_invitation(
            target_row=target_row
        )

        invites.close_delete_invitation()

        print("\nRecords after closing:")
        print(invites.get_column_values(2))

        print(f"\nCurrent URL: {invites.page.url}")

        if invites.active_page.is_visible():
            print(
                f"Current page: "
                f"{invites.current_page_number()}"
            )

        expect(target_row).to_have_count(
            1,
            timeout=15000,
        )

        expect(target_row).to_be_visible()

        print(f"Invitation preserved: {client_name}")


# ==============================================
# 17. INVITATION PAGINATION
# ==============================================

@pytest.mark.positive
class TestInvitationPagination:

    def test_positive_invitation_pagination_visible(
        self,
        invites,
    ):

        expect(
            invites.pagination
        ).to_be_visible()

    def test_positive_invitation_default_page_number(
        self,
        invites,
    ):

        assert invites.current_page_number() == 1

    def test_positive_invitation_previous_button_visible(
        self,
        invites,
    ):

        expect(
            invites.previous_page
        ).to_be_visible()

    def test_positive_invitation_next_button_visible(
        self,
        invites,
    ):

        expect(
            invites.next_page
        ).to_be_visible()

    def test_positive_invitation_next_page_navigation(
        self,
        invites,
    ):

        if invites.next_page.is_disabled():

            pytest.skip(
                "Only one invitation page available."
            )

        invites.go_to_next_page()

        assert invites.current_page_number() == 2

    def test_positive_invitation_previous_page_navigation(
        self,
        invites,
    ):

        if invites.next_page.is_disabled():

            pytest.skip(
                "Only one invitation page available."
            )

        invites.go_to_next_page()
        invites.go_to_previous_page()

        assert invites.current_page_number() == 1

    def test_positive_invitation_page_size_selector(
        self,
        invites,
    ):

        if invites.page_size_selector.count() == 0:

            pytest.skip(
                "Page size selector is unavailable "
                "for the current dataset."
            )

        expect(
            invites.page_size_selector
        ).to_be_visible()


@pytest.mark.negative
class TestInvitationPaginationNegative:

    def test_negative_invitation_previous_disabled_first_page(
        self,
        invites,
    ):

        expect(
            invites.previous_page
        ).to_be_disabled()

    def test_negative_invitation_next_disabled_single_page(
        self,
        invites,
    ):

        if invites.pagination.locator(
            ".ant-pagination-item"
        ).count() != 1:

            pytest.skip(
                "Multiple invitation pages available."
            )

        expect(
            invites.next_page
        ).to_be_disabled()


# ==============================================
# 18. SECURITY
# ==============================================

@pytest.mark.negative
class TestAccessControlSecurity:

    @pytest.mark.parametrize(
        "route",
        [
            ACCESS_CONTROL_ROUTE,
            ACCESS_CONTROL_ROUTE + "?tab=invite",
        ],
    )
    def test_negative_access_control_without_login(
        self,
        browser,
        review_origin,
        route,
    ):

        # Create an isolated browser context so that
        # existing authentication cannot be reused.

        context = browser.new_context()

        try:

            page = context.new_page()

            page.goto(
                review_origin + route,
                wait_until="domcontentloaded",
            )

            expect(page).to_have_url(
                re.compile(
                    tenant_text(r".*/nolimit/login/?(?:[?#].*)?$")
                ),
                timeout=30000,
            )

            expect(
                page.get_by_role(
                    "heading",
                    name="Log in",
                    exact=True,
                )
            ).to_be_visible()

            expect(
                page.locator("main").get_by_role(
                    "heading",
                    name="Access Control",
                    exact=True,
                )
            ).to_have_count(0)

        finally:

            context.close()

    def test_negative_access_control_after_logout(
            self,
            access,
    ):

        login_url = re.compile(
            tenant_text(r".*/nolimit/login/?(?:[?#].*)?$")
        )

        home = HomePage(access.page)
        expect(access.logout_button).to_be_visible()
        home.logout()
        expect(access.page).to_have_url(login_url, timeout=30000)
        expect(access.login_heading).to_be_visible()
        expect(access.logout_button).to_be_hidden()
        expect(home.confirm_logout_button).to_be_hidden()

        # Attempt to access the protected page.
        access.page.goto(
            access.origin + ACCESS_CONTROL_ROUTE,
            wait_until="domcontentloaded",
        )

        expect(access.page).to_have_url(
            login_url,
            timeout=30000,
        )

        expect(
            access.heading
        ).to_have_count(0)

        expect(
            access.login_heading
        ).to_be_visible()

        expect(home.navbar).to_be_hidden()
        print("Unauthorized access blocked successfully.")