from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='student') # 'admin' or 'student'
    
    issued_books = db.relationship('IssuedBook', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=True, default="Uncategorized")
    quantity = db.Column(db.Integer, nullable=False, default=0)
    
    issues = db.relationship('IssuedBook', backref='book', lazy=True)

class IssuedBook(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    issue_date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date)
    due_date = db.Column(db.Date, nullable=False)
    return_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(20), nullable=False, default='Issued') # 'Issued' or 'Returned'

    def __init__(self, **kwargs):
        super(IssuedBook, self).__init__(**kwargs)
        if hasattr(self, 'issue_date') and self.issue_date:
            if not getattr(self, 'due_date', None):
                self.due_date = self.issue_date + timedelta(days=14)
        elif not getattr(self, 'due_date', None):
            self.due_date = datetime.utcnow().date() + timedelta(days=14)
