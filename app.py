from flask import Flask, session, render_template, request, redirect, url_for
from authentication import authentication
from ai import verify_photo
import os
from dotenv import load_dotenv
from missions import missions, load_user, save_user, check_streak, build_board, today_str, TYPE_NAMES

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "secret-key-needs-to-be-changed") # change secret key if importing from GitHub
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024 # 5mo pics max
app.register_blueprint(authentication)
app.register_blueprint(missions)

@app.route('/')
def index():
    return render_template("index.html")

@app.route('/dashboard')
def dashboard():
    if "email" not in session:
        return redirect(url_for('authentication.login'))
    user = load_user()
    check_streak(user)
    save_user(user)

    today = today_str()
    done_today = 0
    for mission in user["missions"]:
        if mission['done_date'] == today: # if there's a mission done today
            done_today += 1
    return render_template('dashboard.html', user=user, today=today, done_today=done_today,
                           type_names=TYPE_NAMES, board=build_board(user))

@app.errorhandler(413) #just so that when a file is too heavy, the error message is cleanly printed
def file_too_large(error):
    flash("Picture is too heavy (5Mb max.).", "error")
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True)
