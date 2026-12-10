from config.tenant_loader import tenant_text, tenant_data
import os
import re
from urllib.parse import urlsplit

from playwright.sync_api import Page, expect


class ConfigPage:

    QA_ORIGIN = tenant_text("https://sentinel-austrac-qa.northlark.com")

    UNITS = (
        "Minutes",
        "Hours",
        "Days",
        "Weeks",
        "Months"
    )

    SECTIONS = (
        "Onboarding",
        "Invite Client",
        "Feedback",
        "Display Forms module",
        "Display property listing"
    )

    REMINDER = "Reminder emails to end user"

    SWITCHES = (
        "Individual Onboarding Source of Funds uploader",
        "Risk Assessment approval",
        REMINDER,
        "Invite expiry email to admin",
        "Configure end-user email and default login language",
        "Allow clients to send feedback",
        "Show the Forms module",
        "Show property listing"
    )

    TOOLTIPS = {
        "Individual Onboarding Source of Funds uploader":
            "When enabled, selecting Buyer as the Client Role "
            "during individual onboarding shows an optional "
            "Source of Funds document uploader. Uploaded "
            "documents are stored only and are not sent for OCR "
            "extraction. When disabled, the uploader and Source "
            "of Funds document cabinet are hidden.",

        "Risk Assessment approval":
            "When enabled, an authorised approver must approve "
            "and sign a Risk Assessment before it can be saved. "
            "When disabled, the standard Save action is available.",

        "Verification validity period":
            "How long an invite link stays active before expiring. "
            "Maximum is 12 months.",

        REMINDER:
            "Send reminder emails to end users who haven't "
            "completed verification. Reminder timing is based "
            "on a background schedule and may vary slightly.",

        "Invite expiry email to admin":
            "When enabled, admins receive an email after an "
            "invite expires without any submission. When disabled, "
            "only the in-app notification is sent.",

        "Configure end-user email and default login language":
            "When enabled, the Invite Client form shows a language "
            "selector for invitation emails, OTP emails, and the "
            "end user's default login language. When disabled, "
            "the selector is hidden and all invited clients use "
            "English. English and Chinese are supported.",

        "Allow clients to send feedback":
            "When enabled, clients can submit feedback from their "
            "portal. When disabled, the feedback option is hidden "
            "from clients.",

        "Show the Forms module":
            "When enabled, the Forms module is shown to Admin "
            "and Compliance Officer roles. When disabled, "
            "it is hidden from them.",

        "Show property listing":
            "When enabled, the property listing section will "
            "appear in the Transaction add and edit modals. "
            "When disabled, it is hidden from those modals."
    }

    def __init__(self, page: Page):

        self.page = page
        self.main = page.locator("main")

        self.heading = self.main.get_by_role(
            "heading", name="Config", exact=True
        )

        self.description = self.main.get_by_text(
            "Manage application configuration used across "
            "onboarding workflows.",
            exact=True
        )

        self.invite_card = self.main.locator(
            "div.max-w-lg"
        ).filter(
            has=self.page.get_by_text(
                "Verification validity period",
                exact=True
            )
        )

        self.validity_label = self.invite_card.get_by_text(
            "Verification validity period",
            exact=True
        )

        self.validity_select = self.invite_card.locator(
            ".ant-select"
        ).first

        self.validity_input = self.invite_card.locator(
            'input[type="number"]'
        ).first

        self.add_reminder_button = self.invite_card.locator("button:has(i.fa-plus)")

        self.remove_reminder_buttons = self.invite_card.locator(
            "button:has(i.fa-times)"
        )

        self.reminder_rows = self.remove_reminder_buttons.locator(
            "xpath=ancestor::div[.//input[@type='number'] and .//*[contains(concat(' ', normalize-space(@class), ' '), ' ant-select ')]][1]"
        )

        self.save_button = self.invite_card.get_by_role(
            "button", name="Save", exact=True
        )

        self.current_validity = self.invite_card.get_by_text(
            re.compile(r"^Currently:")
        )

        self.save_success = page.get_by_text(
            "Invite link settings updated.",
            exact=True
        ).filter(visible=True)

        self.expiry_validation = self.invite_card.get_by_text(
            "Must be before the invite expiry.",
            exact=True
        )

    # =====================================================
    # NAVIGATION
    # =====================================================

    def open(self, base_url):

        parts = urlsplit(base_url)
        origin = f"{parts.scheme}://{parts.netloc}"

        assert origin == self.QA_ORIGIN, (
            "Config tests are restricted to the QA environment."
        )

        self.page.goto(
            tenant_text(f"{origin}/nolimit/app/config"),
            wait_until="domcontentloaded",
            timeout=60000
        )

        self.assert_loaded()

    def assert_loaded(self):

        expect(self.heading).to_be_visible(timeout=30000)

        expected_switches = (
            "Individual Onboarding Source of Funds uploader",
            "Risk Assessment approval",
            "Reminder emails to end user",
            "Invite expiry email to admin",
            "Configure end-user email and default login language",
            "Allow clients to send feedback",
            "Show the Forms module",
            "Show property listing",
        )

        for label in expected_switches:
            switch = self.switch_row(label).get_by_role("switch")

            expect(switch).to_have_count(1, timeout=15000)
            expect(switch).to_be_visible(timeout=15000)

        # Diagnose unexpected switches without changing their states.
        all_switches = self.main.get_by_role("switch")
        actual_count = all_switches.count()

        print(f"Expected configuration switches: {len(expected_switches)}")
        print(f"Actual switches detected: {actual_count}")

        if actual_count != len(expected_switches):
            print("Unexpected switch count detected.")

            for index, switch in enumerate(all_switches.all()):
                print(
                    f"Switch {index + 1}: "
                    f"{switch.evaluate('(el) => el.parentElement.parentElement.innerText')}"
                )

        expect(self.current_validity).to_be_visible(timeout=30000)
        expect(self.current_validity).to_have_text(
            re.compile(r"^Currently:\s*\d+\s+\w+"), timeout=30000
        )
        expect(self.validity_select.locator(".ant-select-selection-item")).to_have_text(
            re.compile(r"^(Minutes|Hours|Days|Weeks|Months)$"), timeout=30000
        )
        expect(self.validity_input).to_have_value(re.compile(r"^\d+$"), timeout=30000)
        for label in self.SWITCHES:
            self.wait_switch_ready(label)
        expect(self.validity_select.get_by_role("combobox")).to_be_enabled(timeout=30000)
        expect(self.validity_input).to_be_enabled(timeout=30000)
        expect(self.save_button).to_be_enabled(timeout=30000)

    def reload(self):
        response = self.page.reload(wait_until="commit", timeout=60000)
        assert response is not None, "Configuration reload returned no response."
        assert response.ok, f"Configuration reload failed: HTTP {response.status}"
        expect(self.page).to_have_url(
            re.compile(re.escape(self.QA_ORIGIN) + tenant_text(r"/nolimit/app/config/?(?:[?#].*)?$")),
            timeout=30000,
        )
        self.assert_loaded()

    # =====================================================
    # SWITCHES
    # =====================================================

    def switch_row(self, label):

        text = self.main.get_by_text(label, exact=True)

        if label == self.REMINDER:
            return text.locator("..")

        return text.locator("../..")

    def switch(self, label):

        return self.switch_row(label).get_by_role("switch")

    def switch_state_label(self, label):

        return self.switch_row(label).get_by_text(
            re.compile(r"^(On|Off)$")
        )

    def wait_switch_ready(self, label):
        switch = self.switch(label)
        expect(switch).to_be_visible(timeout=30000)
        expect(switch).to_be_enabled(timeout=30000)
        expect(switch).not_to_have_class(re.compile(r"ant-switch-loading"), timeout=30000)
        expect(switch).to_have_attribute("aria-checked", re.compile(r"^(true|false)$"))
        state = switch.get_attribute("aria-checked") == "true"
        expect(self.switch_state_label(label)).to_have_text("On" if state else "Off", timeout=15000)
        return state

    def get_switch_state(self, label):
        return self.wait_switch_ready(label)

    def assert_switch_state(self, label, enabled):
        expect(self.switch(label)).to_have_attribute(
            "aria-checked", "true" if enabled else "false", timeout=30000
        )
        expect(self.switch_state_label(label)).to_have_text(
            "On" if enabled else "Off", timeout=30000
        )
        expect(self.switch(label)).to_be_enabled(timeout=30000)
        expect(self.switch(label)).not_to_have_class(re.compile(r"ant-switch-loading"))
        print(f"{label}: {'ON' if enabled else 'OFF'}")

    def set_switch(self, label, enabled):
        if label != self.REMINDER:
            assert os.getenv("CONFIG_ALLOW_PERSISTENT_WRITES") == "1", "Persistent switch writes disabled."
        switch = self.switch(label)
        if self.get_switch_state(label) != enabled:
            switch.scroll_into_view_if_needed()
            switch.click()
            if label == self.REMINDER:
                try:
                    expect(switch).to_have_attribute("aria-checked", str(enabled).lower(), timeout=3000)
                except AssertionError:
                    # Retry only if the first click did not change the local state.
                    if self.wait_switch_ready(label) != enabled:
                        switch.press("Space")
        self.assert_switch_state(label, enabled)
        if label == self.REMINDER:
            self.assert_reminder_controls(enabled)

    def set_auto_switch(self, label, enabled):
        assert label != self.REMINDER
        self.set_switch(label, enabled)
        self.reload()
        self.assert_switch_state(label, enabled)

    # =====================================================
    # INFORMATION ICONS AND TOOLTIPS
    # =====================================================

    def tooltip_container(self, label):

        return self.main.get_by_text(
            label, exact=True
        ).locator("..").locator(".popover-z")

    def info_icon(self, label):

        return self.tooltip_container(label).locator(
            "i.fa-info-circle"
        )

    def verify_tooltip(self, label):

        icon = self.info_icon(label)

        expect(icon).to_be_visible()

        icon.scroll_into_view_if_needed()
        icon.hover()

        tooltip = self.tooltip_container(label).locator(
            ".popover-content-z"
        )

        expect(tooltip).to_be_visible(timeout=10000)

        expect(tooltip).to_have_text(
            self.TOOLTIPS[label]
        )

        self.heading.hover()

        print(f"Tooltip verified: {label}")

    # =====================================================
    # DROPDOWNS
    # =====================================================

    def dropdown_options(self):
        return self.page.locator(".rc-virtual-list:visible .ant-select-item-option:visible")

    def open_dropdown(self, select):
        combo = select.get_by_role("combobox")
        expect(combo).to_be_enabled(timeout=30000)
        expect(select).not_to_have_class(re.compile(r"ant-select-disabled"), timeout=30000)
        trigger = select.locator(".ant-select-selector")
        for attempt in range(3):
            expect(combo).to_be_enabled(timeout=30000)
            if combo.get_attribute("aria-expanded") != "true":
                if attempt == 1:
                    combo.press("ArrowDown")
                else:
                    trigger.click()
            try:
                expect(combo).to_have_attribute("aria-expanded", "true", timeout=4000)
                expect(self.dropdown_options()).to_have_count(len(self.UNITS), timeout=4000)
                return
            except AssertionError:
                if attempt == 2:
                    raise
                if combo.get_attribute("aria-expanded") == "true":
                    combo.press("Escape")
                    expect(combo).to_have_attribute("aria-expanded", "false", timeout=5000)

    def get_selected_unit(self, select):

        selected = select.locator(
            ".ant-select-selection-item"
        )

        expect(select.get_by_role("combobox")).to_be_enabled(timeout=30000)
        expect(selected).to_be_visible()

        return selected.inner_text().strip()

    def select_unit(self, select, unit):

        assert unit in self.UNITS

        from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
        combo = select.get_by_role("combobox")
        for attempt in range(3):
            if self.get_selected_unit(select) == unit:
                return
            try:
                self.open_dropdown(select)
                option = self.dropdown_options().and_(self.page.locator(f'.ant-select-item-option[title="{unit}"]'))
                option.click(timeout=4000)
                expect(select.locator(".ant-select-selection-item")).to_have_text(unit, timeout=5000)
                return
            except (AssertionError, PlaywrightTimeoutError):
                if self.get_selected_unit(select) == unit:
                    return
                if combo.get_attribute("aria-expanded") == "true":
                    combo.press("Escape")
                if attempt == 2:
                    raise

    def verify_dropdown_options(self, select):

        self.open_dropdown(select)

        try:

            expect(self.dropdown_options()).to_have_count(
                len(self.UNITS)
            )

            actual = [
                value.strip()
                for value in self.dropdown_options().all_inner_texts()
            ]

            assert actual == list(self.UNITS), (
                f"Unexpected dropdown options: {actual}"
            )

        finally:

            self.page.keyboard.press("Escape")

    # =====================================================
    # VALIDITY PERIOD
    # =====================================================

    def set_validity(self, unit, value):

        self.select_unit(self.validity_select, unit)

        self.validity_input.fill(str(value))

        self.validity_input.press("Tab")

        expect(self.validity_input).to_have_value(
            str(value)
        )

        print(f"Validity period: {value} {unit}")

    # =====================================================
    # REMINDER CONTROLS
    # =====================================================

    def reminder_count(self):

        return self.remove_reminder_buttons.count()

    def reminder_row(self, index):

        return self.reminder_rows.nth(index)

    def reminder_select(self, index):

        return self.reminder_row(index).locator(
            ".ant-select"
        )

    def reminder_input(self, index):

        return self.reminder_row(index).locator(
            'input[type="number"]'
        )

    def verify_reminder_labels(self):

        count = self.reminder_count()

        for index in range(count):

            expected = (
                "Final reminder"
                if index == count - 1
                else f"Reminder {index + 1}"
            )

            expect(
                self.reminder_row(index).get_by_text(
                    expected, exact=True
                )
            ).to_be_visible()

    def add_reminder(self):

        previous = self.reminder_count()

        expect(self.add_reminder_button).to_be_enabled(timeout=15000)

        self.add_reminder_button.click()

        expect(self.remove_reminder_buttons).to_have_count(
            previous + 1
        )

        self.verify_reminder_labels()

    def remove_reminder(self, index):

        previous = self.reminder_count()

        self.remove_reminder_buttons.nth(index).click()

        expect(self.remove_reminder_buttons).to_have_count(
            previous - 1
        )

        self.verify_reminder_labels()

    def set_reminder(self, index, unit, value):

        self.select_unit(
            self.reminder_select(index),
            unit
        )

        field = self.reminder_input(index)

        field.fill(str(value))
        field.press("Tab")

        expect(field).to_have_value(str(value))

    def assert_reminder_controls(self, enabled):

        if enabled:

            expect(
                self.add_reminder_button
            ).to_be_visible()

            for index in range(self.reminder_count()):

                expect(
                    self.reminder_select(index)
                ).to_be_visible()

                expect(
                    self.reminder_input(index)
                ).to_be_visible()

                expect(
                    self.remove_reminder_buttons.nth(index)
                ).to_be_visible()

        else:

            expect(
                self.add_reminder_button
            ).to_be_hidden()

            expect(
                self.remove_reminder_buttons
            ).to_have_count(0)

        expect(self.validity_select).to_be_visible()
        expect(self.validity_input).to_be_visible()
        expect(self.save_button).to_be_visible()

    # =====================================================
    # SAVE AND CONFIGURATION SNAPSHOT
    # =====================================================

    def save_invitation_settings(self):
        assert os.getenv("CONFIG_ALLOW_PERSISTENT_WRITES") == "1", "Persistent saves disabled."

        expect(self.save_button).to_be_enabled()

        # Prevent a previous toast from satisfying this save.
        expect(self.save_success).to_have_count(
            0, timeout=15000
        )

        self.save_button.click()

        expect(self.save_success.first).to_be_visible(
            timeout=30000
        )

        print("Invite link settings updated.")

    def read_invitation_settings(self):

        expect(self.current_validity).to_be_visible(timeout=30000)
        enabled = self.get_switch_state(self.REMINDER)

        reminders = []

        if enabled:

            for index in range(self.reminder_count()):

                reminders.append({
                    "unit": self.get_selected_unit(
                        self.reminder_select(index)
                    ),
                    "value": self.reminder_input(
                        index
                    ).input_value()
                })

        return {
            "unit": self.get_selected_unit(
                self.validity_select
            ),
            "value": self.validity_input.input_value(),
            "enabled": enabled,
            "reminders": reminders
        }

    def snapshot_invitation_settings(self):

        original = self.read_invitation_settings()

        # Capture hidden reminder values without saving.
        if not original["enabled"]:

            try:

                self.set_switch(self.REMINDER, True)

                original["reminders"] = (
                    self.read_invitation_settings()["reminders"]
                )

            finally:

                self.reload()

        return original

    def apply_invitation_settings(self, settings):

        self.set_validity(
            settings["unit"],
            settings["value"]
        )

        self.set_switch(self.REMINDER, True)

        desired = settings["reminders"]

        while self.reminder_count() > len(desired):
            self.remove_reminder(self.reminder_count() - 1)

        for index, reminder in enumerate(desired):
            if self.reminder_count() <= index:
                self.add_reminder()
            self.set_reminder(index, reminder["unit"], reminder["value"])

        self.set_switch(
            self.REMINDER,
            settings["enabled"]
        )

    def assert_invitation_settings(self, expected):

        actual = self.read_invitation_settings()

        assert actual["unit"] == expected["unit"]
        assert actual["value"] == str(expected["value"])
        assert actual["enabled"] == expected["enabled"]

        if expected["enabled"]:

            expected_rows = [
                {
                    "unit": item["unit"],
                    "value": str(item["value"])
                }
                for item in expected["reminders"]
            ]

            assert actual["reminders"] == expected_rows

        print("Invitation settings verified.")

    def restore_invitation_settings(self, original):

        print("Restoring original invitation settings...")

        self.open(self.QA_ORIGIN)

        # Avoid unnecessary writes when the failed test never saved.
        if self.snapshot_invitation_settings() == original:
            self.assert_invitation_settings(original)
            print("Original invitation settings already intact.")
            return

        self.apply_invitation_settings(original)

        self.save_invitation_settings()

        self.reload()

        self.assert_invitation_settings(original)

        print("Original invitation settings restored.")

    def three_minute_settings(self):

        return {
            "unit": "Minutes",
            "value": "3",
            "enabled": True,
            "reminders": [
                {"unit": "Minutes", "value": "1"},
                {"unit": "Minutes", "value": "2"}
            ]
        }