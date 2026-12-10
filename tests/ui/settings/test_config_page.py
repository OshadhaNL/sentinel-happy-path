from config.tenant_loader import tenant_text, tenant_data
import os
import re
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import expect

from pages.login.loginPage import LoginPage
from pages.settings.configPage import ConfigPage


pytestmark = pytest.mark.ui

CONFIG_API_HOST = tenant_text("sentinel-austrac-qa-be.northlark.com")


def config_api_url(url):
    parts = urlsplit(url)
    return parts.hostname == CONFIG_API_HOST or parts.path.startswith("/api/")


def log_config_response(response):
    if config_api_url(response.url) and response.status >= 400:
        parts = urlsplit(response.url)
        print(f"[CONFIG HTTP] {response.status} {parts.hostname}{parts.path}")


def log_config_request_failure(request):
    if config_api_url(request.url):
        parts = urlsplit(request.url)
        print(f"[CONFIG NETWORK] {request.method} {parts.hostname}{parts.path}: {request.failure}")


def make_config_guard(blocked):
    def guard(route):
        request = route.request
        method = request.method.upper()
        if method in {"GET", "HEAD", "OPTIONS"}:
            route.continue_()
            return
        parts = urlsplit(request.url)
        endpoint = f"{method} {parts.scheme}://{parts.netloc}{parts.path}"
        blocked.append(endpoint)
        print(f"[CONFIG SAFETY] Blocked: {endpoint}")
        route.abort()
    return guard



@pytest.fixture
def browser_context_args(browser_context_args):
    return {**browser_context_args, "service_workers": "block"}


@pytest.fixture
def config(page, base_url):

    from urllib.parse import urlsplit
    parts = urlsplit(base_url)
    assert f"{parts.scheme}://{parts.netloc}" == ConfigPage.QA_ORIGIN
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
        timeout=60000
    )

    config_page = ConfigPage(page)

    config_page.open(base_url)

    return config_page


@pytest.fixture
def config_write(config, request):

    workers = request.config.getoption(
        "numprocesses", default=0
    )

    if workers not in (0, None):

        pytest.skip(
            "Config write tests require serial execution: -n 0."
        )

    full = os.getenv("CONFIG_ALLOW_PERSISTENT_WRITES") == "1"
    if full:
        try:
            yield config
        finally:
            config.reload()
        return

    if os.getenv("CONFIG_ALLOW_TEMPORARY_UI") != "1":
        pytest.skip("Temporary configuration UI testing is not enabled.")

    original = config.read_invitation_settings()
    original_switches = {label: config.get_switch_state(label) for label in config.SWITCHES}
    blocked = []

    # Match API traffic only; routing all static resources broke reloads.
    context = config.page.context
    guard = make_config_guard(blocked)
    context.route(config_api_url, guard)
    context.on("response", log_config_response)
    context.on("requestfailed", log_config_request_failure)
    try:
        yield config
    finally:
        try:
            # Unmount the edited form through normal application navigation.
            # Keep the guard active, then verify the server-backed values.
            try:
                home = config.page.locator(tenant_text('aside.sidebar a[href="/nolimit/app/home"]'))
                home.click()
                expect(config.page).to_have_url(ConfigPage.QA_ORIGIN + tenant_text("/nolimit/app/home"), timeout=30000)
                expect(config.page.get_by_role("heading", name="Welcome", exact=True)).to_be_visible(timeout=30000)
                config.open(ConfigPage.QA_ORIGIN)
                config.assert_invitation_settings(original)
                for label, state in original_switches.items():
                    config.assert_switch_state(label, state)
                print("Original configuration verified after leaving the form.")
            finally:
                assert not blocked, f"Unexpected non-read requests blocked: {blocked}"
        finally:
            context.unroute(config_api_url, guard)
            context.remove_listener("response", log_config_response)
            context.remove_listener("requestfailed", log_config_request_failure)


@pytest.fixture
def invitation_config(config_write):

    if os.getenv("CONFIG_ALLOW_PERSISTENT_WRITES") != "1":
        pytest.skip("Persistent configuration writes disabled.")
    original = config_write.snapshot_invitation_settings()

    print(f"Original invitation configuration: {original}")

    try:

        yield config_write

    finally:

        config_write.restore_invitation_settings(original)


# =========================================================
# PAGE VISIBILITY
# =========================================================

