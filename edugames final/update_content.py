import random
from app import app, db
from models import Question

def update_crossword_content():
    print("Connecting to database...")
    with app.app_context():
        # 1. Clear existing Crossword questions
        print("Clearing old Crossword questions...")
        deleted = Question.query.filter_by(category='crossword').delete()
        print(f"Deleted {deleted} rows.")
        
        # 2. Add High School Level Questions
        # Mix of Science, History, Geography, Lit
        new_data = [
            # Science (Bio/Chem/Phys)
            ("Center of an atom", "NUCLEUS"),
            ("Powerhouse of the cell", "MITOCHONDRIA"),
            ("Process of cell division", "MITOSIS"),
            ("Force = Mass x Acceleration", "NEWTON"),
            ("Table of elements", "PERIODIC"),
            ("Symbol for Gold", "AU"),
            ("Symbol for Iron", "FE"),
            ("Ph scale of 7", "NEUTRAL"),
            ("Study of fossils", "PALEONTOLOGY"),
            ("Speed of light constant", "C"),
            ("Hardest mineral", "DIAMOND"),
            ("Gas we breathe out", "DIOXIDE"), # Carbon Dioxide (simpler for grid)
            ("Closest planet to Sun", "MERCURY"),
            ("Red planet", "MARS"),
            ("Galaxy we live in", "MILKYWAY"),
            ("Study of heredity", "GENETICS"),
            ("Double helix structure", "DNA"),
            ("Green pigment in plants", "CHLOROPHYLL"),
            ("Process plants use for food", "PHOTOSYNTHESIS"),
            ("Molten rock underground", "MAGMA"),
            
            # History
            ("First US President", "WASHINGTON"),
            ("Declaration of ...", "INDEPENDENCE"),
            ("Ancient Egyptian kings", "PHARAOHS"),
            ("Empire of Julius Caesar", "ROMAN"),
            ("War of 1861-1865", "CIVIL"),
            ("Invented the lightbulb", "EDISON"),
            ("Discovered gravity", "NEWTON"),
            ("Nurse in Crimean War", "NIGHTINGALE"),
            ("Civil Rights leader", "KING"),
            ("Wall that fell in 1989", "BERLIN"),
            ("Ship of 1620", "MAYFLOWER"),
            ("French general", "NAPOLEON"),
            ("Ancient Greek city state", "SPARTA"),
            ("Goddess of wisdom", "ATHENA"),
            ("God of the sea", "POSEIDON"),
            
            # Geography
            ("Longest river in Africa", "NILE"),
            ("Longest river in S.America", "AMAZON"),
            ("Highest mountain", "EVEREST"),
            ("Largest continent", "ASIA"),
            ("Continent with penguins", "ANTARCTICA"),
            ("Capital of France", "PARIS"),
            ("Capital of Japan", "TOKYO"),
            ("Capital of Russia", "MOSCOW"),
            ("Capital of Italy", "ROME"),
            ("Canal in Panama", "PANAMA"),
            ("Desert in Africa", "SAHARA"),
            ("Ocean near California", "PACIFIC"),
            ("Ocean near New York", "ATLANTIC"),
            ("Country of Pyramids", "EGYPT"),
            ("Country of Kangaroos", "AUSTRALIA"),
            
            # Literature/Arts
            ("Playwright of Hamlet", "SHAKESPEARE"),
            ("Wrote Huckleberry Finn", "TWAIN"),
            ("Painted Starry Night", "VANGOGH"),
            ("Painted Mona Lisa", "DAVINCI"),
            ("Greek epic poet", "HOMER"),
            ("Wrote 1984", "ORWELL"),
            ("Wrote Pride and Prejudice", "AUSTEN"),
            ("Study of stars (Horoscope)", "ASTROLOGY"), # Wait, Astrology is pseudo science, assume Astronomy context via clue? No, keeping simple.
            ("Study of stars (Science)", "ASTRONOMY"),
            ("Theater art form", "DRAMA"),
            ("Type of poem 14 lines", "SONNET"),
            ("Japanese poem 3 lines", "HAIKU"),
            
            # General
            ("Unit of electricity", "VOLT"),
            ("Opposite of Utopia", "DYSTOPIA"),
            ("Study of the mind", "PSYCHOLOGY"),
            ("Government by the people", "DEMOCRACY"),
            ("Absence of government", "ANARCHY"),
            ("Buying and selling goods", "TRADE"),
            ("Money of Europe", "EURO"),
            ("Money of Japan", "YEN"),
            ("Square root of 64", "EIGHT"),
            ("Triangle with right angle", "RIGHT"),
            ("Distance around circle", "CIRCUMFERENCE"),
            ("Line across circle", "DIAMETER"),
            
            # Technology
            ("Brain of the computer", "CPU"),
            ("Volatile computer memory", "RAM"),
            ("Global network", "INTERNET"),
            ("Malicious software", "VIRUS"),
            ("Wireless networking", "WIFI"),
            ("Portable computer", "LAPTOP"),
            ("Writes code", "PROGRAMMER"),
            ("Sequence of instructions", "ALGORITHM"),
            ("Binary digit", "BIT"),
            ("8 bits", "BYTE"),
            
            # Space
            ("Our galaxy", "MILKYWAY"),
            ("Path of a planet", "ORBIT"),
            ("Natural satellite", "MOON"),
            ("Study of space", "ASTRONOMY"),
            ("Exploding star", "SUPERNOVA"),
            ("Black hole boundary", "EVENTHORIZON"),
            ("Vehicle for space", "ROCKET"),
            ("Person in space", "ASTRONAUT"),
            
            # Nature
            ("Study of plants", "BOTANY"),
            ("Tallest grass", "BAMBOO"),
            ("Fastest land animal", "CHEETAH"),
            ("King of the jungle", "LION"),
            ("Largest mammal", "WHALE"),
            ("Bird that cannot fly", "PENGUIN"),
            ("Amphibian distinct from frog", "TOAD"),
            ("Group of wolves", "PACK"),
            ("Group of fish", "SCHOOL")
        ]
        
        print(f"Inserting {len(new_data)} new items...")
        for q, a in new_data:
            # Check length limit for grid (12)
            if len(a) <= 12:
                new_q = Question(category='crossword', question_text=q, answer=a)
                db.session.add(new_q)
            else:
                print(f"Skipping {a} (too long)")
            
        db.session.commit()
        print("Done! Crossword content updated.")

if __name__ == "__main__":
    update_crossword_content()
