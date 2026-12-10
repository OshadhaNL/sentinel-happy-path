from config.tenant_loader import tenant_text, tenant_data

import os
import re
from urllib.parse import parse_qs, urljoin, urlsplit

import pytest
from playwright.sync_api import (
    Page,
    expect,
    TimeoutError as PlaywrightTimeoutError,
)

from pages.login.loginPage import LoginPage
from pages.profiles.profilesPage import ProfilesPage


def login_and_open_profiles(
    page: Page,
    base_url: str,
) -> ProfilesPage:
    """Log in and navigate to Profiles > All Files."""

    email = os.getenv("TEST_EMAIL")
    password = os.getenv("TEST_PASSWORD")

    assert email and password, (
        "Set TEST_EMAIL and TEST_PASSWORD environment variables"
    )

    login = LoginPage(page)

    login.open(base_url)
    login.login(email, password)
    login.verify_login_successful()

    profiles = ProfilesPage(page)

    profiles.open_profiles()
    profiles.select_all_files()

    expect(profiles.heading).to_be_visible(timeout=20000)

    return profiles


def _open_profile_link(page: Page, link, client_type: str, client_id: str):
    origin = urlsplit(page.url)
    expected_path = tenant_text(f"/nolimit/app/profiles/{client_type}/process")

    def matches_identity(url: str) -> bool:
        target = urlsplit(url)
        return (
            (target.scheme, target.netloc) == (origin.scheme, origin.netloc)
            and target.path.rstrip("/") == expected_path
            and parse_qs(target.query).get("client") == [client_id]
        )

    href = link.get_attribute("href", timeout=10000)
    assert href and matches_identity(urljoin(page.url, href)), (
        "Profile link does not target the requested client and type"
    )
    link.click()
    page.wait_for_url(
        matches_identity,
        wait_until="commit",
        timeout=20000,
    )

def open_client_profile(
    page: Page,
    base_url: str,
    client_type: str,
    client_id: str | None = None,
):
    """
    Open an individual or entity profile from All Files.

    Features:
    - Searches by exact client ID when provided.
    - Verifies the client type.
    - Avoids stale indexed row locators.
    - Supports pagination.
    - Never substitutes another client for an explicit ID.
    """

    profiles = login_and_open_profiles(page, base_url)

    expected_type = client_type.strip().casefold()
    expected_id = client_id.strip() if client_id else None

    if expected_id:
        profiles.perform_search(expected_id)
        exact_id = re.compile(rf"^\s*{re.escape(expected_id)}\s*$")
        identity_link = page.locator("td:first-child a[href]", has_text=exact_id)
        row = profiles.rows.filter(has=identity_link)
        expect(row).to_have_count(1, timeout=30000)
        profiles.wait_for_table()
        expect(row.locator("td").nth(2)).to_have_text(
            re.compile(rf"^\s*{re.escape(expected_type)}\s*$", re.I),
            timeout=10000,
        )
        _open_profile_link(page, row.locator("td:first-child a[href]"), expected_type, expected_id)
        return expected_id

    max_attempts = 3
    last_error = None

    for attempt in range(1, max_attempts + 1):

        print(
            f"Searching for {client_type} profile "
            f"(attempt {attempt}/{max_attempts})"
        )

        try:
            # Restore All Files after a retry.
            if attempt > 1:
                page.reload(wait_until="domcontentloaded")

                expect(profiles.heading).to_be_visible(
                    timeout=20000
                )

                profiles.select_all_files()

            profiles.wait_for_table()

            # Search results may temporarily be empty.
            try:
                expect(profiles.rows.first).to_be_visible(
                    timeout=15000
                )
            except (AssertionError, PlaywrightTimeoutError):
                raise AssertionError(
                    "No profile records appeared after search"
                )

            # Process the current page, then subsequent pages.
            while True:

                # Use a snapshot of matching IDs rather than
                # iterating through potentially stale row indexes.
                links = profiles.rows.locator(
                    "td:first-child a[href]"
                )

                candidate_ids = [
                    value.strip()
                    for value in links.all_text_contents()
                    if value.strip()
                ]

                for found_id in candidate_ids:

                    # Re-locate the row for each candidate.
                    row = profiles.rows.filter(
                        has=page.locator(
                            "td:first-child a[href]",
                            has_text=re.compile(
                                rf"^\s*{re.escape(found_id)}\s*$"
                            ),
                        )
                    ).first

                    if row.count() == 0:
                        continue

                    cells = row.locator("td")

                    if cells.count() < 3:
                        continue

                    try:
                        actual_type = cells.nth(2).inner_text(
                            timeout=5000
                        ).strip().casefold()

                    except PlaywrightTimeoutError:
                        # The table refreshed while reading.
                        # Retry the whole search.
                        raise AssertionError(
                            "Profiles table refreshed during row inspection"
                        )

                    if actual_type != expected_type:
                        continue

                    link = row.locator(
                        "td:first-child a[href]"
                    ).first

                    expect(link).to_be_visible(timeout=10000)

                    # Verify exact client ID before clicking.
                    expect(link).to_have_text(
                        re.compile(
                            rf"^\s*{re.escape(found_id)}\s*$"
                        )
                    )

                    _open_profile_link(page, link, expected_type, found_id)
                    return found_id

                # Stop if no pagination or no next page.
                if (
                    profiles.pagination.count() == 0
                    or profiles.pagination_disabled("next")
                ):
                    break

                profiles.navigate_page("next")

        except (
            AssertionError,
            PlaywrightTimeoutError,
        ) as exc:

            last_error = exc

            print(
                f"Profile navigation attempt {attempt} failed: {exc}"
            )

            if attempt < max_attempts:
                continue

        # A profile was not found on this attempt.
        if attempt < max_attempts:
            print("Retrying profile search...")

    pytest.fail(
        f"No matching {client_type} profile found in All Files"
        + (
            f"; last error: {last_error}"
            if last_error
            else ""
        )
    )