class TestConfigVisibility:

    def test_positive_config_heading_visible(self, config):

        expect(config.heading).to_be_visible()

    def test_positive_config_description_visible(self, config):

        expect(config.description).to_be_visible()

    @pytest.mark.parametrize("section", ConfigPage.SECTIONS)
    def test_positive_config_section_visible(
        self, config, section
    ):

        expect(
            config.main.get_by_role(
                "heading", name=section, exact=True
            )
        ).to_be_visible()

    @pytest.mark.parametrize("label", ConfigPage.SWITCHES)
    def test_positive_config_switch_visible(
        self, config, label
    ):

        expect(config.switch(label)).to_be_visible()

    @pytest.mark.parametrize("label", ConfigPage.SWITCHES)
    def test_positive_config_switch_label_visible(
        self, config, label
    ):

        expect(
            config.main.get_by_text(label, exact=True)
        ).to_be_visible()

    @pytest.mark.parametrize("label", ConfigPage.SWITCHES)
    def test_positive_config_switch_state_label_visible(
        self, config, label
    ):

        enabled = config.get_switch_state(label)

        config.assert_switch_state(label, enabled)

    @pytest.mark.parametrize(
        "label", tuple(ConfigPage.TOOLTIPS)
    )
    def test_positive_config_info_icon_visible(
        self, config, label
    ):

        expect(config.info_icon(label)).to_be_visible()

    def test_positive_config_reload_without_changes(self, config):
        page = config.page

        expect(config.heading).to_be_visible()

        response = page.reload(
            wait_until="domcontentloaded",
            timeout=60000
        )

        assert response is not None
        assert response.ok

        expect(config.heading).to_be_visible(timeout=30000)

        config.assert_loaded()

        print("Configuration page reloaded successfully.")

    def test_positive_config_reload_with_write_guard(self, config):
        context = config.page.context
        blocked = []
        guard = make_config_guard(blocked)
        context.route(config_api_url, guard)
        context.on("response", log_config_response)
        context.on("requestfailed", log_config_request_failure)
        try:
            config.reload()
            assert not blocked, f"Unexpected API requests blocked: {blocked}"
            print("Configuration reload with API guard passed.")
        finally:
            context.unroute(config_api_url, guard)
            context.remove_listener("response", log_config_response)
            context.remove_listener("requestfailed", log_config_request_failure)


# =========================================================
# TOOLTIP CONTENT
# =========================================================

class TestConfigTooltips:

    @pytest.mark.parametrize(
        "label", tuple(ConfigPage.TOOLTIPS)
    )
    def test_positive_config_tooltip_content(
        self, config, label
    ):

        config.verify_tooltip(label)


# =========================================================
# AUTOMATICALLY SAVED SWITCHES
# =========================================================
@pytest.mark.skipif(
    os.getenv("CONFIG_ALLOW_PERSISTENT_WRITES") != "1",
    reason="Automatically saved switches disabled."
)
class TestConfigSwitches:

    @pytest.mark.parametrize(
        "label",
        [
            label
            for label in ConfigPage.SWITCHES
            if label != ConfigPage.REMINDER
        ]
    )
    @pytest.mark.parametrize(
        "enabled", [True, False], ids=["ON", "OFF"]
    )
    def test_positive_config_switch_state_and_persistence(
        self, config_write, label, enabled
    ):

        if os.getenv("CONFIG_ALLOW_PERSISTENT_WRITES") != "1":
            pytest.skip("Automatically saved switches disabled.")
        original = config_write.get_switch_state(label)

        try:

            # Ensure a real transition is exercised.
            config_write.set_auto_switch(
                label, not enabled
            )

            config_write.set_auto_switch(
                label, enabled
            )

            config_write.assert_switch_state(
                label, enabled
            )

        finally:

            config_write.set_auto_switch(
                label, original
            )

            config_write.reload()
            config_write.assert_switch_state(label, original)
            print("Original switch state restored.")


# =========================================================
# INVITATION VALIDITY CONTROLS
# =========================================================

class TestConfigValidity:

    def test_positive_validity_label_visible(self, config):

        expect(config.validity_label).to_be_visible()

    def test_positive_validity_dropdown_visible(self, config):

        expect(config.validity_select).to_be_visible()

    def test_positive_validity_input_visible(self, config):

        expect(config.validity_input).to_be_visible()

    def test_positive_invitation_save_button_visible(
        self, config
    ):

        expect(config.save_button).to_be_visible()

    def test_positive_current_validity_visible(self, config):

        expect(config.current_validity).to_be_visible()

    def test_positive_validity_dropdown_options(
        self, config
    ):

        config.verify_dropdown_options(
            config.validity_select
        )

    @pytest.mark.parametrize("unit", ConfigPage.UNITS)
    def test_positive_select_validity_unit(
        self, config_write, unit
    ):

        config_write.select_unit(
            config_write.validity_select,
            unit
        )

    def test_positive_validity_numeric_input(
        self, config_write
    ):

        config_write.set_validity("Minutes", 3)

        expect(
            config_write.validity_input
        ).to_have_value("3")


