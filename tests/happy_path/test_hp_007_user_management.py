from config.tenant_loader import tenant_text, tenant_data
import os
from uuid import uuid4
from urllib.parse import urlsplit
import pytest
from playwright.sync_api import expect
from pages.settings.accessControlPage import AccessControlPage
from pages.homePage import HomePage
pytestmark = [pytest.mark.ui, pytest.mark.happy_path]

def test_hp_007_add_user_and_verify_record(readonly_page, review_origin):
    origin = urlsplit(review_origin)
    if (origin.scheme, origin.netloc) != ('https', tenant_text('sentinel-austrac-qa.northlark.com')):
        pytest.skip('User creation is restricted to the Sentinel QA environment')
    domain = os.getenv('HAPPY_PATH_USER_EMAIL_DOMAIN','').strip().lower()
    if not domain or os.getenv('HAPPY_PATH_ALLOW_USER_CREATION') != '1':
        pytest.skip('Approved controlled email domain and user creation permission required')
    assert domain != 'example.invalid', 'Use an approved test mailbox domain'
    # Mailinator is approved for synthetic QA Analyst accounts only.
    assert '@' not in domain and not any(c.isspace() for c in domain), 'Specify an email domain only'
    email = f'qa-hp-{uuid4().hex[:12]}@{domain}'
    print(f'Creating synthetic QA Analyst using domain: {domain}')
    view = AccessControlPage(readonly_page, review_origin)
    view.open()
    view.open_add_user()
    view.fill_add_user_form('Automation','HappyPath',email,role='Analyst')
    expect(view.add_user_submit).to_be_enabled()
    view.add_user_submit.click()
    expect(view.add_user_modal).to_be_hidden(timeout=30000)
    view.page.reload(wait_until='domcontentloaded')
    view.open_user_management()
    for _ in range(100):
        row = view.rows.filter(has=view.page.get_by_text(email,exact=True))
        if row.count():
            expect(row).to_have_count(1)
            expect(row.get_by_text('Analyst',exact=True)).to_be_visible()
            print('Created user and Analyst role verified.')
            break
        if not view.next_page.is_visible() or not view.next_page.is_enabled():
            pytest.fail('Created user not found in user management')
        view.go_to_next_page()
    else:
        pytest.fail('User search exceeded 100 pages')
    HomePage(view.page).logout()
