import os
import re
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import Page, expect

from pages.login.loginPage import LoginPage
from pages.header.headerPage import HeaderPage, ThemeRestorationIssue


pytestmark = pytest.mark.ui

TIMEOUT = 30000

MODULES = [
    ("Home", "/nolimit/app/home"),
    ("Dashboard", "/nolimit/app/dashboard"),
    ("Onboarding", "/nolimit/app/onboarding"),
    ("Profiles", "/nolimit/app/profiles"),
    ("Forms", "/nolimit/app/property-agent-forms"),
    ("Transactions", "/nolimit/app/transaction-activities"),
    ("Screening", "/nolimit/app/screening"),
]

HEADER_BUTTONS = {
    "invite": "button:has(i.fa-user-plus)",
    "notification": "button:has(i.fa-bell)",
    "theme": (
        "button:has(i.fa-sun), "
        "button:has(i.fa-moon), "
        "button:has(i.fa-moon-stars)"
    ),
    "language": "button:has(i.fa-language)",
    "logout": 'button[title="Logout"]',
}


# ============================================================
# FIXTURES
# ============================================================

@pytest.fixture
def header_page(page: Page, base_url: str, request):
    parsed = urlsplit(base_url)
    assert (parsed.scheme, parsed.netloc) == ("https", "sentinel-austrac-qa.northlark.com"), "QA only"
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
        re.compile(r".*/nolimit/app/home/?$"),
        timeout=60000,
    )

    expect(
        page.get_by_role(
            "heading",
            name="Welcome",
            exact=True,
        )
    ).to_be_visible(timeout=TIMEOUT)

    print("Login successful.")
    print("Header loaded successfully.")

    if request.node.originalname in {"test_positive_theme_changes", "test_positive_theme_can_switch_back", "test_positive_theme_persists_after_refresh", "test_negative_theme_click_does_not_logout"}:
        obj = HeaderPage(page)
        original = obj.get_theme()
        request.addfinalizer(lambda: obj.restore_theme(original))
    return page


# ============================================================
# HELPER METHODS
# ============================================================

def header_button(page, name):
    return page.locator("nav.navbar").locator(
        HEADER_BUTTONS[name]
    ).filter(visible=True)


def visible_modal(page, title):
    return page.locator(
        ".modal-z-card:visible"
    ).filter(
        has=page.get_by_text(title, exact=True)
    )


def open_invite(page):
    button = header_button(page, "invite")

    expect(button).to_be_visible(timeout=TIMEOUT)
    button.click()

    modal = visible_modal(page, "Invite New Client")

    expect(modal).to_be_visible(timeout=TIMEOUT)

    return modal


def open_logout(page):
    button = header_button(page, "logout")

    expect(button).to_be_visible()
    button.click()

    dialog = page.get_by_role(
        "dialog",
        name="Confirm Logout",
    )

    expect(dialog).to_be_visible(timeout=TIMEOUT)

    return dialog


def confirm_logout(page):
    dialog = open_logout(page)
    HeaderPage(page).confirm_logout()

    expect(page).to_have_url(
        re.compile(r".*/nolimit/login/?(?:[?#].*)?$"),
        timeout=TIMEOUT,
    )

    expect(
        page.get_by_role(
            "heading",
            name="Log in",
            exact=True,
        )
    ).to_be_visible()

    expect(page.locator("nav.navbar")).to_be_hidden(timeout=TIMEOUT)
    expect(dialog).to_be_hidden(timeout=TIMEOUT)
    print("Logout completed successfully.")


def get_theme_state(page):
    return HeaderPage(page).get_theme()


def change_theme(page):
    header = HeaderPage(page)
    header.toggle_theme()
    return header.get_theme()


# ============================================================
# HEADER BUTTON VISIBILITY
# ============================================================

class TestHeaderVisibility:

    @pytest.mark.parametrize(
        "button_name",
        list(HEADER_BUTTONS),
    )
    def test_positive_header_button_visible(
        self,
        header_page,
        button_name,
    ):
        button = header_button(header_page, button_name)

        expect(button).to_be_visible(timeout=TIMEOUT)

        print(f"{button_name} button is visible.")

    @pytest.mark.parametrize(
        "button_name",
        list(HEADER_BUTTONS),
    )
    def test_positive_header_button_enabled(
        self,
        header_page,
        button_name,
    ):
        button = header_button(header_page, button_name)

        expect(button).to_be_enabled(timeout=TIMEOUT)

        print(f"{button_name} button is enabled.")

    @pytest.mark.parametrize(
        "button_name",
        list(HEADER_BUTTONS),
    )
    def test_positive_header_button_has_icon(
        self,
        header_page,
        button_name,
    ):
        button = header_button(header_page, button_name)

        expect(button.locator("i").first).to_be_visible()

        print(f"{button_name} icon is visible.")


