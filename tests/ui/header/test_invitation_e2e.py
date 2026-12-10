from config.tenant_loader import tenant_text, tenant_data
import pytest
import os
import re

from urllib.parse import urlsplit, parse_qs
from pages.login.loginPage import LoginPage
from playwright.sync_api import expect

from pages.header.mailinatorPage import MailinatorPage

from pages.header.stripePaymentPage import StripePaymentPage

from pages.header.invitedOnboardingPage import (
    InvitedOnboardingPage,
)

from tests.ui.header.invitation_test_data import (
    CLIENT_TYPES,
    ALLOW_CAMERA_TESTS,
    ASIC_DOCUMENT,
    INDIVIDUAL_FRONT,
    INDIVIDUAL_BACK,
    generate_client,
)


pytestmark = [
    pytest.mark.ui,
    pytest.mark.skipif(
        os.getenv("HEADER_ALLOW_INVITATION_WRITES") != "1"
        or os.getenv("HEADER_ALLOW_MAILINATOR_E2E") != "1",
        reason="Invitation E2E requires explicit write and Mailinator opt-in.",
    ),
]


def create_and_open_client(
    invitation_write, external_pages, client_type
):
    data = generate_client()

    mail_page, client_page = external_pages

    invitation_write.create_invitation(
        client_type,
        data["name"],
        data["email"]
    )

    client_name = (
        f'{data["name"]} Tester'
        if client_type == "Individual"
        else data["name"]
    )

    mailinator = MailinatorPage(mail_page)

    mailinator.open_temporary_login(
        client_page,
        data["email"],
        client_type,
        invitation_write.origin
    )

    onboarding = InvitedOnboardingPage(client_page)

    onboarding.start_and_accept_consent()
    onboarding.assert_loaded(client_type)

    reference = parse_qs(urlsplit(client_page.url).query).get("client", [None])[0]

    return onboarding, client_name, reference


def prepare_entity_payment(
    invitation_write, external_pages
):
    assert ASIC_DOCUMENT.is_file(), (
        f"Configure the ASIC test document: {ASIC_DOCUMENT}"
    )

    onboarding, name, reference = create_and_open_client(
        invitation_write,
        external_pages,
        "Entity"
    )

    onboarding.assert_entity_upload_page()

    onboarding.upload_entity_document(ASIC_DOCUMENT)
    onboarding.open_entity_payment()

    payment = StripePaymentPage(onboarding.page)
    payment.assert_fee_content()

    reference = parse_qs(urlsplit(onboarding.page.url).query).get("client", [reference])[0]

    return payment, name, reference


def prepare_individual_camera_payment(
    invitation_write, external_pages
):
    if not ALLOW_CAMERA_TESTS:
        pytest.skip("Camera-dependent invitation tests disabled.")

    assert INDIVIDUAL_FRONT.is_file()
    assert INDIVIDUAL_BACK.is_file()

    onboarding, name, reference = create_and_open_client(
        invitation_write,
        external_pages,
        "Individual"
    )

    onboarding.prepare_individual_verification(
        INDIVIDUAL_FRONT,
        INDIVIDUAL_BACK
    )

    payment = StripePaymentPage(onboarding.page)
    payment.assert_fee_content()

    reference = parse_qs(urlsplit(onboarding.page.url).query).get("client", [reference])[0]

    return payment, name, reference


def verify_admin_status(
    invitation_write,
    client_name,
    reference,
    status
):

    print(f"Verifying client: {reference or client_name}")

    actual_reference, row = (
        invitation_write.find_pending_record(
            client_name=client_name,
            status=status,
            reference=reference
        )
    )

    if reference:
        assert actual_reference == reference, (
            f"Expected reference: {reference}; "
            f"Actual reference: {actual_reference}"
        )

    print("Admin client record verified successfully.")


