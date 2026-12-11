import csv
import os
import random

DATA_DIR = 'data'
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

# --- 1. MEMORY MATCH DATA (Pairs) ---
# Format: id, text_a, text_b
memory_data = []
concepts = [
    # Math
    ('5 + 5', '10'), ('2 x 4', '8'), ('10 - 3', '7'), ('Half of 20', '10'), ('Square root of 16', '4'),
    ('12 / 4', '3'), ('Zero', '0'), ('One Hundred', '100'), ('50 + 50', '100'), ('10 x 10', '100'),
    ('3 squared', '9'), ('2 cubed', '8'), ('First Prime', '2'), ('Pi', '3.14'), ('Right Angle', '90 deg'),
    # Coding
    ('Python Logo', 'Snake'), ('Java Logo', 'Coffee'), ('Linux Mascot', 'Penguin'), ('Apple OS', 'MacOS'),
    ('Windows Creator', 'Microsoft'), ('HTML', 'Tags'), ('CSS', 'Styles'), ('JS', 'Script'),
    ('Git', 'Version Control'), ('Bug', 'Error'), ('Loop', 'Repeat'), ('If', 'Condition'),
    ('List', 'Array'), ('Dict', 'Key-Value'), ('Float', 'Decimal'), ('Int', 'Whole Number'),
    ('Str', 'Text'), ('Bool', 'True/False'), ('Print', 'Output'), ('Input', 'User Data'),
    # General
    ('Capital of France', 'Paris'), ('Capital of Japan', 'Tokyo'), ('H2O', 'Water'), ('O2', 'Oxygen'),
    ('Au', 'Gold'), ('Ag', 'Silver'), ('Fe', 'Iron'), ('He', 'Helium'), ('NaCl', 'Salt'),
    ('Red + Blue', 'Purple'), ('Red + Yellow', 'Orange'), ('Blue + Yellow', 'Green'),
    ('Largest Planet', 'Jupiter'), ('Red Planet', 'Mars'), ('Our Star', 'Sun'),
    ('Opposite of Up', 'Down'), ('Opposite of Left', 'Right'), ('Opposite of Hot', 'Cold')
]

# Generate variations to reach ~300
for i in range(1, 301):
    if i < len(concepts) + 1:
        pair = concepts[i-1]
        memory_data.append([i, pair[0], pair[1]])
    else:
        # Generate Procedural Math Pairs for padding
        a = random.randint(1, 100)
        b = random.randint(1, 100)
        op = random.choice(['+', '-'])
        if op == '+':
            memory_data.append([i, f"{a} + {b}", str(a+b)])
        else:
            # Ensure positive for simplicity
            if a < b: a, b = b, a
            memory_data.append([i, f"{a} - {b}", str(a-b)])

with open(f'{DATA_DIR}/memory.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['id', 'card_a', 'card_b'])
    writer.writerows(memory_data)

# --- 2. SPEED TYPER DATA (Words) ---
# Format: word
typer_data = []
# Base list of Tech/Code words
base_words = [
    "PYTHON", "JAVA", "HTML", "CSS", "FLASK", "CODE", "BUG", "LOOP", "IF", "ELSE",
    "CLASS", "DEF", "RETURN", "LIST", "DICT", "TUPLE", "SET", "PRINT", "INPUT",
    "BOOL", "INT", "STR", "FLOAT", "IMPORT", "FROM", "TRUE", "FALSE", "NONE",
    "AND", "OR", "NOT", "WHILE", "FOR", "BREAK", "PASS", "LAMBDA", "GLOBAL",
    "ASYNC", "AWAIT", "YIELD", "TRY", "EXCEPT", "RAISE", "ASSERT", "WITH",
    "DJANGO", "REACT", "VUE", "NODE", "SQL", "DB", "API", "JSON", "REST",
    "GIT", "COMMIT", "PUSH", "PULL", "MERGE", "BRANCH", "MAIN", "ORIGIN",
    "LINUX", "BASH", "SHELL", "SUDO", "ROOT", "USER", "PATH", "HOME",
    "SERVER", "CLIENT", "HTTP", "HTTPS", "URL", "DOMAIN", "HOST", "PORT",
    "SOCKET", "TCP", "IP", "DNS", "CLOUD", "AWS", "AZURE", "DOCKER",
    "POD", "KUBE", "CONTAINER", "IMAGE", "VOLUME", "NETWORK", "SERVICE",
    "DATA", "CACHE", "REDIS", "MONGO", "TABLE", "ROW", "COLUMN", "INDEX",
    "QUERY", "JOIN", "VIEW", "STORE", "PROC", "FUNC", "VAR", "CONST",
    "LET", "BLOCK", "SCOPE", "HOIST", "CLOSURE", "PROMISE", "FETCH", "AXIOS",
    "DOM", "EVENT", "CLICK", "HOVER", "STYLE", "COLOR", "FONT", "GRID",
    "FLEX", "BOX", "MARGIN", "PADDING", "BORDER", "WIDTH", "HEIGHT", "TOP"
]

# Multiply to reach 300
count = 0
while len(typer_data) < 300:
    for w in base_words:
        if len(typer_data) >= 300: break
        # Add slight variation or duplicates (User just needs to type, duplicates ok for practice)
        typer_data.append([w]) 

with open(f'{DATA_DIR}/typer.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['word'])
    writer.writerows(typer_data)


print("DONE: Scaling complete! Generated data for Memory and Typer games.")