# ============================================================
# USER ACCOUNT INFORMATION
# ============================================================

class TestHeaderAccount:

    def test_positive_logged_in_email_visible(
        self,
        header_page,
    ):
        email = os.getenv("TEST_EMAIL")

        expect(
            header_page.get_by_text(
                email,
                exact=True,
            ).filter(visible=True).first
        ).to_be_visible()

        print("Logged-in user email is visible.")

    def test_positive_account_email_matches_login(
        self,
        header_page,
    ):
        expected_email = os.getenv("TEST_EMAIL")

        account_email = header_page.get_by_text(
            expected_email,
            exact=True,
        ).filter(visible=True).first

        expect(account_email).to_have_text(expected_email)

        print("Account email matches login email.")

    def test_positive_account_email_after_refresh(
        self,
        header_page,
    ):
        email = os.getenv("TEST_EMAIL")

        header_page.reload(
            wait_until="domcontentloaded"
        )

        expect(
            header_page.get_by_text(
                email,
                exact=True,
            ).filter(visible=True).first
        ).to_be_visible(timeout=TIMEOUT)

        print("Account information retained after refresh.")


# ============================================================
# HEADER INVITE CLIENT ENTRY POINT
# ============================================================

class TestHeaderInviteClient:

    def test_positive_invite_button_opens_modal(
        self,
        header_page,
    ):
        modal = open_invite(header_page)

        expect(modal).to_be_visible()

    def test_positive_invite_modal_title(
        self,
        header_page,
    ):
        modal = open_invite(header_page)

        expect(
            modal.locator(":scope > .modal-z-title")
        ).to_have_text("Invite New Client")

    def test_positive_invite_modal_individual_option(
        self,
        header_page,
    ):
        modal = open_invite(header_page)

        expect(
            modal.get_by_text(
                "Individual",
                exact=True,
            )
        ).to_be_visible()

    def test_positive_invite_modal_entity_option(
        self,
        header_page,
    ):
        modal = open_invite(header_page)

        expect(
            modal.get_by_text(
                "Entity",
                exact=True,
            )
        ).to_be_visible()

    def test_positive_invite_modal_cancel_button(
        self,
        header_page,
    ):
        modal = open_invite(header_page)

        expect(
            modal.get_by_role(
                "button",
                name="Cancel",
                exact=True,
            )
        ).to_be_visible()

    def test_positive_invite_modal_send_button(
        self,
        header_page,
    ):
        modal = open_invite(header_page)

        expect(
            modal.get_by_role(
                "button",
                name="Send Invite",
                exact=True,
            )
        ).to_be_visible()

    def test_positive_invite_modal_close_icon(
        self,
        header_page,
    ):
        modal = open_invite(header_page)

        expect(
            modal.locator(":scope > button.modal-z-close")
        ).to_be_visible()

    def test_positive_invite_modal_cancel_closes_modal(
        self,
        header_page,
    ):
        modal = open_invite(header_page)

        modal.get_by_role(
            "button",
            name="Cancel",
            exact=True,
        ).click()

        expect(modal).to_have_count(0)

    def test_positive_invite_modal_close_icon_closes_modal(
        self,
        header_page,
    ):
        modal = open_invite(header_page)

        modal.locator(
            ":scope > button.modal-z-close"
        ).click()

        expect(modal).to_have_count(0)

    def test_positive_invite_modal_can_reopen(
        self,
        header_page,
    ):
        modal = open_invite(header_page)

        modal.get_by_role(
            "button",
            name="Cancel",
            exact=True,
        ).click()

        expect(modal).to_have_count(0)

        reopened = open_invite(header_page)

        expect(reopened).to_be_visible()

    def test_negative_invite_cancel_does_not_navigate(
        self,
        header_page,
    ):
        original_url = header_page.url

        modal = open_invite(header_page)

        modal.get_by_role(
            "button",
            name="Cancel",
            exact=True,
        ).click()

        expect(modal).to_have_count(0)
        expect(header_page).to_have_url(original_url)

    def test_negative_invite_close_does_not_navigate(
        self,
        header_page,
    ):
        original_url = header_page.url

        modal = open_invite(header_page)

        modal.locator(
            ":scope > button.modal-z-close"
        ).click()

        expect(modal).to_have_count(0)
        expect(header_page).to_have_url(original_url)


# ============================================================
# NOTIFICATIONS
# ============================================================

