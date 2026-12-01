import os
import re

import pytest
from playwright.sync_api import expect

from pages.loginPage import LoginPage
from pages.settings.configPage import ConfigPage


pytestmark = pytest.mark.ui


@pytest.fixture
def config(page, base_url):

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

    return config


@pytest.fixture
def invitation_config(config_write):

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

        try:

            config_write.select_unit(
                config_write.validity_select,
                unit
            )

        finally:

            # No Save: discard temporary UI changes.
            config_write.reload()

    def test_positive_validity_numeric_input(
        self, config_write
    ):

        try:

            config_write.set_validity("Minutes", 3)

            expect(
                config_write.validity_input
            ).to_have_value("3")

        finally:

            config_write.reload()


# =========================================================
# REMINDER CONTROLS
# =========================================================

class TestConfigReminders:

    def test_positive_reminder_switch_on_shows_controls(
        self, config_write
    ):

        try:

            config_write.set_switch(
                ConfigPage.REMINDER, False
            )

            config_write.set_switch(
                ConfigPage.REMINDER, True
            )

            config_write.assert_reminder_controls(True)

        finally:

            config_write.reload()

    def test_positive_reminder_switch_off_hides_controls(
        self, config_write
    ):

        try:

            config_write.set_switch(
                ConfigPage.REMINDER, True
            )

            config_write.set_switch(
                ConfigPage.REMINDER, False
            )

            config_write.assert_reminder_controls(False)

        finally:

            config_write.reload()

    def test_positive_add_reminder_button_visible(
        self, config_write
    ):

        try:

            config_write.set_switch(
                ConfigPage.REMINDER, True
            )

            expect(
                config_write.add_reminder_button
            ).to_be_visible()

        finally:

            config_write.reload()

    def test_positive_reminder_dropdown_visible(
        self, config_write
    ):

        try:

            config_write.apply_invitation_settings(
                config_write.three_minute_settings()
            )

            for index in range(2):

                expect(
                    config_write.reminder_select(index)
                ).to_be_visible()

        finally:

            config_write.reload()

    def test_positive_reminder_input_visible(
        self, config_write
    ):

        try:

            config_write.apply_invitation_settings(
                config_write.three_minute_settings()
            )

            for index in range(2):

                expect(
                    config_write.reminder_input(index)
                ).to_be_visible()

        finally:

            config_write.reload()

    def test_positive_remove_reminder_buttons_visible(
        self, config_write
    ):

        try:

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

        finally:

            config_write.reload()

    def test_positive_reminder_dropdown_options(
        self, config_write
    ):

        try:

            config_write.apply_invitation_settings(
                config_write.three_minute_settings()
            )

            config_write.verify_dropdown_options(
                config_write.reminder_select(0)
            )

        finally:

            config_write.reload()

    @pytest.mark.parametrize("unit", ConfigPage.UNITS)
    def test_positive_select_reminder_unit(
        self, config_write, unit
    ):
        try:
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

        finally:
            config_write.reload()

    def test_positive_add_third_reminder(
        self, config_write
    ):

        try:

            config_write.apply_invitation_settings(
                config_write.three_minute_settings()
            )

            # Leave room for a third reminder before expiry.
            config_write.set_validity("Minutes", 5)
            config_write.add_reminder()

            assert config_write.reminder_count() == 3

            config_write.verify_reminder_labels()

        finally:

            config_write.reload()

    def test_positive_remove_reminder(
        self, config_write
    ):

        try:

            config_write.apply_invitation_settings(
                config_write.three_minute_settings()
            )

            config_write.set_validity("Minutes", 5)
            config_write.add_reminder()

            config_write.remove_reminder(1)

            assert config_write.reminder_count() == 2

            config_write.verify_reminder_labels()

        finally:

            config_write.reload()

    def test_positive_reminder_numbering(
        self, config_write
    ):

        try:

            config_write.apply_invitation_settings(
                config_write.three_minute_settings()
            )

            # Leave room for a third reminder before expiry.
            config_write.set_validity("Minutes", 5)
            config_write.add_reminder()

            config_write.verify_reminder_labels()

        finally:

            config_write.reload()

    def test_positive_final_reminder_label(
        self, config_write
    ):

        try:

            config_write.apply_invitation_settings(
                config_write.three_minute_settings()
            )

            expect(
                config_write.reminder_row(1).get_by_text(
                    "Final reminder", exact=True
                )
            ).to_be_visible()

        finally:

            config_write.reload()

    @pytest.mark.parametrize("minutes", [1, 2])
    def test_positive_reminder_before_expiry(
        self, config_write, minutes
    ):

        try:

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

        finally:

            config_write.reload()

    @pytest.mark.parametrize("minutes", [3, 4])
    def test_negative_reminder_at_or_after_expiry(
        self, config_write, minutes
    ):

        try:

            config_write.apply_invitation_settings(
                config_write.three_minute_settings()
            )

            config_write.set_reminder(
                1, "Minutes", minutes
            )

            expect(
                config_write.expiry_validation.first
            ).to_be_visible()

        finally:

            config_write.reload()


# =========================================================
# SAVE AND PERSISTENCE
# =========================================================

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