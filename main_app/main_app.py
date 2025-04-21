from kivy.app import App
from kivy.modules import inspector
from kivy.core.window import Window

class MainApp(App):
    def __init__(self, **kwargs):
        super(MainApp, self).__init__(**kwargs)
        inspector.create_inspector(Window, self)

    def login(self):
        # TODO: this needs to get either the user selected or create a new user based on the text input
        app.root.current = "main_navigation"

    def select_portfolio(self):
        # TODO: this should send the user to the portfolio app
        pass

    def select_watchlist(self):
        # TODO: this should navigate the user to the watchlist app
        pass

    def switch_user(self):
        app.root.current = "login"

    def select_help(self):
        app.root.current = "about_screen"

if __name__ == '__main__':
    app = MainApp()
    app.run()