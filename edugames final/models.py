from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_encrypted = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='user')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Activity Tracking
    last_seen = db.Column(db.DateTime)
    activity_status = db.Column(db.String(100))
    
    # Customization
    theme = db.Column(db.String(20), default='regular') # 'regular' or 'dark'
    
    # Relationships
    scores = db.relationship('Score', backref='user', lazy=True, cascade="all, delete-orphan")
    achievements = db.relationship('Achievement', backref='user', lazy=True, cascade="all, delete-orphan")

    @property
    def total_score(self):
        return sum(s.score for s in self.scores)

    @property
    def level_info(self):
        xp = self.total_score
        # Leveling Curve: 0-200 (Lvl 1), 200-500 (Lvl 2), etc.
        # Formula: Level = roughly sqrt(XP / 100) + 1
        # Let's use tiers:
        tiers = [
            (0, 'Script Kiddie'),
            (200, 'Hello Worlder'),
            (500, 'Bug Hunter'),
            (1000, 'Code Ninja'),
            (2000, 'System Architect'),
            (5000, 'AI Overlord')
        ]
        
        current_level = 1
        title = tiers[0][1]
        next_xp = tiers[1][0]
        
        for i, (threshold, name) in enumerate(tiers):
            if xp >= threshold:
                current_level = i + 1
                title = name
                if i + 1 < len(tiers):
                    next_xp = tiers[i+1][0]
                else:
                    next_xp = xp * 1.5 # Cap
            else:
                break
                
        return {
            'level': current_level,
            'title': title,
            'current_xp': xp,
            'next_xp': next_xp,
            'progress': min(100, int((xp / next_xp) * 100)) if next_xp > 0 else 100
        }

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(20), nullable=False) # 'iq', 'word', 'crossword'
    
    # Shared Fields
    question_text = db.Column(db.Text) # IQ Question / Crossword Riddle
    answer = db.Column(db.String(255)) # IQ Option Key (option_a) / Word Answer / Cross Answer
    
    # IQ Specific
    option_a = db.Column(db.String(255))
    option_b = db.Column(db.String(255))
    option_c = db.Column(db.String(255))
    option_d = db.Column(db.String(255))
    
    # Word Specific
    hint = db.Column(db.Text)

class Score(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    game_type = db.Column(db.String(50), nullable=False)
    score = db.Column(db.Integer, default=0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)

class Achievement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    achievement_id = db.Column(db.String(50), nullable=False)
    achievement_name = db.Column(db.String(100))
    unlocked_at = db.Column(db.DateTime, default=datetime.utcnow)