def verify_successful_submission(
    payment, invitation_write, name, reference
):

    client_page = payment.page

    # Capture the exact client reference before logout.
    client_url = urlsplit(client_page.url)

    query = parse_qs(client_url.query)

    client_reference = query.get(
        "client", [reference]
    )[0]

    assert client_reference, (
        "Client reference ID could not be identified."
    )

    if reference:
        assert client_reference == reference, (
            "Client reference ID mismatch."
        )

    print(f"Client name: {name}")
    print(f"Client reference ID: {client_reference}")

    # ==========================================
    # COMPLETE CLIENT PAYMENT
    # ==========================================

    payment.fill_card("successful")
    payment.pay()
    payment.assert_success()
    payment.skip_and_exit()

    # Close the temporary client browser window.
    client_page.close()

    print("Temporary client browser window closed.")

    # ==========================================
    # LOGIN USING ORIGINAL CREDENTIALS
    # ==========================================

    admin_page = invitation_write.page

    email = os.getenv("TEST_EMAIL")
    password = os.getenv("TEST_PASSWORD")

    assert email, "TEST_EMAIL is required."
    assert password, "TEST_PASSWORD is required."

    # Clear the previous admin session.
    admin_page.context.clear_cookies()

    admin_page.goto(
        tenant_text(f"{invitation_write.origin}/nolimit/login"),
        wait_until="domcontentloaded"
    )

    admin_page.evaluate(
        """() => {
            localStorage.clear();
            sessionStorage.clear();
        }"""
    )

    login = LoginPage(admin_page)

    login.open(
        tenant_text(f"{invitation_write.origin}/nolimit/login")
    )

    login.enter_email(email)
    login.enter_password(password)
    login.click_login()

    expect(admin_page).to_have_url(
        re.compile(tenant_text(r".*/nolimit/app/home/?$")),
        timeout=60000
    )

    expect(
        admin_page.get_by_role(
            "heading",
            name="Welcome",
            exact=True
        )
    ).to_be_visible(timeout=30000)

    print("Admin logged in again successfully.")

    # ==========================================
    # NAVIGATE TO PENDING ONBOARDING
    # ==========================================

    admin_page.get_by_role(
        "link",
        name="Onboarding",
        exact=False
    ).click()

    expect(admin_page).to_have_url(
        re.compile(tenant_text(r".*/nolimit/app/onboarding/?$")),
        timeout=60000
    )

    admin_page.get_by_text(
        "Pending Onboarding",
        exact=True
    ).click()

    print("Pending Onboarding opened successfully.")

    # ==========================================
    # SEARCH BY EXACT CLIENT REFERENCE
    # ==========================================

    search = admin_page.get_by_placeholder(
        "Search by Reference ID or Client name"
    )

    expect(search).to_be_visible(timeout=30000)

    search.fill(client_reference)
    search.press("Enter")

    print(f"Searching client: {client_reference}")

    rows = admin_page.locator(
        "main tbody tr.ant-table-row"
    )

    row = rows.filter(
        has=admin_page.get_by_text(
            client_reference,
            exact=True
        )
    )

    expect(row).to_have_count(
        1,
        timeout=60000
    )

    expect(row).to_be_visible(timeout=30000)

    expect(
        row.get_by_role(
            "cell",
            name=name,
            exact=True
        )
    ).to_be_visible(timeout=30000)

    print("Submitted client record found successfully.")

    # ==========================================
    # VERIFY AND RECORD CURRENT STATUS
    # ==========================================

    cells = row.get_by_role("cell")

    expect(cells).to_have_count(7)

    client_type = cells.nth(2).inner_text().strip()
    actual_status = cells.nth(3).inner_text().strip()

    print(f"Client type: {client_type}")
    print(f"Current onboarding status: {actual_status}")

    print(f"Client reference verified: {client_reference}")
    print("Submitted client found in Pending Onboarding.")
    print("Complete invitation E2E workflow passed.")

class TestInvitationEmail:

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_positive_invitation_email_and_temporary_login(
        self, invitation_write, external_pages, client_type
    ):
        onboarding, name, reference = create_and_open_client(
            invitation_write,
            external_pages,
            client_type
        )

        onboarding.assert_loaded(client_type)

        if client_type == "Entity":
            verify_admin_status(
                invitation_write, name, reference, "Ongoing"
            )

    def test_positive_entity_consent_letter_cabinet(
        self, invitation_write, external_pages
    ):
        onboarding, _, _ = create_and_open_client(
            invitation_write,
            external_pages,
            "Entity"
        )

        onboarding.assert_consent_cabinet()


