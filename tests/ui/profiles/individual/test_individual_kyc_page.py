"""Profile KYC regression: no Save clicks or camera requirements."""
from config.tenant_loader import tenant_text, tenant_data
import os
import pytest
from playwright.sync_api import expect
import re
from pages.individualOnboardingPage import IndividualOnboardingPage
from pages.profiles.individual.individualProfilePage import IndividualProfilePage
from pages.profiles.profileNavigation import open_client_profile

pytestmark = pytest.mark.ui
READ_ID = tenant_data('TEST_INDIVIDUAL_KYC_CLIENT_ID', 'SENTINELE7CE963CAACEA23')

@pytest.fixture
def kyc(page, base_url):
    ref = os.getenv('TEST_INDIVIDUAL_KYC_CLIENT_ID', READ_ID).strip()
    assert ref
    open_client_profile(page, base_url, 'individual', ref)
    profile = IndividualProfilePage(page)
    profile.open_tab('KYC Form')
    form = IndividualOnboardingPage(page)
    form.kyc_assert_loaded()
    expect(form.kyc_form.locator('h4.secondary-title').filter(has_text='Client ID:').locator('span')).to_have_text(ref, timeout=15000)
    return form


def test_positive_kyc_client_identity(kyc):
    kyc.verify_kyc_client_id()
    kyc.verify_kyc_save_button()

@pytest.mark.parametrize('field', ['full_name','contact','email','document_number','passport_number'])
def test_positive_kyc_text_field_visible(kyc, field):
    expect(kyc.kyc_text_input(field)).to_be_visible()

@pytest.mark.parametrize('label', ['Gender','Country of Residency','Occupation'])
def test_positive_kyc_dropdown_options(kyc, label):
    _, options = kyc.kyc_dropdown_options(label)
    expect(options.first).to_be_visible()
    kyc.page.keyboard.press('Escape')

@pytest.mark.parametrize('index', [0,1])
def test_positive_kyc_address_visible(kyc, index):
    expect(kyc.kyc_address(index)).to_be_visible()

@pytest.mark.parametrize('kind', ['Single','Dual','Multiple'])
def test_positive_kyc_nationality_option_visible(kyc, kind):
    expect(kyc.kyc_nationality_radio(kind)).to_be_visible()


def test_positive_kyc_saved_nationality_structure(kyc):
    selected = [kind for kind in ('Single','Dual','Multiple') if kyc.kyc_nationality_radio(kind).is_checked()]
    assert len(selected) == 1
    count = kyc.kyc_nationality_selects().count()
    passports = kyc.kyc_passport_inputs().count()
    if selected[0] == 'Multiple':
        assert count >= 3 and passports >= 3
    else:
        expected = {'Single':1,'Dual':2}[selected[0]]
        assert count == passports == expected

@pytest.mark.parametrize('name', IndividualOnboardingPage.KYC_WEALTH_OPTIONS)
def test_positive_kyc_wealth_option_visible(kyc, name):
    expect(kyc.kyc_wealth_input(name)).to_be_visible()


def test_positive_kyc_wealth_count(kyc):
    kyc.verify_kyc_source_of_wealth()


def _saved_snapshot(kyc):
    # Read-only seed retains its populated-name check. Writable data may be blank.
    from urllib.parse import parse_qs, urlsplit
    writable = parse_qs(urlsplit(kyc.page.url).query).get('client') == [WRITE_ID]
    if not writable:
        expect(kyc.kyc_text_input('full_name')).to_have_value(
            re.compile(r"\S"), timeout=30000
        )
    else:
        _assert_write_identity(kyc)
    def snapshot():
        return {
            'text': {field: kyc.kyc_text_input(field).input_value()
                     for field in ('full_name', 'contact', 'email', 'document_number')},
            'addresses': [kyc.kyc_address(i).input_value() for i in (0, 1)],
            'wealth': sorted(kyc.kyc_wealth_checked_values()),
        }
    # Require stable readings after navigation/readiness checks.
    previous = snapshot()
    stable = 0
    for _ in range(60):
        kyc.page.wait_for_timeout(250)
        current = snapshot()
        stable = stable + 1 if current == previous else 0
        if stable >= (8 if writable else 4) and (writable or current['text']['full_name'].strip()):
            return current
        previous = current
    pytest.fail('KYC saved fields did not stabilize')


