from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from functools import wraps
from config import Config
from models import db, User, Book, IssuedBook
from datetime import datetime, timedelta

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('student_dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# --- Routes ---

@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('student_dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role') # 'admin' or 'student'
        
        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email address already exists', 'danger')
            return redirect(url_for('register'))
            
        new_user = User(name=name, email=email, role=role)
        new_user.set_password(password)
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful. Please log in.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user)
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid email or password', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    total_books = Book.query.count()
    total_students = User.query.filter_by(role='student').count()
    total_issued = IssuedBook.query.filter_by(status='Issued').count()
    return render_template('admin_dashboard.html', total_books=total_books, total_students=total_students, total_issued=total_issued)

@app.route('/admin/books')
@login_required
@admin_required
def view_books():
    search_query = request.args.get('search')
    if search_query:
        books = Book.query.filter(
            (Book.title.ilike(f'%{search_query}%')) | 
            (Book.author.ilike(f'%{search_query}%'))
        ).all()
    else:
        books = Book.query.all()
    return render_template('view_books.html', books=books, search_query=search_query)

@app.route('/admin/books/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_book():
    if request.method == 'POST':
        title = request.form.get('title')
        author = request.form.get('author')
        quantity = request.form.get('quantity')
        category = request.form.get('category') or 'Uncategorized'
        
        new_book = Book(title=title, author=author, category=category, quantity=int(quantity))
        db.session.add(new_book)
        db.session.commit()
        flash('Book added successfully.', 'success')
        return redirect(url_for('view_books'))
    return render_template('add_book.html')

@app.route('/admin/books/edit/<int:book_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_book(book_id):
    book = Book.query.get_or_404(book_id)
    if request.method == 'POST':
        book.title = request.form.get('title')
        book.author = request.form.get('author')
        book.category = request.form.get('category') or 'Uncategorized'
        book.quantity = int(request.form.get('quantity'))
        db.session.commit()
        flash('Book updated successfully.', 'success')
        return redirect(url_for('view_books'))
    return render_template('edit_book.html', book=book)

@app.route('/admin/books/delete/<int:book_id>', methods=['POST'])
@login_required
@admin_required
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)
    issues = IssuedBook.query.filter_by(book_id=book.id, status='Issued').count()
    if issues > 0:
        flash('Cannot delete book as it is currently issued.', 'danger')
    else:
        db.session.delete(book)
        db.session.commit()
        flash('Book deleted successfully.', 'success')
    return redirect(url_for('view_books'))

@app.route('/admin/issued', methods=['GET'])
@login_required
@admin_required
def issue_books():
    issued_records = IssuedBook.query.all()
    today = datetime.utcnow().date()
    return render_template('issue_books.html', issued_records=issued_records, today=today)

@app.route('/admin/return/<int:issue_id>', methods=['POST'])
@login_required
@admin_required
def admin_return_book(issue_id):
    issue = IssuedBook.query.get_or_404(issue_id)
    if issue.status == 'Issued':
        issue.status = 'Returned'
        issue.return_date = datetime.utcnow().date()
        issue.book.quantity += 1
        db.session.commit()
        flash('Book marked as returned.', 'success')
    return redirect(url_for('issue_books'))

@app.route('/student/dashboard')
@login_required
def student_dashboard():
    search_query = request.args.get('search')
    if search_query:
        books = Book.query.filter(
            (Book.title.ilike(f'%{search_query}%')) | 
            (Book.author.ilike(f'%{search_query}%'))
        ).all()
    else:
        books = Book.query.all()
    return render_template('student_dashboard.html', books=books, search_query=search_query)

@app.route('/student/issue/<int:book_id>', methods=['POST'])
@login_required
def issue_book(book_id):
    book = Book.query.get_or_404(book_id)
    
    if book.quantity <= 0:
        flash('Book is currently out of stock.', 'danger')
        return redirect(url_for('student_dashboard'))
        
    existing_issue = IssuedBook.query.filter_by(user_id=current_user.id, book_id=book.id, status='Issued').first()
    if existing_issue:
        flash('You have already issued this book. Please return it before issuing again.', 'warning')
        return redirect(url_for('student_dashboard'))
        
    new_issue = IssuedBook(user_id=current_user.id, book_id=book.id)
    book.quantity -= 1
    
    db.session.add(new_issue)
    db.session.commit()
    
    flash(f'Successfully issued "{book.title}". Due date is {new_issue.due_date.strftime("%Y-%m-%d")}.', 'success')
    return redirect(url_for('my_books'))

@app.route('/student/my_books')
@login_required
def my_books():
    issued_records = IssuedBook.query.filter_by(user_id=current_user.id).all()
    today = datetime.utcnow().date()
    return render_template('my_books.html', issued_records=issued_records, today=today)

@app.route('/student/return/<int:issue_id>', methods=['POST'])
@login_required
def return_book(issue_id):
    issue = IssuedBook.query.get_or_404(issue_id)
    
    if issue.user_id != current_user.id:
        flash('Unauthorized action.', 'danger')
        return redirect(url_for('my_books'))
        
    if issue.status == 'Issued':
        issue.status = 'Returned'
        issue.return_date = datetime.utcnow().date()
        issue.book.quantity += 1
        db.session.commit()
        flash('Book returned successfully.', 'success')
        
    return redirect(url_for('my_books'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5001)
