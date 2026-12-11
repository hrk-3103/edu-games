
import os
import sys
import csv
import time
import random
import platform
import socket
import traceback
from datetime import datetime, timedelta, timezone
from functools import wraps
from collections import deque

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from cryptography.fernet import Fernet
from sqlalchemy import func

# Local imports
from models import db, User, Question, Score, Achievement
from achievements_lib import ACHIEVEMENT_DEFINITIONS, ACHIEVEMENT_MAP

# Try importing psutil for admin stats
try:
    import psutil
except ImportError:
    psutil = None

# --- CONFIGURATION ---

# Absolute Path to DB
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, 'edugames.db')
DATA_DIR = os.path.join(BASE_DIR, 'data')

app = Flask(__name__)
app.debug = True
app.secret_key = 'edugames_secret_key_change_me'

# Database Config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + DB_PATH
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize DB
db.init_app(app)

# Encryption Setup
KEY_FILE = 'secret.key'
ENCRYPTION_KEY = None

if os.path.exists(KEY_FILE):
    with open(KEY_FILE, 'rb') as kf:
        ENCRYPTION_KEY = kf.read()
else:
    print("WARNING: secret.key not found. Generating ephemeral key (DB passwords will fail).")
    ENCRYPTION_KEY = Fernet.generate_key()

cipher_suite = Fernet(ENCRYPTION_KEY)

# Ensure tables exist
with app.app_context():
    db.create_all()

# --- LOGGING & MIDDLEWARE ---

# Console Capture Buffer associated with Admin Panel
CONSOLE_LOGS = deque(maxlen=1000)

class LogCapture:
    def __init__(self, original_stream):
        self.original_stream = original_stream

    def write(self, data):
        if self.original_stream:
            try:
                self.original_stream.write(data)
                self.original_stream.flush()
            except: pass
        if data:
            CONSOLE_LOGS.append(data)

    def flush(self):
        if self.original_stream:
            try: self.original_stream.flush()
            except: pass

# Redirect Streams
if not isinstance(sys.stdout, LogCapture):
    sys.stdout = LogCapture(sys.stdout)
if not isinstance(sys.stderr, LogCapture):
    sys.stderr = LogCapture(sys.stderr)

# Global 500 Handler
@app.errorhandler(500)
def handle_500(e):
    error_msg = f"{datetime.now()} - 500 ERROR: {str(e)}\n{traceback.format_exc()}\n"
    print(error_msg)
    # UTF-8 SAFE write
    try:
        with open("global_error.log", "a", encoding="utf-8") as f:
            f.write(error_msg)
    except:
        pass # Fallback if FS fails
    return "Internal Server Error. Please check global_error.log", 500

# Auth Decorators
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            return "Access Denied: Admins only.", 403
        return f(*args, **kwargs)
    return decorated_function

# Activity Tracking Helper
def get_activity_name(endpoint):
    mapping = {
        'index': 'Browsing Home',
        'dashboard': 'On Dashboard',
        'game_iq': 'Playing IQ Challenge',
        'game_word': 'Playing Word Quiz',
        'game_crossword': 'Solving Crossword',
        'game_memory': 'Playing Memory Match',
        'game_typer': 'Speed Typer',
        'game_binary': 'Binary Blitz',
        'game_output': 'Predicting Output',
        'leaderboard': 'Checking Scores',
        'admin_panel': 'Admin Control',
        'login': 'Logging In',
        'register': 'Registering',
        'logout': 'Logging Out'
    }
    return mapping.get(endpoint, 'Browsing App')

@app.before_request
def update_last_seen():
    if 'user' in session and request.endpoint and 'static' not in request.endpoint:
        try:
            user = User.query.filter_by(username=session['user']).first()
            if user:
                user.last_seen = datetime.now(timezone.utc)
                user.activity_status = get_activity_name(request.endpoint)
                session['role'] = user.role
                session['theme'] = user.theme
                db.session.commit()
        except:
            db.session.rollback()

# --- HELPERS ---

def get_current_user():
    return User.query.filter_by(username=session.get('user')).first()

@app.context_processor
def inject_user():
    return dict(current_user=get_current_user())

