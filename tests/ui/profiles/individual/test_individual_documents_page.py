from config.tenant_loader import tenant_text, tenant_data

import os
import re
import uuid
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

from pages.profiles.individual.individualDocumentsPage import IndividualDocumentsPage
from pages.profiles.profileNavigation import open_client_profile


READONLY_DOCUMENT_CLIENT_ID = tenant_data('TEST_INDIVIDUAL_DOCUMENT_CLIENT_ID', "SENTINEL7DE75E4CDAB30D7")

DOCUMENT_CATEGORIES = {
    "Driver Licence": 2,
    "Transactions": 9,
    "Risk Assessment": 1,
    "Verification": 2,
}

DOCUMENT_TYPES = (
    "Passport Copy",
    "Driver Licence",
    "Proof of Age Card",
    "Others",
)

SUPPORTED_FORMATS = ("pdf", "png", "jpg", "jpeg")
MAX_FILE_SIZE = 10 * 1024 * 1024


# ============================================================
# LOGIN AND PROFILE NAVIGATION
# ============================================================

def open_individual_profile(page: Page, base_url: str, client_id: str | None = None):
    open_client_profile(page, base_url, "individual", client_id)
    profile = IndividualDocumentsPage(page)
    expect(profile.heading).to_be_visible(timeout=15000)
    profile.open_document_subtab("Upload")
    return profile


# ============================================================
# FIXTURES
# ============================================================

@pytest.fixture
def readonly_profile(page: Page, base_url: str):
    client_id = (
        os.getenv("TEST_INDIVIDUAL_DOCUMENT_CLIENT_ID", "").strip()
        or READONLY_DOCUMENT_CLIENT_ID
    )
    return open_individual_profile(page, base_url, client_id)


@pytest.fixture
def writable_profile(page: Page, base_url: str):
    if os.getenv("PYTEST_XDIST_WORKER", "master") != "master":
        pytest.fail("Document write tests require serial execution (-n 0)")
    if os.getenv("TEST_INDIVIDUAL_ALLOW_DOCUMENT_CHANGES") != "1":
        pytest.skip("Set TEST_INDIVIDUAL_ALLOW_DOCUMENT_CHANGES=1 to enable writes")

    client_id = os.getenv("TEST_INDIVIDUAL_WRITE_CLIENT_ID", "").strip()
    if not client_id:
        pytest.skip("Set TEST_INDIVIDUAL_WRITE_CLIENT_ID for a disposable client")

    readonly_ids = {
        READONLY_DOCUMENT_CLIENT_ID.upper(),
        os.getenv("TEST_INDIVIDUAL_DOCUMENT_CLIENT_ID", "").strip().upper(),
        os.getenv("TEST_INDIVIDUAL_CLIENT_ID", "").strip().upper(),
    }
    if client_id.upper() in readonly_ids:
        pytest.fail("Write client must differ from every protected read-only client")

    profile = open_individual_profile(page, base_url, client_id)
    stale = os.getenv("TEST_INDIVIDUAL_CLEANUP_FILENAME", "").strip()
    if stale:
        profile.wait_for_upload_slot("Others")
        if uploaded_document(profile, "Others").count() and document_filename(profile, "Others").inner_text().strip() == stale:
            delete_test_document(profile, "Others", stale)
    return profile


@pytest.fixture
def documents_page(readonly_profile):
    profile = readonly_profile
    profile.open_documents_upload()
    expected_id = (
        os.getenv("TEST_INDIVIDUAL_DOCUMENT_CLIENT_ID", "").strip()
        or READONLY_DOCUMENT_CLIENT_ID
    )
    expect(profile.document_reference()).to_contain_text(expected_id)
    return profile


# ============================================================
# DOCUMENT LOCATORS
# ============================================================

def document_section(profile, document_type):
    return profile.document_section(document_type)

def document_uploader(profile, document_type):
    return document_section(
        profile, document_type
    ).locator(".uploader-z").first


def document_input(profile, document_type):
    # The HTML contains repeated id="dealCsv".
    # Always scope the input to the document section.
    return document_uploader(
        profile, document_type
    ).locator('input[type="file"]')


