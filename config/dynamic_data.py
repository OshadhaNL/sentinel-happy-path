"""Read-only runtime discovery; never selects arbitrary records for writes."""
import re
import pytest
from config.tenant_loader import active

def pending_refs(page, kind, count=1):
    from pages.onboarding.pendingOnboardingPage import PendingOnboardingPage
    pending = PendingOnboardingPage(page)
    pending.open_from_sidebar()
    pending.open_pending()
    from config.runtime_registry import created_refs
    preferred = created_refs("pending_" + kind)
    found = []
    for _ in range(10):
        records = pending.record_snapshots()
        records.sort(key=lambda row: row["id"] not in preferred)
        for row in records:
            ref = row['cells'][0].strip() if row['cells'] else ''
            if len(row['cells']) > 2 and row['cells'][2].casefold() == kind and re.fullmatch(r'SENTINEL[A-Za-z0-9]+', ref) and ref not in found:
                found.append(ref)
                from config.runtime_registry import remember
                remember("pending_" + kind, ref)
                if len(found) == count:
                    return tuple(found)
        if not records or not pending.has_next_page():
            break
        pending.go_next()
    pytest.skip(f'BLOCKED: need {count} distinct pending {kind} records in current tenant (first ten pages)')


def prepare_pending(page):
    """Reuse existing pending records; do not manufacture individual records
    that may not persist until verification. Dependent tests report shortages."""
    from config.runtime_registry import remember
    from pages.onboarding.pendingOnboardingPage import PendingOnboardingPage
    pending = PendingOnboardingPage(page)
    pending.open_from_sidebar()
    pending.open_pending()
    for _ in range(20):
        for row in pending.record_snapshots():
            cells = row['cells']
            if len(cells) > 2 and cells[2].casefold() in ('individual', 'entity'):
                ref = cells[0].strip()
                if re.fullmatch(r'SENTINEL[A-Za-z0-9]+', ref):
                    remember('pending_' + cells[2].casefold(), ref)
        if not pending.has_next_page():
            break
        pending.go_next()


def discover_ann_read_data():
    """Discover before pytest imports test modules. Never assign write IDs."""
    import os
    from playwright.sync_api import sync_playwright, expect
    from config.tenant_loader import tenant_text
    from pages.login.loginPage import LoginPage
    from pages.profiles.profilesPage import ProfilesPage
    from config.runtime_registry import discover_features
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            login = LoginPage(page)
            login.open(os.environ['BASE_URL'])
            login.login(os.environ['TEST_EMAIL'], os.environ['TEST_PASSWORD'])
            expect(page).to_have_url(re.compile(tenant_text(r'/nolimit/app/home/?$')), timeout=45000)
            discover_features(page)
            profiles = ProfilesPage(page)
            profiles.open_profiles()
            profiles.all_files_tab.click()
            profiles.wait_for_table()
            rows = profiles.get_all_records() if profiles.rows.count() else []
            for kind, keys in [('individual', ('TEST_INDIVIDUAL_CLIENT_ID','TEST_INDIVIDUAL_DOCUMENT_CLIENT_ID','TEST_INDIVIDUAL_KYC_CLIENT_ID','RISK_TEST_READ_CLIENT_ID')), ('entity', ('TEST_ENTITY_CLIENT_ID','TEST_ENTITY_PROFILE_ID'))]:
                candidates = [r for r in rows if r['type'].casefold()==kind and r['status'].casefold()=='onboarded' and re.fullmatch(r'SENTINEL[A-Za-z0-9]+',r['client_id']) and r['name'].startswith('Automation '+kind.title()+' ')]
                for key in keys:
                    if candidates and os.getenv(key) not in {r['client_id'] for r in candidates}:
                        os.environ[key]=candidates[0]['client_id']
            print('Ann discovery: completed profile candidates scanned:', len(rows))
            # Only previously identified automation records, with exact names and IDs,
            # visible in My Files and owned by the authenticated analyst.
            from pages.homePage import HomePage
            owner = HomePage(page).nav_account_name.inner_text().strip().casefold()
            profiles.select_my_files()
            mine = profiles.get_all_records() if profiles.rows.count() else []
            known = {'SENTINEL1D69AC9BA07CEC5': 'Automation Individual 121b2aaeae29',
                     'SENTINEL93FD84CCE3C4A5D': 'Automation Individual 6667dff2ab6f'}
            safe = [r for r in mine if owner and r['onboarded_by'].casefold() == owner
                    and known.get(r['client_id']) == r['name']
                    and r['type'].casefold() == 'individual' and r['status'].casefold() == 'onboarded'
                    and sum(x['name'] == r['name'] for x in rows) == 1]
            for key in ('TEST_INDIVIDUAL_WRITE_CLIENT_ID','TEST_INDIVIDUAL_KYC_WRITE_ID','RISK_TEST_WRITE_CLIENT_ID','TEST_TRANSACTION_BUYER','TEST_TRANSACTION_SELLER','ACTIVITIES_TEST_CLIENT_ID'):
                os.environ.pop(key, None)
            if len(safe) == 2:
                read, write = sorted(safe, key=lambda r: r['client_id'])
                for key in ('TEST_INDIVIDUAL_CLIENT_ID','TEST_INDIVIDUAL_DOCUMENT_CLIENT_ID','TEST_INDIVIDUAL_KYC_CLIENT_ID','RISK_TEST_READ_CLIENT_ID'):
                    os.environ[key] = read['client_id']
                for key in ('TEST_INDIVIDUAL_WRITE_CLIENT_ID','TEST_INDIVIDUAL_KYC_WRITE_ID','RISK_TEST_WRITE_CLIENT_ID'):
                    os.environ[key] = write['client_id']
                os.environ.update(TEST_TRANSACTION_BUYER=read['name'], TEST_TRANSACTION_SELLER=write['name'], ACTIVITIES_TEST_CLIENT_ID=write['client_id'], TEST_INDIVIDUAL_ALLOW_DOCUMENT_CHANGES='1', RISK_TEST_ALLOW_CHANGES='1', TRANSACTIONS_ALLOW_WRITES='1', TRANSACTIONS_DISPOSABLE_DATA_CONFIRMED='1')
                os.environ.pop('TEST_INDIVIDUAL_CLEANUP_FILENAME', None)
                print('Ann: two exact owned synthetic profiles verified')
            else:
                print('Ann: writable profile/transaction prerequisites not verified; dependent tests remain blocked')
            prepare_pending(page)
        finally:
            browser.close()
