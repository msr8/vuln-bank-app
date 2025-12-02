import os
from flask import Flask, render_template, request, redirect, url_for, session, g, flash
from flask_sqlalchemy import SQLAlchemy
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import secrets



# --- App Initialization ---
app = Flask(__name__)

limiter = Limiter(
    get_remote_address,
    app = app,
)

# --- Configuration ---
app.config['SECRET_KEY'] = 'passw0rd'
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- Models (SQLAlchemy) ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)
    firstname = db.Column(db.String(100))
    lastname = db.Column(db.String(100))
    money = db.Column(db.Float, default=1000)
    messages = db.relationship('Messages', backref='user', lazy=True)

class Messages(db.Model):
    msg_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    amount = db.Column(db.Float, nullable=False)
    message = db.Column(db.String(500))
    sender = db.Column(db.String(120), nullable=False)
    recipient = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    sent_at = db.Column(db.DateTime, server_default=db.func.now())



# --- Routes ---

@app.route('/')
def index():
    """Renders the homepage."""
    return render_template('index.html', title="Home")

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Handles user registration."""
    if request.method == 'POST':
        email     = request.form['email']
        password  = request.form['password']
        firstname = request.form['firstname']
        lastname  = request.form['lastname']

        error = None
        # Check if email already exists
        if User.query.filter_by(email=email).first() is not None: error = 'Email already registered.'

        if error is None:
            # Create new user
            new_user = User(
                email=email,
                password=password,
                firstname=firstname,
                lastname=lastname
            )
            db.session.add(new_user)
            db.session.commit()
            
            session['user_id'] = new_user.id
            session['email'] = new_user.email
            return redirect(url_for('profile', id=new_user.id))

        flash(error, 'error')

    return render_template('register.html', title="Register")


'''
hydra -l test@gmail.com 127.0.0.1 -s 5000 http-post-form \
"/login:email=^USER^&password=^PASS^:Incorrect" \
-P ~/Documents/wordlists/rockyou.txt \
-I -t 64
'''
@app.route('/login', methods=['GET', 'POST'])
# @limiter.limit("5 per minute")
def login():
    """Handles user login."""
    if request.method == 'POST':
        email    = request.form['email']
        password = request.form['password']
        error = None

        user = User.query.filter_by(email=email).first()

        if user is None: error = 'Incorrect email'
        elif user.password != password: error = 'Incorrect password'

        if error is None:
            # Login successful, store user ID in the session
            session.clear()
            session['user_id'] = user.id
            session['email'] = user.email
            flash('Login successful!', 'success')
            return redirect(url_for('profile', id=user.id))
        
        flash(error, 'error')

    return render_template('login.html', title="Login")




@app.route('/profile')
def profile():
    user_id = request.args['id']

    # # Check if the logged-in user matches the requested profile
    # if 'user_id' not in session or str(session['user_id']) != str(user_id):
    #     flash('You are not authorized to view this profile.', 'error')
    #     return redirect(url_for('login'))

    # We fetch the user's data
    user = db.session.get(User, user_id)
    
    if user is None:
        flash('User not found. Please log in again.', 'error')
        return redirect(url_for('login'))

    return render_template('profile.html', title="Your Profile", user=user)



@app.route('/transfer')
def transfer():
    sender_email    = request.args['from']
    recipient_email = request.args['to']
    msg             = request.args.get('msg', 'No message sent')
    amount          = float(request.args['amount'])

    # # Check if the person initiating the transfer is the sender
    # if session['email'] != sender_email:
    #     flash('You are not the sender.', 'error')
    #     return redirect(url_for('profile', id=session['user_id']))

    sender = User.query.filter_by(email=sender_email).first()
    recipient = User.query.filter_by(email=recipient_email).first()

    if sender is None:
        flash('Sender not found.', 'error')
        return redirect(url_for('login'))

    if recipient is None:
        flash('Recipient not found.', 'error')
        return redirect(url_for('profile'), id=sender.id)

    if amount <= 0:
        flash('Transfer amount must be positive.', 'error')
        return redirect(url_for('profile'), id=sender.id)

    if sender.money < amount:
        flash('Insufficient funds for this transfer.', 'error')
        return redirect(url_for('profile'), id=sender.id)

    # Perform the transfer
    sender.money -= amount
    recipient.money += amount
    # Add the message
    new_message = Messages(
        amount=amount,
        message=msg,
        sender=sender.email,
        recipient=recipient.id
    )
    db.session.add(new_message)
    db.session.commit()

    flash(f'Successfully transferred ₹{amount} to {recipient.email}.', 'success')
    return redirect(url_for('profile', id=sender.id))



@app.route('/logout')
def logout():
    """Logs the user out by clearing the session."""
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('index'))

# --- Main execution ---
if __name__ == '__main__':
    # Create the database and tables if they don't exist
    with app.app_context():
        db.create_all()
    app.run(debug=False)
