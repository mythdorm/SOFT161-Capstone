from sys import stderr

from kivy.app import App
from kivy.modules import inspector  # For inspection
from kivy.core.window import Window  # For inspection
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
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
        snapshot = ""
        if self.currentSize < len(self.elon):
            i = 0
            while i < len(self.elon):
                snapshot += f"{self.symbol[i]}        "
                snapshot += f"{self.price[i] * self.quantity[i]}   ("
                snapshot += f"{(((self.price[i] - self.lastPrice[i] ) / self.lastPrice[i] )*100 ):.1f} %)\n"
                i += 1
            self.currentSize = len(self.elon)
            print(snapshot)
            self.Portfolio = snapshot

    def print_input(self):
        valid = True
        crypto = self.root.ids.name_input.text
        crypto_symbol = self.root.ids.symbol_input.text
        crypto_cost = self.root.ids.price_spin.text


        if crypto in self.elon:
            print(f"{crypto} already added ")
            popup = Popup(title=f'{crypto} already added', content=Label(text=f"{crypto} was already added to your database "),
                          size_hint=(0.7, 0.2))
            popup.open()
        else:

            print(f"{crypto}, {crypto_symbol}, {crypto_cost}")
            self.elon.append(crypto)
            self.price.append(int(crypto_cost))
            self.lastPrice.append(100)
            self.quantity.append(1)
            self.symbol.append(crypto_symbol.upper())
            popup = Popup(title=f'{crypto} added',
                          content=Label(text=f"{crypto} was added to your database "),
                          size_hint=(0.7, 0.2))
            popup.open()

        pass
    def set_cap(self):
        name = self.root.ids.input.text
        if len(name) > 3:
            self.root.ids.input.text = name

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
