import os, re
from urllib.parse import urlsplit
import pytest
from playwright.sync_api import expect
from pages.login.loginPage import LoginPage
from pages.onboarding.mainOnboardingPage import MainOnboardingPage
from pages.onboarding.pendingOnboardingPage import PendingOnboardingPage

URL='https://sentinel.northlark.com/zest-property-partners/login'
PREFIX='/zest-property-partners/app/'
@pytest.fixture(autouse=True)
def guard():
    assert os.getenv('SENTINEL_ACTIVE_CRITICAL_TENANT')=='zest-property-partners'
    assert os.getenv('BASE_URL')==URL
    assert os.getenv('SENTINEL_NO_REAL_CAMERA')=='1'

def route(page):
    u=urlsplit(page.url)
    assert u.scheme=='https' and u.netloc=='sentinel.northlark.com' and u.path.startswith(PREFIX)

@pytest.fixture
def authenticated(page):
    login=LoginPage(page); login.open(URL)
    assert page.url.rstrip('/')==URL
    login.login(os.environ['TEST_EMAIL'],os.environ['TEST_PASSWORD'])
    expect(page.get_by_role('heading',name='Welcome',exact=True)).to_be_visible(timeout=30000)
    route(page)
    return page

def nav(page,name):
    route(page)
    page.get_by_text(name,exact=True).filter(visible=True).first.click()
    route(page)

def heading(page,name):
    expect(page.get_by_role('heading',name=name,exact=True).first).to_be_visible(timeout=30000)

def empty(page):
    expect(page.get_by_text('No data',exact=True).filter(visible=True).first).to_be_visible(timeout=30000)
    expect(page.locator('tr.ant-table-row[data-row-key]:visible')).to_have_count(0)

def test_login_password_masked(page):
    login=LoginPage(page); login.open(URL); login.verify_password_masked()

def test_login_success(authenticated): heading(authenticated,'Welcome')

@pytest.mark.parametrize('path',['home','dashboard'])
def test_protected_route(page,path):
    page.goto(URL.removesuffix('/login')+'/app/'+path)
    expect(page.get_by_role('heading',name='Log in',exact=True)).to_be_visible(timeout=30000)
    assert page.url.rstrip('/')==URL

@pytest.mark.parametrize('module,title',[('Dashboard','Dashboard'),('Onboarding','Onboarding'),('Profiles','Profiles'),('Forms','Forms'),('Transactions','Real Estate Transactions'),('Screening','Screening')])
def test_module_navigation(authenticated,module,title):
    nav(authenticated,module); heading(authenticated,title)

def test_empty_dashboard(authenticated):
    p=authenticated; nav(p,'Dashboard')
    for label in ['Ongoing Onboarding','Individuals','Companies']:
        card=p.get_by_text(label,exact=True).first.locator('..')
        expect(card.get_by_role("heading", name="0", exact=True)).to_be_visible(timeout=30000)

def test_onboarding_options(authenticated):
    p=authenticated; nav(p,'Onboarding'); expect(p.get_by_placeholder('Enter client name')).to_be_editable()
    for label in ['Onboard Individual','Onboard Entity']: heading(p,label)

def test_empty_pending(authenticated):
    p=authenticated; nav(p,'Onboarding'); pending=PendingOnboardingPage(p); pending.open_pending(); pending.assert_empty_results()

@pytest.mark.parametrize('tab',['My Files','All Files'])
def test_empty_profiles(authenticated,tab):
    p=authenticated; nav(p,'Profiles'); p.get_by_text(tab,exact=True).first.click(); empty(p)

@pytest.mark.parametrize('tab',['Saved Forms','Completed Forms'])
def test_empty_forms(authenticated,tab):
    p=authenticated; nav(p,'Forms'); p.get_by_text(tab,exact=True).first.click(); empty(p)

def test_empty_transactions(authenticated):
    p=authenticated; nav(p,'Transactions'); empty(p)

def test_empty_screening(authenticated):
    p=authenticated; nav(p,'Screening'); expect(p.get_by_text('No data was found to render.',exact=True)).to_be_visible(timeout=30000)

def test_screening_controls(authenticated):
    p=authenticated; nav(p,'Screening')
    for label in ['Single Screening','Daily Screening','Analyze']: expect(p.get_by_text(label,exact=True).first).to_be_visible()

def test_seed_pending_entity(authenticated):
    assert os.getenv('ZEST_RELEASE_PHASE')=='seed'
    p=authenticated; nav(p,'Onboarding'); route(p)
    pending=PendingOnboardingPage(p); pending.open_pending(); pending.wait_for_table()
    name='QA_AUTO_ZEST_ENTITY_001'
    pending.submit_search(name); pending.wait_for_table()
    rows=pending.rows.filter(has_text=name)
    if rows.count()==0:
        pending.assert_empty_results(); pending.open_new(); route(p)
        ref=MainOnboardingPage(p).create_client('entity',name)
        route(p); pending.open_from_sidebar(); pending.open_pending(); pending.search_reference(ref)
    else:
        assert rows.count()==1, 'Duplicate synthetic records; stop'
        ref=rows.first.locator('td').first.inner_text().strip()
    assert re.fullmatch(r'SENTINEL[A-Za-z0-9]+',ref)
    record=pending.first_record(); assert record['id']==ref and record['cells'][1]==name and record['cells'][2].casefold()=='entity'
    print('Verified retained synthetic entity:',ref)

