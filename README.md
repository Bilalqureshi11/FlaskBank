# FlaskBank 🏦

A simple banking web application built with Flask. Users can register, log in, deposit and withdraw money, transfer funds to other users, and view their transaction history — all with secure password handling.

## Features

- **User Authentication** — Register and log in securely using Flask-Login, with passwords hashed via bcrypt (never stored in plain text)
- **Deposit & Withdraw** — Add or remove funds from your account balance, with validation to prevent invalid or overdrawn transactions
- **Transfer Money** — Send money to another registered user by email, with balance checks and error handling
- **Transaction History** — View all past transactions on the dashboard, filterable by type (deposit, withdraw, sent, received)
- **Profile Management** — Update your username and change your password (requires current password verification)

## Tech Stack

- **Backend:** Python, Flask
- **Database:** SQLite with Flask-SQLAlchemy (ORM)
- **Authentication:** Flask-Login, bcrypt
- **Frontend:** HTML, Jinja2 templates, Bootstrap 5

## Project Structure

flaskbank/
├── app/
│ ├── init.py # App factory, extension setup
│ ├── extensions.py # Flask-SQLAlchemy & Flask-Login instances
│ ├── models.py # User and Transaction database models
│ ├── routes.py # All application routes and logic
│ └── templates/ # HTML templates (base, login, dashboard, etc.)
├── requirements.txt
└── run.py # Application entry point

## Getting Started

### Prerequisites
- Python 3.8+

### Installation

1. Clone the repository
```bash
   git clone https://github.com/Bilalqureshi11/flaskbank.git
   cd flaskbank
```

2. Install dependencies
```bash
   pip install -r requirements.txt
```

3. Run the application
```bash
   python run.py
```

4. Open your browser at `http://127.0.0.1:5000`

The SQLite database is created automatically on first run.

## How It Works

- Passwords are hashed with **bcrypt** before being stored — plain text passwords are never saved to the database.
- Each transaction is recorded with a type (`deposit`, `withdraw`, `transfer`, `received`) so the dashboard can display and filter history accurately.
- Transfers create two linked transaction records — one for the sender and one for the receiver — so both users see the correct entry on their dashboards.

## Future Improvements

- Add unit tests for core banking logic
- Email verification on signup
- Transaction receipts / PDF export
- Interest calculation on savings balance

## Author

**Bilal Qureshi**
[GitHub](https://github.com/Bilalqureshi11) · [LinkedIn](https://www.linkedin.com/in/bilal-qureshi-005000299)
