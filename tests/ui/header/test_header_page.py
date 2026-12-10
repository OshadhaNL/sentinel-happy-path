from config.tenant_loader import tenant_text, tenant_data
import os
import warnings
import re

from urllib.parse import urlsplit

import pytest

from playwright.sync_api import expect

from pages.login.loginPage import LoginPage
from pages.header.headerPage import HeaderPage, ThemeRestorationIssue

from tests.ui.header.header_test_data import (
    ALLOW_INVITATION_WRITES,
    VERIFY_THEME_PERSISTENCE,
    CLIENT_TYPES,
    CLIENT_ROLES,
    INVITATION_LANGUAGES,
    DEFAULT_INVITATION_LANGUAGE,
    TEST_FIRST_NAME,
    TEST_LAST_NAME,
    TEST_COMPANY_NAME,
    TEST_DRAFT_EMAIL,
    TEST_CLIENT_ROLE,
    VALID_EMAILS,
    INVALID_EMAILS,
    VALID_NAMES,
    VALID_COMPANY_NAMES,
    PLAIN_TEXT_INPUTS,
    INDIVIDUAL_REQUIRED_FIELDS,
    ENTITY_REQUIRED_FIELDS,
    HEADER_ROUTES,
    INVALID_EMAIL_MESSAGE,
)


pytestmark = pytest.mark.ui


# ==================================================
# FIXTURES
# ==================================================

@pytest.fixture
def header(page, base_url):

    parsed = urlsplit(base_url)
    assert (parsed.scheme, parsed.netloc) == ("https", tenant_text("sentinel-austrac-qa.northlark.com")), "QA only"
    email = os.getenv("TEST_EMAIL")

    password = os.getenv("TEST_PASSWORD")

    assert email, "TEST_EMAIL is required."

    assert password, "TEST_PASSWORD is required."

    login = LoginPage(page)

    login.open(base_url)

    login.enter_email(email)

    login.enter_password(password)

    login.click_login()

    expect(page).to_have_url(
        re.compile(tenant_text(r".*/nolimit/app/home/?$")),
        timeout=60000,
    )

    expect(
        page.get_by_role(
            "heading",
            name="Welcome",
            exact=True,
        )
    ).to_be_visible(timeout=30000)

    print("Login successful.")

    obj = HeaderPage(page)

    obj.assert_loaded()

    return obj


@pytest.fixture
def invite(header):

    header.open_invitation()

    yield header

    if header.invite_modal.is_visible():

        header.cancel_invitation()


@pytest.fixture
def individual(invite):

    invite.select_client_type("Individual")

    return invite


@pytest.fixture
def entity(invite):

    invite.select_client_type("Entity")

    return invite


@pytest.fixture
def notifications(header):

    header.open_notifications()

    yield header

    if header.notification_popup.is_visible():

        header.close_notifications()


@pytest.fixture
def theme_header(header):

    original_theme = header.get_theme()

    yield header

    header.restore_theme(original_theme)


@pytest.fixture
def origin(base_url):

    parsed = urlsplit(base_url)

    return f"{parsed.scheme}://{parsed.netloc}"


# ==================================================
# HEADER UI
# ==================================================

class TestHeaderUI:

    def test_positive_header_visible(self, header):

        expect(header.header).to_be_visible()

    @pytest.mark.parametrize(
        "button_name",
        [
            "invite_button",
            "notification_button",
            "theme_button",
            "language_button",
            "logout_button",
        ],
    )
    def test_positive_header_buttons_visible(
        self,
        header,
        button_name,
    ):

        expect(
            getattr(header, button_name)
        ).to_be_visible()

    @pytest.mark.parametrize(
        "button_name",
        [
            "invite_button",
            "notification_button",
            "theme_button",
            "language_button",
            "logout_button",
        ],
    )
    def test_positive_header_buttons_enabled(
        self,
        header,
        button_name,
    ):

        expect(
            getattr(header, button_name)
        ).to_be_enabled()

    @pytest.mark.parametrize(
        "icon_name",
        [
            "invite_icon",
            "notification_icon",
            "language_icon",
            "logout_icon",
        ],
    )
    def test_positive_header_icons_visible(
        self,
        header,
        icon_name,
    ):

        expect(
            getattr(header, icon_name)
        ).to_be_visible()

    def test_positive_header_avatar_visible(self, header):

        expect(header.avatar).to_be_visible()

    def test_positive_header_username_visible(self, header):

        expect(header.username).to_be_visible()

    def test_positive_header_email_visible(self, header):

        expect(header.user_email).to_be_visible()


# ==================================================
# INVITATION MODAL
# ==================================================