def update_score_db(user, game_type, points, is_replace=False):
    if not user: return
    score_entry = Score.query.filter_by(user_id=user.id, game_type=game_type).first()
    if not score_entry:
        score_entry = Score(user_id=user.id, game_type=game_type, score=0)
        db.session.add(score_entry)
    
    if is_replace:
        if points > score_entry.score:
            score_entry.score = points
    else:
        score_entry.score += points
    
    score_entry.updated_at = datetime.now()
    db.session.commit()

def check_achievements(user, game_type=None, game_score=0):
    if not user: return []
    newly_unlocked = []
    existing_ids = {a.achievement_id for a in user.achievements}

    for ach_def in ACHIEVEMENT_DEFINITIONS:
        if ach_def.id in existing_ids:
            continue
            
        if ach_def.condition(user, game_type, game_score):
            new_ach = Achievement(
                user_id=user.id, 
                achievement_id=ach_def.id, 
                achievement_name=ach_def.title
            )
            db.session.add(new_ach)
            newly_unlocked.append(ach_def.title)
    
    if newly_unlocked:
        db.session.commit()
    return newly_unlocked

def get_leaderboard_data(game_type, limit=5):
    scores = Score.query.filter_by(game_type=game_type).order_by(Score.score.desc()).limit(limit).all()
    return [{'username': s.user.username if s.user else "Unknown", 'score': s.score} for s in scores]

def load_game_data(filename, limit=20):
    filepath = os.path.join(DATA_DIR, filename)
    if not os.path.exists(filepath): return []
    try:
        # UTF-8 SAFE load
        with open(filepath, 'r', encoding='utf-8') as f:
            data = list(csv.DictReader(f))
            if len(data) > limit: return random.sample(data, limit)
            random.shuffle(data)
            return data
    except Exception as e:
        print(f"Error loading {filename}: {e}"); return []

# --- AUTH ROUTES ---

@app.route('/')
def home():
    if 'user' in session: return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user:
            try:
                decrypted_pw = cipher_suite.decrypt(user.password_encrypted.encode()).decode()
                if decrypted_pw == password:
                    session['user'] = user.username
                    session['role'] = user.role
                    return redirect(url_for('admin_panel')) if user.role == 'admin' else redirect(url_for('dashboard'))
            except: pass
            
        flash("Invalid credentials", "error")
        return render_template('login.html')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if User.query.filter_by(username=username).first():
            flash("Username already exists", "error")
            return render_template('register.html')
            
        encrypted_pw = cipher_suite.encrypt(password.encode()).decode()
        
        new_user = User(username=username, password_encrypted=encrypted_pw, role='user')
        db.session.add(new_user)
        db.session.commit()
        
        flash("Registration complete! Please login.", "success")
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/update_theme/<mode>')
@login_required
def update_theme(mode):
    if mode not in ['regular', 'dark']: mode = 'regular'
    user = get_current_user()
    if user:
        user.theme = mode
        db.session.commit()
        session['theme'] = mode
    return redirect(request.referrer or url_for('profile'))

@app.route('/refresh_session')
def refresh_session():
    if 'user' in session:
        user = User.query.filter_by(username=session['user']).first()
        if user:
            session['role'] = user.role
            return f"Session updated: {session['role']}"
    return redirect(url_for('login'))

# --- CORE ROUTES ---

@app.route('/dashboard')
@login_required
def dashboard():
    user = get_current_user()
    if not user: return redirect(url_for('logout'))
    
    # Leaderboards integration
    game_tops = {
        'iq_top': get_leaderboard_data('IQ Test', 3),
        'word_top': get_leaderboard_data('Word Quiz', 3),
        'cross_top': get_leaderboard_data('Crossword', 3),
        'memory_top': get_leaderboard_data('Memory Match', 3),
        'typer_top': get_leaderboard_data('Speed Typer', 3),
        'output_top': get_leaderboard_data('Output Oracle', 3),
        'binary_top': get_leaderboard_data('Binary Blitz', 3)
    }
    return render_template('dashboard.html', user=user.username, **game_tops)