# =========================================================
# REMINDER CONTROLS
# =========================================================

class TestConfigReminders:

    def test_positive_reminder_switch_on_shows_controls(
        self, config_write
    ):

        config_write.set_switch(
            ConfigPage.REMINDER, False
        )

        config_write.set_switch(
            ConfigPage.REMINDER, True
        )

        config_write.assert_reminder_controls(True)

    def test_positive_reminder_switch_off_hides_controls(
        self, config_write
    ):

        config_write.set_switch(
            ConfigPage.REMINDER, True
        )

        config_write.set_switch(
            ConfigPage.REMINDER, False
        )

        config_write.assert_reminder_controls(False)

    def test_positive_add_reminder_button_visible(
        self, config_write
    ):

        config_write.set_switch(
            ConfigPage.REMINDER, True
        )

        expect(
            config_write.add_reminder_button
        ).to_be_visible()

    def test_positive_reminder_dropdown_visible(
        self, config_write
    ):

        config_write.apply_invitation_settings(
            config_write.three_minute_settings()
        )

        for index in range(2):

            expect(
                config_write.reminder_select(index)
            ).to_be_visible()

    def test_positive_reminder_input_visible(
        self, config_write
    ):

        config_write.apply_invitation_settings(
            config_write.three_minute_settings()
        )

        for index in range(2):

            expect(
                config_write.reminder_input(index)
            ).to_be_visible()

    def test_positive_remove_reminder_buttons_visible(
        self, config_write
    ):

        config_write.apply_invitation_settings(
            config_write.three_minute_settings()
        )

        expect(
            config_write.remove_reminder_buttons
        ).to_have_count(2)

        for index in range(2):

            expect(
                config_write.remove_reminder_buttons.nth(
                    index
                )
            ).to_be_visible()

    def test_positive_reminder_dropdown_options(
        self, config_write
    ):

        config_write.apply_invitation_settings(
            config_write.three_minute_settings()
        )

        config_write.verify_dropdown_options(
            config_write.reminder_select(0)
        )

    @pytest.mark.parametrize("unit", ConfigPage.UNITS)
    def test_positive_select_reminder_unit(
        self, config_write, unit
    ):
        settings = {
            "unit": "Months",
            "value": "12",
            "enabled": True,
            "reminders": [
                {"unit": "Minutes", "value": "1"}
            ]
        }

        config_write.apply_invitation_settings(settings)

        config_write.select_unit(
            config_write.reminder_select(0),
            unit
        )

        expect(
            config_write.reminder_select(0).locator(
                ".ant-select-selection-item"
            )
        ).to_have_text(unit)

        print(f"Reminder unit verified: {unit}")

    def test_positive_add_third_reminder(
        self, config_write
    ):

        config_write.apply_invitation_settings(
            config_write.three_minute_settings()
        )

        # Leave room for a third reminder before expiry.
        config_write.set_validity("Minutes", 5)
        config_write.add_reminder()

        assert config_write.reminder_count() == 3

        config_write.verify_reminder_labels()

    def test_positive_remove_reminder(
        self, config_write
    ):

        config_write.apply_invitation_settings(
            config_write.three_minute_settings()
        )

        config_write.set_validity("Minutes", 5)
        config_write.add_reminder()

        config_write.remove_reminder(1)

        assert config_write.reminder_count() == 2

        config_write.verify_reminder_labels()

    def test_positive_reminder_numbering(
        self, config_write
    ):

        config_write.apply_invitation_settings(
            config_write.three_minute_settings()
        )

        # Leave room for a third reminder before expiry.
        config_write.set_validity("Minutes", 5)
        config_write.add_reminder()

        config_write.verify_reminder_labels()

    def test_positive_final_reminder_label(
        self, config_write
    ):

        config_write.apply_invitation_settings(
            config_write.three_minute_settings()
        )

        expect(
            config_write.reminder_row(1).get_by_text(
                "Final reminder", exact=True
            )
        ).to_be_visible()

    @pytest.mark.parametrize("minutes", [1, 2])
    def test_positive_reminder_before_expiry(
        self, config_write, minutes
    ):

        config_write.apply_invitation_settings(
            config_write.three_minute_settings()
        )

        index = minutes - 1

        config_write.set_reminder(
            index, "Minutes", minutes
        )

        expect(
            config_write.expiry_validation
        ).to_have_count(0)

    @pytest.mark.parametrize("minutes", [3, 4])
    def test_negative_reminder_at_or_after_expiry(
        self, config_write, minutes
    ):

        config_write.apply_invitation_settings(
            config_write.three_minute_settings()
        )

        config_write.set_reminder(
            1, "Minutes", minutes
        )

        expect(
            config_write.expiry_validation.first
        ).to_be_visible()


