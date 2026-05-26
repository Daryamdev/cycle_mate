# 🩸 Cycle Mate

Cycle Mate is a production-ready web application for tracking and predicting menstrual cycles. No layout-breaking direct HTML execution here — everything runs in a synchronized server-client loop with strict state management.

Because periods suck. This makes them suck with ✨ style ✨ and solid engineering.

---

## 🚀 Key Features

* **Secure Authentication:** User registration and login utilizing synchronized cryptographic password hashing (`pbkdf2_sha256`) and dynamic JWT token generation.
* **Smart Route Protection:** Mid-flight cookie validation. The system acts as a strict gatekeeper — unauthorized requests or ghost cookies (from deleted databases) automatically purge tokens and redirect to registration.
* **Relational Database Architecture:** Data persistence via SQLite and SQLAlchemy, mapping strict One-to-Many relationships between Users and their Cycles (`owner_id` foreign keys).
* **Automated Cycle Forecasts:** Instant calculations of next period dates, ovulation days, and fertile windows based on personalized cycle history.

---

## 📸 Interface Preview

Here is a look inside the application architecture and UI:

### 1. Welcome & Access Gate
Users are greeted with a secure login and registration system. 
![Login Screen](1.png)

### 2. Main Dashboard & Calculator
Once authenticated, the dashboard unlocks the calendar, automated calculations, and user-specific logs. Note the absolute-positioned "Logout" anchor in the top-right corner for seamless session clearing.
![Dashboard Screen](2.png)

---

## 🛠️ Tech Stack

* **Backend:** Python (FastAPI)
* **Database & ORM:** SQLite, SQLAlchemy
* **Security:** Passlib (PBKDF2-SHA256), Python-Jose (JWT Tokens)
* **Frontend:** HTML5, CSS3, Jinja2 Templates
* **Server:** Uvicorn (StatReload ASGI)

---

## ⚙️ Quick Start (Local Setup)

Follow these steps to run the application on your local machine:
1. **Clone the repository:**
```bash
git clone https://github.com/Daryamdev/cycle_mate.git
cd cycle_mate
``` 
2. **Activate your Virtual Environment**
 # on Windows
    venv/Scripts/activate

3. **Install updated dependencies:**
   ```bash
   pip install -r requirements.txt

4. **Launch the ASGI Server**
    uvicorn main:app --reload

5. **Access the Application:**
   Open your browser and navigate strictly to: `[http://127.0.0.1:8000/](http://127.0.0.1:8000/)`

---

## 📜 Database Schema Brief

The application relies on two coupled models to ensure user data isolation:
* **User Model:** Stores unique emails and encrypted `hashed_password` strings.
* **Cycle Model:** Stores cycle parameters linked to a unique user through `owner_id = Column(Integer, ForeignKey("users.id"))`.

---

💬 *Say no to everything today. Just because.*