import re
from playwright.sync_api import expect
from pages.profiles.baseProfilePage import BaseProfilePage


class IndividualDocumentsPage(BaseProfilePage):
    """Document-specific locators and actions. Reused by IndividualProfilePage."""
    TABS = ("Verification", "Documents", "Screening", "KYC Form", "Risk Assessment", "Activities")

    def open_document_subtab(self, name: str):
        self.open_tab("Documents")
        tab = self.page.locator(".tab-z-option").filter(
            has=self.page.locator("label", has_text=re.compile(rf"^\s*{re.escape(name)}\s*$"))
        ).first
        tab.click()
        expect(tab).to_have_class(re.compile(r"\bactive\b"))

    DOCUMENT_TYPES = (
        "Passport Copy",
        "Driver Licence",
        "Proof of Age Card",
        "Others",
    )

    @property
    def heading(self):
        return self.page.get_by_role(
            "heading",
            name="Profile - Individual",
            exact=True,
        )

    def open_documents_upload(self):
        self.open_document_subtab("Upload")

    def document_section(self, document_type: str):
        if document_type not in self.DOCUMENT_TYPES:
            raise ValueError(f"Unknown document type: {document_type}")

        return self.page.locator(
            ".custom-form > div"
        ).filter(
            has=self.page.locator(
                "label.document-label",
                has_text=re.compile(
                    rf"^\s*{re.escape(document_type)}" + (r"(?:\s*-\s*(?:Front|Back) side)?\s*$" if document_type == "Driver Licence" else r"\s*$")
                ),
            )
        )

    def wait_for_upload_slot(self, document_type):
        uploader = self.document_uploader(document_type)
        expect(uploader).to_be_visible(timeout=15000)
        ready = uploader.locator(".uploaded.show-file:visible, .upload-wrapper:visible")
        expect(ready.first).to_be_visible(timeout=15000)
        return uploader

    def document_uploader(self, document_type: str):
        return self.document_section(document_type).locator(
            ".uploader-z"
        ).first

    def document_file_input(self, document_type: str):
        return self.document_uploader(document_type).locator(
            'input[type="file"]'
        )

    def document_has_uploaded_file(self, document_type: str):
        return self.document_uploader(document_type).locator(
            ".uploaded.show-file:visible"
        ).count() > 0

    def document_filename(self, document_type: str):
        return self.document_uploader(document_type).locator(
            ".uploaded.show-file .uploaded-file h6"
        ).inner_text().strip()

    def document_action(self, document_type: str, action: str):
        return self.document_uploader(document_type).locator(
            f'button[title="{action}"]'
        )

    def upload_document(self, document_type: str, file_path: str):
        self.document_file_input(document_type).set_input_files(
            file_path
        )

    def open_document_preview(self, document_type: str, index: int = 0):
        self.document_section(document_type).locator('.uploader-z').nth(index).locator('button[title="View"]').click()
        return self.wait_for_preview()

    def wait_for_preview(self):
        modal = self.page.locator('.document-preview-modal:visible, .ant-image-preview-wrap:visible, [role="dialog"]:visible').filter(has=self.page.locator('img:visible, iframe:visible, embed:visible, object:visible, canvas:visible')).first
        expect(modal).to_be_visible(timeout=20000)
        return modal

    def assert_preview_content(self, modal, filename):
        if re.search(r'\.(jpg|jpeg|png)$', filename, re.I):
            img = self.page.locator('img.ant-image-preview-img:visible').and_(self.page.get_by_alt_text(filename, exact=True))
            expect(img).to_be_visible(timeout=20000)
            handle = img.element_handle()
            self.page.wait_for_function('(img) => img.complete && img.naturalWidth > 0 && img.naturalHeight > 0', arg=handle, timeout=20000)
        else:
            expect(modal.locator('iframe:visible, embed:visible, object:visible, canvas:visible, img:visible').first).to_be_visible(timeout=20000)

    def close_preview(self, modal):
        image = self.page.locator("img.ant-image-preview-img:visible")
        if image.count():
            close = self.page.get_by_role("button", name="close", exact=True).filter(visible=True)
        else:
            close = modal.locator("button.modal-z-close:visible")
        expect(close).to_have_count(1)
        expect(close).to_be_visible(timeout=10000)
        close.click()
        expect(modal).to_be_hidden(timeout=10000)
        expect(image).to_have_count(0, timeout=10000)

    def verify_named_file(self, category, filename):
        return self.verify_files(category).filter(
            has=self.page.locator(".uploaded-file h6", has_text=re.compile(r"^" + re.escape(filename) + r"$"))
        )

    def confirm_qa_document_delete(self, category, filename, *, accept):
        """Handle one native confirmation, only for an exact synthetic QA file."""
        assert category == "Others"
        assert re.fullmatch(r"qa-test-[0-9a-f]{32}\.(pdf|png|jpg|jpeg|txt)", filename)
        self.open_verify()
        target = self.verify_named_file(category, filename)
        expect(target).to_have_count(1, timeout=20000)
        button = target.locator('button[title="Delete"]')
        expect(button).to_have_count(1)
        expect(button).to_be_enabled()
        message = f'Are you sure you want to delete "{filename}"?'
        observed = []
        handled = []
        errors = []

        def handle_dialog(dialog):
            actual = (dialog.type, dialog.message)
            observed.append(actual)
            try:
                if actual == ("confirm", message) and accept:
                    dialog.accept()
                else:
                    dialog.dismiss()
                handled.append(actual)
            except Exception as exc:
                errors.append(exc)

        # Register only after all locator readiness checks. A once listener
        # cannot handle a second dialog, and is removed even if click fails.
        self.page.once("dialog", handle_dialog)
        try:
            button.click(timeout=20000)
        finally:
            self.page.remove_listener("dialog", handle_dialog)
        if errors:
            raise AssertionError("Native delete dialog could not be handled; check competing listeners") from errors[0]
        assert observed == [("confirm", message)], "Expected exact QA delete confirmation"
        assert handled == observed, "Delete confirmation was not handled"

    def delete_document(self, document_type: str):
        self.document_action(document_type, "Delete").click()

        modal = self.page.locator(
            ".modal-z:visible"
        ).filter(
            has=self.page.locator(
                ".modal-z-title",
                has_text="Delete document",
            )
        )

        expect(modal).to_be_visible()
        return modal



    # --------------------------------------------------------
    # Read-only Documents helpers
    # --------------------------------------------------------

    def document_reference(self):
        return self.page.locator(
            "h4.secondary-title"
        ).filter(has_text="Ref ID:")

    def document_client_name(self):
        return self.page.locator(
            "h4.secondary-title"
        ).filter(has_text="Client Name:")

    def open_verify(self):
        self.open_document_subtab("Verify")

    def open_cabinets(self):
        self.open_document_subtab("Cabinets")

    def verify_category(self, name: str):
        return self.page.locator(
            ".border-box"
        ).filter(
            has=self.page.locator(
                "label.border-box-label",
                has_text=re.compile(
                    rf"^\s*{re.escape(name)}\s*$"
                )
            )
        )

    def verify_files(self, name: str):
        return self.verify_category(name).locator(
            ".uploaded.show-file:visible"
        )

    def verify_file_action(
        self,
        category: str,
        action: str,
        index: int = 0,
    ):
        return self.verify_files(category).nth(index).locator(
            f'button[title="{action}"]'
        )

    def verify_preview(self, category: str, index: int = 0):
        self.verify_file_action(category, "View", index).click()
        return self.wait_for_preview()

    def cabinets_table(self):
        return self.page.locator(
            ".custom-table table:visible"
        ).filter(has=self.page.locator("thead th", has_text=re.compile(r"^Cabinet$"))).first

    def cabinet_rows(self):
        return self.cabinets_table().locator(
            "tbody.ant-table-tbody tr.ant-table-row"
        )

    def cabinet_row(self, name: str):
        return self.cabinet_rows().filter(
            has=self.page.locator(
                "a.table-link",
                has_text=re.compile(
                    rf"^\s*{re.escape(name)}\s*\(\d+\)\s*$"
                )
            )
        )

    def open_cabinet(self, name: str):
        row = self.cabinet_row(name)
        expect(row).to_have_count(1)
        row.locator("a.table-link").click()

    def listing_table(self):
        return self.page.locator(
            ".custom-table table:visible"
        ).filter(has=self.page.locator("thead th", has_text=re.compile(r"^Document$"))).first

    def listing_rows(self):
        return self.listing_table().locator(
            "tbody.ant-table-tbody tr.ant-table-row"
        )

    def listing_search(self):
        return self.page.get_by_placeholder(
            "Search documents"
        )

    def listing_search_button(self):
        return self.page.locator(
            ".search-box-z button.search-btn"
        )

    def listing_clear_button(self):
        return self.page.locator(
            ".search-box-z button.clear-btn"
        )

    def listing_back(self):
        return self.page.locator(
            "button.back-link"
        ).first