class TestHeaderNotifications:

    def test_positive_notification_button_visible(
        self,
        header_page,
    ):
        expect(
            header_button(
                header_page,
                "notification",
            )
        ).to_be_visible()

    def test_positive_notification_button_clickable(
        self,
        header_page,
    ):
        button = header_button(
            header_page,
            "notification",
        )

        expect(button).to_be_enabled()

        button.click(trial=True)

    def test_positive_notification_badge_format(
        self,
        header_page,
    ):
        button = header_button(
            header_page,
            "notification",
        )

        badge_text = button.inner_text().strip()

        if not badge_text:
            pytest.skip(
                "No notification count is currently displayed."
            )

        assert re.fullmatch(
            r"\d+\+?",
            badge_text,
        ), f"Unexpected notification badge: {badge_text}"

        print(f"Notification count: {badge_text}")

    def test_positive_notification_panel_opens(
            self,
            header_page,
    ):
        header_button(
            header_page,
            "notification",
        ).click()

        notification_heading = header_page.get_by_role(
            "heading",
            name=re.compile(
                r"^Notifications(?:\s+\d+\+?)?$"
            ),
        )

        expect(
            notification_heading
        ).to_be_visible(timeout=TIMEOUT)

        expect(
            header_page.get_by_role(
                "button",
                name="View All",
                exact=True,
            )
        ).to_be_visible(timeout=TIMEOUT)

        print("Notification panel opened successfully.")

    def test_negative_notification_does_not_logout(
            self,
            header_page,
    ):
        original_url = header_page.url

        header_button(
            header_page,
            "notification",
        ).click()

        expect(
            header_page.get_by_role(
                "heading",
                name=re.compile(r"^Notifications(?:\s+\d+\+?)?$"),
            )
        ).to_be_visible(timeout=TIMEOUT)

        expect(header_page).to_have_url(original_url)

        expect(
            header_page.get_by_role(
                "heading",
                name="Welcome",
                exact=True,
            )
        ).to_be_visible()

        expect(
            header_button(header_page, "logout")
        ).to_be_visible()

# ============================================================
# THEME
# ============================================================

class TestHeaderTheme:

    def test_positive_theme_button_visible(
        self,
        header_page,
    ):
        expect(
            header_button(header_page, "theme")
        ).to_be_visible()

    def test_positive_theme_button_clickable(
        self,
        header_page,
    ):
        header_button(
            header_page,
            "theme",
        ).click(trial=True)

    def test_positive_theme_changes(
        self,
        header_page,
    ):
        change_theme(header_page)

    @pytest.mark.xfail(raises=ThemeRestorationIssue, strict=False, reason="Known theme restoration issue; XPASS requires review.")
    def test_positive_theme_can_switch_back(
        self,
        header_page,
    ):
        original_theme = get_theme_state(header_page)

        change_theme(header_page)
        restored_theme = change_theme(header_page)

        if restored_theme != original_theme:
            raise ThemeRestorationIssue("Original stable theme was not restored.")

    @pytest.mark.skipif(os.getenv("HEADER_VERIFY_THEME_PERSISTENCE") != "1", reason="Theme persistence requirement unconfirmed.")
    def test_positive_theme_persists_after_refresh(
        self,
        header_page,
    ):
        selected_theme = change_theme(header_page)

        header_page.reload(
            wait_until="domcontentloaded"
        )

        expect(
            header_page.get_by_role(
                "heading",
                name="Welcome",
                exact=True,
            )
        ).to_be_visible(timeout=TIMEOUT)

        assert get_theme_state(header_page) == selected_theme, (
            "Selected theme was not retained after refresh."
        )

    def test_negative_theme_click_does_not_logout(
        self,
        header_page,
    ):
        header_button(
            header_page,
            "theme",
        ).click()

        expect(
            header_button(header_page, "logout")
        ).to_be_visible()

        expect(header_page).not_to_have_url(
            re.compile(r".*/nolimit/login/?$")
        )


# ============================================================
# LANGUAGE
# ============================================================