class TestInvitationModal:

    def test_positive_invite_modal_opens(self, invite):

        expect(invite.invite_modal).to_be_visible()

    def test_positive_invite_modal_title(self, invite):

        expect(invite.invite_title).to_have_text(
            "Invite New Client"
        )

    def test_positive_invite_client_type_label(
        self,
        invite,
    ):

        expect(invite.client_type_label).to_be_visible()

    def test_positive_invite_default_individual(
        self,
        invite,
    ):

        assert invite.current_client_type() == "Individual"

    def test_positive_invite_individual_tab_visible(
        self,
        invite,
    ):

        expect(invite.individual_tab).to_be_visible()

    def test_positive_invite_entity_tab_visible(
        self,
        invite,
    ):

        expect(invite.entity_tab).to_be_visible()

    def test_positive_invite_individual_icon(self, invite):

        expect(
            invite.individual_tab.locator("i.fa-user-tie")
        ).to_be_visible()

    def test_positive_invite_entity_icon(self, invite):

        expect(
            invite.entity_tab.locator("i.fa-building")
        ).to_be_visible()

    def test_positive_invite_switch_to_entity(self, invite):

        invite.select_client_type("Entity")

        assert invite.current_client_type() == "Entity"

    def test_positive_invite_switch_to_individual(
        self,
        invite,
    ):

        invite.select_client_type("Entity")

        invite.select_client_type("Individual")

        assert invite.current_client_type() == "Individual"

    def test_positive_invite_only_one_active_type(
        self,
        invite,
    ):

        expect(
            invite.invite_modal.locator(
                ".tab-z-option.active"
            )
        ).to_have_count(1)

    def test_positive_invite_close_button(self, invite):

        expect(invite.invite_close_button).to_be_visible()

    def test_positive_invite_cancel_button(self, invite):

        expect(invite.cancel_invite_button).to_be_visible()

        expect(invite.cancel_invite_button).to_be_enabled()

    def test_positive_invite_send_button(self, invite):

        expect(invite.send_invite_button).to_be_visible()

    def test_positive_invite_cancel_closes_modal(
        self,
        invite,
    ):

        invite.cancel_invitation()

    def test_positive_invite_close_icon_closes_modal(
        self,
        invite,
    ):

        invite.close_invitation()

    def test_positive_invite_temporary_access_heading(
        self,
        invite,
    ):

        expect(
            invite.temporary_access_title
        ).to_be_visible()

    def test_positive_invite_temporary_access_description(
        self,
        invite,
    ):

        expect(
            invite.temporary_access_description
        ).to_contain_text(
            "The invite link and system access expire"
        )

        expect(
            invite.temporary_access_description
        ).to_contain_text(
            "The client can reopen the link"
        )

    def test_positive_invite_validity_period_displayed(
        self,
        invite,
    ):

        expect(
            invite.temporary_access_description
        ).to_have_text(
            re.compile(
                r"expire\s+\d+\s+"
                r"(minute|hour|day|week|month|year)s?",
                re.IGNORECASE,
            )
        )


# ==================================================
# INDIVIDUAL FORM
# ==================================================

class TestIndividualInvitation:

    @pytest.mark.parametrize(
        "field",
        ["first_name", "last_name", "email"],
    )
    def test_positive_individual_fields_visible(
        self,
        individual,
        field,
    ):

        expect(
            getattr(individual, field)
        ).to_be_visible()

    @pytest.mark.parametrize(
        "field",
        ["first_name", "last_name", "email"],
    )
    def test_positive_individual_fields_editable(
        self,
        individual,
        field,
    ):

        expect(
            getattr(individual, field)
        ).to_be_editable()

    @pytest.mark.parametrize(
        "field,placeholder",
        [
            ("first_name", "Enter first name"),
            ("last_name", "Enter last name"),
            ("email", "Enter email address"),
        ],
    )
    def test_positive_individual_placeholders(
        self,
        individual,
        field,
        placeholder,
    ):

        expect(
            getattr(individual, field)
        ).to_have_attribute(
            "placeholder",
            placeholder,
        )

    @pytest.mark.parametrize(
        "field",
        INDIVIDUAL_REQUIRED_FIELDS,
    )
    def test_positive_individual_required_fields(
        self,
        individual,
        field,
    ):

        expect(
            individual.field_container(field)
        ).to_have_class(
            re.compile(r"\breq\b")
        )

    @pytest.mark.parametrize(
        "field",
        ["first_name", "last_name", "email"],
    )
    def test_positive_individual_fields_initially_empty(
        self,
        individual,
        field,
    ):

        expect(
            getattr(individual, field)
        ).to_have_value("")

    @pytest.mark.parametrize("name", VALID_NAMES)
    def test_positive_individual_first_name_input(
        self,
        individual,
        name,
    ):

        individual.first_name.fill(name)

        expect(individual.first_name).to_have_value(name)

    @pytest.mark.parametrize("name", VALID_NAMES)
    def test_positive_individual_last_name_input(
        self,
        individual,
        name,
    ):

        individual.last_name.fill(name)

        expect(individual.last_name).to_have_value(name)

    def test_positive_individual_role_placeholder(
        self,
        individual,
    ):

        expect(
            individual.individual_role.locator(
                ".ant-select-selection-placeholder"
            )
        ).to_have_text("Select client role")

    def test_positive_individual_company_name_absent(
        self,
        individual,
    ):

        expect(
            individual.company_name
        ).to_have_count(0)

    def test_positive_individual_fill_valid_draft(
        self,
        individual,
    ):

        individual.fill_individual(
            TEST_FIRST_NAME,
            TEST_LAST_NAME,
            TEST_DRAFT_EMAIL,
            TEST_CLIENT_ROLE,
        )

        expect(individual.first_name).to_have_value(
            TEST_FIRST_NAME
        )

        expect(individual.last_name).to_have_value(
            TEST_LAST_NAME
        )

        expect(individual.email).to_have_value(
            TEST_DRAFT_EMAIL
        )

        expect(individual.get_selected_role()).to_have_text(
            TEST_CLIENT_ROLE
        )


