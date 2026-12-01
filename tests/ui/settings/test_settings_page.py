import re

import pytest

from playwright.sync_api import expect

from pages.settings.settingsPage import (
    SETTINGS_ROUTES,
    SettingsPage,
)


pytestmark = [
    pytest.mark.ui,
    pytest.mark.readonly,
    pytest.mark.positive,
]


@pytest.fixture
def settings(readonly_page, review_origin):

    return SettingsPage(
        readonly_page,
        review_origin,
    )


class TestSettingsNavigation:

    def test_positive_settings_menu_visible(
        self,
        settings,
    ):

        expect(
            settings.settings_menu
        ).to_be_visible()


    def test_positive_settings_menu_enabled(
        self,
        settings,
    ):

        expect(
            settings.settings_menu
        ).to_be_enabled()


    def test_positive_settings_menu_expands(
        self,
        settings,
    ):

        settings.collapse_settings()
        settings.expand_settings()

        for name in SETTINGS_ROUTES:

            expect(
                settings.get_settings_link(name)
            ).to_be_visible()


    def test_positive_settings_menu_collapses(
        self,
        settings,
    ):

        settings.expand_settings()
        settings.collapse_settings()

        for name in SETTINGS_ROUTES:

            expect(
                settings.get_settings_link(name)
            ).to_be_hidden()


    def test_positive_settings_submenu_count(
        self,
        settings,
    ):

        settings.expand_settings()

        visible_links = [
            name
            for name in SETTINGS_ROUTES
            if settings.get_settings_link(name).is_visible()
        ]

        assert len(visible_links) == 4


    @pytest.mark.parametrize(
        "name",
        list(SETTINGS_ROUTES),
    )
    def test_positive_settings_submenu_link_visible(
        self,
        settings,
        name,
    ):

        settings.expand_settings()

        expect(
            settings.get_settings_link(name)
        ).to_be_visible()


    @pytest.mark.parametrize(
        "name",
        list(SETTINGS_ROUTES),
    )
    def test_positive_settings_submenu_href(
        self,
        settings,
        name,
    ):

        settings.expand_settings()

        expect(
            settings.get_settings_link(name)
        ).to_have_attribute(
            "href",
            SETTINGS_ROUTES[name],
        )


    @pytest.mark.parametrize(
        "name",
        list(SETTINGS_ROUTES),
    )
    def test_positive_settings_submenu_navigation(
        self,
        settings,
        name,
    ):

        settings.open_from_sidebar(name)

        expect(settings.page).to_have_url(
            re.compile(
                rf".*{re.escape(SETTINGS_ROUTES[name])}"
                r"/?(?:[?#].*)?$"
            )
        )

        expect(
            settings.main.get_by_role(
                "heading",
                name=name,
                exact=True,
            )
        ).to_be_visible()


    def test_positive_settings_repeated_expand_and_collapse(
        self,
        settings,
    ):

        for _ in range(3):

            settings.expand_settings()

            for name in SETTINGS_ROUTES:

                expect(
                    settings.get_settings_link(name)
                ).to_be_visible()

            settings.collapse_settings()

            for name in SETTINGS_ROUTES:

                expect(
                    settings.get_settings_link(name)
                ).to_be_hidden()