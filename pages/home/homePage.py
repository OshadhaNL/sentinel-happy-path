from config.tenant_loader import tenant_text, tenant_data
import re
from urllib.parse import quote, quote_plus, unquote, unquote_plus
from playwright.sync_api import Page, expect, TimeoutError as PlaywrightTimeoutError


class HomePage:
    def __init__(self, page: Page):
        self.page = page
        self.home_page = page.locator('.home-page')
        self.welcome_heading = page.get_by_role('heading', name='Welcome', level=1)
        self.username = page.locator('.home-content h2')
        self.description = page.locator('.home-content p')
        self.logo = page.locator('img.home-logo')
        self.navbar = page.locator('nav.navbar')
        self.nav_account_email = page.locator('.nav-avatar p')
        self.nav_account_name = page.locator('.nav-avatar h6')
        self.logout_button = page.locator('nav.navbar button[title="Logout"]')
        # Logout confirmation dialog
        self.logout_dialog = page.get_by_role(
            "dialog", name="Confirm Logout"
        )

        self.confirm_logout_button = self.logout_dialog.get_by_role(
            "button", name="Yes, Logout"
        )

        self.cancel_logout_button = self.logout_dialog.get_by_role(
            "button", name="Cancel"
        )

    def verify_welcome_heading(self):
        expect(self.welcome_heading).to_be_visible()
        expect(self.welcome_heading).to_have_text('Welcome')

    def verify_username(self):
        expect(self.username).to_be_visible()
        expect(self.username).not_to_be_empty()

    def verify_description(self):
        expect(self.description).to_be_visible()
        expect(self.description).to_have_text(
            'A complete solution to support secure, efficient, '
            'and streamlined customer onboarding'
        )

    def verify_logo(self):
        expect(self.logo).to_be_visible()
        expect(self.logo).to_have_attribute('alt', 'SENTINEL')
        self.page.wait_for_function(
            "() => { const img = document.querySelector('img.home-logo'); return !!img && img.complete && img.naturalWidth > 0 && img.naturalHeight > 0; }",
            timeout=15000,
        )

    def verify_home_visible(self):
        expect(self.home_page).to_be_visible()
        self.verify_welcome_heading()

    def verify_account_email(self, expected_email: str):
        expect(self.nav_account_email).to_be_visible()
        expect(self.nav_account_email).to_have_text(expected_email)

    def verify_no_password_in_url(self, password: str):
        assert password, 'Password must not be empty'
        url = self.page.url
        assert all(value not in url for value in {password, quote(password, safe=''), quote_plus(password)}), 'Password is exposed in the page URL'
        assert password not in unquote(url) and password not in unquote_plus(url), 'Decoded URL exposes password'

    def click_logout(self):
        # Dismiss success notifications using their normal UI close control.
        # Never force a click through an overlay or dismiss error messages.
        notices = self.page.locator(
            ".ant-notification-notice-success:visible"
        )
        for _ in range(10):
            close = notices.locator(".ant-notification-notice-close:visible")
            if not close.count():
                break
            try:
                close.first.click(timeout=5000)
            except PlaywrightTimeoutError:
                # A transient success toast may expire during the click.
                # Only continue if the success notification actually clears.
                expect(notices).to_have_count(0, timeout=10000)
        expect(notices).to_have_count(0, timeout=10000)
        self.logout_button.click()

    def verify_login_page(self):
        expect(self.page).to_have_url(re.compile(tenant_text(r'.*/nolimit/login/?$')), timeout=15000)

    def verify_protected_home_not_accessible(self):
        # Allow the application's asynchronous auth check to finish.
        expect(self.page).to_have_url(
            re.compile(tenant_text(r".*/nolimit/login/?$")),
            timeout=30000
        )

        # Protected content must no longer be present.
        expect(self.home_page).to_have_count(0)

    def confirm_logout(self):
        expect(self.logout_dialog).to_be_visible()
        self.confirm_logout_button.click()

    def cancel_logout(self):
        expect(self.logout_dialog).to_be_visible()
        self.cancel_logout_button.click()
        expect(self.logout_dialog).to_be_hidden()

    def wait_for_logout_completion(self):
        """Observe logout without changing browser authentication state."""
        self.verify_login_page()
        expect(self.page.get_by_role("heading", name="Log in", exact=True)).to_be_visible(timeout=30000)
        expect(self.navbar).to_be_hidden(timeout=30000)
        expect(self.logout_dialog).to_be_hidden(timeout=30000)

        # The login route may render before asynchronous token cleanup.
        # Observe only the known Sentinel key names, never token values.
        try:
            self.page.wait_for_function(
                """() => [localStorage, sessionStorage].every(storage =>
                    !Object.keys(storage).some(key =>
                        /^(accessToken|refreshToken)(:|$)/i.test(key)))""",
                timeout=15000,
            )
            print("Logout: known authentication storage keys cleared.")
        except PlaywrightTimeoutError:
            # Retained keys alone do not prove that a server session is valid.
            # Continue to the original protected-route assertion, without
            # deleting keys, reloading, or retrying the protected navigation.
            print("Logout: known authentication storage keys still present after 15 seconds.")
        self.verify_login_page()
        expect(self.page.get_by_role("heading", name="Log in", exact=True)).to_be_visible(timeout=30000)
        expect(self.navbar).to_be_hidden(timeout=30000)

    def logout(self):
        self.click_logout()
        self.confirm_logout()
        self.wait_for_logout_completion()

    def verify_authenticated_home(self, expected_email):
        expect(self.page).to_have_url(re.compile(tenant_text(r".*/nolimit/app/home/?$")), timeout=60000)
        self.verify_home_visible()
        self.verify_account_email(expected_email)

    def verify_logout_dialog_controls(self):
        expect(self.logout_dialog).to_be_visible()
        for button in (self.confirm_logout_button, self.cancel_logout_button):
            expect(button).to_be_visible()
            expect(button).to_be_enabled()

    def verify_logged_out(self):
        self.verify_protected_home_not_accessible()
        expect(self.page.get_by_role("heading", name="Log in", exact=True)).to_be_visible(timeout=30000)
        expect(self.navbar).to_be_hidden()
        expect(self.logout_dialog).to_be_hidden()