def test_positive_kyc_saved_text_survives_reload(kyc):
    before = _saved_snapshot(kyc)
    kyc.page.reload(wait_until='domcontentloaded')
    IndividualProfilePage(kyc.page).open_tab('KYC Form')
    kyc.kyc_assert_loaded()
    expect(kyc.kyc_text_input('full_name')).to_have_value(
        before['text']['full_name'], timeout=30000
    )
    for field, value in before['text'].items():
        expect(kyc.kyc_text_input(field)).to_have_value(value, timeout=15000)
    for i, value in enumerate(before['addresses']):
        expect(kyc.kyc_address(i)).to_have_value(value, timeout=15000)
    for name in kyc.KYC_WEALTH_OPTIONS:
        if name in before['wealth']:
            expect(kyc.kyc_wealth_input(name)).to_be_checked(timeout=15000)
        else:
            expect(kyc.kyc_wealth_input(name)).not_to_be_checked(timeout=15000)
    after = _saved_snapshot(kyc)
    assert after == before, 'Saved KYC fields changed after reload'


# Functional coverage: explicitly authorized disposable QA client only.
WRITE_ID = tenant_data('TEST_INDIVIDUAL_KYC_WRITE_ID', "SENTINEL7DE75E4CDAB30D7")

@pytest.fixture
def kyc_write(page, base_url):
    from config.tenant_loader import active
    if active() and not os.getenv("TEST_INDIVIDUAL_KYC_WRITE_ID"):
        pytest.skip("Configure disposable KYC client")
    assert WRITE_ID != READ_ID
    with page.expect_response(_write_kyc_get, timeout=30000) as pending:
        open_client_profile(page, base_url, 'individual', WRITE_ID)
        IndividualProfilePage(page).open_tab('KYC Form')
    _assert_kyc_response(pending.value)
    form = IndividualOnboardingPage(page)
    form.kyc_assert_loaded()
    _assert_write_identity(form)
    _saved_snapshot(form)
    return form


def _write_kyc_get(response):
    from urllib.parse import urlsplit
    return (response.request.method == 'GET' and
            urlsplit(response.url).path.rstrip('/').endswith(
                f'/clients/{WRITE_ID}/kyc-form'))


def _assert_kyc_response(response):
    assert response.ok, f'KYC load failed: HTTP {response.status}'
    assert response.finished() is None, 'KYC response did not finish'
    print(f'Writable KYC data loaded: HTTP {response.status}')


def _assert_write_identity(form):
    expect(form.kyc_form.locator('h4.secondary-title').filter(
        has_text='Client ID:').locator('span')).to_have_text(WRITE_ID, timeout=15000)


def _reload_write(form):
    with form.page.expect_response(_write_kyc_get, timeout=30000) as pending:
        form.page.reload(wait_until='domcontentloaded')
        IndividualProfilePage(form.page).open_tab('KYC Form')
    _assert_kyc_response(pending.value)
    form.kyc_assert_loaded()
    _assert_write_identity(form)
    return _saved_snapshot(form)


def _save_write(form):
    _assert_write_identity(form)
    success = form.page.get_by_text('KYC Form updated successfully', exact=True).filter(visible=True)
    expect(success).to_have_count(0, timeout=15000)
    form.kyc_click_save()
    expect(success).to_be_visible(timeout=30000)


def _enter_text(form, field, value):
    form.kyc_fill_text(field, value)
    form.kyc_text_input(field).press('Tab')
    expect(form.kyc_text_input(field)).to_have_value(value)


@pytest.mark.parametrize('kind,count', [('Single',1),('Dual',2),('Multiple',3)])
def test_positive_kyc_functional_nationality_switch(kyc_write, kind, count):
    form = kyc_write
    form.kyc_choose_nationality_type('Dual' if kind == 'Single' else 'Single')
    form.kyc_choose_nationality_type(kind)
    expect(form.kyc_nationality_selects()).to_have_count(count)
    expect(form.kyc_passport_inputs()).to_have_count(count)
    for i in range(count):
        expect(form.kyc_passport_inputs().nth(i)).to_be_visible()


@pytest.mark.parametrize('name', IndividualOnboardingPage.KYC_WEALTH_OPTIONS)
def test_positive_kyc_functional_wealth_toggle(kyc_write, name):
    form = kyc_write
    before = set(form.kyc_wealth_checked_values())
    form.kyc_set_wealth(name, name not in before)
    assert set(form.kyc_wealth_checked_values()) == before.symmetric_difference({name})
    form.kyc_set_wealth(name, name in before)
    assert set(form.kyc_wealth_checked_values()) == before


