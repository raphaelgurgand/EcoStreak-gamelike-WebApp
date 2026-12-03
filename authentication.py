import json     #formatted
import re       #regexp
import uuid     #so that users have all a unique id
import bcrypt   #to crypt password
import os       #to access files and folders
from flask import Blueprint, request, jsonify, render_template, session, redirect, url_for # flask

authentication = Blueprint('authentication', __name__)
USERS_DIR = "resources/users"
EMAIL_REGEX = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

def user_path(email):
    return os.path.join(USERS_DIR, email + ".json") # returns user's json file

def verify_form(username, email, password, confirm): # returns "" if every information is correct, else it returns what's wrong
    if len(username) < 2 or len(username) > 40:
        return "Name has to contain between 2 and 40 characters."
    if not re.fullmatch(EMAIL_REGEX, email):
        return "Wrong email format"
    if len(password) < 8:
        return "Password must be at least 8 characters long"
    if not any(c.isdigit() for c in password):
        return "Password must contain at least one number"
    if password != confirm:
        return "Passwords must match."
    return ""

@authentication.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower() # lower makes sure that two emails are the same (not case-sensitive)
        password = request.form.get('password', '')
        confirm = request.form.get('confirm', '')

        error = verify_form(username, email, password, confirm)
        if error == "" and os.path.exists(user_path(email)):
            return "An account with that email already exists."
        if error != "":
            return render_template('register.html', error=error, username=username, email=email), 400

        hashed_password = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode() # encoding is important!
        os.makedirs(USERS_DIR, exist_ok =True) # creates the directory if it doesn't exist
        with open(user_path(email), "w") as f:
            json.dump({"username": username, "email": email, "password": hashed_password}, f)
        session['username'] = username
        session['email'] = email
        return redirect(url_for('dashboard'))

@authentication.route('/logout', methods=['GET'])
def logout():
    session.clear()
    return redirect(url_for('index'))

@authentication.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')
    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '')
    error_message = "email or password is incorrect." #not saying wether the email exists or not
    if not re.fullmatch(EMAIL_REGEX, email) or not os.path.exists(user_path(email)): # making sure that the passed email is in format again, to prevent an attack
        return render_template("login.html", error=error_message, email=email), 401
    with open(user_path(email), "r") as f:
        user = json.load(f) # loading this file in JSON format
    if not bcrypt.checkpw(password.encode(), user["password"].encode()):
        return render_template("login.html", error=error_message, email=email), 401
    # if everything is good, get on with the session
    session["username"] = user["username"]
    session["email"] = user["email"]
    return redirect(url_for('dashboard'))



