from config.tenant_loader import tenant_text, tenant_data
import re
from urllib.parse import urlsplit, parse_qs
from playwright.sync_api import expect
from pages.profiles.baseProfilePage import BaseProfilePage

class EntityProfilePage(BaseProfilePage):
    TABS = ("Documents", "Screening", "KYC Form", "Risk Assessment", "Ownership", "Activities")
    def assert_identity(self, ref):
        url = urlsplit(self.page.url)
        assert (url.scheme, url.netloc) == ("https", tenant_text("sentinel-austrac-qa.northlark.com"))
        assert url.path.rstrip("/") == tenant_text("/nolimit/app/profiles/entity/process")
        assert parse_qs(url.query).get("client") == [ref]
    def open_main_tab(self, name):
        assert name in self.TABS
        self.open_tab(name)
        return self.tab(name)