# =========================================================
# SAVE AND PERSISTENCE
# =========================================================
@pytest.mark.skipif(
    os.getenv("CONFIG_ALLOW_PERSISTENT_WRITES") != "1",
    reason="Persistent configuration writes disabled."
)
class TestConfigPersistence:

    def test_positive_save_invitation_configuration(
        self, invitation_config
    ):

        settings = (
            invitation_config.three_minute_settings()
        )

        invitation_config.apply_invitation_settings(
            settings
        )

        invitation_config.save_invitation_settings()

        invitation_config.assert_invitation_settings(
            settings
        )

    def test_positive_saved_validity_persists(
        self, invitation_config
    ):

        settings = (
            invitation_config.three_minute_settings()
        )

        invitation_config.apply_invitation_settings(
            settings
        )

        invitation_config.save_invitation_settings()

        invitation_config.reload()

        invitation_config.assert_invitation_settings(
            settings
        )

        expect(
            invitation_config.current_validity
        ).to_have_text("Currently: 3 minutes")

    @pytest.mark.parametrize(
        "enabled", [True, False], ids=["ON", "OFF"]
    )
    def test_positive_reminder_switch_persistence(
        self, invitation_config, enabled
    ):

        settings = (
            invitation_config.three_minute_settings()
        )

        settings["enabled"] = enabled

        invitation_config.apply_invitation_settings(
            settings
        )

        invitation_config.save_invitation_settings()

        invitation_config.reload()

        invitation_config.assert_invitation_settings(
            settings
        )

        invitation_config.assert_reminder_controls(
            enabled
        )

class TestConfigTemporarySafety:
    def test_positive_unsaved_validity_discarded(self, config_write):
        original = config_write.read_invitation_settings()
        current = config_write.current_validity.inner_text()
        value = 2 if original["unit"] == "Minutes" and original["value"] == "3" else 3
        config_write.set_validity("Minutes", value)
        expect(config_write.current_validity).to_have_text(current)
        config_write.reload()
        config_write.assert_invitation_settings(original)

    def test_negative_direct_access_without_login(self, browser, base_url):
        from urllib.parse import urlsplit
        parts = urlsplit(base_url)
        origin = f"{parts.scheme}://{parts.netloc}"
        assert origin == ConfigPage.QA_ORIGIN
        context = browser.new_context()
        try:
            page = context.new_page()
            page.goto(origin + tenant_text("/nolimit/app/config"), wait_until="domcontentloaded")
            expect(page).to_have_url(re.compile(tenant_text(r"/nolimit/login/?(?:[?#].*)?$")), timeout=30000)
            expect(ConfigPage(page).heading).to_be_hidden()
        finally:
            context.close()

    def test_negative_access_after_logout(self, config):
        page = config.page
        page.locator('button[title="Logout"]').click()
        dialog = page.get_by_role("dialog", name="Confirm Logout")
        expect(dialog).to_be_visible()
        with page.expect_response(lambda r: "/auth/logout" in r.url and r.request.method == "POST", timeout=30000) as pending:
            dialog.get_by_role("button", name="Yes, Logout", exact=True).click()
        response = pending.value
        assert response.ok
        response.finished()
        login = re.compile(tenant_text(r"/nolimit/login/?(?:[?#].*)?$"))
        expect(page).to_have_url(login, timeout=30000)
        expect(page.get_by_role("heading", name="Log in", exact=True)).to_be_visible()
        page.goto(config.QA_ORIGIN + tenant_text("/nolimit/app/config"), wait_until="domcontentloaded")
        expect(page).to_have_url(login, timeout=30000)
        expect(config.heading).to_be_hidden()