@pytest.mark.parametrize('label', ['Gender','Country of Residency','Occupation'])
def test_positive_kyc_functional_dropdown_selection(kyc_write, label):
    form = kyc_write
    selected = form.kyc_choose_first_dropdown_option(label)
    expect(form.kyc_select_for_label(label).locator('.ant-select-selection-item').first).to_have_text(selected)


def test_positive_kyc_functional_passport_entry(kyc_write):
    form = kyc_write
    form.kyc_choose_nationality_type('Dual')
    for i, value in enumerate(('QA123456','QA654321')):
        form.kyc_fill_passport_number(i, value)
    for i, value in enumerate(('QA123456','QA654321')):
        expect(form.kyc_passport_inputs().nth(i)).to_have_value(value)


def test_positive_kyc_functional_dob_calendar_selection(kyc_write):
    value = kyc_write.kyc_select_calendar_day(0)
    assert value.strip()


def test_negative_kyc_functional_unsaved_changes_not_persisted(kyc_write):
    form = kyc_write
    before = _saved_snapshot(form)
    _enter_text(form, 'full_name', before['text']['full_name'] + ' QA Unsaved')
    form.kyc_set_wealth('Savings', 'Savings' not in before['wealth'])
    assert _reload_write(form) == before, 'Unsaved changes persisted after reload'


def test_positive_kyc_functional_save_and_restore(kyc_write):
    from uuid import uuid4
    form = kyc_write
    before = _saved_snapshot(form)
    new_email = f'qa.kyc.{uuid4().hex[:8]}@example.com'
    new_wealth = set(before['wealth']).symmetric_difference({'Savings'})
    # Restore only the two fields this test intentionally changes.
    try:
        form.kyc_set_wealth('Savings', 'Savings' in new_wealth)
        _enter_text(form, 'email', new_email)
        assert set(form.kyc_wealth_checked_values()) == new_wealth
        _save_write(form)
        _reload_write(form)
        expect(form.kyc_text_input('email')).to_have_value(new_email, timeout=30000)
        assert set(_saved_snapshot(form)['wealth']) == new_wealth
    finally:
        _reload_write(form)
        form.kyc_set_wealth('Savings', 'Savings' in before['wealth'])
        _enter_text(form, 'email', before['text']['email'])
        _save_write(form)
        assert _reload_write(form) == before, 'Original captured KYC values not restored'


# Final coverage: temporary acceptance is not approval of validation rules.
# TODO(KYC-VALIDATION): replace temporary acceptance assertions with rejection
# and unchanged persisted data assertions once requirements/fixes are approved.
from datetime import date, timedelta
from uuid import uuid4
from pages.homePage import HomePage


def _reopen_final(form):
    # Wait for the saved KYC response even when the legal name is empty.
    with form.page.expect_response(_write_kyc_get, timeout=30000) as pending:
        form.page.reload(wait_until='domcontentloaded')
        IndividualProfilePage(form.page).open_tab('KYC Form')
    _assert_kyc_response(pending.value)
    form.kyc_assert_loaded()
    _assert_write_identity(form)
    _saved_snapshot(form)


def _set_wealth_exact(form, values):
    for name in form.KYC_WEALTH_OPTIONS:
        form.kyc_set_wealth(name, name in values)
    assert set(form.kyc_wealth_checked_values()) == set(values)


def _assert_wealth_exact(form, values):
    for name in form.KYC_WEALTH_OPTIONS:
        assertion = expect(form.kyc_wealth_input(name))
        if name in values:
            assertion.to_be_checked(timeout=30000)
        else:
            assertion.not_to_be_checked(timeout=30000)


