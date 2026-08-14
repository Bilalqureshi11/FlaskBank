from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, login_required, logout_user, current_user
import bcrypt

from .models import User, Transaction
from .extensions import db, login_manager

main = Blueprint('main', __name__)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@main.route('/')
def home():
    return redirect(url_for('main.dashboard'))


@main.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash("Passwords do not match.")
            return redirect(url_for('main.register'))

        if User.query.filter_by(email=email).first():
            flash("Email already exists.")
            return redirect(url_for('main.register'))

        # Password ko plain text mein kabhi save nahi karte — hash karke store karo
        hashed_password = bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt()
        ).decode('utf-8')

        user = User(username=username, email=email, password=hashed_password)
        db.session.add(user)
        db.session.commit()

        login_user(user)
        return redirect(url_for('main.dashboard'))

    return render_template('register.html')


@main.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()

        # bcrypt.checkpw — entered password ko hashed password se compare karta hai
        if user and bcrypt.checkpw(
            password.encode('utf-8'),
            user.password.encode('utf-8')
        ):
            login_user(user)
            return redirect(url_for('main.dashboard'))

        flash("Invalid credentials.")

    return render_template('login.html')


@main.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.login'))


@main.route('/dashboard')
@login_required
def dashboard():
    # URL se ?type=deposit jaisi value read karta hai — filter ke liye
    filter_type = request.args.get('type')

    query = Transaction.query.filter_by(user_id=current_user.id)

    if filter_type and filter_type != 'all':
        query = query.filter(Transaction.type == filter_type)

    transactions = query.order_by(Transaction.timestamp.desc()).all()

    return render_template(
        'dashboard.html',
        transactions=transactions,
        balance=current_user.balance,
        filter_type=filter_type or 'all'
    )


@main.route('/deposit', methods=['GET', 'POST'])
@login_required
def deposit():
    if request.method == 'POST':
        amount = float(request.form['amount'])

        if amount <= 0:
            flash("Amount must be greater than 0.")
            return redirect(url_for('main.deposit'))

        current_user.balance += amount

        transaction = Transaction(
            amount=amount,
            type='deposit',
            user_id=current_user.id
        )

        db.session.add(transaction)
        db.session.commit()

        flash(f"Rs.{amount:.2f} deposited successfully!")
        return redirect(url_for('main.dashboard'))

    return render_template('deposit.html')


@main.route('/withdraw', methods=['GET', 'POST'])
@login_required
def withdraw():
    if request.method == 'POST':
        amount = float(request.form['amount'])

        if amount <= 0:
            flash("Amount must be greater than 0.")
            return redirect(url_for('main.withdraw'))

        if amount > current_user.balance:
            flash("Insufficient balance.")
            return redirect(url_for('main.withdraw'))

        current_user.balance -= amount

        transaction = Transaction(
            amount=amount,
            type='withdraw',
            user_id=current_user.id
        )

        db.session.add(transaction)
        db.session.commit()

        flash(f"Rs.{amount:.2f} withdrawn successfully!")
        return redirect(url_for('main.dashboard'))

    return render_template('withdraw.html')


@main.route('/transfer', methods=['GET', 'POST'])
@login_required
def transfer():
    if request.method == 'POST':
        email = request.form['email']
        amount = float(request.form['amount'])

        receiver = User.query.filter_by(email=email).first()

        if not receiver:
            flash("User not found.")
            return redirect(url_for('main.transfer'))

        if receiver.id == current_user.id:
            flash("You cannot transfer money to yourself.")
            return redirect(url_for('main.transfer'))

        if amount <= 0:
            flash("Invalid amount.")
            return redirect(url_for('main.transfer'))

        if amount > current_user.balance:
            flash("Insufficient balance.")
            return redirect(url_for('main.transfer'))

        current_user.balance -= amount
        receiver.balance += amount

        # Sender ke liye ek transaction, receiver ke liye ek — dono ke
        # dashboard par sahi entry dikhani hai
        sender_txn = Transaction(
            amount=amount,
            type='transfer',
            user_id=current_user.id,
            receiver_id=receiver.id
        )

        receiver_txn = Transaction(
            amount=amount,
            type='received',
            user_id=receiver.id,
            receiver_id=current_user.id
        )

        db.session.add(sender_txn)
        db.session.add(receiver_txn)
        db.session.commit()

        flash(f"Rs.{amount:.2f} transferred to {receiver.username} successfully!")
        return redirect(url_for('main.dashboard'))

    return render_template('transfer.html')


@main.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        # Profile page par do forms hain — action field se pata chalta hai
        # kaun sa form submit hua
        action = request.form.get('action')

        if action == 'update_username':
            new_username = request.form.get('username')

            if not new_username:
                flash("Username cannot be empty.")
                return redirect(url_for('main.profile'))

            current_user.username = new_username
            db.session.commit()

            flash("Username updated successfully!")
            return redirect(url_for('main.profile'))

        elif action == 'change_password':
            current_password = request.form.get('current_password')
            new_password = request.form.get('new_password')
            confirm_password = request.form.get('confirm_password')

            if not bcrypt.checkpw(
                current_password.encode('utf-8'),
                current_user.password.encode('utf-8')
            ):
                flash("Current password is incorrect.")
                return redirect(url_for('main.profile'))

            if new_password != confirm_password:
                flash("New passwords do not match.")
                return redirect(url_for('main.profile'))

            if len(new_password) < 6:
                flash("New password must be at least 6 characters.")
                return redirect(url_for('main.profile'))

            hashed = bcrypt.hashpw(
                new_password.encode('utf-8'),
                bcrypt.gensalt()
            ).decode('utf-8')

            current_user.password = hashed
            db.session.commit()

            flash("Password changed successfully!")
            return redirect(url_for('main.profile'))

    return render_template('profile.html')
