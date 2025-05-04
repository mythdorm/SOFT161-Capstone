from datetime import date
from sys import stderr

from Demos.security.sspi.validate_password import validate
from kivy.app import App
from kivy.modules import inspector  # For inspection
from kivy.core.window import Window  # For inspection
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.properties import NumericProperty, ListProperty, StringProperty
from sqlalchemy.exc import SQLAlchemyError
from pycoingecko import CoinGeckoAPI
from sqlalchemy.util import symbol

Window.size = (400, 700)

coin_gecko_api = CoinGeckoAPI()


checked_coin = coin_gecko_api.get_price(ids='zzz', vs_currencies='usd')

arb_date = '01-02-2025'
date_format = '%d-%m-%Y'

today = date.strftime(
    date.today(),date_format)


class PortfolioApp(App):
    item = NumericProperty(2)
    user_crypto_name = ListProperty()
    symbol = ListProperty()
    purchase_price = ListProperty()

    #lastPrice = ListProperty()
    dates = ListProperty()
    user_portfolio_entry = ListProperty()
    quantity = ListProperty()

    Portfolio = StringProperty("")
    Portfolio_symbols = StringProperty("")
    user_crypto_entry = StringProperty("")

    currentSize = 0

    def build(self):
        inspector.create_inspector(Window, self)  # For inspection (press control-e to toggle).
        print(self.currentSize)
        print(len(self.user_portfolio_entry))

    def get_portfolio_value(self):
        snapshot = ""
        symbol_snapshot = ""
        print("im currenty the current size! my size is: ", self.currentSize)
        print("im the portfoilo length! my length is: ", len(self.user_portfolio_entry))
        if self.currentSize != len(self.user_portfolio_entry):
            i = 0
            while i < len(self.user_portfolio_entry):
                amount = self.get_entry_amount(self.user_portfolio_entry[i])
                current_price = self.get_entry_current_price(self.user_portfolio_entry[i])
                snapshot += f"{self.user_portfolio_entry[i].upper()}        " # getting symbol for coin
                snapshot += f"{amount * self.quantity[i]:.5f}  (" # calculation for current value of a coin
                snapshot += f"{(((current_price - self.purchase_price[i]) / current_price) * 100):.1f} %)\n" # calculation of percent change of coin
                symbol_snapshot += f"- {self.user_portfolio_entry[i]} -" # building String for deletion screen
                i += 1

            self.currentSize = len(self.user_portfolio_entry)
            print(snapshot)
            print(self.Portfolio_symbols)
            self.Portfolio = snapshot
            self.Portfolio_symbols = symbol_snapshot

    def get_entry_amount(self, target_symbol):
        price_index = self.symbol.index(target_symbol)
        value = self.purchase_price[price_index]
        print(value)
        return value

    def get_entry_current_price(self, param):
        name_index = self.symbol.index(param)
        crypto_name = f"{self.user_crypto_name[name_index]}"
        print(crypto_name)
        #obtains the current price of cryptocurrency
        get_price = coin_gecko_api.get_price(ids=f"{crypto_name}", vs_currencies='usd')
        value = get_price[crypto_name]["usd"]
        return value

    def delete_entry(self):
        symbol_input = self.root.ids.delete_input.text.upper()
        if symbol_input in self.user_portfolio_entry:
            delete_index = self.user_portfolio_entry.index(symbol_input)
            print(delete_index)
            del self.user_portfolio_entry[delete_index]
            del self.quantity[delete_index]
            del self.dates[delete_index]

            self.get_portfolio_value()
            self.currentSize = len(self.user_portfolio_entry)

            print(self.symbol)
            popup = Popup(title=f'{symbol_input} Deleted',
                          content=Label(
                              text=f"{symbol_input} was removed from your portfolio "),
                          size_hint=(0.7, 0.2))
            popup.open()

            print("Yup")
        else:
            popup = Popup(title=f'{symbol_input} not found',
                          content=Label(
                              text=f"{symbol_input} was not in your portfolio\n Make sure to use the correct symbol. "),
                          size_hint=(0.7, 0.2))
            popup.open()
            print("nope")
            print(self.symbol)

    def update_purchase_price(self, param, purchase_date):
        name_index = self.symbol.index(param)
        crypto_name = f"{self.user_crypto_name[name_index]}"
        coin_purchase_value = coin_gecko_api.get_coin_history_by_id(id=f'{crypto_name}', date=purchase_date)
        try:
            self.purchase_price[name_index] = coin_purchase_value["market_data"]["current_price"]["usd"]
        except KeyError:
            popup = Popup(title=f'Notice Date',
                          content=Label(
                              text=f"{crypto_name} date is in the future. "),
                          size_hint=(0.7, 0.2))
            popup.open()



    def add_crypto(self):
        crypto = self.root.ids.name_input.text
        crypto_symbol = self.root.ids.symbol_input.text.upper()
        #crypto_cost = int(self.root.ids.price_spin.text)
        # gecko_coins = coin_gecko_api.get_coins_list()


        if len(crypto) == 0 or len(crypto_symbol) == 0:
            popup = Popup(title="error",
                          content=Label(text="Please fill in all fields "),
                          size_hint=(0.7, 0.2))
            print(self.symbol)
            print(crypto_symbol)
            popup.open()
        else:
            try:
                coin_data = coin_gecko_api.get_price(ids=f'{crypto}', vs_currencies='usd')
                crypto_cost = coin_data[f"{crypto}"]["usd"]
            except KeyError:
                print('CoinGecko API error')
                popup = Popup(title='error',
                              content=Label(text="CoinGecko API error - please try again"),
                              size_hint=(0.7, 0.2))
                popup.open()

            if crypto in self.user_crypto_name:
                print(f"{crypto} already added ")
                popup = Popup(title=f'{crypto} already added',
                              content=Label(text=f"{crypto} was already in to your database! "),
                              size_hint=(0.7, 0.2))
                print(self.symbol)
                print(crypto_symbol)
                popup.open()

            elif crypto_symbol in self.symbol:
                print(f"{crypto} already added ")
                popup = Popup(title=f'{crypto} already added',
                              content=Label(
                                  text=f"{crypto} was already in your database\n(Shares same symbol as! \"{crypto_symbol}\") "),
                              size_hint=(0.7, 0.2))
                popup.open()
                print(self.symbol)
                print(crypto_symbol)
            elif len(coin_data) == 0:
                print(f"{crypto_symbol} not an available coin")
                popup = Popup(title=f'{crypto} not valid',
                              content=Label(
                                  text=f"{crypto} was not found as a currency in the coingecko database"),
                              size_hint=(0.7, 0.2))
                popup.open()
            else:

                print(f"{crypto}, {crypto_symbol}, {crypto_cost}")
                self.user_crypto_name.append(crypto)
                self.purchase_price.append(coin_data[f"{crypto}"]["usd"])
                #self.lastPrice.append(crypto_cost)
                self.symbol.append(crypto_symbol.upper())
                popup = Popup(title=f'{crypto} added successfully',
                              content=Label(text=f"{crypto} was added to your database "),
                              size_hint=(0.7, 0.2))
                popup.open()
                print(self.symbol)
                print(crypto_symbol)
                self.user_crypto_entry += f"-{crypto_symbol}-"

    def remove_crypto(self):
        crypto_input = self.root.ids.crypto_input_delete.text.upper()
        if crypto_input in self.user_portfolio_entry:
            popup = Popup(title=f'{crypto_input} wasn\'t removed',
                          content=Label(
                              text=f"{crypto_input} could not be removed from your portfolio\n({crypto_input} is an entry in your portfolio)"),
                          size_hint=(0.8, 0.2))
            popup.open()

        elif crypto_input in self.symbol:
            popup = Popup(title=f'{crypto_input} removed',
                          content=Label(
                              text=f"{crypto_input} was removed from your account"),
                          size_hint=(0.7, 0.2))
            popup.open()
            delete_index = self.symbol.index(crypto_input)
            print(delete_index)
            del self.symbol[delete_index]
            del self.purchase_price[delete_index]
            #del self.lastPrice[delete_index]
            del self.user_crypto_name[delete_index]
            print(crypto_input)


            i = 0
            snapshot = ""
            while i < len(self.symbol):
                snapshot += f" -{self.symbol[i]}- "
                i = i + 1
            self.user_crypto_entry = snapshot

    def add_portfolio_entry(self):
        crypto_quantity = self.root.ids.input_quantity.text
        crypto_symbol = self.root.ids.spinner_symbol.text.upper()


        if len(crypto_symbol) == 0:
            popup = Popup(title='Error',
                          content=Label(text="Please select a crypto symbol\n(if none found, add a new crytocurrency!)"),
                          size_hint=(0.7, 0.2))
            popup.open()
        elif len(crypto_quantity) == 0 or crypto_quantity == 0:
            popup = Popup(title='Error',
                          content=Label(text="please enter a valid quantity"),
                          size_hint=(0.7, 0.2))
            popup.open()


        elif crypto_symbol in self.user_portfolio_entry:
            print(f"{crypto_symbol} already added ")
            popup = Popup(title=f'{crypto_symbol} already added',
                          content=Label(text=f"{crypto_symbol} was already in your portfolio! "),
                          size_hint=(0.7, 0.2))
            print(self.symbol)
            print(crypto_symbol)
            popup.open()
        else:
            if self.get_purchase_date(crypto_symbol):

                popup = Popup(title=f'{crypto_symbol} added',
                              content=Label(text=f"{crypto_symbol} was to your Portfolio :)"),
                              size_hint=(0.7, 0.2))
                popup.open()
                self.quantity.append(int(crypto_quantity))
                self.user_portfolio_entry.append(crypto_symbol)
                print(self.currentSize)
                print(len(self.user_portfolio_entry))


    def get_purchase_date(self,crypto_symbol):

        try:
            day = int(self.root.ids.spinner_day.text)
            month = int(self.root.ids.spinner_month.text)
            year = int(self.root.ids.spinner_year.text)
            valid_date = True

            purchase_date = f"{day}-{month}-{year}"
            if purchase_date !=today:
                self.update_purchase_price(crypto_symbol,purchase_date)

            print(purchase_date)
            self.dates.append(purchase_date)
            print(self.dates)



            return valid_date
        except ValueError:
            popup = Popup(title=f'invalid date',
                          content=Label(text="Please enter a valid date Within past 365 days"),
                          size_hint=(0.7, 0.2))
            popup.open()







    def load_temp_data(self):
        i = 0
        while i < len(self.symbol):
            self.user_crypto_entry += f" -{self.symbol[i]}- "
            i = i + 1


def main():
    try:
        app = PortfolioApp()
        app.load_temp_data()
        app.run()

    except SQLAlchemyError as exception:
        print('Database connection failed!', file=stderr)
        print(f'Cause: {exception}', file=stderr)
        exit(1)


if __name__ == '__main__':
    main()