@app.route('/profile')
@login_required
def profile():
    user = get_current_user()
    if not user: return redirect(url_for('logout'))
    
    scores_dict = {s.game_type: s for s in user.scores}
    
    # Last played
    last_played = 'Never'
    if user.scores:
        latest = max(user.scores, key=lambda s: s.updated_at or datetime.min)
        if latest.updated_at:
            last_played = latest.updated_at.strftime('%Y-%m-%d %H:%M')

    unlocked_map = {a.achievement_id: {'date': a.unlocked_at.strftime('%Y-%m-%d')} for a in user.achievements}

    user_stats = {
        'iq_best': scores_dict.get('IQ Test').score if 'IQ Test' in scores_dict else 0,
        'word_total': scores_dict.get('Word Quiz').score if 'Word Quiz' in scores_dict else 0,
        'cross_total': scores_dict.get('Crossword').score if 'Crossword' in scores_dict else 0,
        'last_played': last_played
    }

    # Skill Radar
    skills = {"Logic": 0, "Word": 0, "Memory": 0, "Coding": 0}
    for gtype, s in scores_dict.items():
        if gtype == 'IQ Test': skills['Logic'] += s.score
        elif gtype in ['Word Quiz', 'Crossword']: skills['Word'] += s.score
        elif gtype == 'Memory Match': skills['Memory'] += s.score
        elif gtype in ['Speed Typer', 'Output Oracle', 'Binary Blitz']: skills['Coding'] += s.score
    
    return render_template('profile.html', 
                           user=user.username,
                           skill_data=skills, 
                           user_stats=user_stats, 
                           unlocked_map=unlocked_map,
                           all_achievements=ACHIEVEMENT_DEFINITIONS)

@app.route('/leaderboards')
@login_required
def view_leaderboards():
    user = get_current_user()
    game_types = ['IQ Test', 'Word Quiz', 'Crossword', 'Memory Match', 'Speed Typer', 'Binary Blitz', 'Output Oracle']
    leaderboards = {gt: get_leaderboard_data(gt) for gt in game_types}
    return render_template('leaderboards_full.html', user=user.username, leaderboards=leaderboards)


# --- GAME ROUTES ---

@app.route('/game/iq', methods=['GET', 'POST'])
@login_required
def game_iq():
    all_questions = Question.query.filter_by(category='iq').all()
    if not all_questions: 
        return render_template('game_iq.html', questions=[], error="No questions available.")

    if request.method == 'POST':
        score = 0
        detailed_results = []
        
        for q in all_questions:
            user_opt = request.form.get(f'q{q.id}')
            if not user_opt: continue
            
            # Key/Value Resolution for clean grading
            def resolve_key(question):
                ans = str(question.answer).strip().lower()
                mapping = {'option_a':'option_a','option_b':'option_b','option_c':'option_c','option_d':'option_d',
                           'a':'option_a','b':'option_b','c':'option_c','d':'option_d'}
                if ans in mapping: return mapping[ans]
                if str(question.option_a).strip().lower() == ans: return 'option_a'
                if str(question.option_b).strip().lower() == ans: return 'option_b'
                if str(question.option_c).strip().lower() == ans: return 'option_c'
                if str(question.option_d).strip().lower() == ans: return 'option_d'
                return None

            correct_key = resolve_key(q)
            user_text = getattr(q, user_opt, "Unknown")
            correct_text = getattr(q, correct_key, "Unknown") if correct_key else "Unknown"

            is_correct = (user_opt == correct_key) or \
                         (str(user_text).strip().lower() == str(correct_text).strip().lower()) or \
                         (str(user_text).strip().lower() == str(q.answer).strip().lower())
            
            if is_correct: score += 1
            detailed_results.append({
                'question': q.question_text,
                'user_answer': user_text,
                'correct_answer': correct_text,
                'is_correct': is_correct
            })
        
        final_score = score * 10 
        user = get_current_user()
        update_score_db(user, 'IQ Test', final_score, is_replace=False)
        unlocked = check_achievements(user, 'IQ Test', final_score)
        
        return render_template('leaderboard.html', user=user.username, score=final_score, 
                               game='IQ Test', achievements=unlocked, 
                               leaderboard=get_leaderboard_data('IQ Test'), game_type='IQ Test',
                               detailed_results=detailed_results)

    # Deck Logic
    iq_deck = session.get('iq_deck', [])
    if len(iq_deck) < 10:
        all_ids = [q.id for q in all_questions]
        random.shuffle(all_ids)
        session['iq_deck'] = all_ids[:100]
        iq_deck = session['iq_deck']

    draw_ids = iq_deck[:10]
    session['iq_deck'] = iq_deck[10:]
    
    q_map = {q.id: q for q in all_questions}
    display_questions = [q_map[qid] for qid in draw_ids if qid in q_map]
    
    return render_template('game_iq.html', questions=display_questions)