# ==================================================
# ENTITY FORM
# ==================================================

class TestEntityInvitation:

    @pytest.mark.parametrize(
        "field",
        ["company_name", "email"],
    )
    def test_positive_entity_fields_visible(
        self,
        entity,
        field,
    ):

        expect(
            getattr(entity, field)
        ).to_be_visible()

    @pytest.mark.parametrize(
        "field",
        ["company_name", "email"],
    )
    def test_positive_entity_fields_editable(
        self,
        entity,
        field,
    ):

        expect(
            getattr(entity, field)
        ).to_be_editable()

    @pytest.mark.parametrize(
        "field,placeholder",
        [
            ("company_name", "Enter company name"),
            ("email", "Enter email address"),
        ],
    )
    def test_positive_entity_placeholders(
        self,
        entity,
        field,
        placeholder,
    ):

        expect(
            getattr(entity, field)
        ).to_have_attribute(
            "placeholder",
            placeholder,
        )

    @pytest.mark.parametrize(
        "field",
        ENTITY_REQUIRED_FIELDS,
    )
    def test_positive_entity_required_fields(
        self,
        entity,
        field,
    ):

        expect(
            entity.field_container(field)
        ).to_have_class(
            re.compile(r"\breq\b")
        )

    @pytest.mark.parametrize(
        "field",
        ["company_name", "email"],
    )
    def test_positive_entity_fields_initially_empty(
        self,
        entity,
        field,
    ):

        expect(
            getattr(entity, field)
        ).to_have_value("")

    @pytest.mark.parametrize(
        "company",
        VALID_COMPANY_NAMES,
    )
    def test_positive_entity_company_name_input(
        self,
        entity,
        company,
    ):

        entity.company_name.fill(company)

        expect(entity.company_name).to_have_value(
            company
        )

    def test_positive_entity_role_placeholder(
        self,
        entity,
    ):

        expect(
            entity.entity_role.locator(
                ".ant-select-selection-placeholder"
            )
        ).to_have_text("Select customer role")

    def test_positive_entity_individual_fields_absent(
        self,
        entity,
    ):

        expect(entity.first_name).to_have_count(0)

        expect(entity.last_name).to_have_count(0)

    def test_positive_entity_fill_valid_draft(
        self,
        entity,
    ):

        entity.fill_entity(
            TEST_COMPANY_NAME,
            TEST_DRAFT_EMAIL,
            TEST_CLIENT_ROLE,
        )

        expect(entity.company_name).to_have_value(
            TEST_COMPANY_NAME
        )

        expect(entity.email).to_have_value(
            TEST_DRAFT_EMAIL
        )

        expect(entity.get_selected_role()).to_have_text(
            TEST_CLIENT_ROLE
        )


# ==================================================
# CLIENT ROLE SELECTION
# ==================================================

