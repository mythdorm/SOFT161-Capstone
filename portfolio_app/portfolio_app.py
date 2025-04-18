from sys import stderr

from kivy.app import App
from kivy.modules import inspector  # For inspection
from kivy.core.window import Window  # For inspection
from kivy.uix.textinput import TextInput
from kivy.properties import NumericProperty, ListProperty, StringProperty
from sqlalchemy.exc import SQLAlchemyError
Window.size = (400, 700)

class PortfolioApp(App):
    item = NumericProperty(2)
    elon = ListProperty(["Crypt0","Crypt1","Crypt2"])
    symbol = ListProperty(["CRY","PAT","STAR"])
    price = ListProperty([50,40,400])
    quantity = ListProperty([5,2,3])
    lastPrice = ListProperty([30,50,400])
    Portfolio = StringProperty("")
    currentSize = 0

    def build(self):
        inspector.create_inspector(Window, self)  # For inspection (press control-e to toggle).

    def get_portfolio_value(self):
        if self.currentSize < len(self.elon):
            i = 0
            while i < len(self.elon):
                self.Portfolio += f"{self.symbol[i]}        "
                self.Portfolio += f"{self.price[i] * self.quantity[i]}   ("
                self.Portfolio += f"{(((self.price[i] - self.lastPrice[i] ) / self.lastPrice[i] )*100 ):.1f} %)\n"
                i += 1
            self.currentSize = len(self.elon)


def main():
    try:
        app = PortfolioApp()
        app.run()
    except SQLAlchemyError as exception:
        print('Database connection failed!', file=stderr)
        print(f'Cause: {exception}', file=stderr)
        exit(1)

if __name__ == '__main__':
    main()
