from config.tenant_loader import tenant_text, tenant_data
import re

from playwright.sync_api import Page, expect

import os
from urllib.parse import urlsplit
from pages.homePage import HomePage


class ThemeRestorationIssue(AssertionError):
    """Known application issue: stable theme differs after restoration."""


class HeaderPage:

    TIMEOUT = 30000

    def __init__(self, page: Page):

        self.page = page

        # ==========================================
        # HEADER
        # ==========================================

        self.header = page.locator("nav.navbar")

        self.hamburger_button = self.header.locator(
            'button[aria-label="Toggle navigation"]'
        )

        self.invite_button = self.header.locator(
            "button:has(i.fa-user-plus)"
        )

        self.invite_icon = self.invite_button.locator(
            "i.fa-user-plus"
        )

        self.notification_wrapper = self.header.locator(
            ".notification-wrapper"
        )

        self.notification_button = (
            self.notification_wrapper.locator(
                "button:has(i.fa-bell)"
            )
        )

        self.notification_icon = (
            self.notification_button.locator("i.fa-bell")
        )

        self.notification_badge = (
            self.notification_button.locator("span")
        )

        self.theme_button = self.header.locator(
            "button:has(i.fa-sun), "
            "button:has(i.fa-moon), "
            "button:has(i.fa-moon-stars)"
        )

        self.language_button = self.header.locator(
            "button:has(i.fa-language)"
        )

        self.language_icon = self.language_button.locator(
            "i.fa-language"
        )

        self.avatar_container = self.header.locator(
            ".nav-avatar"
        )

        self.avatar = self.avatar_container.locator(
            "h4.temp-avatar"
        )

        self.username = self.avatar_container.locator("h6")

        self.user_email = self.avatar_container.locator("p")

        self.logout_button = self.header.locator(
            'button[title="Logout"]'
        )

        self.logout_icon = self.logout_button.locator(
            "i.fa-sign-out-alt"
        )

        # ==========================================
        # INVITATION MODAL
        # ==========================================

        self.invite_modal = self.header.locator(
            ".modal-z-card:visible"
        ).filter(
            has=page.locator(
                ":scope > .modal-z-title h6"
            ).get_by_text(
                "Invite New Client",
                exact=True,
            )
        )

        self.invite_title = self.invite_modal.locator(
            ":scope > .modal-z-title h6"
        )

        self.invite_close_button = self.invite_modal.locator(
            ":scope > button.modal-z-close"
        )

        self.client_type_label = (
            self.invite_modal.get_by_text(
                "Client Type",
                exact=True,
            )
        )

        self.individual_tab = self.invite_modal.locator(
            ".tab-z-option"
        ).filter(
            has_text=re.compile(r"^\s*Individual\s*$")
        )

        self.entity_tab = self.invite_modal.locator(
            ".tab-z-option"
        ).filter(
            has_text=re.compile(r"^\s*Entity\s*$")
        )

        self.first_name = self.invite_modal.locator(
            'input[name="firstName"]'
        )

        self.last_name = self.invite_modal.locator(
            'input[name="lastName"]'
        )

        self.company_name = self.invite_modal.locator(
            'input[name="companyName"]'
        )

        self.email = self.invite_modal.locator(
            'input[name="email"]'
        )

        self.individual_role = self.field_container(
            "individualType"
        ).locator(".ant-select")

        self.entity_role = self.field_container(
            "customerRole"
        ).locator(".ant-select")

        self.invitation_language = self.field_container(
            "endUserLanguage"
        ).locator(".ant-select")

        self.language_info_icon = self.field_container(
            "endUserLanguage"
        ).locator("i.fa-info-circle")

        self.language_info_text = self.field_container(
            "endUserLanguage"
        ).locator(".popover-content-z")

        self.temporary_access_title = (
            self.invite_modal.get_by_role(
                "heading",
                name="Temporary client access",
                exact=True,
            )
        )

        self.temporary_access_description = (
            self.invite_modal.locator("p.description")
        )

        self.cancel_invite_button = (
            self.invite_modal.get_by_role(
                "button",
                name="Cancel",
                exact=True,
            )
        )

        self.send_invite_button = (
            self.invite_modal.get_by_role(
                "button",
                name="Send Invite",
                exact=True,
            )
        )

        self.dropdown = page.locator(
            ".ant-select-dropdown:visible"
        )

        self.dropdown_options = self.dropdown.locator(
            ".ant-select-item-option-content"
        )

        # ==========================================
        # NOTIFICATIONS
        # ==========================================

        self.notification_popup = (
            self.notification_wrapper.locator(
                ".notification-popup"
            )
        )

        self.notification_heading = (
            self.notification_popup.locator(
                ".notification-header h6"
            )
        )

        self.notification_popup_count = (
            self.notification_heading.locator(".count")
        )

        self.notification_close_button = (
            self.notification_popup.locator(
                ".notification-header button.close-btn"
            )
        )

        self.unread_tab = self.notification_popup.locator(
            ".tab-z-option"
        ).filter(
            has_text=re.compile(r"^\s*Unread\s*$")
        )

        self.read_tab = self.notification_popup.locator(
            ".tab-z-option"
        ).filter(
            has_text=re.compile(r"^\s*Read\s*$")
        )

        self.view_all_notifications = (
            self.notification_popup.get_by_role(
                "button",
                name="View All",
                exact=True,
            )
        )

        self.notification_content = (
            self.notification_popup.locator(
                ".notification-wrap"
            )
        )

        self.no_notification_message = (
            self.notification_popup.get_by_text(
                "No new notification",
                exact=True,
            )
        )

        # ==========================================
        # LOGOUT
        # ==========================================

        self.logout_dialog = page.get_by_role(
            "dialog",
            name="Confirm Logout",
        )

        self.logout_message = self.logout_dialog.get_by_text(
            "Are you sure you want to log out?",
            exact=True,
        )

        self.cancel_logout_button = (
            self.logout_dialog.get_by_role(
                "button",
                name="Cancel",
                exact=True,
            )
        )

        self.confirm_logout_button = (
            self.logout_dialog.get_by_role(
                "button",
                name="Yes, Logout",
                exact=True,
            )
        )

        self.login_heading = page.get_by_role(
            "heading",
            name="Log in",
            exact=True,
        )

    # ==============================================
    # COMMON HEADER METHODS
    # ==============================================

    def assert_loaded(self):

        expect(self.header).to_be_visible(
            timeout=self.TIMEOUT
        )

        expect(self.username).to_be_visible()

        expect(self.user_email).to_be_visible()

        expect(self.logout_button).to_be_visible()

        print("Header loaded successfully.")

    def get_username(self):

        return self.username.inner_text().strip()

    def get_user_email(self):

        return self.user_email.inner_text().strip()

    def open_application_language_options(self):
        combo = self.page.get_by_role("combobox").filter(visible=True)
        # Wait for authenticated account data before opening the popup.
        expect(self.user_email).to_have_text(re.compile(r"@"), timeout=self.TIMEOUT)
        if combo.count() == 0:
            self.language_button.click()
        expect(combo).to_have_count(1, timeout=self.TIMEOUT)
        expect(combo).to_be_visible(timeout=self.TIMEOUT)
        selector = self.page.locator(".ant-select-selector").filter(has=combo)
        if combo.get_attribute("aria-expanded") != "true":
            selector.click()
        expect(combo).to_have_attribute("aria-expanded", "true", timeout=self.TIMEOUT)
        expect(self.dropdown).to_be_visible(timeout=self.TIMEOUT)
        return selector

    def get_avatar_initials(self):

        expect(self.avatar).to_have_text(re.compile(r"\S"), timeout=self.TIMEOUT)
        return self.avatar.inner_text().strip()

    # ==============================================
    # INVITATION METHODS
    # ==============================================

    def field_container(self, field_name):

        return self.invite_modal.locator(
            ".input-box"
        ).filter(
            has=self.page.locator(
                f'label[for="{field_name}"]'
            )
        )

    def field_error(self, field_name):

        return self.field_container(field_name).locator(
            ".err-meg:visible, .war-meg:visible"
        ).filter(
            has_text=re.compile(r"\S")
        )

    def open_invitation(self):

        expect(self.invite_button).to_be_enabled()

        self.invite_button.click()

        expect(self.invite_modal).to_be_visible(
            timeout=self.TIMEOUT
        )

        expect(self.invite_title).to_have_text(
            "Invite New Client"
        )

        expect(self.first_name).to_be_visible()

        print("Invite New Client modal opened.")

    def select_client_type(self, client_type):

        if client_type == "Individual":

            self.individual_tab.click()

            expect(self.individual_tab).to_have_class(
                re.compile(r"\bactive\b")
            )

            expect(self.first_name).to_be_visible()

            expect(self.company_name).to_have_count(0)

        elif client_type == "Entity":

            self.entity_tab.click()

            expect(self.entity_tab).to_have_class(
                re.compile(r"\bactive\b")
            )

            expect(self.company_name).to_be_visible()

            expect(self.first_name).to_have_count(0)

        else:

            raise ValueError(
                f"Unsupported client type: {client_type}"
            )

        print(f"Selected client type: {client_type}")

    def current_client_type(self):

        if "active" in (
            self.individual_tab.get_attribute("class") or ""
        ).split():

            return "Individual"

        return "Entity"

    def current_role_control(self):

        if self.current_client_type() == "Individual":

            return self.individual_role

        return self.entity_role

    def open_dropdown(self, control):

        selector = control.locator(".ant-select-selector")
        expect(selector).to_be_visible(timeout=self.TIMEOUT)
        selector.click(position={"x": 12, "y": 12})

        expect(self.dropdown).to_be_visible()

    def close_dropdown(self):

        self.page.keyboard.press("Escape")

        expect(self.dropdown).to_have_count(0)

    def select_dropdown_option(self, control, value):

        self.open_dropdown(control)

        # get_by_role can support Ant Design virtual lists
        # when the target option is available.
        option = self.dropdown_options.filter(
            has_text=re.compile(
                rf"^\s*{re.escape(value)}\s*$"
            )
        )

        expect(option).to_be_visible()

        option.click()

        expect(
            control.locator(".ant-select-selection-item")
        ).to_have_text(value, timeout=self.TIMEOUT)
        expect(self.dropdown).to_have_count(0, timeout=self.TIMEOUT)

    def select_client_role(self, role):

        self.select_dropdown_option(
            self.current_role_control(),
            role,
        )

        print(f"Selected client role: {role}")

    @staticmethod
    def invitation_language_label(language):
        return "Chinese (中文)" if language == "Chinese" else language

    def select_invitation_language(self, language):

        self.select_dropdown_option(
            self.invitation_language,
            self.invitation_language_label(language),
        )

        print(f"Selected invitation language: {language}")

    def get_selected_role(self):

        return self.current_role_control().locator(
            ".ant-select-selection-item"
        )

    def get_selected_language(self):

        return self.invitation_language.locator(
            ".ant-select-selection-item"
        )

    def fill_individual(
        self,
        first_name,
        last_name,
        email,
        role=None,
        language=None,
    ):

        self.select_client_type("Individual")

        self.first_name.fill(first_name)

        self.last_name.fill(last_name)

        if role is not None:

            self.select_client_role(role)

        if language is not None:

            self.select_invitation_language(language)

        self.email.fill(email)

    def fill_entity(
        self,
        company_name,
        email,
        role=None,
        language=None,
    ):

        self.select_client_type("Entity")

        self.company_name.fill(company_name)

        self.email.fill(email)

        if role is not None:

            self.select_client_role(role)

        if language is not None:

            self.select_invitation_language(language)

    def cancel_invitation(self):

        self.cancel_invite_button.click()

        expect(self.invite_modal).to_have_count(0)

        print("Invitation cancelled.")

    def close_invitation(self):

        self.invite_close_button.click()

        expect(self.invite_modal).to_have_count(0)

        print("Invitation modal closed.")

    def submit_invitation(self):

        assert os.getenv("HEADER_ALLOW_INVITATION_WRITES") == "1", "Invitation submission disabled."
        assert urlsplit(self.page.url).netloc == tenant_text("sentinel-austrac-qa.northlark.com")
        assert urlsplit(self.page.url).scheme == "https"

        expect(self.send_invite_button).to_be_enabled()

        self.send_invite_button.click()

    def assert_invitation_success(self):

        expect(
            self.page.get_by_text(
                "Invite email sent successfully",
                exact=True,
            ).filter(visible=True)
        ).to_be_visible(timeout=self.TIMEOUT)

        print("Invitation success notification displayed.")

    def assert_duplicate_email_error(self):

        expect(
            self.page.get_by_text(
                "Email already registered",
                exact=True,
            ).filter(visible=True)
        ).to_be_visible(timeout=self.TIMEOUT)

        print("Duplicate email correctly rejected.")

    # ==============================================
    # NOTIFICATION METHODS
    # ==============================================

    def open_notifications(self):

        self.notification_button.click()

        expect(self.notification_popup).to_be_visible(
            timeout=self.TIMEOUT
        )

        expect(self.notification_heading).to_contain_text(
            "Notifications"
        )

        print("Notifications popup opened.")

    def close_notifications(self):

        self.notification_close_button.click()

        expect(self.notification_popup).to_be_hidden()

    def select_notification_tab(self, tab):

        if tab == "Unread":

            target = self.unread_tab

        elif tab == "Read":

            target = self.read_tab

        else:

            raise ValueError(f"Unknown tab: {tab}")

        target.click()

        expect(target).to_have_class(
            re.compile(r"\bactive\b")
        )

    def get_notification_count(self):

        if not self.notification_badge.is_visible():

            return "0"

        return self.notification_badge.inner_text().strip()

    # ==============================================
    # THEME METHODS
    # ==============================================

    def get_theme(self, previous=None):
        # Wait for a stable rendered colour, not an intermediate transition.
        handle = self.page.wait_for_function(
            """previous => {
                const header = document.querySelector('nav.navbar');
                if (!header) return false;
                const color = getComputedStyle(header).backgroundColor;
                const now = performance.now();
                const state = window.__qaHeaderThemeSample;
                if (!state || state.color !== color || state.previous !== previous) {
                    window.__qaHeaderThemeSample = {color, previous, since: now};
                    return false;
                }
                const moving = header.getAnimations().some(a =>
                    a.playState === 'running' && a.transitionProperty);
                return !moving && color !== previous && now - state.since >= 500
                    ? color : false;
            }""", arg=previous, timeout=self.TIMEOUT,
        )
        try:
            return handle.json_value()
        finally:
            handle.dispose()
            self.page.evaluate("delete window.__qaHeaderThemeSample")

    def toggle_theme(self):
        before = self.get_theme()
        self.theme_button.click()
        self.get_theme(previous=before)
        print("Theme changed successfully.")

    def restore_theme(self, original_theme):
        if self.get_theme() != original_theme:
            self.toggle_theme()
        if self.get_theme() != original_theme:
            raise ThemeRestorationIssue("Original stable theme was not restored.")

    # ==============================================
    # LOGOUT METHODS
    # ==============================================

    def open_logout(self):

        self.logout_button.click()

        expect(self.logout_dialog).to_be_visible()

    def cancel_logout(self):

        self.cancel_logout_button.click()

        expect(self.logout_dialog).to_be_hidden()

        self.assert_loaded()

    def confirm_logout(self):

        self.confirm_logout_button.click()

        HomePage(self.page).wait_for_logout_completion()
        self.assert_login_required()

        print("Logout completed successfully.")

    def assert_login_required(self):

        expect(self.page).to_have_url(
            re.compile(
                tenant_text(r".*/nolimit/login/?(?:[?#].*)?$")
            ),
            timeout=self.TIMEOUT,
        )

        expect(self.login_heading).to_be_visible()

        expect(self.header).to_be_hidden()