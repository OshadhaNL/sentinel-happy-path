from config.tenant_loader import tenant_text, tenant_data
import re
import time

from urllib.parse import urlsplit, parse_qs

from playwright.sync_api import (
    Page,
    expect,
    Error as PlaywrightError,
)


class StripePaymentPage:

    QA_ORIGIN = tenant_text("https://sentinel-austrac-qa.northlark.com")

    CARD_PRESETS = {
        "successful": ("Successful Visa", "4242"),
        "declined": ("Declined card", "0002"),
        "fraudulent": ("Fraudulent card", "0019"),
        "3ds_required": ("3DS2 required card", "3184"),
    }

    def __init__(self, page: Page):

        self.page = page

        self.modal = page.locator(
            ".modal-z-card:visible"
        ).filter(
            has=page.locator(".modal-z-title").get_by_text(
                "Verification Fee",
                exact=True
            )
        )

        self.iframe = self.modal.locator(
            'iframe[title="Secure payment input frame"]'
        )

        self.payment_frame = self.iframe.content_frame

        self.pay_button = self.modal.get_by_role(
            "button",
            name="Pay & Confirm",
            exact=True
        )

        self.cancel_button = self.modal.get_by_role(
            "button",
            name="Cancel",
            exact=True
        )

        self.success = page.get_by_role(
            "heading",
            name="Submission Successful",
            exact=True
        ).filter(visible=True)

    # =========================================================
    # STRIPE TEST MODE SAFETY
    # =========================================================

    def assert_test_mode(self):

        current_url = urlsplit(self.page.url)

        current_origin = (
            f"{current_url.scheme}://{current_url.netloc}"
        )

        assert current_origin == self.QA_ORIGIN, (
            "Payment blocked: not running in Sentinel QA."
        )

        expect(
            self.modal
        ).to_be_visible(timeout=60000)

        expect(
            self.iframe
        ).to_be_visible(timeout=60000)

        src = self.iframe.get_attribute("src") or ""

        parsed = urlsplit(src)

        params = parse_qs(parsed.fragment)

        assert (
            parsed.scheme == "https"
            and parsed.hostname == "js.stripe.com"
        ), (
            "Payment blocked: unexpected Stripe iframe origin."
        )

        assert params.get("keyMode") == ["test"], (
            "Payment blocked: Stripe test mode not confirmed."
        )

        api_key = params.get("apiKey", [""])[0]

        assert api_key.startswith("pk_test_"), (
            "Payment blocked: test publishable key not found."
        )

        print("Stripe test mode verified successfully.")

    # =========================================================
    # VERIFICATION FEE MODAL
    # =========================================================

    def assert_fee_content(self):

        self.assert_test_mode()

        expected_content = [
            "Verification Charge",
            "Total Payable",
            "1.00 AUD",
            "+0.50 AUD",
            "1.50 AUD",
            "GST (50%)",
        ]

        for text in expected_content:

            expect(
                self.modal.get_by_text(
                    text,
                    exact=True
                )
            ).to_be_visible(timeout=30000)

        expect(
            self.modal.get_by_text(
                "A one-time fee is required to confirm "
                "your verification details.",
                exact=True
            )
        ).to_be_visible()

        expect(self.pay_button).to_be_visible()
        expect(self.cancel_button).to_be_visible()

        print("Verification Fee modal content verified.")
        print("Verification charge: 1.00 AUD")
        print("GST: 0.50 AUD")
        print("Total payable: 1.50 AUD")

    # =========================================================
    # FIND VISIBLE CONTROL ACROSS FRAMES
    # =========================================================

    def find_visible_control(
        self,
        role,
        name,
        exact=True,
        timeout=60000
    ):

        deadline = time.monotonic() + timeout / 1000
        last_log = time.monotonic()

        while time.monotonic() < deadline:

            for frame in self.page.frames:

                try:

                    if frame.is_detached():
                        continue

                    locator = frame.get_by_role(
                        role,
                        name=name,
                        exact=exact
                    ).filter(visible=True)

                    count = locator.count()

                    for index in range(count):

                        candidate = locator.nth(index)

                        if (
                            candidate.is_visible()
                            and candidate.is_enabled()
                        ):

                            print(
                                f"Stripe control detected: {name}"
                            )

                            return candidate

                except PlaywrightError:

                    # Stripe may recreate frames while loading.
                    continue

            if time.monotonic() - last_log >= 10:

                print(f"Still waiting for Stripe control: {name}")

                last_log = time.monotonic()

            self.page.wait_for_timeout(500)

        print(f"Stripe control not found: {name}")

        for frame in self.page.frames:

            print(
                f"Detected frame: "
                f"name={frame.name}, "
                f"origin={urlsplit(frame.url).netloc}"
            )

        self.page.screenshot(
            path="stripe_control_failure.png",
            full_page=True
        )

        raise AssertionError(
            f"Visible and enabled Stripe control not found: {name}"
        )

    # =========================================================
    # OPEN STRIPE DEVELOPER TOOLS
    # =========================================================

    def open_stripe_developer_tools(self):

        self.assert_test_mode()

        print("Waiting for Stripe Developer Tools...")

        # Check whether the developer tools are already open.
        for frame in self.page.frames:

            try:

                test_tab = frame.get_by_role(
                    "tab",
                    name="Test",
                    exact=True
                ).filter(visible=True)

                if test_tab.count() == 1:

                    if test_tab.get_attribute(
                        "aria-selected"
                    ) != "true":

                        test_tab.click()

                    expect(test_tab).to_have_attribute(
                        "aria-selected",
                        "true",
                        timeout=30000
                    )

                    print("Stripe Developer Tools already open.")

                    return

            except PlaywrightError:
                continue

        stripe_button = self.find_visible_control(
            role="button",
            name="Open Stripe Developer Tools",
            timeout=120000
        )

        expect(stripe_button).to_be_visible(timeout=30000)
        expect(stripe_button).to_be_enabled(timeout=30000)

        stripe_button.scroll_into_view_if_needed()
        stripe_button.click(timeout=30000)

        print("Stripe Developer Tools button clicked.")

        test_tab = self.find_visible_control(
            role="tab",
            name="Test",
            timeout=60000
        )

        if test_tab.get_attribute("aria-selected") != "true":

            test_tab.click()

        expect(test_tab).to_have_attribute(
            "aria-selected",
            "true",
            timeout=60000
        )

        print("Stripe Developer Tools opened successfully.")
        print("Waiting for Stripe card presets...")

    # =========================================================
    # VERIFY AVAILABLE CARD PRESETS
    # =========================================================

    def assert_card_presets(self):

        for card_name, last_four in self.CARD_PRESETS.values():

            card_button = self.find_visible_control(
                role="button",
                name=re.compile(
                    rf"^{re.escape(card_name)}.*"
                    rf"{last_four}\s*$",
                    re.IGNORECASE
                ),
                exact=False,
                timeout=30000
            )

            expect(card_button).to_be_visible()
            expect(card_button).to_be_enabled()

            print(
                f"Available card preset: "
                f"{card_name} - {last_four}"
            )

    # =========================================================
    # CLOSE STRIPE DEVELOPER TOOLS IF STILL OPEN
    # =========================================================

    def close_stripe_developer_tools_if_open(self):

        deadline = time.monotonic() + 60
        last_click = 0
        clicked = False

        while time.monotonic() < deadline:

            close_button = None

            for frame in self.page.frames:

                try:

                    if frame.is_detached():
                        continue

                    buttons = frame.get_by_role(
                        "button",
                        name="Close Stripe Developer Tools",
                        exact=True
                    ).filter(visible=True)

                    if buttons.count() > 0:
                        close_button = buttons.first
                        break

                except PlaywrightError:
                    continue

            if close_button is None:

                if clicked:
                    print("Stripe Developer Tools closed.")
                else:
                    print("Stripe Developer Tools already closed.")

                return

            if time.monotonic() - last_click >= 10:

                try:

                    if close_button.is_enabled():
                        print("Closing Stripe Developer Tools...")

                        close_button.click(timeout=5000)

                        clicked = True

                except PlaywrightError:
                    pass

                last_click = time.monotonic()

            self.page.wait_for_timeout(500)

        print(
            "Stripe Developer Tools close was not confirmed. "
            "Checking whether payment fields are accessible."
        )

    # =========================================================
    # SELECT STRIPE TEST CARD PRESET
    # =========================================================

    def fill_card(self, card_type):

        assert card_type in self.CARD_PRESETS, (
            f"Unsupported Stripe card type: {card_type}"
        )

        self.assert_test_mode()

        card_name, last_four = self.CARD_PRESETS[card_type]

        self.open_stripe_developer_tools()

        print("Waiting for Stripe card presets to load...")

        card_button = self.find_visible_control(
            role="button",
            name=re.compile(
                rf"^{re.escape(card_name)}.*"
                rf"{last_four}\s*$",
                re.IGNORECASE
            ),
            exact=False,
            timeout=60000
        )

        card_button.scroll_into_view_if_needed()

        expect(card_button).to_be_visible(timeout=60000)
        expect(card_button).to_be_enabled(timeout=60000)

        print(f"Selecting Stripe card: {card_name}")

        card_button.click()

        print("Stripe card preset clicked successfully.")

        # Wait until Stripe automatically fills the card.
        self.assert_card_autofilled(last_four)

        # Close the Stripe Developer Tools panel.
        self.close_stripe_developer_tools_if_open()

        expect(self.modal).to_be_visible(timeout=30000)

        expect(self.pay_button).to_be_visible(timeout=30000)
        expect(self.pay_button).to_be_enabled(timeout=60000)

        print(f"Stripe card ready: {card_name}")
        print("Ready to click Pay & Confirm.")

    # =========================================================
    # VERIFY AUTOMATIC CARD FIELD POPULATION
    # =========================================================

    def assert_card_autofilled(self, last_four):

        frame = self.payment_frame

        print("Waiting for Stripe card details to populate...")

        # Verify card number.
        card_number = frame.get_by_role(
            "textbox",
            name="Card number"
        )

        expect(card_number).to_have_value(
            re.compile(rf"{last_four}\s*$"),
            timeout=60000
        )

        print(f"Card number verified: ending {last_four}")

        # Verify expiration date.
        expiry = frame.locator(
            'input[autocomplete="cc-exp"], '
            'input[placeholder="MM / YY"], '
            'input[placeholder="MM/YY"]'
        ).filter(visible=True)

        expect(expiry).to_have_value(
            re.compile(r"^\d{2}\s*/?\s*\d{2}$"),
            timeout=60000
        )

        print("Expiration date populated successfully.")

        # Verify security code.
        cvc = frame.locator(
            'input[autocomplete="cc-csc"], '
            'input[placeholder="CVC"]'
        ).filter(visible=True)

        expect(cvc).to_have_value(
            re.compile(r"^\d{3,4}$"),
            timeout=60000
        )

        print("Security code populated successfully.")

        # Close Stripe Developer Tools.
        self.close_stripe_developer_tools_if_open()

        # Locate ZIP code field.
        print("Waiting for ZIP code field...")

        zip_code = frame.get_by_role(
            "textbox",
            name=re.compile(
                r"ZIP code",
                re.IGNORECASE
            )
        )

        expect(zip_code).to_be_visible(timeout=60000)

        expect(zip_code).to_be_editable(timeout=60000)

        zip_code.scroll_into_view_if_needed()

        # Enter the required ZIP code.
        print("Entering ZIP code: 12345")

        zip_code.click(timeout=30000)
        zip_code.fill("12345")
        zip_code.press("Tab")

        expect(zip_code).to_have_value(
            "12345",
            timeout=30000
        )

        print("ZIP code entered successfully: 12345")

        # Recheck card number before payment.
        expect(card_number).to_have_value(
            re.compile(rf"{last_four}\s*$"),
            timeout=30000
        )

        expect(self.pay_button).to_be_visible(
            timeout=30000
        )

        expect(self.pay_button).to_be_enabled(
            timeout=60000
        )

        print("Stripe card details are ready.")

    # =========================================================
    # PAY AND CONFIRM
    # =========================================================

    def pay(self):

        self.assert_test_mode()

        expect(self.pay_button).to_be_visible(timeout=30000)
        expect(self.pay_button).to_be_enabled(timeout=60000)

        print("Clicking Pay & Confirm...")

        self.pay_button.click(timeout=60000)

        print("Payment confirmation submitted.")

    # =========================================================
    # DECLINED CARD
    # =========================================================

    def assert_declined(self):

        expect(
            self.modal.get_by_text(
                "Your card has been declined.",
                exact=True
            )
        ).to_be_visible(timeout=60000)

        expect(self.modal).to_be_visible()

        expect(self.success).to_be_hidden()

        print("Declined card error verified.")
        print("Payment modal remains open.")

    # =========================================================
    # FRAUDULENT CARD
    # =========================================================

    def assert_fraudulent_declined(self):

        expect(
            self.modal.get_by_text(
                "Your card was declined. "
                "Please contact your card issuer.",
                exact=True
            )
        ).to_be_visible(timeout=60000)

        expect(self.modal).to_be_visible()

        expect(self.success).to_be_hidden()

        print("Fraudulent card decline error verified.")
        print("Payment modal remains open.")

    # =========================================================
    # 3DS2 AUTHENTICATION POPUP
    # =========================================================

    def assert_3ds_popup_and_cancel(self):

        print("Waiting for 3DS2 authentication popup...")

        deadline = time.monotonic() + 120

        challenge_frame = None
        challenge_page = None

        heading_pattern = re.compile(
            r"3D\s*Secure\s*2\s*Test\s*Page",
            re.IGNORECASE
        )

        last_log = time.monotonic()

        while time.monotonic() < deadline:

            for current_page in self.page.context.pages:

                if current_page.is_closed():
                    continue

                for frame in current_page.frames:

                    try:

                        if frame.is_detached():
                            continue

                        heading = frame.get_by_text(
                            heading_pattern
                        ).filter(visible=True)

                        if heading.count() > 0:

                            challenge_frame = frame
                            challenge_page = current_page
                            break

                    except PlaywrightError:
                        continue

                if challenge_frame is not None:
                    break

            if challenge_frame is not None:
                break

            if time.monotonic() - last_log >= 10:

                print(
                    "Still waiting for 3DS2 "
                    "authentication popup..."
                )

                last_log = time.monotonic()

            self.page.wait_for_timeout(500)

        # Diagnostic information if the popup is not detected.
        if challenge_frame is None:

            print("3DS2 authentication popup was not detected.")

            for current_page in self.page.context.pages:

                if current_page.is_closed():
                    continue

                for frame in current_page.frames:

                    print(
                        f"Detected frame: "
                        f"name={frame.name}, "
                        f"origin={urlsplit(frame.url).netloc}"
                    )

            self.page.screenshot(
                path="stripe_3ds_failure.png",
                full_page=True
            )

            raise AssertionError(
                "3DS2 authentication popup was not "
                "displayed or detected within 120 seconds."
            )

        print("3DS2 authentication popup displayed.")

        # Verify authentication popup content.
        expect(
            challenge_frame.get_by_text(
                heading_pattern
            ).filter(visible=True).first
        ).to_be_visible(timeout=30000)

        expect(
            challenge_frame.get_by_text(
                re.compile(
                    r"This is a test 3D Secure 2 authentication",
                    re.IGNORECASE
                )
            ).first
        ).to_be_visible(timeout=30000)

        expect(
            challenge_frame.get_by_text(
                re.compile(
                    r"In live mode, customers will be asked "
                    r"to verify their identity",
                    re.IGNORECASE
                )
            ).first
        ).to_be_visible(timeout=30000)

        # Verify FAIL and COMPLETE buttons.
        fail_button = challenge_frame.get_by_role(
            "button",
            name=re.compile(r"^FAIL$", re.IGNORECASE)
        )

        complete_button = challenge_frame.get_by_role(
            "button",
            name=re.compile(r"^COMPLETE$", re.IGNORECASE)
        )

        expect(fail_button).to_be_visible(timeout=30000)
        expect(complete_button).to_be_visible(timeout=30000)

        print("3DS2 popup content verified successfully.")
        print("FAIL button is visible.")
        print("COMPLETE button is visible.")

        # Find CANCEL inside the challenge or its parent frames.
        cancel_button = None
        cancel_deadline = time.monotonic() + 30

        while time.monotonic() < cancel_deadline:

            frame = challenge_frame

            while frame is not None:

                # Do not accidentally cancel the Verification
                # Fee modal in the original Sentinel page.
                if (
                    frame == self.page.main_frame
                    and challenge_page == self.page
                ):
                    break

                try:

                    candidate = frame.get_by_role(
                        "button",
                        name=re.compile(
                            r"^CANCEL$",
                            re.IGNORECASE
                        )
                    ).filter(visible=True)

                    if candidate.count() == 1:

                        cancel_button = candidate
                        break

                    candidate = frame.get_by_text(
                        "CANCEL",
                        exact=True
                    ).filter(visible=True)

                    if candidate.count() == 1:

                        cancel_button = candidate
                        break

                except PlaywrightError:
                    pass

                frame = frame.parent_frame

            if cancel_button is not None:
                break

            self.page.wait_for_timeout(500)

        assert cancel_button is not None, (
            "3DS2 CANCEL control not found."
        )

        print("Clicking 3DS2 CANCEL...")

        cancel_button.click(timeout=30000)

        # Verify the authentication challenge has closed.
        close_deadline = time.monotonic() + 30
        challenge_closed = False

        while time.monotonic() < close_deadline:

            if (
                challenge_page.is_closed()
                or challenge_frame.is_detached()
            ):

                challenge_closed = True
                break

            try:

                if not challenge_frame.get_by_text(
                    heading_pattern
                ).filter(visible=True).count():

                    challenge_closed = True
                    break

            except PlaywrightError:

                if challenge_frame.is_detached():
                    challenge_closed = True
                    break

            self.page.wait_for_timeout(500)

        assert challenge_closed, (
            "3DS2 authentication popup did not close."
        )

        expect(self.modal).to_be_visible(timeout=30000)
        expect(self.success).to_be_hidden()

        print("3DS2 authentication cancelled successfully.")
        print("Verification Fee modal remains open.")
        print("Payment was not completed.")

    # =========================================================
    # SUCCESSFUL SUBMISSION
    # =========================================================

    def assert_success(self):

        print("Waiting for successful submission...")

        expect(self.success.first).to_be_visible(
            timeout=120000
        )

        print("Submission Successful heading verified.")

        expect(self.modal).to_be_hidden(
            timeout=60000
        )

        print("Verification Fee modal closed successfully.")

        success_modal = self.get_success_modal()

        expect(success_modal).to_be_visible(
            timeout=30000
        )

        # Verify successful submission heading.
        heading = success_modal.get_by_role(
            "heading",
            name="Submission Successful",
            exact=True
        ).filter(visible=True).first

        expect(heading).to_be_visible(
            timeout=30000
        )

        # Verify submission description.
        description = success_modal.get_by_text(
            "Your information has been received "
            "and is being processed for onboarding.",
            exact=True
        ).filter(visible=True).first

        expect(description).to_be_visible(
            timeout=30000
        )

        print("Submission confirmation message verified.")

        # Verify feedback question.
        feedback_question = success_modal.get_by_text(
            "How was your experience?",
            exact=True
        ).filter(visible=True).first

        expect(feedback_question).to_be_visible(
            timeout=30000
        )

        print("Feedback question verified.")

        # Verify optional comment field.
        comment = success_modal.get_by_placeholder(
            "Leave a comment (optional)...",
            exact=True
        ).filter(visible=True).first

        expect(comment).to_be_visible(
            timeout=30000
        )

        print("Optional feedback comment field verified.")

        # Verify Submit Feedback button.
        submit_feedback = success_modal.get_by_role(
            "button",
            name="Submit Feedback",
            exact=True
        ).filter(visible=True).first

        expect(submit_feedback).to_be_visible(
            timeout=30000
        )

        print("Submit Feedback button verified.")

        # Verify Skip & Exit button.
        skip_exit = success_modal.get_by_role(
            "button",
            name="Skip & Exit",
            exact=True
        ).filter(visible=True).first

        expect(skip_exit).to_be_visible(
            timeout=30000
        )

        expect(skip_exit).to_be_enabled(
            timeout=30000
        )

        print("Skip & Exit button verified.")
        print("Submission Successful modal verified successfully.")

    # =========================================================
    # SKIP FEEDBACK AND EXIT
    # =========================================================

    def skip_and_exit(self):

        success_modal = self.get_success_modal()

        skip_exit = success_modal.get_by_role(
            "button",
            name="Skip & Exit",
            exact=True
        ).filter(visible=True).first

        expect(skip_exit).to_be_visible(
            timeout=30000
        )

        expect(skip_exit).to_be_enabled(
            timeout=30000
        )

        print("Clicking Skip & Exit...")

        skip_exit.click(timeout=30000)

        expect(self.page).to_have_url(
            re.compile(tenant_text(r".*/nolimit/login/?(?:\?.*)?$")),
            timeout=60000
        )

        expect(
            self.page.get_by_role(
                "heading",
                name="Log in",
                exact=True
            )
        ).to_be_visible(timeout=30000)

        expect(self.success).to_have_count(
            0,
            timeout=30000
        )

        print("Skip & Exit completed successfully.")
        print("Temporary client logged out successfully.")

    # =========================================================
    # CANCEL PAYMENT
    # =========================================================

    def cancel(self):

        expect(
            self.cancel_button
        ).to_be_visible(timeout=30000)

        expect(self.cancel_button).to_be_enabled()

        print("Cancelling payment...")

        self.cancel_button.click()

        expect(
            self.modal
        ).to_be_hidden(timeout=30000)

        expect(self.success).to_be_hidden()

        print("Payment cancelled successfully.")

    def get_success_modal(self):

        return self.page.locator("div:visible").filter(
            has=self.page.get_by_role(
                "heading",
                name="Submission Successful",
                exact=True
            )
        ).filter(
            has=self.page.get_by_role(
                "button",
                name="Skip & Exit",
                exact=True
            )
        ).filter(
            has=self.page.get_by_text(
                "Your information has been received "
                "and is being processed for onboarding.",
                exact=True
            )
        ).last