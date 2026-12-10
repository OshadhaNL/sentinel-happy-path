from pages.entitySectionsPage import EntitySectionsPage
from pages.profiles.entity.entityProfilePage import EntityProfilePage

class EntityProfileSectionsPage(EntitySectionsPage):
    def open_main_tab(self, name):
        return EntityProfilePage(self.page).open_main_tab(name)
