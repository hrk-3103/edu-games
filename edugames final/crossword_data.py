import random
from models import Question

def get_db_words():
    try:
        # Fetch words from both 'word' (Word Quiz) and 'crossword' categories
        
        words = []
        GRID_LIMIT = 12 # Sync with generate_crossword
        
        # Word Quiz Items
        wq_items = Question.query.filter_by(category='word').all()
        for item in wq_items:
            # Filter: Must be valid and fit in grid
            if item.answer and item.hint and 2 < len(item.answer) <= GRID_LIMIT:
                words.append({
                    'word': item.answer.upper().strip(),
                    'clue': item.hint
                })
                
        # Crossword Items
        cw_items = Question.query.filter_by(category='crossword').all()
        for item in cw_items:
            if item.answer and item.question_text and 2 < len(item.answer) <= GRID_LIMIT:
                words.append({
                    'word': item.answer.upper().strip(),
                    'clue': item.question_text
                })
        
        # Fallback if DB is empty
        if not words:
            return [
                {'word': 'PYTHON', 'clue': 'A popular programming language.'},
                {'word': 'FLASK', 'clue': 'A micro web framework.'},
                {'word': 'DATA', 'clue': 'Facts and statistics collected together.'},
                {'word': 'CODE', 'clue': 'Program instructions.'},
                {'word': 'BUG', 'clue': 'An error in a program.'}
            ]
            
        random.shuffle(words)
        return words
    except Exception as e:
        print(f"DB Error in Crossword: {e}")
        return []

def generate_crossword():
    grid_size = 12
    word_list = get_db_words()
    
    # Try multiple times to generate a valid grid
    best_grid = None
    best_words = []
    
    for _ in range(5): # 5 attempts at layout
        grid = [['' for _ in range(grid_size)] for _ in range(grid_size)]
        placed_words = []
        
        # Sort by length desc for better packing
        available_words = sorted(word_list, key=lambda x: len(x['word']), reverse=True)
        
        # Must place at least one word
        if not available_words: break
        
        # Place first word in middle ACROSS (default)
        # We want 2 Across and 3 Down.
        # Let's ensure strict adherence if possible.
        
        counts = {'across': 0, 'down': 0}
        
        # Force first word ACROSS
        first = available_words.pop(0)
        start_row = grid_size // 2
        start_col = (grid_size - len(first['word'])) // 2
        
        for i, char in enumerate(first['word']):
            grid[start_row][start_col + i] = char
            
        placed_words.append({
            'id': 1,
            'word': first['word'],
            'clue': first['clue'],
            'start_row': start_row,
            'start_col': start_col,
            'direction': 'across'
        })
        counts['across'] += 1
        
        # Try to place subsequent words
        for w_data in available_words:
            if len(placed_words) >= 8: break # Increase density target slightly
            
            # Check what we still need
            # Remove strict direction limits to allow better filling
            
            word = w_data['word']
            placed = False
            
            # Find intersections
            for i, letter in enumerate(word):
                for r in range(grid_size):
                    for c in range(grid_size):
                        if grid[r][c] == letter:
                            # Potential intersection
                            
                            # Try DOWN if needed (prioritize balance)
                            if counts['down'] <= counts['across'] + 2:
                                start_r = r - i
                                start_c = c
                                if can_place(grid, word, start_r, start_c, 'down'):
                                    place_word(grid, word, start_r, start_c, 'down')
                                    placed_words.append({
                                        'id': len(placed_words) + 1,
                                        'word': word,
                                        'clue': w_data['clue'],
                                        'start_row': start_r,
                                        'start_col': start_c,
                                        'direction': 'down'
                                    })
                                    counts['down'] += 1
                                    placed = True
                                    break
                            
                            # Try ACROSS if not placed yet
                            if not placed and counts['across'] <= counts['down'] + 2:
                                start_r = r
                                start_c = c - i
                                if can_place(grid, word, start_r, start_c, 'across'):
                                    place_word(grid, word, start_r, start_c, 'across')
                                    placed_words.append({
                                        'id': len(placed_words) + 1,
                                        'word': word,
                                        'clue': w_data['clue'],
                                        'start_row': start_r,
                                        'start_col': start_c,
                                        'direction': 'across'
                                    })
                                    counts['across'] += 1
                                    placed = True
                                    break
                    if placed: break
                if placed: break
        
        if len(placed_words) > len(best_words):
            best_grid = grid
            best_words = placed_words

    # Sanity check: If we failed to place lots of words, fallback to a simple list
    if not best_words:
        return {'grid_size': grid_size, 'words': [], 'grid': []}

    # Transform to UI Grid format
    final_grid = [[None for _ in range(grid_size)] for _ in range(grid_size)]
    for w in best_words:
        r, c = w['start_row'], w['start_col']
        dr, dc = (1, 0) if w['direction'] == 'down' else (0, 1)
        
        for i, char in enumerate(w['word']):
            curr_r, curr_c = r + i*dr, c + i*dc
            
            cell = final_grid[curr_r][curr_c]
            if cell is None:
                cell = {'char': char, 'words': [], 'number': None}
                final_grid[curr_r][curr_c] = cell
            
            cell['words'].append(w['id'])
            if i == 0:
                cell['number'] = w['id']

    return {
        'grid_size': grid_size,
        'words': best_words,
        'solution_grid': final_grid
    }