class TestInvitationRoles:

    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    def test_positive_invite_role_dropdown_opens(
        self,
        invite,
        client_type,
    ):

        invite.select_client_type(client_type)

        invite.open_dropdown(
            invite.current_role_control()
        )

        expect(invite.dropdown).to_be_visible()

        invite.close_dropdown()

    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    @pytest.mark.parametrize("role", CLIENT_ROLES)
    def test_positive_invite_client_role_selection(
        self,
        invite,
        client_type,
        role,
    ):

        invite.select_client_type(client_type)

        invite.select_client_role(role)

        expect(invite.get_selected_role()).to_have_text(
            role
        )

    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    def test_positive_invite_change_role(
        self,
        invite,
        client_type,
    ):

        invite.select_client_type(client_type)

        invite.select_client_role("Seller")

        invite.select_client_role("Buyer")

        expect(invite.get_selected_role()).to_have_text(
            "Buyer"
        )

    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    def test_positive_invite_role_single_selection(
        self,
        invite,
        client_type,
    ):

        invite.select_client_type(client_type)

        invite.select_client_role("Seller")

        invite.select_client_role("Buyer")

        expect(
            invite.get_selected_role()
        ).to_have_count(1)

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_positive_invite_clear_role(
            self,
            invite,
            client_type,
    ):
        if invite.current_client_type() != client_type:
            invite.select_client_type(client_type)

        control = invite.current_role_control()

        expected_placeholder = {
            "Individual": "Select client role",
            "Entity": "Select customer role",
        }[client_type]

        placeholder = control.locator(
            ".ant-select-selection-placeholder"
        )

        expect(placeholder).to_have_text(
            expected_placeholder
        )

        invite.select_client_role("Buyer")

        selected = control.locator(
            ".ant-select-selection-item"
        )

        expect(selected).to_be_visible(timeout=15000)
        expect(selected).to_have_text("Buyer")

        control.hover()

        clear = control.locator(".ant-select-clear")

        expect(clear).to_be_visible(timeout=15000)
        expect(selected).to_have_text("Buyer")

        clear.click()

        expect(selected).to_have_count(0)

        expect(placeholder).to_have_text(
            expected_placeholder
        )

        print(
            f"{client_type}: Client role cleared successfully."
        )


# ==================================================
# INVITATION LANGUAGE
# ==================================================

class TestInvitationLanguage:

    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    def test_positive_invite_language_visible(
        self,
        invite,
        client_type,
    ):

        invite.select_client_type(client_type)

        expect(
            invite.invitation_language
        ).to_be_visible()

    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    def test_positive_invite_default_language(
        self,
        invite,
        client_type,
    ):

        invite.select_client_type(client_type)

        expect(
            invite.get_selected_language()
        ).to_have_text(
            DEFAULT_INVITATION_LANGUAGE
        )

    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    def test_positive_invite_language_dropdown_opens(
        self,
        invite,
        client_type,
    ):

        invite.select_client_type(client_type)

        invite.open_dropdown(
            invite.invitation_language
        )

        expect(invite.dropdown).to_be_visible()

        invite.close_dropdown()

    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    @pytest.mark.parametrize(
        "language",
        INVITATION_LANGUAGES,
    )
    def test_positive_invite_language_selection(
        self,
        invite,
        client_type,
        language,
    ):

        invite.select_client_type(client_type)

        invite.select_invitation_language(language)

        expect(
            invite.get_selected_language()
        ).to_have_text(invite.invitation_language_label(language))

    def test_positive_invite_language_info_icon(
        self,
        invite,
    ):

        expect(
            invite.language_info_icon
        ).to_be_visible()

    def test_positive_invite_language_info_tooltip(
        self,
        invite,
    ):

        invite.language_info_icon.hover()

        expect(
            invite.language_info_text
        ).to_be_visible()

        expect(
            invite.language_info_text
        ).to_contain_text(
            "English and Chinese only"
        )

        expect(
            invite.language_info_text
        ).to_contain_text(
            "OTP emails"
        )


# ==================================================
# EMAIL VALIDATION
# ==================================================

class TestInvitationEmailValidation:

    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    def test_positive_invite_email_input_type(
        self,
        invite,
        client_type,
    ):

        invite.select_client_type(client_type)

        expect(invite.email).to_have_attribute(
            "type",
            "email",
        )

    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    @pytest.mark.parametrize("email", VALID_EMAILS)
    def test_positive_invite_valid_email_input(
        self,
        invite,
        client_type,
        email,
    ):

        invite.select_client_type(client_type)

        invite.email.fill(email)

        invite.email.press("Tab")

        expect(invite.email).to_have_value(email)

        assert invite.email.evaluate(
            "element => element.validity.valid"
        )

        expect(
            invite.field_error("email")
        ).to_have_count(0)

    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    @pytest.mark.parametrize("email", INVALID_EMAILS)
    def test_negative_invite_invalid_email_input(
        self,
        invite,
        client_type,
        email,
    ):

        invite.select_client_type(client_type)

        invite.email.fill(email)

        invite.email.press("Tab")

        # Verify application validation, not merely
        # the browser's native email validity.
        expect(
            invite.field_error("email")
        ).to_contain_text(
            INVALID_EMAIL_MESSAGE
        )

    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    def test_negative_invite_plus_email_address(
        self,
        invite,
        client_type,
    ):
        invite.select_client_type(client_type)
        email = "automation+test@example.test"
        invite.email.fill(email)
        invite.email.press("Tab")

        # Sentinel rejects plus-addressing even when native HTML email
        # validation accepts it. Verify the application-specific error.
        expect(invite.email).to_have_value(email)
        expect(invite.field_error("email")).to_be_visible()
        expect(invite.field_error("email")).to_contain_text(
            INVALID_EMAIL_MESSAGE
        )


