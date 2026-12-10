from config.tenant_loader import tenant_text, tenant_data
import os
import time
import re
from uuid import uuid4
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import expect

from pages.header.inviteClientPage import InviteClientPage
from pages.header.mailinatorPage import MailinatorPage

from tests.ui.settings.test_config_page import (
    config,
    config_write,
    invitation_config
)


pytestmark = [pytest.mark.ui, pytest.mark.skipif(os.getenv("CONFIG_ALLOW_PERSISTENT_WRITES") != "1" or os.getenv("CONFIG_ALLOW_INVITATION_E2E") != "1", reason="Invitation E2E disabled")]


INVITATION_SUBJECT = "Your Temporary Access Invitation"

REMINDER_SUBJECT = "Reminder: Complete Your Verification"

FIRST_REMINDER_CONTENT = (
    "This is a reminder that your verification "
    "process is still incomplete."
)

FINAL_REMINDER_CONTENT = (
    "This is a final reminder that your verification "
    "process has not yet been completed."
)

FIRST_REMINDER_SECONDS = 60
FINAL_REMINDER_SECONDS = 180
EXPIRY_SECONDS = 300

# Allow for background scheduler and email delivery delays.
REMINDER_TOLERANCE_SECONDS = 120

POLL_INTERVAL_SECONDS = 5


def wait_until(page, deadline):

    while time.monotonic() < deadline:

        remaining = deadline - time.monotonic()

        page.wait_for_timeout(
            min(1000, max(1, int(remaining * 1000)))
        )


def validate_invitation_url(href, origin):

    assert href, "Invitation URL is missing."

    target = urlsplit(href)
    allowed = urlsplit(origin)

    assert target.scheme == "https"

    assert target.netloc == allowed.netloc

    assert target.path == tenant_text("/nolimit/invite")

    assert "token=" in target.fragment

    return href


def assert_mailinator_available(page):

    rate_limited = page.get_by_text(
        "You are being rate limited",
        exact=True
    )

    assert not rate_limited.is_visible(), (
        "Mailinator is rate limiting requests."
    )


def wait_for_reminder_count(
    mail_page,
    count,
    sent_at,
    expected_seconds
):

    deadline = (
        sent_at
        + expected_seconds
        + REMINDER_TOLERANCE_SECONDS
    )

    messages = mail_page.get_by_text(
        REMINDER_SUBJECT,
        exact=True
    ).filter(visible=True)

    while time.monotonic() < deadline:

        assert_mailinator_available(mail_page)

        actual = messages.count()

        elapsed = time.monotonic() - sent_at

        print(
            f"Reminder emails: {actual}/{count}; "
            f"elapsed: {elapsed:.0f}s"
        )

        if actual >= count:

            # Small allowance for invitation request duration
            # and the scheduler's time resolution.
            assert elapsed >= expected_seconds - 10, (
                f"Reminder {count} appeared too early."
            )

            print(
                f"Reminder {count} observed after "
                f"{elapsed:.0f} seconds."
            )

            return elapsed

        mail_page.wait_for_timeout(
            POLL_INTERVAL_SECONDS * 1000
        )

    raise AssertionError(
        f"Expected {count} reminder emails within "
        f"{expected_seconds + REMINDER_TOLERANCE_SECONDS} "
        "seconds of sending the invitation."
    )


def verify_reminder_email(
    mail_page,
    index,
    client_name,
    origin
):

    messages = mail_page.get_by_text(
        REMINDER_SUBJECT,
        exact=True
    ).filter(visible=True)

    expect(messages.nth(index)).to_be_visible(
        timeout=30000
    )

    messages.nth(index).click()

    deadline = time.monotonic() + 30

    while time.monotonic() < deadline:

        for frame in mail_page.frames:

            body = frame.locator("body")
            if not body.is_visible():
                continue
            body_text = " ".join(body.inner_text().split())
            kind = next((kind for kind, phrase in (
                ("first", FIRST_REMINDER_CONTENT),
                ("final", FINAL_REMINDER_CONTENT),
            ) if phrase.casefold() in body_text.casefold()), None)
            if kind is None:
                continue

            expect(
                frame.get_by_text(
                    client_name,
                    exact=False
                ).first
            ).to_be_visible()

            link = frame.get_by_role(
                "link",
                name="Temporary Login Link",
                exact=True
            )

            expect(link).to_be_visible()

            validate_invitation_url(
                link.get_attribute("href"),
                origin
            )

            expect(
                frame.get_by_text(
                    "Your temporary login link will expire on",
                    exact=False
                ).first
            ).to_be_visible()

            print(f"{kind.capitalize()} reminder email content verified.")

            return kind

        mail_page.wait_for_timeout(500)

    raise AssertionError(
        "Expected reminder email content was not found."
    )


