from kivy.app import App

class DBMixin:
    @property
    def session(self):
        return App.get_running_app().session

    @property
    def current_user(self):
        return App.get_running_app().current_user