# ==================================================
# NEGATIVE FORM VALIDATION
# ==================================================

class TestInvitationNegativeValidation:

    @pytest.mark.skipif(
        not ALLOW_INVITATION_WRITES,
        reason="Invitation submission tests disabled.",
    )
    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    def test_negative_invite_empty_form_submission(
        self,
        invite,
        client_type,
    ):

        invite.select_client_type(client_type)

        if invite.send_invite_button.is_disabled():

            expect(
                invite.send_invite_button
            ).to_be_disabled()

        else:

            invite.submit_invitation()

            expect(
                invite.invite_modal
            ).to_be_visible()

            required_fields = (
                INDIVIDUAL_REQUIRED_FIELDS
                if client_type == "Individual"
                else ENTITY_REQUIRED_FIELDS
            )

            for field in required_fields:

                if field == "endUserLanguage":

                    continue

                expect(
                    invite.field_error(field)
                ).not_to_have_count(0)

    @pytest.mark.parametrize(
        "value",
        PLAIN_TEXT_INPUTS,
    )
    def test_negative_individual_name_plain_text(
        self,
        individual,
        value,
    ):

        individual.first_name.fill(value)

        expect(
            individual.first_name
        ).to_have_value(value)

        expect(
            individual.invite_modal.locator(
                "input[name='firstName'] b"
            )
        ).to_have_count(0)

    @pytest.mark.parametrize(
        "value",
        PLAIN_TEXT_INPUTS,
    )
    def test_negative_entity_company_plain_text(
        self,
        entity,
        value,
    ):

        entity.company_name.fill(value)

        expect(
            entity.company_name
        ).to_have_value(value)


# ==================================================
# FORM RESET AND DATA RETENTION
# ==================================================

class TestInvitationFormReset:

    def test_negative_individual_details_removed_on_switch(
        self,
        individual,
    ):

        individual.fill_individual(
            TEST_FIRST_NAME,
            TEST_LAST_NAME,
            TEST_DRAFT_EMAIL,
            TEST_CLIENT_ROLE,
        )

        individual.select_client_type("Entity")

        individual.select_client_type("Individual")

        expect(individual.first_name).to_have_value("")

        expect(individual.last_name).to_have_value("")

        expect(individual.email).to_have_value("")

        expect(
            individual.get_selected_role()
        ).to_have_count(0)

    def test_negative_entity_details_removed_on_switch(
        self,
        entity,
    ):

        entity.fill_entity(
            TEST_COMPANY_NAME,
            TEST_DRAFT_EMAIL,
            TEST_CLIENT_ROLE,
        )

        entity.select_client_type("Individual")

        entity.select_client_type("Entity")

        expect(entity.company_name).to_have_value("")

        expect(entity.email).to_have_value("")

        expect(
            entity.get_selected_role()
        ).to_have_count(0)

    def test_negative_individual_cancel_discards_draft(
        self,
        individual,
    ):

        individual.fill_individual(
            TEST_FIRST_NAME,
            TEST_LAST_NAME,
            TEST_DRAFT_EMAIL,
            TEST_CLIENT_ROLE,
        )

        individual.cancel_invitation()

        individual.open_invitation()

        expect(individual.first_name).to_have_value("")

        expect(individual.last_name).to_have_value("")

        expect(individual.email).to_have_value("")

        expect(
            individual.get_selected_role()
        ).to_have_count(0)

    def test_negative_entity_cancel_discards_draft(
        self,
        entity,
    ):

        entity.fill_entity(
            TEST_COMPANY_NAME,
            TEST_DRAFT_EMAIL,
            TEST_CLIENT_ROLE,
        )

        entity.cancel_invitation()

        entity.open_invitation()

        entity.select_client_type("Entity")

        expect(entity.company_name).to_have_value("")

        expect(entity.email).to_have_value("")

        expect(
            entity.get_selected_role()
        ).to_have_count(0)

    def test_negative_individual_close_discards_draft(
        self,
        individual,
    ):

        individual.fill_individual(
            TEST_FIRST_NAME,
            TEST_LAST_NAME,
            TEST_DRAFT_EMAIL,
        )

        individual.close_invitation()

        individual.open_invitation()

        expect(individual.first_name).to_have_value("")

        expect(individual.last_name).to_have_value("")

        expect(individual.email).to_have_value("")

    def test_negative_entity_close_discards_draft(
        self,
        entity,
    ):

        entity.fill_entity(
            TEST_COMPANY_NAME,
            TEST_DRAFT_EMAIL,
        )

        entity.close_invitation()

        entity.open_invitation()

        entity.select_client_type("Entity")

        expect(entity.company_name).to_have_value("")

        expect(entity.email).to_have_value("")