@pytest.mark.skipif(os.getenv("HEADER_ALLOW_TEST_PAYMENT") != "1", reason="Test payment opt-in required.")
class TestEntityInvitationPayment:

    def test_positive_entity_complete_invitation_e2e(
        self, invitation_write, external_pages
    ):
        payment, name, reference = prepare_entity_payment(
            invitation_write, external_pages
        )

        verify_successful_submission(
            payment, invitation_write, name, reference
        )

    def test_negative_entity_declined_payment(
        self, invitation_write, external_pages
    ):
        payment, name, reference = prepare_entity_payment(
            invitation_write, external_pages
        )

        payment.fill_card("declined")
        payment.pay()
        payment.assert_declined()

        payment.cancel()

        verify_admin_status(
            invitation_write, name, reference, "Ongoing"
        )

    def test_negative_entity_fraudulent_payment(
        self, invitation_write, external_pages
    ):
        payment, name, reference = prepare_entity_payment(
            invitation_write, external_pages
        )

        payment.fill_card("fraudulent")
        payment.pay()
        payment.assert_fraudulent_declined()

        payment.cancel()

        verify_admin_status(
            invitation_write, name, reference, "Ongoing"
        )

    def test_positive_entity_3ds_popup_and_cancel(
        self, invitation_write, external_pages
    ):
        payment, name, reference = prepare_entity_payment(
            invitation_write, external_pages
        )

        payment.fill_card("3ds_required")
        payment.pay()
        payment.assert_3ds_popup_and_cancel()

        payment.cancel()

        verify_admin_status(
            invitation_write, name, reference, "Ongoing"
        )

    def test_negative_entity_cancel_payment(
        self, invitation_write, external_pages
    ):
        payment, name, reference = prepare_entity_payment(
            invitation_write, external_pages
        )

        payment.cancel()

        verify_admin_status(
            invitation_write, name, reference, "Ongoing"
        )

    def test_positive_entity_retry_after_decline(
        self, invitation_write, external_pages
    ):
        payment, name, reference = prepare_entity_payment(
            invitation_write, external_pages
        )

        payment.fill_card("declined")
        payment.pay()
        payment.assert_declined()

        verify_successful_submission(
            payment, invitation_write, name, reference
        )


@pytest.mark.camera
@pytest.mark.skipif(os.getenv("HEADER_ALLOW_CAMERA") != "1" or os.getenv("HEADER_ALLOW_TEST_PAYMENT") != "1" or not ALLOW_CAMERA_TESTS, reason="Camera and test payment opt-in required.")
class TestIndividualInvitationCameraPayment:

    def test_positive_individual_camera_complete_invitation_e2e(
        self, invitation_write, external_pages
    ):
        payment, name, reference = (
            prepare_individual_camera_payment(
                invitation_write, external_pages
            )
        )

        verify_successful_submission(
            payment, invitation_write, name, reference
        )

    def test_negative_individual_camera_declined_payment(
        self, invitation_write, external_pages
    ):
        payment, name, reference = (
            prepare_individual_camera_payment(
                invitation_write, external_pages
            )
        )

        payment.fill_card("declined")
        payment.pay()
        payment.assert_declined()
        payment.cancel()


    def test_negative_individual_camera_fraudulent_payment(
        self, invitation_write, external_pages
    ):
        payment, name, reference = (
            prepare_individual_camera_payment(
                invitation_write, external_pages
            )
        )

        payment.fill_card("fraudulent")
        payment.pay()
        payment.assert_fraudulent_declined()
        payment.cancel()


    def test_positive_individual_camera_3ds_popup_and_cancel(
        self, invitation_write, external_pages
    ):
        payment, name, reference = (
            prepare_individual_camera_payment(
                invitation_write, external_pages
            )
        )

        payment.fill_card("3ds_required")
        payment.pay()
        payment.assert_3ds_popup_and_cancel()
        payment.cancel()

    def test_negative_individual_camera_cancel_payment(
        self, invitation_write, external_pages
    ):
        payment, name, reference = (
            prepare_individual_camera_payment(
                invitation_write, external_pages
            )
        )

        payment.cancel()

    def test_positive_individual_camera_retry_after_decline(
        self, invitation_write, external_pages
    ):
        payment, name, reference = (
            prepare_individual_camera_payment(
                invitation_write, external_pages
            )
        )

        payment.fill_card("declined")
        payment.pay()
        payment.assert_declined()

        verify_successful_submission(
            payment, invitation_write, name, reference
        )