@pytest.mark.parametrize('field,value', [('full_name',''), ('email','abc'), ('contact','abc')])
def test_positive_kyc_final_temporary_invalid_text_save(kyc_write, field, value):
    # TODO: reject these inputs when the validation rules are implemented.
    form = kyc_write
    before = _saved_snapshot(form)
    original = before['text'][field]
    if original == value:
        pytest.skip(f'{field} already has target value; distinct saved baseline required')
    try:
        _enter_text(form, field, value)
        _save_write(form)
        _reopen_final(form)
        # Blank name cannot be a readiness anchor; check unchanged fields too.
        for key, saved in before['text'].items():
            expect(form.kyc_text_input(key)).to_have_value(value if key == field else saved, timeout=30000)
        for i, saved in enumerate(before['addresses']):
            expect(form.kyc_address(i)).to_have_value(saved, timeout=30000)
        _assert_wealth_exact(form, before['wealth'])
        # Observe a bounded stability window to avoid accepting an initial empty input.
        for _ in range(8):
            form.page.wait_for_timeout(250)
            assert form.kyc_text_input(field).input_value() == value
    finally:
        _reopen_final(form)
        _enter_text(form, field, original)
        _save_write(form)
        assert _reload_write(form) == before, 'Original KYC snapshot not restored'


@pytest.mark.parametrize('mode', ['none','multiple'])
def test_positive_kyc_final_wealth_save_restore(kyc_write, mode):
    # TODO: confirm whether no source of wealth is allowed by requirements.
    form = kyc_write
    before = _saved_snapshot(form)
    target = set() if mode == 'none' else {'Savings','Inheritance','Business Income'}
    if set(before['wealth']) == target:
        # Establish a distinct persisted baseline so the save is meaningful.
        target = set() if mode == 'none' else {'Gift','Savings'}
    try:
        if mode == 'none' and not before['wealth']:
            _set_wealth_exact(form, {'Savings'})
            _save_write(form)
            _reload_write(form)
            _assert_wealth_exact(form, {'Savings'})
        _set_wealth_exact(form, target)
        _save_write(form)
        _reload_write(form)
        _assert_wealth_exact(form, target)
    finally:
        _reload_write(form)
        _set_wealth_exact(form, before['wealth'])
        _save_write(form)
        assert _reload_write(form) == before


def test_positive_kyc_final_address_save_restore(kyc_write):
    form = kyc_write
    before = _saved_snapshot(form)
    suffix = uuid4().hex[:8]
    values = [f'QA Home {suffix}, Colombo', f'QA Current {suffix}, Negombo']
    def fill_addresses(items):
        for i, value in enumerate(items):
            form.kyc_fill_address(i, value)
            form.kyc_address(i).press('Tab')
            expect(form.kyc_address(i)).to_have_value(value)
    try:
        fill_addresses(values)
        _save_write(form)
        _reload_write(form)
        for i, value in enumerate(values):
            expect(form.kyc_address(i)).to_have_value(value, timeout=30000)
    finally:
        _reload_write(form)
        fill_addresses(before['addresses'])
        _save_write(form)
        assert _reload_write(form) == before


def test_positive_kyc_final_temporary_empty_passport_save(kyc_write):
    # TODO: confirm passport mandatory rules per nationality/document type.
    form = kyc_write
    before = _saved_snapshot(form)
    passport = form.kyc_passport_inputs().first
    original = passport.input_value()
    if not original:
        pytest.skip('Fixture passport already empty; populated baseline required')
    try:
        passport.fill('')
        passport.press('Tab')
        expect(passport).to_have_value('')
        _save_write(form)
        _reload_write(form)
        expect(passport).to_have_value('', timeout=30000)
    finally:
        _reload_write(form)
        passport.fill(original)
        passport.press('Tab')
        _save_write(form)
        _reload_write(form)
        expect(passport).to_have_value(original, timeout=30000)
        assert _saved_snapshot(form) == before


def _nationality_label(form, index):
    return form.kyc_select_for_label(f'Nationality {index}', form.kyc_nationality_box).locator('.ant-select-selection-item')


def test_positive_kyc_final_temporary_duplicate_nationality_selection(kyc_write):
    # TODO: reject duplicate countries; this verifies selection, not save.
    form = kyc_write
    form.kyc_choose_nationality_type('Dual')
    first = form.kyc_choose_first_dropdown_option('Nationality 1', form.kyc_nationality_box, search='Sri Lanka')
    second = form.kyc_choose_first_dropdown_option('Nationality 2', form.kyc_nationality_box, search='Sri Lanka')
    assert first == second
    for i in (1,2):
        expect(_nationality_label(form,i)).to_have_text(first)