class TestHeaderLanguage:

    def test_positive_language_button_visible(
        self,
        header_page,
    ):
        expect(
            header_button(header_page, "language")
        ).to_be_visible()

    def test_positive_language_button_clickable(
        self,
        header_page,
    ):
        header_button(
            header_page,
            "language",
        ).click(trial=True)

    def test_positive_language_menu_opens(
        self,
        header_page,
    ):
        header_button(
            header_page,
            "language",
        ).click()

        expect(
            header_page.get_by_text(
                "English",
                exact=True,
            ).filter(visible=True).first
        ).to_be_visible(timeout=TIMEOUT)

    def test_positive_english_language_option(
        self,
        header_page,
    ):
        header_button(
            header_page,
            "language",
        ).click()

        expect(
            header_page.get_by_text(
                "English",
                exact=True,
            ).filter(visible=True).first
        ).to_be_visible()

    def test_positive_chinese_language_option(
            self,
            header_page,
    ):
        header_button(
            header_page,
            "language",
        ).click()

        dropdown = header_page.get_by_role("combobox")

        expect(dropdown).to_be_visible(timeout=TIMEOUT)

        selector = header_page.locator(
            ".ant-select-selector"
        ).filter(
            has=dropdown
        )

        expect(selector).to_be_visible()

        selector.click()

        expect(dropdown).to_have_attribute(
            "aria-expanded",
            "true",
        )

        chinese_option = header_page.locator(
            ".ant-select-dropdown:visible "
            ".ant-select-item-option-content"
        ).filter(
            has_text=re.compile(
                r"Chinese|中文|简体中文|繁體中文",
                re.IGNORECASE,
            )
        )

        expect(
            chinese_option.first
        ).to_be_visible(timeout=TIMEOUT)

        print("Chinese language option is visible.")

    def test_positive_select_english_language(
        self,
        header_page,
    ):
        obj = HeaderPage(header_page)
        selector = obj.open_application_language_options()
        expect(selector.locator(".ant-select-selection-item")).to_have_text("English")
        option = obj.dropdown_options.filter(has_text=re.compile(r"^English$"))
        expect(option).to_be_visible(timeout=TIMEOUT)
        option.click()

        expect(
            header_page.get_by_role(
                "heading",
                name="Welcome",
                exact=True,
            )
        ).to_be_visible(timeout=TIMEOUT)

    def test_negative_language_menu_does_not_logout(
        self,
        header_page,
    ):
        header_button(
            header_page,
            "language",
        ).click()

        expect(
            header_button(header_page, "logout")
        ).to_be_visible()

        expect(header_page).not_to_have_url(
            re.compile(r".*/nolimit/login/?$")
        )


# ============================================================
# LOGOUT
# ============================================================

class TestHeaderLogout:

    def test_positive_logout_button_visible(
        self,
        header_page,
    ):
        expect(
            header_button(header_page, "logout")
        ).to_be_visible()

    def test_positive_logout_confirmation_opens(
        self,
        header_page,
    ):
        dialog = open_logout(header_page)

        expect(dialog).to_be_visible()

    def test_positive_logout_confirmation_title(
        self,
        header_page,
    ):
        dialog = open_logout(header_page)

        expect(dialog).to_contain_text("Confirm Logout")

    def test_positive_logout_confirm_button_visible(
        self,
        header_page,
    ):
        dialog = open_logout(header_page)

        expect(
            dialog.get_by_role(
                "button",
                name="Yes, Logout",
                exact=True,
            )
        ).to_be_visible()

    def test_positive_logout_cancel_button_visible(
        self,
        header_page,
    ):
        dialog = open_logout(header_page)

        expect(
            dialog.get_by_role(
                "button",
                name="Cancel",
                exact=True,
            )
        ).to_be_visible()

    def test_positive_logout_cancel_closes_dialog(
        self,
        header_page,
    ):
        dialog = open_logout(header_page)

        dialog.get_by_role(
            "button",
            name="Cancel",
            exact=True,
        ).click()

        expect(dialog).to_be_hidden()

    def test_negative_logout_cancel_retains_session(
        self,
        header_page,
    ):
        original_url = header_page.url

        dialog = open_logout(header_page)

        dialog.get_by_role(
            "button",
            name="Cancel",
            exact=True,
        ).click()

        expect(dialog).to_be_hidden()
        expect(header_page).to_have_url(original_url)

        expect(
            header_page.get_by_role(
                "heading",
                name="Welcome",
                exact=True,
            )
        ).to_be_visible()

    def test_positive_logout_redirects_to_login(
        self,
        header_page,
    ):
        confirm_logout(header_page)

    def test_negative_header_not_visible_after_logout(
        self,
        header_page,
    ):
        confirm_logout(header_page)

        for name in HEADER_BUTTONS:
            expect(
                header_button(header_page, name)
            ).to_be_hidden()

    def test_negative_direct_home_access_after_logout(
        self,
        header_page,
    ):
        home_url = header_page.url

        confirm_logout(header_page)

        header_page.goto(
            home_url,
            wait_until="domcontentloaded",
        )

        expect(header_page).to_have_url(
            re.compile(
                r".*/nolimit/login/?(?:[?#].*)?$"
            ),
            timeout=TIMEOUT,
        )

        expect(
            header_page.get_by_role(
                "heading",
                name="Log in",
                exact=True,
            )
        ).to_be_visible()

    def test_negative_browser_back_after_logout(
        self,
        header_page,
    ):
        confirm_logout(header_page)

        header_page.go_back(
            wait_until="domcontentloaded"
        )

        expect(header_page).to_have_url(
            re.compile(
                r".*/nolimit/login/?(?:[?#].*)?$"
            ),
            timeout=TIMEOUT,
        )

        expect(
            header_page.get_by_role(
                "heading",
                name="Welcome",
                exact=True,
            )
        ).to_have_count(0)


