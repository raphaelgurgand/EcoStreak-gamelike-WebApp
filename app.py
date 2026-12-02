from flask import Flask, session, render_template, request, redirect, url_for
from authentication import authentication
app = Flask(__name__)
app.secret_key = "change-later"
app.register_blueprint(authentication)

@app.route('/')
def index():
    return render_template("index.html")

@app.route('/dashboard')
def dashboard():
    if "email" not in session:
        return redirect(url_for(authentication.login))
    return render_template("dashboard.html", username = session["username"])

if __name__ == '__main__':
    app.run(debug=True)