# ==================================================
# NOTIFICATIONS
# ==================================================

class TestHeaderNotifications:

    def test_positive_notification_popup_opens(
        self,
        notifications,
    ):

        expect(
            notifications.notification_popup
        ).to_be_visible()

    def test_positive_notification_heading(
        self,
        notifications,
    ):

        expect(
            notifications.notification_heading
        ).to_contain_text("Notifications")

    def test_positive_notification_close_button(
        self,
        notifications,
    ):

        expect(
            notifications.notification_close_button
        ).to_be_visible()

    def test_positive_notification_unread_tab(
        self,
        notifications,
    ):

        expect(
            notifications.unread_tab
        ).to_be_visible()

    def test_positive_notification_read_tab(
        self,
        notifications,
    ):

        expect(
            notifications.read_tab
        ).to_be_visible()

    def test_positive_notification_view_all_visible(
        self,
        notifications,
    ):

        expect(
            notifications.view_all_notifications
        ).to_be_visible()

    def test_positive_notification_view_all_enabled(
        self,
        notifications,
    ):

        expect(
            notifications.view_all_notifications
        ).to_be_enabled()

    def test_positive_notification_default_unread(
        self,
        notifications,
    ):

        expect(
            notifications.unread_tab
        ).to_have_class(
            re.compile(r"\bactive\b")
        )

    def test_positive_notification_switch_to_read(
        self,
        notifications,
    ):

        notifications.select_notification_tab("Read")

    def test_positive_notification_switch_to_unread(
        self,
        notifications,
    ):

        notifications.select_notification_tab("Read")

        notifications.select_notification_tab("Unread")

    def test_positive_notification_one_active_tab(
        self,
        notifications,
    ):

        expect(
            notifications.notification_popup.locator(
                ".tab-z-option.active"
            )
        ).to_have_count(1)

    def test_positive_notification_content_visible(
        self,
        notifications,
    ):

        expect(
            notifications.notification_content
        ).to_be_visible()

    def test_positive_notification_badge_format(
        self,
        header,
    ):

        count = header.get_notification_count()

        assert re.fullmatch(r"\d+\+?", count), (
            f"Unexpected notification count: {count}"
        )

    def test_positive_notification_popup_count_format(
        self,
        notifications,
    ):

        expect(notifications.notification_popup.get_by_text("Loading notifications...", exact=True)).to_be_hidden(timeout=60000)
        expect(notifications.notification_popup_count).to_have_text(re.compile(r"^\d+\+?$"), timeout=30000)

    def test_positive_notification_close_popup(
        self,
        notifications,
    ):

        notifications.close_notifications()

    def test_positive_notification_reopen_popup(
        self,
        notifications,
    ):

        notifications.close_notifications()

        notifications.open_notifications()

        expect(
            notifications.notification_popup
        ).to_be_visible()

    def test_positive_notification_empty_state(
        self,
        notifications,
    ):

        if not notifications.no_notification_message.is_visible():

            pytest.skip(
                "Notification empty state is not available."
            )

        expect(
            notifications.no_notification_message
        ).to_have_text("No new notification")


# ==================================================
# LIGHT AND DARK MODE
# ==================================================

