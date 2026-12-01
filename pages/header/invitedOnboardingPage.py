import re

from pathlib import Path

from playwright.sync_api import Page, expect

from pages.individualOnboardingPage import IndividualOnboardingPage


class InvitedOnboardingPage:

    CABINETS = [
        "Commercial Registration (ASIC Extract)",
        "Trust Deed",
        "National ID / Driving Licence",
        "Passport",
        "Financial Statements (6 Months)",
        "Power of Attorney",
        "Ownership",
        "Others",
    ]

    def __init__(self, page: Page):
        self.page = page
        self.main = page.locator("main")

        self.start_button = page.get_by_role(
            "button",
            name="Start",
            exact=True
        ).filter(visible=True)

        self.consent_modal = page.locator(
            ".modal-z-card:visible"
        ).filter(
            has=page.locator(".modal-z-title").get_by_text(
                "Consent Letter",
                exact=True
            )
        )

        self.consent_checkbox = self.consent_modal.get_by_role(
            "checkbox"
        )

        self.agree_button = self.consent_modal.get_by_role(
            "button",
            name="I Agree",
            exact=True
        )

        self.upload_all = self.main.get_by_role(
            "button",
            name=re.compile(r"Upload All\s*$", re.IGNORECASE)
        ).filter(visible=True)

    # =========================================================
    # PAGE VERIFICATION
    # =========================================================

    def assert_loaded(self, client_type):
        title = (
            "Individual Onboarding"
            if client_type == "Individual"
            else "Onboarding Entity"
        )

        expect(
            self.main.get_by_role(
                "heading",
                name=title,
                exact=True
            )
        ).to_be_visible(timeout=60000)

        print(f"{client_type} onboarding page loaded successfully.")

    # =========================================================
    # WELCOME AND CONSENT
    # =========================================================

    def start_and_accept_consent(self):

        expect(
            self.start_button
        ).to_be_visible(timeout=30000)

        self.start_button.click()

        expect(
            self.consent_modal
        ).to_be_visible(timeout=30000)

        expect(
            self.consent_checkbox
        ).not_to_be_checked()

        self.consent_checkbox.check()

        expect(
            self.consent_checkbox
        ).to_be_checked()

        expect(
            self.agree_button
        ).to_be_enabled()

        self.agree_button.click()

        expect(
            self.consent_modal
        ).to_be_hidden(timeout=30000)

        print("Consent accepted successfully.")

    # =========================================================
    # ENTITY DOCUMENT UPLOAD PAGE
    # =========================================================

    def assert_entity_upload_page(self):

        self.assert_loaded("Entity")

        expect(
            self.main.get_by_text(
                "Bulk Upload",
                exact=True
            )
        ).to_be_visible(timeout=30000)

        for cabinet in self.CABINETS:

            expect(
                self.main.get_by_text(
                    cabinet,
                    exact=True
                ).first
            ).to_be_visible(timeout=30000)

        expect(
            self.main.get_by_text(
                "0/0 Documents Validated",
                exact=True
            )
        ).to_be_visible(timeout=30000)

        print("Entity document upload page verified successfully.")

    # =========================================================
    # ENTITY CABINET UPLOAD BUTTON
    # =========================================================

    def get_cabinet_upload_button(self, cabinet_name):
        upload_button = self.main.get_by_role(
            "button",
            name=re.compile(
                rf"^Upload documents to {re.escape(cabinet_name)}"
            )
        ).filter(visible=True)

        expect(upload_button).to_have_count(
            1, timeout=30000
        )

        expect(upload_button).to_be_visible(
            timeout=30000
        )

        expect(upload_button).to_be_enabled()

        return upload_button

    # =========================================================
    # ENTITY ASIC DOCUMENT UPLOAD
    # =========================================================

    def upload_entity_document(self, document_path):

        document = Path(document_path).resolve()

        assert document.is_file(), (
            f"ASIC test document not found: {document}"
        )

        cabinet_name = "Commercial Registration (ASIC Extract)"

        print(f"ASIC document: {document.name}")
        print(f"Locating cabinet: {cabinet_name}")

        upload_button = self.get_cabinet_upload_button(
            cabinet_name
        )

        upload_button.scroll_into_view_if_needed()

        print("Clicking ASIC cabinet '+' upload button...")

        # Register the file chooser event before clicking
        # the actual plus button.
        with self.page.expect_file_chooser(
            timeout=30000
        ) as chooser:

            upload_button.click()

        file_chooser = chooser.value

        file_chooser.set_files(str(document))

        print("ASIC document selected successfully.")
        print("Waiting for ASIC document validation...")

        # Wait until the uploaded document is validated.
        expect(
            self.main.get_by_text(
                "1/1 Documents Validated",
                exact=True
            )
        ).to_be_visible(timeout=120000)

        print("ASIC document validated successfully.")

        # Verify uploaded file count.
        expect(
            self.main.get_by_text(
                "1 Files Uploaded",
                exact=True
            )
        ).to_be_visible(timeout=30000)

        # Verify Upload All becomes available.
        expect(
            self.upload_all
        ).to_be_visible(timeout=30000)

        expect(
            self.upload_all
        ).to_be_enabled(timeout=30000)

        print("Upload All button is enabled.")

    # =========================================================
    # ENTITY PAYMENT
    # =========================================================

    def open_entity_payment(self):
        expect(
            self.main.get_by_text(
                "1/1 Documents Validated",
                exact=True
            )
        ).to_be_visible(timeout=120000)

        expect(
            self.upload_all
        ).to_have_count(1, timeout=30000)

        expect(
            self.upload_all
        ).to_be_visible(timeout=30000)

        expect(
            self.upload_all
        ).to_be_enabled(timeout=30000)

        self.upload_all.scroll_into_view_if_needed()

        print("Clicking Upload All button...")

        self.upload_all.click()

        print("Upload All button clicked successfully.")
        print("Waiting for Verification Fee modal...")

        expect(
            self.page.get_by_text(
                "Verification Fee",
                exact=True
            ).filter(visible=True)
        ).to_be_visible(timeout=60000)

        print("Entity Verification Fee modal opened successfully.")

    # =========================================================
    # CONSENT LETTER CABINET
    # =========================================================

    def assert_consent_cabinet(self):

        cabinets_tab = self.main.locator(
            ".tab-z-option"
        ).filter(
            has_text="Cabinets"
        )

        expect(
            cabinets_tab
        ).to_be_visible(timeout=30000)

        cabinets_tab.click()

        expect(
            self.main.get_by_role(
                "link",
                name=re.compile(r"Consent Letter")
            )
        ).to_be_visible(timeout=30000)

        print("Consent Letter cabinet verified successfully.")

    # =========================================================
    # INDIVIDUAL VERIFICATION
    # =========================================================

    def prepare_individual_verification(
        self,
        front_path,
        back_path
    ):

        front = Path(front_path).resolve()
        back = Path(back_path).resolve()

        assert front.is_file(), (
            f"Front document missing: {front}"
        )

        assert back.is_file(), (
            f"Back document missing: {back}"
        )

        individual = IndividualOnboardingPage(self.page)

        print("Starting Individual identity verification...")

        # Capture and verify the live photo.
        individual.capture_and_verify_photo()

        print("Live photo verification completed.")

        # Select document type.
        individual.select_document_type(
            "Driver Licence"
        )

        print("Driver Licence selected.")

        # Upload front document.
        individual.upload_document_front(front)

        individual.verify_document_front_uploaded(
            front.name
        )

        print("Front document uploaded successfully.")

        # Upload back document.
        individual.upload_document_back(back)

        individual.verify_document_back_uploaded(
            back.name
        )

        print("Back document uploaded successfully.")

        # Submit identity verification.
        individual.click_verification_submit()

        print("Identity verification submitted.")

        # Wait for extracted information.
        individual.wait_for_review_extracted_information()

        individual.verify_review_extracted_information_screen()

        print("Extracted information verified successfully.")

        # Select occupation.
        individual.select_review_occupation(
            "Employee"
        )

        print("Occupation selected successfully.")

        # Save and confirm.
        individual.click_review_save_confirm()

        # Wait for payment modal.
        expect(
            self.page.get_by_text(
                "Verification Fee",
                exact=True
            ).filter(visible=True)
        ).to_be_visible(timeout=60000)

        print("Individual verification ready for payment.")