# ============================================================
# CROSS-MODULE HEADER CONSISTENCY
# ============================================================

class TestHeaderCrossModule:

    @pytest.mark.parametrize(
        "module_name,route",
        MODULES,
    )
    def test_positive_header_available_in_module(
        self,
        header_page,
        module_name,
        route,
    ):
        header_page.get_by_role(
            "link",
            name=module_name,
            exact=False,
        ).first.click()

        expect(header_page).to_have_url(
            re.compile(
                rf".*{re.escape(route)}"
                r"(?:[/?#].*)?$"
            ),
            timeout=TIMEOUT,
        )

        for button_name in HEADER_BUTTONS:
            expect(
                header_button(
                    header_page,
                    button_name,
                )
            ).to_be_visible(timeout=TIMEOUT)

        print(f"Header verified in {module_name}.")

    @pytest.mark.parametrize(
        "module_name,route",
        MODULES,
    )
    def test_positive_invite_available_in_module(
        self,
        header_page,
        module_name,
        route,
    ):
        header_page.get_by_role(
            "link",
            name=module_name,
            exact=False,
        ).first.click()

        expect(header_page).to_have_url(
            re.compile(
                rf".*{re.escape(route)}"
                r"(?:[/?#].*)?$"
            ),
            timeout=TIMEOUT,
        )

        modal = open_invite(header_page)

        expect(modal).to_be_visible()

        modal.get_by_role(
            "button",
            name="Cancel",
            exact=True,
        ).click()

        expect(modal).to_have_count(0)

        print(
            f"Invite Client verified in {module_name}."
        )

    @pytest.mark.parametrize(
        "module_name,route",
        MODULES,
    )
    def test_positive_account_retained_in_module(
        self,
        header_page,
        module_name,
        route,
    ):
        email = os.getenv("TEST_EMAIL")

        header_page.get_by_role(
            "link",
            name=module_name,
            exact=False,
        ).first.click()

        expect(header_page).to_have_url(
            re.compile(
                rf".*{re.escape(route)}"
                r"(?:[/?#].*)?$"
            ),
            timeout=TIMEOUT,
        )

        expect(
            header_page.get_by_text(
                email,
                exact=True,
            ).filter(visible=True).first
        ).to_be_visible(timeout=TIMEOUT)

        print(
            f"Account information verified in {module_name}."
        )


# ============================================================
# RESPONSIVE HEADER
# ============================================================

class TestHeaderResponsive:

    @pytest.mark.parametrize(
        "width,height",
        [
            (1920, 1080),
            (1536, 864),
            (1366, 768),
            (1280, 720),
        ],
    )
    def test_positive_header_desktop_resolutions(
        self,
        header_page,
        width,
        height,
    ):
        header_page.set_viewport_size(
            {
                "width": width,
                "height": height,
            }
        )

        for button_name in HEADER_BUTTONS:
            expect(
                header_button(
                    header_page,
                    button_name,
                )
            ).to_be_visible(timeout=TIMEOUT)

        print(
            f"Header verified at {width}x{height}."
        )


# ============================================================
# HEADER SECURITY
# ============================================================

class TestHeaderSecurity:

    def test_negative_header_hidden_without_login(
        self,
        page,
        base_url,
    ):
        page.goto(
            base_url,
            wait_until="domcontentloaded",
        )

        expect(
            page.get_by_role(
                "heading",
                name="Log in",
                exact=True,
            )
        ).to_be_visible(timeout=TIMEOUT)

        for button_name in HEADER_BUTTONS:
            expect(
                header_button(page, button_name)
            ).to_be_hidden()

    def test_negative_invite_unavailable_without_login(
        self,
        page,
        base_url,
    ):
        page.goto(
            base_url,
            wait_until="domcontentloaded",
        )

        expect(
            page.get_by_role(
                "heading",
                name="Log in",
                exact=True,
            )
        ).to_be_visible(timeout=TIMEOUT)

        expect(
            header_button(page, "invite")
        ).to_be_hidden()

        expect(
            visible_modal(page, "Invite New Client")
        ).to_have_count(0)