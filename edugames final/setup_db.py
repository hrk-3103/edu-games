import csv
import os
from datetime import datetime
from app import app
from models import db, User, Question, Score, Achievement
from cryptography.fernet import Fernet

# Initialize Fernet
with open('secret.key', 'rb') as key_file:
    key = key_file.read()
cipher_suite = Fernet(key)

DATA_DIR = 'data'

def migrate_data():
    """Migrate data from CSV to SQLite."""
    with app.app_context():
        # 1. Create Tables
        print("Creating tables...")
        db.create_all()

        # 2. Migrate Users (Encrypt Passwords)
        print("Migrating Users...")
        # Admins
        if os.path.exists(os.path.join(DATA_DIR, 'admins.csv')):
            with open(os.path.join(DATA_DIR, 'admins.csv'), 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if not User.query.filter_by(username=row['username']).first():
                        # Encrypt
                        pw_encrypted = cipher_suite.encrypt(row['password'].encode()).decode()
                        u = User(username=row['username'], password_encrypted=pw_encrypted, role='admin')
                        db.session.add(u)
        
        # Regular Users
        if os.path.exists(os.path.join(DATA_DIR, 'users.csv')):
            with open(os.path.join(DATA_DIR, 'users.csv'), 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if not User.query.filter_by(username=row['username']).first():
                        pw_encrypted = cipher_suite.encrypt(row['password'].encode()).decode()
                        u = User(username=row['username'], password_encrypted=pw_encrypted, role='user')
                        db.session.add(u)
        db.session.commit()

        # 3. Migrate Questions
        print("Migrating Questions...")
        # IQ
        if os.path.exists(os.path.join(DATA_DIR, 'iq_questions.csv')):
            with open(os.path.join(DATA_DIR, 'iq_questions.csv'), 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Check if question exists to avoid duplicates on re-run
                    exists = Question.query.filter_by(category='iq', question_text=row.get('question', row.get('Question'))).first()
                    if not exists:
                        q = Question(
                            category='iq',
                            question_text=row.get('question', row.get('Question')),
                            option_a=row.get('option a', row.get('option_a')),
                            option_b=row.get('option b', row.get('option_b')),
                            option_c=row.get('option c', row.get('option_c')),
                            option_d=row.get('option d', row.get('option_d')),
                            answer=row.get('answer', row.get('Answer'))
                        )
                        db.session.add(q)

        # Word
        if os.path.exists(os.path.join(DATA_DIR, 'word_questions.csv')):
            with open(os.path.join(DATA_DIR, 'word_questions.csv'), 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    exists = Question.query.filter_by(category='word', answer=row.get('Word', row.get('word'))).first()
                    if not exists:
                        q = Question(
                            category='word',
                            hint=row.get('Hint', row.get('hint')),
                            answer=row.get('Word', row.get('word'))
                        )
                        db.session.add(q)

        # Crossword
        if os.path.exists(os.path.join(DATA_DIR, 'crossword_questions.csv')):
            with open(os.path.join(DATA_DIR, 'crossword_questions.csv'), 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    for i in range(1, 6):
                        riddle_key = f'riddle_{i}'
                        answer_key = f'answer_{i}'
                        if row.get(riddle_key) and row.get(answer_key):
                            exists = Question.query.filter_by(category='crossword', question_text=row[riddle_key]).first()
                            if not exists:
                                q = Question(
                                    category='crossword',
                                    question_text=row[riddle_key],
                                    answer=row[answer_key]
                                )
                                db.session.add(q)
        db.session.commit()

        # 4. Migrate Scores (Leaderboard) - Optional if fresh start, but keeping logic
        print("Migrating Scores...")
        if os.path.exists(os.path.join(DATA_DIR, 'leaderboard.csv')):
            with open(os.path.join(DATA_DIR, 'leaderboard.csv'), 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    user = User.query.filter_by(username=row['username']).first()
                    if user:
                        # Simple check to avoid duplicates if re-running
                        # (Ideally check timestamp or score match, but simplified here)
                        s = Score.query.filter_by(user_id=user.id, game_type=row['game_type']).first()
                        if not s:
                            s = Score(
                                user_id=user.id,
                                game_type=row['game_type'],
                                score=int(row['score']),
                                updated_at=datetime.strptime(row['date'], "%Y-%m-%d %H:%M")
                            )
                            db.session.add(s)
        db.session.commit()

        # 5. Migrate Achievements
        print("Migrating Achievements...")
        if os.path.exists(os.path.join(DATA_DIR, 'achievements.csv')):
            with open(os.path.join(DATA_DIR, 'achievements.csv'), 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    user = User.query.filter_by(username=row['username']).first()
                    if user:
                        exists = Achievement.query.filter_by(user_id=user.id, achievement_id=row['achievement_id']).first()
                        if not exists:
                            a = Achievement(
                                user_id=user.id,
                                achievement_id=row['achievement_id'],
                                achievement_name=row['achievement_name'],
                                unlocked_at=datetime.strptime(row['date'], "%Y-%m-%d %H:%M")
                            )
                            db.session.add(a)
        db.session.commit()
        print("Migration Complete! SQLite database 'edugames.db' is ready.")

if __name__ == '__main__':
    # Ensure app is using sqlite
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///edugames.db'
    migrate_data()