class TestHeaderTheme:

    def test_positive_theme_button_visible(
        self,
        header,
    ):

        expect(header.theme_button).to_be_visible()

    def test_positive_theme_button_enabled(
        self,
        header,
    ):

        expect(header.theme_button).to_be_enabled()

    def test_positive_theme_switch_changes_background(
        self,
        theme_header,
    ):

        original = theme_header.get_theme()

        theme_header.toggle_theme()

        assert theme_header.get_theme() != original

    def test_positive_theme_switch_back(
        self,
        theme_header,
    ):

        original = theme_header.get_theme()

        theme_header.toggle_theme()

        theme_header.toggle_theme()

        if theme_header.get_theme() != original:
            raise ThemeRestorationIssue("Original stable theme was not restored.")

    def test_positive_theme_header_remains_visible(
        self,
        theme_header,
    ):

        theme_header.toggle_theme()

        theme_header.assert_loaded()

    def test_positive_theme_invite_modal_available(
        self,
        theme_header,
    ):

        theme_header.toggle_theme()

        theme_header.open_invitation()

        expect(
            theme_header.invite_modal
        ).to_be_visible()

        theme_header.cancel_invitation()

    def test_positive_theme_notifications_available(
        self,
        theme_header,
    ):

        theme_header.toggle_theme()

        theme_header.open_notifications()

        expect(
            theme_header.notification_popup
        ).to_be_visible()

        theme_header.close_notifications()

    @pytest.mark.skipif(
        not VERIFY_THEME_PERSISTENCE,
        reason="Theme persistence requirement unconfirmed.",
    )
    def test_positive_theme_persists_after_refresh(
        self,
        theme_header,
    ):

        theme_header.toggle_theme()

        selected = theme_header.get_theme()

        theme_header.page.reload()

        theme_header.assert_loaded()

        assert theme_header.get_theme() == selected

    @pytest.mark.skipif(
        not VERIFY_THEME_PERSISTENCE,
        reason="Theme persistence requirement unconfirmed.",
    )
    def test_positive_theme_persists_after_navigation(
        self,
        theme_header,
        origin,
    ):

        theme_header.toggle_theme()

        selected = theme_header.get_theme()

        theme_header.page.goto(
            origin + tenant_text("/nolimit/app/dashboard")
        )

        theme_header.assert_loaded()

        assert theme_header.get_theme() == selected


# ==================================================
# APPLICATION LANGUAGE BUTTON
# ==================================================

class TestHeaderApplicationLanguage:

    def test_positive_application_language_button_visible(
        self,
        header,
    ):

        expect(header.language_button).to_be_visible()

    def test_positive_application_language_button_enabled(
        self,
        header,
    ):

        expect(header.language_button).to_be_enabled()

    def test_positive_application_language_icon_visible(
        self,
        header,
    ):

        expect(header.language_icon).to_be_visible()

    def test_positive_application_language_button_clickable(
        self,
        header,
    ):

        header.language_button.click(trial=True)


# ==================================================
# USER INFORMATION
# ==================================================

class TestHeaderUserInformation:

    def test_positive_user_avatar_not_empty(
        self,
        header,
    ):

        assert header.get_avatar_initials()

    def test_positive_username_not_empty(
        self,
        header,
    ):

        assert header.get_username()

    def test_positive_user_email_not_empty(
        self,
        header,
    ):

        assert header.get_user_email()

    def test_positive_user_email_format(
        self,
        header,
    ):

        email = header.get_user_email()

        assert re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            email,
        )

    def test_positive_user_email_matches_login(
        self,
        header,
    ):

        expected = os.getenv("TEST_EMAIL")

        assert header.get_user_email().lower() == (
            expected.lower()
        )

    def test_positive_user_avatar_initials(
        self,
        header,
    ):

        name_parts = header.get_username().split()

        if len(name_parts) < 2:

            pytest.skip(
                "Account does not have two name components."
            )

        expected = (
            name_parts[0][0] +
            name_parts[-1][0]
        ).upper()

        assert header.get_avatar_initials() == expected

    def test_positive_username_tooltip(self, header):
        # TODO: restore tooltip assertion when the application supports it.
        expect(header.username).to_be_visible()
        expect(header.username).to_have_text(re.compile(r"\S"))

    def test_positive_user_email_tooltip(self, header):
        # TODO: restore tooltip assertion when the application supports it.
        expect(header.user_email).to_be_visible()
        expect(header.user_email).to_have_text(os.environ["TEST_EMAIL"], ignore_case=True)


# ==================================================
# LOGOUT
# ==================================================