def can_place(grid, word, row, col, direction):
    size = len(grid)
    dr, dc = (1, 0) if direction == 'down' else (0, 1)
    
    # 1. Check Main Body Boundaries
    if row < 0 or col < 0: return False
    if row + (len(word)-1)*dr >= size: return False
    if col + (len(word)-1)*dc >= size: return False
    
    # 2. Check Start/End "Caps"
    # Ensure there isn't a letter immediately before start or after end
    # Prevents "APPLE" becoming "PINEAPPLE" unintentionally
    
    # Pre-start check
    pre_r, pre_c = row - dr, col - dc
    if 0 <= pre_r < size and 0 <= pre_c < size:
        if grid[pre_r][pre_c] != '': return False
        
    # Post-end check
    post_r = row + len(word)*dr
    post_c = col + len(word)*dc
    if 0 <= post_r < size and 0 <= post_c < size:
        if grid[post_r][post_c] != '': return False

    # 3. Check Cell Conflicts and Parallel Spacing
    for i, char in enumerate(word):
        curr_r, curr_c = row + i*dr, col + i*dc
        
        # A. Conflict Check
        existing = grid[curr_r][curr_c]
        if existing != '' and existing != char:
            return False # Collision with different letter
            
        # B. Spacing Check (The "Buffer Zone")
        # If the cell is empty (we are placing new letter), ensure neighbors are empty
        # If the cell is matching (intersection), neighbors are fine (they belong to crossing word)
        
        if existing == '': 
            # We are placing a new letter here.
            # We must ensure that the "sides" check comes out empty.
            # If direction is ACROSS (0,1), sides are UP (-1,0) and DOWN (1,0)
            # If direction is DOWN (1,0), sides are LEFT (0,-1) and RIGHT (0,1)
            
            side_dr, side_dc = (0, 1) if direction == 'down' else (1, 0) # Flip axis
            
            # Check Side 1
            s1_r, s1_c = curr_r + side_dr, curr_c + side_dc
            if 0 <= s1_r < size and 0 <= s1_c < size:
                if grid[s1_r][s1_c] != '': return False
                
            # Check Side 2
            s2_r, s2_c = curr_r - side_dr, curr_c - side_dc
            if 0 <= s2_r < size and 0 <= s2_c < size:
                if grid[s2_r][s2_c] != '': return False
                
    return True

def place_word(grid, word, row, col, direction):
    dr, dc = (1, 0) if direction == 'down' else (0, 1)
    for i, char in enumerate(word):
        grid[row + i*dr][col + i*dc] = char