def choose_document(profile, document_type, path, *, valid):
    page = profile.page
    responses = []
    def capture(response):
        if response.request.method in ("POST", "PUT", "PATCH"):
            responses.append(response.status)
    page.on("response", capture)
    try:
        control = document_input(profile, document_type)
        expect(control).to_have_count(1)
        # Recheck after reload/hydration, before any file mutation.
        expect(document_uploader(profile, document_type).locator(".upload-wrapper:visible")).to_be_visible(timeout=20000)
        expect(uploaded_document(profile, document_type)).to_have_count(0)
        control.set_input_files(str(path))
        if valid:
            expect(document_filename(profile, document_type)).to_have_text(path.name, timeout=45000)
        else:
            # Allow asynchronous validation/upload to settle before checking persistence.
            page.wait_for_timeout(3000)
            expect(uploaded_document(profile, document_type)).to_have_count(0)
    finally:
        page.remove_listener("response", capture)
        print("Document mutation HTTP statuses:", responses)


def uploaded_document(profile, document_type):
    return document_uploader(
        profile, document_type
    ).locator(".uploaded.show-file")


def document_filename(profile, document_type):
    return uploaded_document(
        profile, document_type
    ).locator(".uploaded-file h6")


def document_action(profile, document_type, action):
    return document_uploader(
        profile, document_type
    ).locator(f'button[title="{action}"]')


# ============================================================
# TEST FILE GENERATION
# ============================================================

def create_test_file(
    tmp_path: Path,
    extension: str,
    size: int | None = None,
):
    filename = f"qa-test-{uuid.uuid4().hex}.{extension}"
    path = tmp_path / filename
    from io import BytesIO
    buffer = BytesIO()
    if extension == "pdf":
        from reportlab.pdfgen import canvas
        pdf = canvas.Canvas(buffer)
        pdf.drawString(72, 720, "SYNTHETIC QA TEST DOCUMENT")
        pdf.save()
        payload = buffer.getvalue()
        assert payload.startswith(b"%PDF-") and b"%%EOF" in payload[-1024:]
    elif extension in ("png", "jpg", "jpeg"):
        from PIL import Image, ImageDraw
        image = Image.new("RGB", (800, 600), "white")
        ImageDraw.Draw(image).text((40, 40), "SYNTHETIC QA TEST DOCUMENT", fill="black")
        image.save(buffer, format="PNG" if extension == "png" else "JPEG")
        payload = buffer.getvalue()
    else:
        payload = b"QA invalid file content\n"

    with path.open("wb") as file:
        file.write(payload)

        if size is not None:
            file.truncate(size)

    return path


# ============================================================
# SAFE DOCUMENT HELPERS
# ============================================================

def require_empty_slot(profile):
    document_type = "Others"

    expect(
        document_section(profile, document_type)
    ).to_be_visible()

    profile.wait_for_upload_slot(document_type)
    if uploaded_document(
        profile, document_type
    ).count() > 0:
        pytest.fail(
            "Others already contains a document. "
            "Refusing to overwrite an existing file; clean the disposable profile first."
        )

    expect(document_uploader(profile, document_type).locator(".upload-wrapper:visible")).to_be_visible(timeout=20000)
    expect(uploaded_document(profile, document_type)).to_have_count(0)
    return document_type


def respond_to_test_delete(profile, document_type, expected_filename, *, accept):
    assert document_type == "Others"
    assert re.fullmatch(r"qa-test-[0-9a-f]{32}\.(pdf|png|jpg|jpeg|txt)", expected_filename)
    expect(document_filename(profile, document_type)).to_have_text(expected_filename)
    profile.confirm_qa_document_delete(document_type, expected_filename, accept=accept)


def delete_test_document(profile, document_type, expected_filename):
    respond_to_test_delete(profile, document_type, expected_filename, accept=True)
    expect(profile.verify_named_file(document_type, expected_filename)).to_have_count(0, timeout=20000)
    profile.open_documents_upload()
    profile.wait_for_upload_slot(document_type)
    expect(uploaded_document(profile, document_type)).to_have_count(0, timeout=20000)
    expect(document_uploader(profile, document_type).locator(".upload-wrapper:visible")).to_be_visible()
    profile.page.reload()
    profile.open_documents_upload()
    profile.wait_for_upload_slot(document_type)
    expect(uploaded_document(profile, document_type)).to_have_count(0, timeout=20000)


def cleanup_test_document(
    profile,
    document_type,
    expected_filename,
):
    # Only remove a file created by this test.
    # Never delete an unrelated client document.
    profile.page.reload()
    profile.open_document_subtab("Upload")

    profile.wait_for_upload_slot(document_type)
    if uploaded_document(
        profile, document_type
    ).count() == 0:
        return

    actual_name = document_filename(
        profile, document_type
    ).inner_text().strip()

    if actual_name == expected_filename:
        delete_test_document(
            profile,
            document_type,
            expected_filename,
        )


