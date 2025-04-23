from kivy.app import App
from kivy.modules import inspector
from kivy.core.window import Window
from kivy.properties import StringProperty, ListProperty


class MainApp(App):
    existing_accounts = ListProperty()

    def __init__(self, **kwargs):
        super(MainApp, self).__init__(**kwargs)
        inspector.create_inspector(Window, self)


    def build(self):
        self.root.ids.choose_existing.values = self.existing_accounts # TODO: on startup, this should be assigned the names of the user saved in the database

    def login(self):
        # TODO: this needs to get either the user selected or create a new user based on the text input
        app.root.current = "main_navigation"
        new_name = self.root.ids.new_name.text
        name = self.root.ids.choose_existing.text
        if new_name:
            name = f"{new_name}"
            self.existing_accounts.append(name)
            self.root.ids.choose_existing.values.append(name)
            pass # TODO: this should contact the database and create a new account

        self.root.ids.navigation_title.text = name

    def select_portfolio(self):
        # TODO: this should send the user to the portfolio app
        pass

    def select_watchlist(self):
        # TODO: this should navigate the user to the watchlist app
        pass

    def switch_user(self):
        self.root.ids.new_name.text = ""
        self.root.current = "login"

    def select_help(self):
        self.root.current = "about_screen"

if __name__ == '__main__':
    app = MainApp()
    app.run()