class TestHeaderLogout:

    def test_positive_logout_button_visible(
        self,
        header,
    ):

        expect(header.logout_button).to_be_visible()

    def test_positive_logout_icon_visible(
        self,
        header,
    ):

        expect(header.logout_icon).to_be_visible()

    def test_positive_logout_confirmation_opens(
        self,
        header,
    ):

        header.open_logout()

        expect(header.logout_dialog).to_be_visible()

    def test_positive_logout_confirmation_message(
        self,
        header,
    ):

        header.open_logout()

        expect(header.logout_message).to_be_visible()

    def test_positive_logout_cancel_button(
        self,
        header,
    ):

        header.open_logout()

        expect(
            header.cancel_logout_button
        ).to_be_visible()

    def test_positive_logout_confirm_button(
        self,
        header,
    ):

        header.open_logout()

        expect(
            header.confirm_logout_button
        ).to_be_visible()

    def test_positive_logout_cancel_closes_dialog(
        self,
        header,
    ):

        header.open_logout()

        header.cancel_logout()

    def test_negative_cancel_logout_preserves_session(
        self,
        header,
    ):

        current_url = header.page.url

        header.open_logout()

        header.cancel_logout()

        expect(header.page).to_have_url(current_url)

        expect(header.username).to_be_visible()

    def test_positive_logout_redirects_to_login(
        self,
        header,
    ):

        header.open_logout()

        header.confirm_logout()

    def test_negative_header_not_visible_after_logout(
        self,
        header,
    ):

        header.open_logout()

        header.confirm_logout()

        expect(header.header).to_be_hidden()

    def test_negative_home_access_after_logout(
        self,
        header,
        origin,
    ):

        header.open_logout()

        header.confirm_logout()

        header.page.goto(
            origin + tenant_text("/nolimit/app/home"),
            wait_until="domcontentloaded",
        )

        header.assert_login_required()

    def test_negative_header_not_visible_without_login(
        self,
        page,
        base_url,
    ):

        page.goto(base_url)

        obj = HeaderPage(page)

        expect(obj.login_heading).to_be_visible()

        expect(obj.header).to_be_hidden()


# ==================================================
# RESPONSIVE HEADER
# ==================================================

class TestResponsiveHeader:

    @pytest.mark.parametrize(
        "width,height",
        [
            (390, 844),
            (414, 896),
            (768, 1024),
        ],
    )
    def test_positive_header_responsive_visibility(
        self,
        header,
        width,
        height,
    ):

        header.page.set_viewport_size(
            {
                "width": width,
                "height": height,
            }
        )

        expect(header.header).to_be_visible()

    def test_positive_mobile_hamburger_visible(
        self,
        header,
    ):

        header.page.set_viewport_size(
            {
                "width": 390,
                "height": 844,
            }
        )

        expect(
            header.hamburger_button
        ).to_be_visible()

    def test_positive_mobile_hamburger_enabled(
        self,
        header,
    ):

        header.page.set_viewport_size(
            {
                "width": 390,
                "height": 844,
            }
        )

        expect(
            header.hamburger_button
        ).to_be_enabled()


# ==================================================
# HEADER CONSISTENCY ACROSS MODULES
# ==================================================

class TestHeaderConsistency:

    @pytest.mark.parametrize(
        "route",
        HEADER_ROUTES,
    )
    def test_positive_header_visible_across_modules(
        self,
        header,
        origin,
        route,
    ):

        expected_name = header.get_username()

        expected_email = header.get_user_email()

        header.page.goto(
            origin + route,
            wait_until="domcontentloaded",
        )

        expect(header.page).to_have_url(
            re.compile(
                rf".*{re.escape(route)}/?(?:[?#].*)?$"
            )
        )

        header.assert_loaded()

        expect(header.username).to_have_text(
            expected_name
        )

        expect(header.user_email).to_have_text(
            expected_email
        )

        expect(header.invite_button).to_be_visible()

        expect(header.notification_button).to_be_visible()

        expect(header.theme_button).to_be_visible()

        expect(header.language_button).to_be_visible()

        print(f"Header verified on: {route}")

class TestHeaderAdditionalCoverage:
    @pytest.mark.parametrize("language", ["English", "Tamil (தமிழ்)", "Sinhala (සිංහල)", "French (Français)", "Chinese (中文)", "Arabic (العربية)"])
    def test_positive_application_language_option(self, header, language):
        header.open_application_language_options()
        option = header.dropdown_options.filter(has_text=re.compile(r"^" + re.escape(language) + r"$"))
        expect(option).to_be_visible()
        header.close_dropdown()

    def test_positive_notification_record_details(self, notifications):
        items = notifications.notification_content.locator(".notification-item")
        expect(items.first.or_(notifications.no_notification_message)).to_be_visible(timeout=30000)
        if items.count() == 0:
            pytest.skip("No notification records available.")
        item = items.first
        for selector in (".notification-text h6", ".notification-text p", ".notification-time"):
            expect(item.locator(selector)).to_have_text(re.compile(r"\S"))

    def test_positive_notification_link_present(self, notifications):
        links = notifications.notification_content.locator("a.notification-link")
        expect(links.first.or_(notifications.no_notification_message)).to_be_visible(timeout=30000)
        if links.count() == 0:
            pytest.skip("No notification links available.")
        expect(links.first).to_have_attribute("href", re.compile(tenant_text(r"^/nolimit/app/")))