def assert_verify_preview_opens_and_closes(documents_page, category):
    documents_page.open_verify()
    files = documents_page.verify_files(category)
    expect(files.first).to_be_visible(timeout=20000)
    filename = files.first.locator('.uploaded-file h6').inner_text().strip()
    assert filename, "Missing document filename"
    modal = documents_page.verify_preview(category)
    documents_page.assert_preview_content(modal, filename)
    documents_page.close_preview(modal)


# ============================================================
# READ-ONLY FUNCTIONAL TESTS
# ============================================================

@pytest.mark.ui
class TestIndividualDocumentReadOnlyFunctional:

    @pytest.mark.parametrize(
        "document_type",
        DOCUMENT_TYPES,
    )
    def test_upload_controls_have_supported_types(
        self,
        readonly_profile,
        document_type,
    ):
        control = document_input(
            readonly_profile, document_type
        )

        expect(control).to_have_count(1)

        accept = control.get_attribute("accept") or ""

        actual_types = {
            item.strip()
            for item in accept.split(",")
        }

        expected_types = {
            "application/pdf",
            "image/png",
            "image/jpeg",
            "image/jpg",
        }

        assert actual_types == expected_types

    @pytest.mark.parametrize(
        "document_type",
        DOCUMENT_TYPES,
    )
    def test_document_file_state_is_consistent(
        self,
        readonly_profile,
        document_type,
    ):
        uploader = document_uploader(
            readonly_profile, document_type
        )

        expect(uploader).to_be_visible()

        if uploaded_document(
            readonly_profile, document_type
        ).count() > 0:

            expect(
                document_filename(
                    readonly_profile, document_type
                )
            ).not_to_be_empty()

            expect(
                document_action(
                    readonly_profile,
                    document_type,
                    "View",
                )
            ).to_be_visible()

            expect(
                document_action(
                    readonly_profile,
                    document_type,
                    "Download",
                )
            ).to_be_visible()

        else:
            expect(
                uploader.locator(".upload-wrapper")
            ).to_be_visible()

    @pytest.mark.parametrize("category", list(DOCUMENT_CATEGORIES))
    def test_preview_opens_and_closes(self, documents_page, category):
        assert_verify_preview_opens_and_closes(documents_page, category)

    def test_download_existing_document(
        self,
        readonly_profile,
    ):
        page = readonly_profile.page
        section = readonly_profile.document_section("Driver Licence")
        target = section.locator(".uploader-z").filter(
            has=page.locator(".uploaded.show-file .uploaded-file h6",
                             has_text=re.compile(r"^doc-front\.jpg$"))
        )
        expect(target).to_have_count(1, timeout=20000)
        expect(target.locator(".uploaded.show-file")).to_be_visible(timeout=20000)
        button = target.locator('button[title="Download"]')
        expect(button).to_be_visible(timeout=20000)
        with page.expect_download(timeout=30000) as info:
            button.click()

        download = info.value

        assert download.suggested_filename
        assert not download.failure(), (
            f"Download failed: {download.failure()}"
        )


# ============================================================
# WRITE TESTS - DISPOSABLE CLIENT ONLY
# ============================================================

@pytest.mark.ui
@pytest.mark.document_write
class TestIndividualDocumentWrites:

    @pytest.mark.parametrize(
        "extension",
        SUPPORTED_FORMATS,
    )
    def test_valid_upload_persists_and_cleanup(
        self,
        writable_profile,
        tmp_path,
        extension,
    ):
        profile = writable_profile
        document_type = require_empty_slot(profile)

        path = create_test_file(
            tmp_path, extension
        )

        try:
            choose_document(profile, document_type, path, valid=True)

            expect(
                uploaded_document(
                    profile, document_type
                )
            ).to_be_visible(timeout=20000)

            expect(
                document_filename(
                    profile, document_type
                )
            ).to_have_text(path.name, timeout=20000)

            profile.page.reload()
            profile.open_document_subtab("Upload")

            expect(
                document_filename(
                    profile, document_type
                )
            ).to_have_text(
                path.name,
                timeout=20000,
            )

        finally:
            cleanup_test_document(
                profile,
                document_type,
                path.name,
            )

    def test_delete_cancel_preserves_document(
        self,
        writable_profile,
        tmp_path,
    ):
        profile = writable_profile
        document_type = require_empty_slot(profile)

        path = create_test_file(
            tmp_path, "png"
        )

        try:
            choose_document(profile, document_type, path, valid=True)

            expect(
                document_filename(
                    profile, document_type
                )
            ).to_have_text(
                path.name,
                timeout=20000,
            )

            respond_to_test_delete(profile, document_type, path.name, accept=False)

            expect(profile.verify_named_file(document_type, path.name)).to_have_count(1)
            profile.open_documents_upload()

            expect(
                document_filename(
                    profile, document_type
                )
            ).to_have_text(path.name, timeout=20000)

            profile.page.reload()
            profile.open_document_subtab("Upload")

            expect(
                document_filename(
                    profile, document_type
                )
            ).to_have_text(
                path.name,
                timeout=20000,
            )

        finally:
            cleanup_test_document(
                profile,
                document_type,
                path.name,
            )

    @pytest.mark.parametrize(
        "extension,size",
        [
            ("txt", None),
            ("pdf", 0),
            ("pdf", MAX_FILE_SIZE + 1),
        ],
        ids=[
            "unsupported-txt",
            "zero-byte-pdf",
            "oversized-pdf",
        ],
    )
    def test_invalid_file_does_not_persist(
        self,
        writable_profile,
        tmp_path,
        extension,
        size,
    ):
        profile = writable_profile
        document_type = require_empty_slot(profile)

        path = create_test_file(
            tmp_path,
            extension,
            size,
        )

        try:
            choose_document(profile, document_type, path, valid=False)

            # Reload checks whether the invalid file
            # has persisted on the server.
            # A more detailed validation-message check
            # can be added after observing the UI.
            profile.page.reload()
            profile.open_document_subtab("Upload")

            profile.wait_for_upload_slot(document_type)
            expect(uploaded_document(profile, document_type)).to_have_count(0, timeout=15000)

        finally:
            cleanup_test_document(
                profile,
                document_type,
                path.name,
            )


