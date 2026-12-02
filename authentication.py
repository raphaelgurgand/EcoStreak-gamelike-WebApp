import json     #formatted
import re       #regexp
import uuid     #so that users have all a unique id
import bcrypt   #to crypt password
import os       #to access files and folders
from flask import Blueprint, request, jsonify, render_template, session, redirect, url_for# flask

authentication = Blueprint('authentication', __name__)
USER_DIR = "resources/users"

def user_path(email):
    return os.path.join(USER_DIR, email + ".json") # returns user's json file

def verify_form(username, email, password, confirm): # returns "" if every information is correct, else it returns what's wrong
    if len(username) < 2 or len(username) > 40:
        return "Name has to contain between 2 and 40 characters."
    if not re.fullmatch(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email):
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
        os.makedirs(USER_DIR, exist_ok =True) # creates the directory if it doesn't exist
        with open(user_path(email), "w") as f:
            json.dump({"username": username, "email": email, "password": hashed_password}, f)
        session['username'] = username
        session['email'] = email
        return redirect(url_for('dashboard'))

@authentication.route('/logout', methods=['GET'])
def logout():
    session.clear()
    return redirect(url_for('index'))

@authentication.route('/login', methods=['POST'])
def login():
    data = request.json
    data['password'] = bcrypt.hashpw(data['password'].encode(), bcrypt.gensalt())