def test_positive_kyc_final_nationality_country_save_restore(kyc_write):
    # Keep the existing nationality structure intact; avoid deleting extra passports.
    form = kyc_write
    before = _saved_snapshot(form)
    item = _nationality_label(form,1)
    if not item.count() or not item.inner_text().strip():
        pytest.skip('Nationality 1 needs a populated baseline for safe restoration')
    original = item.inner_text().strip()
    search = 'Australia' if 'Sri Lanka' in original else 'Sri Lanka'
    try:
        selected = form.kyc_choose_first_dropdown_option('Nationality 1', form.kyc_nationality_box, search=search)
        assert selected != original
        _save_write(form)
        _reload_write(form)
        expect(item).to_have_text(selected, timeout=30000)
    finally:
        _reload_write(form)
        form.kyc_choose_first_dropdown_option('Nationality 1', form.kyc_nationality_box, search=original.split(' (')[0])
        expect(item).to_have_text(original)
        _save_write(form)
        _reload_write(form)
        expect(item).to_have_text(original, timeout=30000)
        assert _saved_snapshot(form) == before


def test_positive_kyc_final_temporary_future_dob_selection(kyc_write):
    # TODO: disable future DOB dates. Input acceptance only; no save.
    form = kyc_write
    popup = form.kyc_open_date_picker(0)
    target = date.today() + timedelta(days=1)
    # Ant calendar cells carry ISO dates in title. Navigate from existing DOB
    # using the year/month header buttons; bounded to avoid infinite loops.
    for _ in range(150):
        cell = popup.locator(f'.ant-picker-cell-in-view[title="{target.isoformat()}"]')
        if cell.count():
            expect(cell).not_to_have_class(re.compile(r'ant-picker-cell-disabled'))
            cell.locator('.ant-picker-cell-inner').click()
            expect(form.kyc_date_input(0)).not_to_have_value('')
            return
        dates = popup.locator('.ant-picker-cell-in-view[title]').evaluate_all('els => els.map(e => e.title)')
        assert dates, 'Calendar date cell titles unavailable'
        shown = date.fromisoformat(dates[0])
        delta = (target.year-shown.year)*12 + target.month-shown.month
        assert delta != 0, 'Future date missing in target month'
        direction = 'next' if delta > 0 else 'prev'
        button = f'.ant-picker-header-super-{direction}-btn' if abs(delta)>=12 else f'.ant-picker-header-{direction}-btn'
        popup.locator(button).click()
    pytest.fail('Could not navigate to future DOB within bounded calendar steps')


def test_negative_kyc_final_cross_client_data_isolation(kyc_write, base_url):
    form = kyc_write
    before = _saved_snapshot(form)
    email = f'qa.isolation.{uuid4().hex[:8]}@example.com'
    # Independent authenticated browser context; never modify the read-only profile.
    browser = form.page.context.browser
    assert browser is not None
    context = browser.new_context()
    try:
        other_page = context.new_page()
        open_client_profile(other_page, base_url, 'individual', READ_ID)
        IndividualProfilePage(other_page).open_tab('KYC Form')
        other = IndividualOnboardingPage(other_page)
        other.kyc_assert_loaded()
        identity = other.kyc_form.locator('h4.secondary-title').filter(has_text='Client ID:').locator('span')
        expect(identity).to_have_text(READ_ID)
        other_before = _saved_snapshot(other)
        try:
            _enter_text(form,'email',email)
            _save_write(form)
            _reload_write(form)
            expect(form.kyc_text_input('email')).to_have_value(email, timeout=30000)
            other_page.reload(wait_until='domcontentloaded')
            IndividualProfilePage(other_page).open_tab('KYC Form')
            other.kyc_assert_loaded()
            expect(identity).to_have_text(READ_ID)
            assert _saved_snapshot(other) == other_before, 'Other client KYC changed'
        finally:
            _reload_write(form)
            _enter_text(form,'email',before['text']['email'])
            _save_write(form)
            assert _reload_write(form) == before
    finally:
        context.close()


def test_negative_kyc_final_direct_access_after_logout(kyc):
    form = kyc
    url = form.page.url
    HomePage(form.page).logout()
    form.page.goto(url, wait_until='domcontentloaded')
    expect(form.page).to_have_url(re.compile(tenant_text(r'.*/nolimit/login/?$')), timeout=30000)
    expect(form.page.get_by_role('heading', name='Log in', exact=True)).to_be_visible()
    expect(form.kyc_form).to_be_hidden()
    expect(form.kyc_save_button()).to_be_hidden()