@app.route('/game/word', methods=['GET', 'POST'])
@login_required
def game_word():
    try:
        if 'word_deck' not in session or not session['word_deck']:
            all_q = Question.query.filter_by(category='word').all()
            if not all_q: return "No questions available."
            # Select 10 random IDs
            deck = random.sample([q.id for q in all_q], min(10, len(all_q)))
            session['word_deck'] = deck
            session['word_q_index'] = 0
            session['word_score'] = 0

        deck, idx = session['word_deck'], session['word_q_index']

        if idx >= len(deck):
            final_score = session.get('word_score', 0)
            user = get_current_user()
            update_score_db(user, 'Word Quiz', final_score, is_replace=False)
            check_achievements(user, 'Word Quiz', final_score)
            session.pop('word_deck', None); session.pop('word_q_index', None)
            return redirect(url_for('game_result', game_slug='word'))
            
        current = Question.query.get(deck[idx])
        if not current: raise ValueError("Question not found")
            
        if request.method == 'POST':
            guess = request.form.get('guess', '').strip().lower()
            if guess == current.answer.lower():
                session['word_score'] += 10
                session['word_q_index'] += 1
                return redirect(url_for('game_word'))
            
            # Wrong Answer Logic: Show Popup & Skip
            flash(current.answer, "wrong_answer_modal")
            session['word_q_index'] += 1
            return redirect(url_for('game_word'))

        # Scramble for GET
        sw_list = list(current.answer.upper())
        random.shuffle(sw_list)
        # Ensure different if possible
        if len(sw_list) > 1 and len(set(sw_list)) > 1:
            while "".join(sw_list) == current.answer.upper():
                random.shuffle(sw_list)
        scrambled = " ".join(sw_list)

        return render_template('game_word.html', hint=current.hint, question_num=idx,
                               total_questions=len(deck), current_score=session.get('word_score', 0),
                               scrambled_word=scrambled)
    except Exception as e:
        print(f"Error in game_word: {e}")
        session.pop('word_deck', None); session.pop('word_q_index', None); session.pop('word_score', None)
        return redirect(url_for('dashboard'))

@app.route('/game/crossword')
@login_required
def game_crossword():
    from crossword_data import generate_crossword
    
    # Generate new puzzle
    cw_data = generate_crossword()
    
    # Store in session for validation
    session['cw_solution'] = cw_data
    
    return render_template('game_crossword.html', 
                           grid=cw_data['solution_grid'], 
                           clues=cw_data['words'], 
                           grid_size=cw_data['grid_size'])

@app.route('/game/crossword/check', methods=['POST'])
@login_required
def check_crossword():
    cw_data = session.get('cw_solution')
    if not cw_data:
        return jsonify({'error': 'Session expired, please reload'}), 400
        
    data = request.get_json(silent=True) or {}
    user_answers = data.get('answers', {})
    score, results, correct_count = 0, {}, 0
    
    for word_def in cw_data['words']:
        wid = str(word_def['id'])
        correct_word = word_def['word'].upper()
        user_guess = user_answers.get(wid, '').upper().strip()
        is_correct = (user_guess == correct_word)
        results[wid] = is_correct
        if is_correct:
            score += len(correct_word) * 10
            correct_count += 1
            
    user = get_current_user()
    update_score_db(user, 'Crossword', score, is_replace=False)
    unlocked = check_achievements(user, 'Crossword', score)
    
    return jsonify({'results': results, 'score': score, 'perfect': correct_count == len(cw_data['words']), 'unlocked': unlocked})

@app.route('/game/memory', methods=['GET', 'POST'])
@login_required
def game_memory():
    if request.method == 'POST':
        data = request.get_json(silent=True) or {}
        score = data.get('score', 0)
        user = get_current_user()
        update_score_db(user, 'Memory Match', score, is_replace=False) 
        check_achievements(user, 'Memory Match', score)
        return jsonify({'success': True})
    
    raw_data = load_game_data('memory.csv', limit=8)
    game_data = [{'id': row['id'], 'text': row['card_a'], 'pair': row['card_b']} for row in raw_data]
    return render_template('game_memory.html', data=game_data)

