from kivy.app import App
from kivy.uix.screenmanager import Screen
from kivy.properties import ListProperty
from installer.database import User
from installer.db_mixin import DBMixin

class LoginScreen(DBMixin, Screen):
    existing_accounts = ListProperty()
    def on_pre_enter(self, *args):
        if 'choose_existing' not in self.ids:
            return
        names = [u.user_name for u in self.session.query(User).all()]
        self.existing_accounts = names
        self.ids['choose_existing'].values = names
        self.ids['choose_existing'].text   = "Choose Existing Account"
        self.ids['login_error'].text = ""

    def login(self):
        new_name = self.ids['new_name'].text.strip()
        chosen   = self.ids['choose_existing'].text
        if new_name:
            if new_name in self.existing_accounts:
                self.ids['login_error'].text = f"Account {new_name} already exists!"
            else:
                usr = User(user_name=new_name)
                self.session.add(usr)
                self.session.commit()
                App.get_running_app().switch_user(new_name)
                self.manager.current = "main_navigation"
                self.manager.get_screen('main_navigation')\
                    .ids['navigation_title'].text = new_name
        elif chosen and chosen != "Choose Existing Account":
            App.get_running_app().switch_user(chosen)
            self.manager.current = "main_navigation"
            self.manager.get_screen('main_navigation')\
                .ids['navigation_title'].text = chosen
        else:
            self.ids['login_error'].text = "Please choose or create an account"

class AboutScreen(Screen):
    pass

class MainNavigationScreen(Screen):
    def select_portfolio(self):
        self.manager.current = 'Home'
    def select_watchlist(self):
        self.manager.current = 'MenuScreen'
    def switch_user(self):
        self.manager.current = 'login'
    def select_help(self):
        self.manager.current = 'about_screen'