# Cycle Mate 💕

A stylish FastAPI-based web application for tracking menstruation cycles and calculating key phases(ovulation,fertile windows,and next period date).

## Tech Stack 

* **Backend:** Python,FastAPI 
* **Database & ORM:**SQLite,SQAlchemy
* **Authentification:** JWT (JSON Web Tokens) via 'python-jose' ,password hashing via 'passlib' (SHA256)
* **Frontend:**  HTML,CSS,Flatpickr(date picker)



## Screenshots
![main](3.png)
![register](4.png)
![login](5.png)




## Core Feautures

* **Full User Authentification:** Secure registration and login.Passwords are hashed and restored in database.
* **JWT Sessions in Cookies:** Automatic Session preservation using secure HttpOnly Cookies.Session persist even if the server restarts.
* **Cycle Calculator:** Dynamic predicition of the next period date,ovulation day and fertile window based on user inputs.
* **History tracking:** All entered cycles are linked to the specific user and saved in a relational SQLite database.
* **UI/UX:** Custom adaptive design featuring smooth flying background animations.

## Installation & Running App

1. Clone Repository
```bash
git clone [https://github.com/Daryamdev/cycle_mate.git](https://github.com/Daryamdev/cycle_mate.git)
cd cycle_mate
```
2. Setup and Run
```bash
#Create an enviroment(root folder)
python -m venv venv 
```
3. Activate
```bash
# On Windows
venv\Scripts\activate 
# On Linux/MacOS:
source venv\bin\activate 

#Install Dependencies
pip install -r requirements.txt

#Start the Server
uvicorn main:app --reload 

#Access the Application:
(http://127.0.0.1:8000/)
```

