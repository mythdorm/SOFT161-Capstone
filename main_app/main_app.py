import os
import subprocess
import sys
from kivy.app import App
from kivy.modules import inspector
from kivy.core.window import Window
from kivy.properties import StringProperty, ListProperty, Clock

from database import UsersDatabase, User


class MainApp(App):
    existing_accounts = ListProperty()

    def __init__(self, **kwargs):
        super(MainApp, self).__init__(**kwargs)
        url = UsersDatabase.construct_mysql_url('localhost', 3306, 'users', 'devuser',
                                                'dev06')  # Change this according to personal machine
        user_database = UsersDatabase(url)
        self.session = user_database.create_session()
        inspector.create_inspector(Window, self)

    def build(self):
        self.get_users()
        self.root.ids.choose_existing.values = self.existing_accounts # TODO: on startup, this should be assigned the names of the user saved in the database

    def get_users(self):
        users = self.session.query(User.user_name).all()
        self.existing_accounts = [user[0] for user in users]

    def login(self):
        # TODO: this needs to get either the user selected or create a new user based on the text input

        new_name = self.root.ids.new_name.text
        name = self.root.ids.choose_existing.text
        if len(new_name) > 0:
            name = f"{new_name}"
            self.existing_accounts.append(name)
            self.root.ids.choose_existing.values.append(name)
            self.create_new_user()
            app.root.current = "main_navigation"
        elif len(new_name) == 0 and name == 'Choose Existing Account':
            self.root.ids.login_error.text = "Please either choose an existing account or create a new account"
        elif new_name in self.existing_accounts:
            self.root.ids.login_error.text = f"Account {new_name} already exist!"
        else:
            app.root.current = "main_navigation"
        self.root.ids.navigation_title.text = name

    def create_new_user(self):
        self.session.add(User(user_name=str(self.root.ids.new_name.text)))
        self.session.commit()
        self.existing_accounts.append(str(self.root.ids.new_name.text))

    def select_portfolio(self):
        # TODO: this should send the user to the portfolio app
        python = sys.executable
        root = os.path.abspath(os.path.join(os.getcwd(), '..'))
        path = os.path.join(root, 'portfolio_app', 'portfolio_app.py')
        subprocess.Popen([python, path])
        Clock.schedule_once(lambda dt: App.get_running_app().stop(), 2)


    def select_watchlist(self):
        python = sys.executable
        path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'watchlist_app', 'watchlist_app.py'))
        print(f"Launching Watchlist App from: {path}")
        subprocess.Popen([python, path])


    def switch_user(self):
        self.root.ids.new_name.text = ""
        self.root.current = "login"

    def select_help(self):
        self.root.current = "about_screen"

if __name__ == '__main__':
    app = MainApp()
    app.run()