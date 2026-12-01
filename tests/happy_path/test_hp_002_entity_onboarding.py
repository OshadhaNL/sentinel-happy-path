import pytest
from playwright.sync_api import expect
from pages.onboarding.mainOnboardingPage import MainOnboardingPage
from pages.onboarding.pendingOnboardingPage import PendingOnboardingPage
from pages.entityDocumentsPage import EntityDocumentsPage
from pages.entitySectionsPage import EntitySectionsPage
from pages.homePage import HomePage
from tests.ui.header.invitation_test_data import ASIC_DOCUMENT

pytestmark = [pytest.mark.ui, pytest.mark.happy_path]

def test_hp_002_entity_creation_and_document_staging(readonly_page):
    page = readonly_page
    main = MainOnboardingPage(page)
    main.open_from_sidebar()
    main.open_new()
    name = main.unique_name('entity')
    ref = main.create_client('entity', name, role='Seller')
    docs = EntityDocumentsPage(page)
    docs.verify_page_loaded()
    docs.upload_bulk_file(ASIC_DOCUMENT)
    expect(docs.upload_all_button).to_be_enabled(timeout=30000)
    # Do not pay or claim full completion: internal entity payment/approval is not covered by existing methods.
    pending = PendingOnboardingPage(page)
    pending.open_from_sidebar()
    pending.open_pending()
    pending.search_reference(ref)
    record = pending.first_record()
    assert record['id'] == ref and record['cells'][1] == name
    assert record['cells'][2].casefold() == 'entity'
    pending.open_record(ref)
    sections = EntitySectionsPage(page)
    sections.open_kyc()
    expect(sections.kyc_client_id).to_contain_text(ref)
    sections.open_risk()
    choices = dict(zip(sections.RISK_OPTIONS, ('low', 'notPep', 'low', 'bankTransfer', 'noHits')))
    radios = {
        title: sections.risk_group(title).locator(f'input[type="radio"][value="{value}"]')
        for title, value in choices.items()
    }
    for attempt in range(1, 6):
        print(f"Risk selection verification attempt {attempt}/5", flush=True)
        for title, radio in radios.items():
            if not radio.is_checked():
                radio.locator('xpath=..').click()
                expect(radio).to_be_checked(timeout=5000)
                # Allow dependent form updates to settle before the next selection.
                page.wait_for_timeout(1000)
        page.wait_for_timeout(1000)
        actual = {
            title: sections.risk_group(title).locator('input[type="radio"]:checked').evaluate_all(
                '(els) => els.map(el => el.value)'
            ) for title in choices
        }
        for title, value in choices.items():
            print(f"{title}: expected={value}, actual={actual[title]}", flush=True)
        if all(actual[title] == [value] for title, value in choices.items()):
            break
    for title, radio in radios.items():
        expect(radio, f"Risk selection did not persist: {title}").to_be_checked(timeout=5000)
    expect(sections.risk_total_score).to_have_text('5', timeout=15000)
    for title, radio in radios.items():
        expect(radio, f"Risk selection reverted: {title}").to_be_checked()
    print("Entity risk calculation verified: Score=5", flush=True)
    expect(sections.risk_classification).to_contain_text('Low')
    HomePage(page).logout()
