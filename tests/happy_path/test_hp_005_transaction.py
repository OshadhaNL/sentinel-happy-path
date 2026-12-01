import os
from decimal import Decimal
from uuid import uuid4
import pytest
from playwright.sync_api import expect
from pages.transactionPage import TransactionPage
from pages.homePage import HomePage
pytestmark = [pytest.mark.ui, pytest.mark.happy_path]

def test_hp_005_transaction_create_edit_search(readonly_page, tmp_path):
    if any(os.getenv(k) != '1' for k in ('TRANSACTIONS_ALLOW_WRITES','TRANSACTIONS_DISPOSABLE_DATA_CONFIRMED')):
        pytest.skip('Existing transaction write and disposable-data gates required')
    view = TransactionPage(readonly_page)
    view.open()
    address = 'QA-HP-' + uuid4().hex[:12].upper()
    created = view.create_disposable_transaction(address)
    assert created['record']['property'] == address
    view.open_edit(created['id'])
    view.fill_field('propertyValue','123456.78')
    from PIL import Image, ImageDraw
    from urllib.parse import urlsplit
    document = tmp_path / f"{address}.png"
    image = Image.new('RGB', (800, 600), 'white')
    ImageDraw.Draw(image).text((50, 50), 'Synthetic QA transaction document', fill='black')
    image.save(document)
    uploader = view.document_uploaders().first
    with view.page.expect_response(lambda r: urlsplit(r.url).path.rstrip('/') == '/api/v1/documents/upload' and r.request.method == 'POST', timeout=60000) as uploaded:
        with view.page.expect_file_chooser(timeout=10000) as chooser:
            uploader.get_by_role('button', name='Choose File').click()
        chooser.value.set_files(str(document))
    response = uploaded.value
    assert response.status == 201
    payload = response.json()
    assert payload.get('success') is True
    filename = payload['data']['fileName']
    expect(uploader.get_by_text(filename, exact=True)).to_be_visible(timeout=30000)
    view.submit_modal()
    view.page.reload(wait_until='domcontentloaded')
    assert view.find_by_address(address)['id'] == created['id']
    view.open_edit(created['id'])
    assert Decimal(view.field_value('propertyValue')) == Decimal('123456.78')
    expect(view.active_modal.get_by_text(filename, exact=True).filter(visible=True).first).to_be_visible(timeout=30000)
    view.cancel_modal()
    HomePage(view.page).logout()
