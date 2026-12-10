from pages.entityDocumentsPage import EntityDocumentsPage
from pages.profiles.entity.entityProfilePage import EntityProfilePage

class EntityProfileDocumentsPage(EntityDocumentsPage):
    def open_main_tab(self, name):
        return EntityProfilePage(self.page).open_main_tab(name)