@app.route('/game/typer', methods=['GET', 'POST'])
@login_required
def game_typer():
    if request.method == 'POST':
        data = request.get_json(silent=True) or {}
        score = data.get('score', 0)
        user = get_current_user()
        update_score_db(user, 'Speed Typer', score, is_replace=False)
        check_achievements(user, 'Speed Typer', score)
        return jsonify({'success': True})
        
    raw_data = load_game_data('typer.csv', limit=50)
    words_list = [row['word'] for row in raw_data]
    return render_template('game_typer.html', data=words_list)

@app.route('/game/binary', methods=['GET', 'POST'])
@login_required
def game_binary():
    if request.method == 'POST':
        data = request.get_json(silent=True) or {}
        score = data.get('score', 0)
        user = get_current_user()
        update_score_db(user, 'Binary Blitz', score, is_replace=False)
        check_achievements(user, 'Binary Blitz', score)
        return jsonify({'success': True})
    return render_template('game_binary.html')

@app.route('/game/output', methods=['GET', 'POST'])
@login_required
def game_output():
    if request.method == 'POST':
        data = request.get_json(silent=True) or {}
        score = data.get('score', 0)
        user = get_current_user()
        update_score_db(user, 'Output Oracle', score, is_replace=False)
        check_achievements(user, 'Output Oracle', score)
        return jsonify({'success': True})
    
    raw_data = load_game_data('output_quest.csv', limit=10)
    return render_template('game_output.html', data=raw_data)

@app.route('/game/result/<game_slug>')
@login_required
def game_result(game_slug):
    slug_map = {'iq': 'IQ Test', 'word': 'Word Quiz', 'crossword': 'Crossword', 
                'output': 'Output Oracle', 'binary': 'Binary Blitz', 
                'memory': 'Memory Match', 'typer': 'Speed Typer'}
    game_type = slug_map.get(game_slug)
    if not game_type: return redirect(url_for('dashboard'))
    
    user = get_current_user()
    score_obj = Score.query.filter_by(user_id=user.id, game_type=game_type).first()
    return render_template('leaderboard.html', user=user.username, score=score_obj.score if score_obj else 0, 
                           game=game_type, game_type=game_type, leaderboard=get_leaderboard_data(game_type), achievements=[])

# --- ADMIN ROUTES ---

@app.route('/admin')
@admin_required
def admin_panel():
    users = User.query.all()
    user_data = {}
    for u in users:
        try: pw = cipher_suite.decrypt(u.password_encrypted.encode()).decode()
        except: pw = "ERROR_DECRYPT"
        user_data[u.username] = {
            'password': pw, 'id': u.id,
            'achievements': [a.achievement_id for a in u.achievements]
        }
    
    db_file = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
    db_size = round(os.path.getsize(db_file) / (1024 * 1024), 2) if os.path.exists(db_file) else 0


    # Calculate Game Popularity
    scores = db.session.query(Score.game_type, func.count(Score.id)).group_by(Score.game_type).all()
    # Normalize data for chart
    labels = [s[0] for s in scores if s[0]]
    data = [s[1] for s in scores if s[0]]
    
    # If no data, provide placeholders to prevent empty chart error
    if not labels:
        labels = ['No Data']
        data = [1]

    # Helper to convert model to dict
    def model_to_list(query_result):
        if not query_result: return []
        return [{c.name: getattr(row, c.name) for c in row.__table__.columns} for row in query_result]

    db_tables = {
        'Users': model_to_list(User.query.all()),
        'Questions': model_to_list(Question.query.all()),
        'Scores': model_to_list(Score.query.all()),
        'Achievements': model_to_list(Achievement.query.all())
    }

    return render_template('admin.html', user_data=user_data,
                           admins=User.query.filter_by(role='admin').all(),
                           sys_info={'db_size': f"{db_size} MB", 'os': platform.system()},
                           db_tables=db_tables,
                           active_users=[],
                           all_achievements=ACHIEVEMENT_MAP,
                           iq_count=Question.query.filter_by(category='iq').count(),
                           word_count=Question.query.filter_by(category='word').count(),
                           game_stats={'labels': labels, 'data': data})

