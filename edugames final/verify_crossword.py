from app import app
from crossword_data import generate_crossword
import sys

def print_grid(grid_data):
    size = grid_data['grid_size']
    grid = grid_data['solution_grid']
    
    print(f"\nGenerated Grid ({size}x{size}):")
    print("-" * (size * 2 + 1))
    
    for row in grid:
        line = "|"
        for cell in row:
            if cell:
                line += cell['char'] + "|"
            else:
                line += " |" # Black/Empty
        print(line)
        print("-" * (size * 2 + 1))
        
    print("\nWords Placed:")
    for w in grid_data['words']:
        print(f"[{w['id']}] {w['word']} ({w['direction']}) - {w['clue']}")
    
    print(f"\nTotal Word Count: {len(grid_data['words'])}")

if __name__ == "__main__":
    with app.app_context():
        try:
            data = generate_crossword()
            print_grid(data)
        except Exception as e:
            print(f"Error: {e}")
