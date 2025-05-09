# Soft161 Milestone 2 



## Apps and Installer
- Main
- Portfolio Tracker
- Crypto Watch List
- Installer

## Main App
The main app is the first app the usr will interact with and will sign in or create an account to view or create a portfolio or a watchlist for their crypto. this is also where the user will navigate to said apps

## Portfolio Tracker
The Portfolio Tracker app is where the user can input an existing crypto currency and add the amount of what their investing as a protfolio entry. after they can view their portfolio ans see if the value of their investment has increased or decreased

## Crypto Watchlist
The Crypto Watchlist allows users to:
Track selected cryptocurrencies.
Set price alerts (target prices).
See live updates if a cryptocurrency reaches a target price.
Organize and refresh their watchlist manually.

## Project Status

### In Progress
- Apps from milestone 1 have been added to app
- Apps from milestone 1 have milestone 2 specification implementation
- Main app has a GUI implemented and can navigate to screens (functionality for returning to main app needed for portfolio app).
- Coingecko API has connected to both apps
- Installer/Database need connection
- DataBase has been set up with connection to Mysql


## Installation/Running
- Before running the App or installer make sure your IDE is on a Python virtual environment that the installer can communicate with MySQL.


- Make sure kivy and sqlalchemy are imported into the IDE.
- Import pycoingecko using "pip install pycoingecko" in the projects terminal.
- Create a MySql Account; (remember your username and password).
- locate "user = UsersDatabase.construct_mysql_url(...)" in the files "main.py" and "installer.py" respectively, update the arguments with you username, password.
- In MySQL create a database with the name "users" for the database to be built in.
- Run the installer to create the database. When you run the installer you should have confirmation of the creation of the database; check your MySQL to confirm.
- Run main.py



**If running main.py results in "sqlalchemy.exc.DatabaseError" run...**

<ins> For Windows PowerShell: </ins>

```bash
mklink database.py ..\installer\database.py
```
<ins> For linux terminal: </ins>

```bash
ln -sf ../installer/database.py database.py
```
 ***Make sure to cd into the folder(s) that has the database.py issues*** 
## Authors 
Jayden, Kojo.T, Ammar, Mihn