@app.route('/admin/logs')
@admin_required
def admin_logs():
    return jsonify({'logs': "".join(list(CONSOLE_LOGS))})

@app.route('/admin/delete_user/<username>')
@admin_required
def delete_user(username):
    if username == session['user']: return "Cannot delete yourself", 400
    u = User.query.filter_by(username=username).first()
    if u:
        db.session.delete(u)
        db.session.commit()
    return redirect(url_for('admin_panel'))

@app.route('/admin/update_score', methods=['POST'])
@admin_required
def admin_update_score():
    username = request.form.get('username')
    game_type = request.form.get('game_type')
    try:
        new_score = int(request.form.get('new_score'))
    except (ValueError, TypeError):
        return "Invalid Score", 400

    user = User.query.filter_by(username=username).first()
    if not user: return "User Not Found", 404

    update_score_db(user, game_type, new_score, is_replace=True)
    return redirect(url_for('admin_panel'))

@app.route('/admin/manage_achievement', methods=['POST'])
@admin_required
def admin_manage_achievement():
    username = request.form.get('username')
    ach_id = request.form.get('achievement_id')
    action = request.form.get('action') # 'grant' or 'revoke'
    
    user = User.query.filter_by(username=username).first()
    if not user: return "User Not Found", 404
    
    if action == 'grant':
        if not any(a.achievement_id == ach_id for a in user.achievements):
            ach_def = ACHIEVEMENT_MAP.get(ach_id)
            if ach_def:
                new_ach = Achievement(user_id=user.id, achievement_id=ach_id, achievement_name=ach_def.title)
                db.session.add(new_ach)
                db.session.commit()
    elif action == 'revoke':
        Achievement.query.filter_by(user_id=user.id, achievement_id=ach_id).delete()
        db.session.commit()
        
    return redirect(url_for('admin_panel'))

@app.route('/admin/add_iq', methods=['POST'])
@admin_required
def admin_add_iq():
    q_text = request.form.get('question')
    opts = {
        'option_a': request.form.get('option_a'),
        'option_b': request.form.get('option_b'),
        'option_c': request.form.get('option_c'),
        'option_d': request.form.get('option_d')
    }
    ans = request.form.get('answer')
    
    new_q = Question(category='iq', question_text=q_text, answer=ans, **opts)
    db.session.add(new_q)
    db.session.commit()
    return redirect(url_for('admin_panel'))

@app.route('/admin/add_word', methods=['POST'])
@admin_required
def admin_add_word():
    word = request.form.get('word')
    hint = request.form.get('hint')
    
    new_q = Question(category='word', answer=word, hint=hint)
    db.session.add(new_q)
    db.session.commit()
    return redirect(url_for('admin_panel'))

@app.route('/admin/add_crossword', methods=['POST'])
@admin_required
def admin_add_crossword():
    riddle = request.form.get('riddle')
    answer = request.form.get('answer')
    
    new_q = Question(category='crossword', question_text=riddle, answer=answer)
    db.session.add(new_q)
    db.session.commit()
    return redirect(url_for('admin_panel'))

@app.route('/admin/add_admin', methods=['POST'])
@admin_required
def admin_add_admin():
    username = request.form.get('username')
    password = request.form.get('password')
    
    if User.query.filter_by(username=username).first():
        return "User already exists", 400
        
    encrypted_pw = cipher_suite.encrypt(password.encode()).decode()
    new_admin = User(username=username, password_encrypted=encrypted_pw, role='admin')
    db.session.add(new_admin)
    db.session.commit()
    
    return redirect(url_for('admin_panel'))

@app.route('/admin/api/stats')
@admin_required
def admin_api_stats():
    if not psutil: return jsonify({'error': 'psutil not installed'})
    return jsonify({'cpu': psutil.cpu_percent(), 'ram': psutil.virtual_memory().percent})

if __name__ == '__main__':
    try:
        # Best effort to find the local IP that connects to the internet/network
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        host_ip = s.getsockname()[0]
        s.close()
        print(f"\n{'='*50}")
        print(f" * GAME ACCESS: http://{host_ip}:5000")
        print(f"{'='*50}\n")
    except Exception:
        pass # Fallback to standard Flask output

    app.run(host='0.0.0.0', port=5000, debug=True)
