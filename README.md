# 📚 Library Management System

A full-featured professional Library Management System built using Python, Flask, SQLite, and Bootstrap 5. It includes separate dashboards and features for administrators and students.

## ✨ Features

**For Admins:**
- Dashboard with total books, student, and issued book statistics.
- Manage Books (Add / Edit / Delete titles and quantities).
- View all currently issued library books.
- Mark issued books as Returned.

**For Students:**
- View the catalog of available library books with current stock statuses.
- Issue available books (Prevents duplicate issuing of the same unreturned book).
- View "My Books" interface to track return dates and statuses.
- Highlighted Overdue warnings.
- Return books easily.

## 🛠 Tech Stack

- **Backend:** Python 3.11+, Flask Web Framework
- **Database:** SQLite (using Flask-SQLAlchemy)
- **Security:** Flask-Login, Werkzeug Security (Password Hashing)
- **Frontend UI:** HTML5, CSS3, Bootstrap 5 (CDN)

---

## 🚀 Installation & Setup

Follow these steps to securely set up and run the Library Management System on your local machine.

### 1. Clone the repository
First, clone this project (or download the ZIP and extract it), and navigate into the main directory in your terminal:
```bash
git clone https://github.com/your-username/library-management-system.git
cd library-management-system
```

### 2. Create a Virtual Environment Structure
It's recommended to run Python projects in isolated environments.
```bash
# Using Mac / Linux
python3 -m venv venv
source venv/bin/activate

# Using Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Install Required Dependencies
Once your virtual environment is activated, install everything listed in the `requirements.txt` file by running:
```bash
pip install -r requirements.txt
```

### 4. Initialize Database & Run the Project 
Start the Flask application server. The database (`database.db`) will be automatically created upon the first launch!
```bash
python app.py
```

### 5. Access the Platform
Open your favorite web browser and navigate to:
👉 **[http://127.0.0.1:5001](http://127.0.0.1:5001)**

*Register a new account (You can choose the Role as either "Admin" or "Student") to get started.*

## 📁 Project Structure

```text
library-management-system/
│
├── app.py                  # Core backend routing logic and setup
├── config.py               # Application configurations (Secret Keys)
├── models.py               # Database schemas (User, Book, IssuedBook)
├── requirements.txt        # Required PyPI packages 
├── database.db             # Auto-generated SQLite Database 
│
├── templates/              # HTML Frontend Templates
│   ├── base.html           # Master Layout Template 
│   ├── login.html
│   ├── register.html
│   ├── admin_dashboard.html
│   ├── view_books.html
│   ├── student_dashboard.html
│   └── my_books.html
│   ...
│
└── static/                 
    └── css/style.css       # Custom styles configuration
```
