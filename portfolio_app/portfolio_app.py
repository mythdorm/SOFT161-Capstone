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
from sqlalchemy.util import symbol

Window.size = (400, 700)

class PortfolioApp(App):
    item = NumericProperty(2)
    user_crypto = ListProperty(["Crypt0", "Crypt1", "Crypt2"])
    symbol = ListProperty(["CRY","PAT","STAR"])
    price = ListProperty([50,40,400])
    quantity = ListProperty([5,2,3])
    lastPrice = ListProperty([30,50,400])
    Portfolio = StringProperty("")
    Portfolio_symbols = StringProperty("")
    currentSize = 0

    def build(self):
        inspector.create_inspector(Window, self)  # For inspection (press control-e to toggle).

    def get_portfolio_value(self):
        snapshot = ""
        symbol_snapshot = ""
        if self.currentSize != len(self.user_crypto):
            i = 0
            while i < len(self.user_crypto):
                snapshot += f"{self.symbol[i].upper()}        "
                snapshot += f"{self.price[i] * self.quantity[i]}   ("
                snapshot += f"{(((self.price[i] - self.lastPrice[i] ) / self.lastPrice[i] )*100 ):.1f} %)\n"
                symbol_snapshot += f"- {self.symbol[i]} -"
                i += 1

            self.currentSize = len(self.user_crypto)
            print(snapshot)
            print(self.Portfolio_symbols)
            self.Portfolio = snapshot
            self.Portfolio_symbols = symbol_snapshot


    def delete_entry(self):
        symbol_input = self.root.ids.delete_input.text.upper()
        if symbol_input in self.symbol:
            delete_index = self.symbol.index(symbol_input)
            print(delete_index)
            del self.symbol[delete_index]
            del self.user_crypto[delete_index]
            del self.price[delete_index]
            del self.lastPrice[delete_index]

            self.get_portfolio_value()
            self.currentSize = len(self.user_crypto)

            print(self.symbol)


            print("Yup")
        else:
            print("nope")
            print(self.symbol)

        pass

    def add_crypto(self):
        crypto = self.root.ids.name_input.text
        crypto_symbol = self.root.ids.symbol_input.text.upper()
        crypto_cost = self.root.ids.price_spin.text


        if crypto in self.user_crypto:
            print(f"{crypto} already added ")
            popup = Popup(title=f'{crypto} already added', content=Label(text=f"{crypto} was already in to your database! "),
                          size_hint=(0.7, 0.2))
            print(self.symbol)
            print(crypto_symbol)
            popup.open()

        elif crypto_symbol in self.symbol:
            print(f"{crypto} already added ")
            popup = Popup(title=f'{crypto} already added',
                          content=Label(text=f"{crypto} was already in your database\n(Shares same symbol as! \"{crypto_symbol}\") "),
                          size_hint=(0.7, 0.2))
            popup.open()
            print(self.symbol)
            print(crypto_symbol)
        else:

            print(f"{crypto}, {crypto_symbol}, {crypto_cost}")
            self.user_crypto.append(crypto)
            self.price.append(int(crypto_cost))
            self.lastPrice.append(100)
            self.quantity.append(1)
            self.symbol.append(crypto_symbol.upper())
            popup = Popup(title=f'{crypto} added successfully',
                          content=Label(text=f"{crypto} was added to your database "),
                          size_hint=(0.7, 0.2))
            popup.open()
            print(self.symbol)
            print(crypto_symbol)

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