# ============================================================
# DOCUMENTS: UPLOAD, VERIFY, CABINETS, LISTING (READ ONLY)
# ============================================================

@pytest.mark.ui
class TestIndividualDocumentsUpload:
    def test_reference_and_name_visible(self, documents_page):
        expect(documents_page.document_reference()).to_be_visible()
        expect(documents_page.document_client_name()).to_be_visible()

    def test_passport_filename_and_size(self, documents_page):
        uploader = documents_page.document_section("Driver Licence")
        expect(uploader.locator(".uploaded-file h6")).to_have_text(["doc-front.jpg", "doc-back.jpg"])
        files = uploader.locator(".uploaded.show-file")
        expect(files).to_have_count(2)
        for file in files.all():
            expect(file).to_contain_text(re.compile(r"\d+(?:\.\d+)?\s*(?:KB|MB)"))

    @pytest.mark.parametrize("action", ("View", "Download"))
    def test_passport_actions_visible(self, documents_page, action):
        controls = documents_page.document_section("Driver Licence").locator(f'button[title="{action}"]')
        expect(controls).to_have_count(2)
        for control in controls.all():
            expect(control).to_be_visible()

    @pytest.mark.parametrize("document_type", ("Passport Copy", "Proof of Age Card", "Others"))
    def test_empty_upload_slots(self, documents_page, document_type):
        uploader = documents_page.document_uploader(document_type)
        expect(uploader.locator(".uploaded.show-file")).to_have_count(0)
        expect(uploader.locator(".upload-wrapper")).to_be_visible()

    @pytest.mark.parametrize("index,filename", [(0, "doc-front.jpg"), (1, "doc-back.jpg")])
    def test_driver_licence_upload_preview(self, documents_page, index, filename):
        modal = documents_page.open_document_preview("Driver Licence", index)
        documents_page.assert_preview_content(modal, filename)
        documents_page.close_preview(modal)

    def test_next_button_visible(self, documents_page):
        expect(documents_page.page.get_by_role("button", name="Next", exact=True)).to_be_visible()


@pytest.mark.ui
class TestIndividualDocumentsVerify:
    @pytest.mark.parametrize("category,count", list(DOCUMENT_CATEGORIES.items()))
    def test_category_document_counts(self, documents_page, category, count):
        documents_page.open_verify()
        expect(documents_page.verify_category(category)).to_be_visible()
        files = documents_page.verify_files(category)
        if category == "Transactions":
            expect(files.nth(count - 1)).to_be_visible(timeout=20000)
        else:
            expect(files).to_have_count(count)

    @pytest.mark.parametrize("category", list(DOCUMENT_CATEGORIES))
    def test_document_actions_visible(self, documents_page, category):
        documents_page.open_verify()
        files = documents_page.verify_files(category)
        expect(files.first).to_be_visible(timeout=20000)
        for index in range(files.count()):
            for action in ("Reupload", "View", "Download", "Delete", "Modify"):
                expect(documents_page.verify_file_action(category, action, index)).to_be_visible()

    @pytest.mark.parametrize("category", list(DOCUMENT_CATEGORIES))
    def test_preview_opens_and_closes(self, documents_page, category):
        assert_verify_preview_opens_and_closes(documents_page, category)