def assert_expired_invitation(page):

    expect(page).to_have_url(
        re.compile(
            tenant_text(r".*/nolimit/invite(?:[?#].*)?$")
        ),
        timeout=60000
    )

    expect(
        page.get_by_role(
            "heading",
            name="Secure onboarding link",
            exact=True
        )
    ).to_be_visible(timeout=60000)

    expect(
        page.locator(".auth-form").get_by_text(
            "Invite link is invalid",
            exact=True
        )
    ).to_be_visible(timeout=60000)

    expect(
        page.locator(
            '.auth-card img.logo[alt="SENTINEL"]'
        )
    ).to_be_visible()

    print("Expired invitation link rejected successfully.")


class TestConfigInvitationE2E:

    def test_positive_invitation_reminders_and_expiry(
        self,
        invitation_config,
        browser
    ):

        config = invitation_config

        # -------------------------------------------------
        # 1. Configure five-minute validity
        # -------------------------------------------------

        settings = {
            "unit": "Minutes",
            "value": "5",
            "enabled": True,
            "reminders": [
                {"unit": "Minutes", "value": "1"},
                {"unit": "Minutes", "value": "3"},
            ],
        }

        config.apply_invitation_settings(settings)

        config.save_invitation_settings()

        config.reload()

        config.assert_invitation_settings(settings)

        expect(config.current_validity).to_have_text(
            "Currently: 5 minutes"
        )

        print("Temporary invitation settings verified.")

        # -------------------------------------------------
        # 2. Generate unique synthetic client
        # -------------------------------------------------

        suffix = uuid4().hex[:16]

        first_name = f"Automation{suffix}"

        client_name = f"{first_name} Tester"

        email = f"sentinelqa{suffix}@mailinator.com"

        origin = config.QA_ORIGIN

        invitation = InviteClientPage(
            config.page,
            origin
        )

        mail_context = browser.new_context()
        client_context = browser.new_context()

        try:

            mail_page = mail_context.new_page()
            client_page = client_context.new_page()

            mailinator = MailinatorPage(mail_page)

            # -------------------------------------------------
            # 3. Send invitation
            # -------------------------------------------------

            sent_at = time.monotonic()

            invitation.create_invitation(
                "Individual",
                first_name,
                email
            )

            confirmed_at = time.monotonic()
            # Creation is bounded by the start and confirmation of the request.
            print(f"Invitation preparation and send took {confirmed_at - sent_at:.1f}s")

            print("Invitation sent successfully.")

            # -------------------------------------------------
            # 4. Receive original invitation email
            # -------------------------------------------------

            mailinator.open_inbox(email)

            mailinator.wait_for_invitation(
                timeout=90
            )

            href = mailinator.find_email_link(
                email,
                "Individual"
            )

            href = validate_invitation_url(
                href, origin
            )

            print("Original invitation email verified.")

            # -------------------------------------------------
            # 5. Verify invitation works before expiry
            # -------------------------------------------------

            assert time.monotonic() < (
                confirmed_at + EXPIRY_SECONDS
            ), "Invitation expired before validity check."

            client_page.goto(
                href,
                wait_until="domcontentloaded",
                timeout=60000
            )

            welcome = client_page.get_by_text(
                "Click \"Start\" to begin your secure "
                "onboarding process.",
                exact=False
            )

            onboarding = client_page.get_by_role(
                "heading",
                name="Individual Onboarding",
                exact=True
            )

            consent = client_page.get_by_text(
                "Consent Letter",
                exact=True
            )

            expect(
                welcome.or_(onboarding).or_(consent)
                .filter(visible=True).first
            ).to_be_visible(timeout=30000)

            expect(
                client_page.get_by_text(
                    "Invite link is invalid",
                    exact=True
                )
            ).to_be_hidden()

            assert time.monotonic() < (
                confirmed_at + EXPIRY_SECONDS
            ), "Valid access was not confirmed before expiry."

            print("Invitation is valid before expiry.")

            # Do not accept consent, submit verification,
            # upload documents or perform payment.

            client_context.close()
            client_context = None

            # -------------------------------------------------
            # 6. Wait for first reminder
            # -------------------------------------------------

            mailinator.open_inbox(email)

            wait_for_reminder_count(
                mail_page=mail_page,
                count=1,
                sent_at=confirmed_at,
                expected_seconds=FIRST_REMINDER_SECONDS
            )

            # Wait for both emails, then classify by body, not position.
            wait_for_reminder_count(
                mail_page=mail_page,
                count=2,
                sent_at=confirmed_at,
                expected_seconds=FINAL_REMINDER_SECONDS
            )

            kinds = []
            for index in range(2):
                mailinator.open_inbox(email)
                expect(mail_page.get_by_text(
                    REMINDER_SUBJECT, exact=True
                ).filter(visible=True)).to_have_count(2)
                kinds.append(verify_reminder_email(
                    mail_page=mail_page,
                    index=index,
                    client_name=client_name,
                    origin=origin
                ))
            assert sorted(kinds) == ["final", "first"], (
                f"Expected one first and one final reminder; got {kinds}"
            )
            print("Both distinct reminder types verified successfully.")

            # -------------------------------------------------
            # 8. Wait until invitation expiry
            # -------------------------------------------------

            # Use confirmation time as the conservative
            # upper bound for when the invite was created.

            expiry_deadline = (
                confirmed_at + EXPIRY_SECONDS + 5
            )

            print("Waiting for invitation expiry...")

            wait_until(mail_page, expiry_deadline)

            # -------------------------------------------------
            # 9. Click the first reminder email link after expiry
            # -------------------------------------------------

            # Locate the first reminder by content, not inbox order.
            for index in range(2):
                mailinator.open_inbox(email)
                expect(mail_page.get_by_text(
                    REMINDER_SUBJECT, exact=True
                ).filter(visible=True)).to_have_count(2)
                kind = verify_reminder_email(
                    mail_page, index, client_name, origin
                )
                if kind == "first":
                    break
            else:
                raise AssertionError("First reminder email not found.")

            login_link = None
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                for frame in mail_page.frames:
                    body = frame.locator("body")
                    if not body.is_visible():
                        continue
                    text = " ".join(body.inner_text().split())
                    if FIRST_REMINDER_CONTENT.casefold() not in text.casefold():
                        continue
                    link = frame.get_by_role(
                        "link", name="Temporary Login Link", exact=True
                    )
                    if link.is_visible():
                        login_link = link
                        break
                if login_link is not None:
                    break
                mail_page.wait_for_timeout(500)

            assert login_link is not None, "Reminder login link not found."
            validate_invitation_url(login_link.get_attribute("href"), origin)
            print("Clicking Temporary Login Link inside first reminder email...")

            # Track context pages directly: no event handler is necessary.
            existing_pages = list(mail_context.pages)
            login_link.click(timeout=30000)
            deadline = time.monotonic() + 60
            expired_page = None
            allowed = urlsplit(origin)
            while time.monotonic() < deadline:
                live_pages = [p for p in mail_context.pages if not p.is_closed()]
                candidates = [p for p in live_pages if p not in existing_pages or p == mail_page]
                for candidate in candidates:
                    target = urlsplit(candidate.url)
                    if (target.scheme == "https"
                            and target.netloc == allowed.netloc
                            and target.path == tenant_text("/nolimit/invite")):
                        expired_page = candidate
                        break
                if expired_page is not None:
                    break
                assert live_pages, "All email browser pages closed."
                live_pages[0].wait_for_timeout(500)

            assert expired_page is not None, (
                "Reminder link click did not open the QA invitation page."
            )
            expired_page.wait_for_load_state("domcontentloaded", timeout=60000)

            assert_expired_invitation(expired_page)

            print(
                "Invitation reminder and expiry "
                "E2E workflow passed."
            )

        finally:
            try:
                if client_context is not None:
                    client_context.close()
            finally:
                mail_context.close()

        # invitation_config fixture restores the original settings.
