from datetime import datetime

class AchievementDef:
    def __init__(self, id, title, description, tier, icon, category, condition):
        self.id = id
        self.title = title
        self.description = description
        self.tier = tier # 'Bronze', 'Silver', 'Gold', 'Platinum'
        self.icon = icon
        self.category = category
        self.condition = condition # func(user, current_game, current_score) -> bool

# Condition Helpers
def check_total_score(user, game_type, threshold):
    # Sum scores from user.scores? 
    # Actually user.scores is a list of Score objects.
    # But currently Score is unique per game_type (one row per game_type per user).
    # See existing Logic: for s in user.scores...
    for s in user.scores:
        if s.game_type == game_type and s.score >= threshold:
            return True
    return False

def check_single_game_perfect(game_type, current_game, current_score):
    # IQ: Perfect is 100 points (10 q * 10 pts)
    if game_type == 'IQ Test' and current_game == 'IQ Test' and current_score >= 100:
        return True
    # Word/Crossword: Harder to define "Perfect" without knowing max possible.
    # We will assume logic handles thresholds.
    return False

# Definitions
ACHIEVEMENT_DEFINITIONS = [
    # --- IQ Achievements ---
    AchievementDef(
        id='iq_novice',
        title='IQ Novice',
        description='Reach a total score of 100 in IQ Test.',
        tier='Bronze',
        icon='🧠',
        category='IQ',
        condition=lambda u, g, s: check_total_score(u, 'IQ Test', 100)
    ),
    AchievementDef(
        id='iq_scholar',
        title='IQ Scholar',
        description='Reach a total score of 500 in IQ Test.',
        tier='Silver',
        icon='🎓',
        category='IQ',
        condition=lambda u, g, s: check_total_score(u, 'IQ Test', 500)
    ),
    AchievementDef(
        id='iq_genius',
        title='IQ Genius',
        description='Reach a total score of 1000 in IQ Test.',
        tier='Gold',
        icon='💡',
        category='IQ',
        condition=lambda u, g, s: check_total_score(u, 'IQ Test', 1000)
    ),
    AchievementDef(
        id='iq_perfect',
        title='Perfect Mind',
        description='Score a perfect 100 (10/10) in a single IQ game.',
        tier='Platinum',
        icon='🌟',
        category='IQ',
        condition=lambda u, g, s: check_single_game_perfect('IQ Test', g, s)
    ),

    # --- Word Achievements ---
    AchievementDef(
        id='word_speller',
        title='Speller',
        description='Reach a total score of 100 in Word Quiz.',
        tier='Bronze',
        icon='📝',
        category='Word',
        condition=lambda u, g, s: check_total_score(u, 'Word Quiz', 100)
    ),
    AchievementDef(
        id='word_wizard',
        title='Word Wizard',
        description='Reach a total score of 1000 in Word Quiz.',
        tier='Silver',
        icon='🧙‍♂️',
        category='Word',
        condition=lambda u, g, s: check_total_score(u, 'Word Quiz', 1000)
    ),
    AchievementDef(
        id='word_champion',
        title='Word Champion',
        description='Reach a total score of 5000 in Word Quiz.',
        tier='Gold',
        icon='🏆',
        category='Word',
        condition=lambda u, g, s: check_total_score(u, 'Word Quiz', 5000)
    ),

    # --- Crossword Achievements ---
    AchievementDef(
        id='cross_puzzler',
        title='Puzzler',
        description='Reach a total score of 100 in Crossword.',
        tier='Bronze',
        icon='🧩',
        category='Crossword',
        condition=lambda u, g, s: check_total_score(u, 'Crossword', 100)
    ),
    AchievementDef(
        id='cross_solver',
        title='Master Solver',
        description='Reach a total score of 1000 in Crossword.',
        tier='Silver',
        icon='🔎',
        category='Crossword',
        condition=lambda u, g, s: check_total_score(u, 'Crossword', 1000)
    ),
     AchievementDef(
        id='cross_legend',
        title='Crossword Legend',
        description='Reach a total score of 5000 in Crossword.',
        tier='Gold',
        icon='👑',
        category='Crossword',
        condition=lambda u, g, s: check_total_score(u, 'Crossword', 5000)
    ),
]

# Legacy / Migration Mappings (to prevent KeyErrors for old unlocks)
LEGACY_DEFINITIONS = [
    AchievementDef('iq_500', 'IQ Master (Legacy)', 'Legacy Achievement', 'Silver', '📜', 'IQ', lambda u,g,s: False),
    AchievementDef('iq_1000', 'IQ Legend (Legacy)', 'Legacy Achievement', 'Gold', '📜', 'IQ', lambda u,g,s: False),
    AchievementDef('word_perfect', 'Word Perfect (Legacy)', 'Legacy Achievement', 'Platinum', '📜', 'Word', lambda u,g,s: False),
    AchievementDef('word_1000', 'Word Collector (Legacy)', 'Legacy Achievement', 'Silver', '📜', 'Word', lambda u,g,s: False),
    AchievementDef('word_5000', 'Word Champion (Legacy)', 'Legacy Achievement', 'Gold', '📜', 'Word', lambda u,g,s: False),
    AchievementDef('cross_perfect', 'Crossword King (Legacy)', 'Legacy Achievement', 'Platinum', '📜', 'Crossword', lambda u,g,s: False),
    AchievementDef('cross_1000', 'Crossword Master (Legacy)', 'Legacy Achievement', 'Silver', '📜', 'Crossword', lambda u,g,s: False),
    AchievementDef('cross_5000', 'Crossword Legend (Legacy)', 'Legacy Achievement', 'Gold', '📜', 'Crossword', lambda u,g,s: False),
]

ACHIEVEMENT_DEFINITIONS.extend(LEGACY_DEFINITIONS)

# Map for easy lookup
ACHIEVEMENT_MAP = {a.id: a for a in ACHIEVEMENT_DEFINITIONS}