@pytest.mark.ui
class TestIndividualDocumentsCabinets:
    def test_cabinet_headers(self, documents_page):
        documents_page.open_cabinets()
        expect(documents_page.cabinets_table().locator("thead th")).to_have_text([
            "Cabinet", "Status", "Uploaded Date", "Date of Expiry", "Uploaded By"
        ])

    def test_cabinet_row_count(self, documents_page):
        documents_page.open_cabinets()
        for category in DOCUMENT_CATEGORIES:
            expect(documents_page.cabinet_row(category)).to_have_count(1)
        # Additional cabinets (e.g. Transactions) are permitted; required cabinets remain mandatory.
        expect(documents_page.cabinet_rows().first).to_be_visible()

    @pytest.mark.parametrize("category,count", list(DOCUMENT_CATEGORIES.items()))
    def test_cabinet_document_count(self, documents_page, category, count):
        documents_page.open_cabinets()
        expect(documents_page.cabinet_row(category)).to_have_count(1)
        text = documents_page.cabinet_row(category).locator("a.table-link").inner_text()
        actual = int(re.search(r"\((\d+)\)", text).group(1))
        assert actual >= count if category == "Transactions" else actual == count

    @pytest.mark.parametrize("category,count", list(DOCUMENT_CATEGORIES.items()))
    def test_cabinet_opens_listing(self, documents_page, category, count):
        documents_page.open_cabinets()
        label = documents_page.cabinet_row(category).locator("a.table-link").inner_text()
        actual = int(re.search(r"\((\d+)\)", label).group(1))
        documents_page.open_cabinet(category)
        expect(documents_page.page).to_have_url(re.compile(tenant_text(r"/nolimit/app/documents/")))
        expect(documents_page.listing_table()).to_be_visible()
        expect(documents_page.listing_rows()).to_have_count(min(actual, 10))


@pytest.mark.ui
class TestIndividualDocumentsListing:
    @pytest.fixture(autouse=True)
    def setup_listing(self, documents_page):
        self.documents = documents_page
        documents_page.open_cabinets()
        documents_page.open_cabinet("Driver Licence")
        expect(documents_page.listing_table()).to_be_visible()

    def test_listing_headers(self):
        expect(self.documents.listing_table().locator("thead th")).to_have_text([
            "Document", "Status", "Uploaded Date", "Date of Expiry", "Uploaded By", "Action"
        ])

    def test_filename_and_status(self):
        row = self.documents.listing_rows().first
        expect(row).to_contain_text("Active")
        expect(row).to_contain_text("doc-front.jpg")

    def test_search_controls(self):
        expect(self.documents.listing_search()).to_be_visible()
        expect(self.documents.listing_search_button()).to_be_visible()

    def test_search_existing_document(self):
        self.documents.listing_search().fill("doc-front.jpg")
        self.documents.listing_search_button().click()
        expect(self.documents.listing_rows()).to_have_count(1)

    def test_negative_search_nonexistent_document(self):
        self.documents.listing_search().fill("qa-nonexistent-document-987654")
        self.documents.listing_search_button().click()
        expect(self.documents.listing_rows()).to_have_count(0)

    def test_search_clear_restores_documents(self):
        search = self.documents.listing_search()
        search.fill("qa-nonexistent-document-987654")
        self.documents.listing_search_button().click()
        expect(self.documents.listing_rows()).to_have_count(0)
        self.documents.listing_clear_button().click()
        expect(search).to_be_empty()
        self.documents.listing_search_button().click()
        expect(self.documents.listing_rows()).to_have_count(2)

    def test_date_filter_fields(self):
        expect(self.documents.page.get_by_placeholder("Start Date")).to_be_visible()
        expect(self.documents.page.get_by_placeholder("End Date")).to_be_visible()

    def test_pagination_controls(self):
        pagination = self.documents.page.locator("ul.ant-pagination")
        expect(pagination).to_be_visible()
        expect(pagination.locator(".ant-pagination-item-active")).to_contain_text("1")

    def test_listing_action_buttons(self):
        row = self.documents.listing_rows().first
        for action in ("View Document", "Download", "Delete Document"):
            expect(row.locator(f'button[title="{action}"]')).to_be_visible()

    def test_back_navigation(self):
        self.documents.listing_back().click()
        expect(self.documents.page.get_by_role(
            "heading", name="Profile - Individual", exact=True
        )).to_be_visible()
