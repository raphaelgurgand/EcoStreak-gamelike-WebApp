import datetime
import json
import os
from flask import Blueprint, request, redirect, url_for, session, flash
from authentication import user_path, USERS_DIR
from ai import verify_photo

missions = Blueprint('missions', __name__)

TYPE_NAMES = {"butts": "Butts", "bottles": "Bottles", "caps": "Caps", "other": "Other"}

DEFAULT_MISSIONS = [
    {"id": 1, "text": "Pick-up 10 cigarette butts", "type": "butts", "xp": 30, "done_date": None, "custom": False},
    {"id": 2, "text": "Pick-up 5 plastic bottles", "type": "bottles", "xp": 25, "done_date": None, "custom": False},
    {"id": 3, "text": "Pick-up 15 caps", "type": "caps", "xp": 20, "done_date": None, "custom": False},
]

def load_user():
    with open(user_path(session['email'])) as f:
        user = json.load(f)
    if 'missions' not in user:          # if it's their first time on the dashboard
        user['xp'] = 0
        user['streak'] = 0
        user['last_date'] = None
        user['next_id'] = 4
        user['missions'] = [dict(m) for m in DEFAULT_MISSIONS] #a list of dicts, every dict is a mission
    return user

def save_user(user):            # saves the user info
    with open(user_path(user['email']), "w") as f: # rewrites over everything in f
        json.dump(user, f)

def today_str():
    return datetime.date.today().isoformat()


def yesterday_str():
    return (datetime.date.today() - datetime.timedelta(days=1)).isoformat()

def check_streak(user):
    if user['last_date'] != today_str() and user['last_date'] != yesterday_str():
        user['streak'] = 0

def complete_mission(user, mission):
    mission['done_date'] = today_str()
    user['xp'] += mission['xp']
    if user['last_date'] != today_str():
        if user['last_date'] == yesterday_str():
            user['streak'] += 1
        else:
            user['streak'] = 1
        user['last_date'] = today_str()

def find_mission(user, mission_id):
    for mission in user['missions']:
        if mission['id'] == mission_id:
            return mission
    return None

def build_board(user):  # real leaderboard building (with all users for now)
    rows = []
    for filename in os.listdir(USERS_DIR):
        if not filename.endswith(".json"): # on mac, there can complications with file openings, making sure that the file is .json so it doesn't crash
            continue
        with open(os.path.join(USERS_DIR, filename)) as f:
            other = json.load(f)
        rows.append({"name": other['username'], "xp": other.get('xp', 0),
                     "is_me": other['email'] == user['email']})
    rows.sort(key=lambda row: row['xp'], reverse=True) # lambda's a mini function returning the xp of a row, so sort is only based on xp
    return rows

def check_goal_text(text):      #making sure the goal has the right form
    if len(text) < 3 or len(text) > 60:
        return "Goal has to contain between 3 and 60 characters."
    return ""

@missions.route('/dashboard/add', methods=['POST']) #add a new personalized mission
def add():
    if 'email' not in session:
        return redirect(url_for('authentication.login'))
    user = load_user()
    text = request.form.get('text', '').strip()
    mission_type = request.form.get('type', '')
    try:
        quantity = int(request.form.get('quantity', ''))
    except ValueError:
        quantity = 0

    error = check_goal_text(text)
    if error == "" and mission_type not in TYPE_NAMES:
        error = "invalid garbage type"
    if error == "" and quantity < 1 or quantity > 100:
        error = "quantity needs to be between 1 and 100"
    if error != "":
        flash(error, "error") # prints an error when the next page is loaded
        return redirect(url_for('dashboard'))

    user['missions'].append({"id": user['next_id'], "text": text, "type": mission_type,
                             "xp": quantity * 2, "done_date": None, "custom": True})
    user['next_id'] += 1
    save_user(user)
    flash("Goal added!", "success") # prints success when dashboard  reloaded
    return redirect(url_for('dashboard'))

@missions.route('/dashboard/<int:mission_id>/edit', methods= ['POST'])      # to edit a mission
def edit(mission_id):
    if 'email' not in session:
        return redirect(url_for('authentication.login'))
    user = load_user()
    mission = find_mission(user, mission_id)
    if mission is None or not mission['custom']:
        flash("Mission can't be modified", "error")
        return redirect(url_for('dashboard'))

    text = request.form.get('text', '').strip()
    error = check_goal_text(text)
    if error != "":
        flash(error, "error")
        return redirect(url_for('dashboard'))

    mission['text'] = text
    save_user(user)
    flash("Goal modified.", "success")
    return redirect(url_for('dashboard'))

@missions.route('/missions/<int:mission_id>/delete', methods=['POST'])
def delete(mission_id):
    if 'email' not in session:
        return redirect(url_for('authentication.login'))
    user = load_user()
    mission = find_mission(user, mission_id)
    if mission is None or not mission['custom']:
        flash("This goal can't be deleted.", "error")
        return redirect(url_for('dashboard'))

    user['missions'].remove(mission)
    save_user(user)
    flash("Goal deleted.", "success")
    return redirect(url_for('dashboard'))

@missions.route('/missions/<int:mission_id>/complete', methods=['POST']) #to mark a mission as completed
def complete(mission_id):
    if 'email' not in session:
        return redirect(url_for('authentication.login'))
    user = load_user()
    mission = find_mission(user, mission_id)
    if mission is None:
        flash("This mission doesn't exist.", "error")
        return redirect(url_for('dashboard'))
    if mission['done_date'] == today_str():
        flash("Mission already validated today.", "error")
        return redirect(url_for('dashboard'))

    photo = request.files.get('photo')
    if photo is None or photo.filename == "":
        flash("Please take a picture.", "error")
        return redirect(url_for('dashboard'))
    if not photo.mimetype.startswith("image/"):
        flash("The chosen file needs to be an image.", "error")
        return redirect(url_for('dashboard'))

    image_bytes = photo.read()
    is_valid, reason = verify_photo(
        image_bytes, photo.mimetype, mission['text'], TYPE_NAMES[mission['type']]
    )
    if not is_valid:
        flash("Photo rejected: " + reason, "error") # if the photo doesn't look right, it's rejected and sent as an error message
        return redirect(url_for('dashboard'))
    complete_mission(user, mission)
    save_user(user)
    flash("Picture verified! +" + str(mission['xp']) + " XP", "success")
    return redirect(url_for('dashboard'))



