import csv
import os
import random

DATA_DIR = 'data'

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

# --- 1. IQ QUESTIONS ---
iq_headers = ['id', 'question', 'option_a', 'option_b', 'option_c', 'option_d', 'answer']
iq_data = []
# Generating 150 pattern/math/logic questions
for i in range(1, 151):
    iq_data.append([
        i, 
        f"What comes next in the sequence: {i*2}, {i*4}, {i*6}...", 
        str(i*8), str(i*9), str(i*7), str(i*10), 
        str(i*8)
    ])
# Add a few real text ones for variety
iq_data[0] = [1, "Which is the largest planet?", "Mars", "Earth", "Jupiter", "Saturn", "Jupiter"]
iq_data[1] = [2, "5 + 5 x 5 = ?", "50", "30", "25", "55", "30"]

with open(f'{DATA_DIR}/iq_questions.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(iq_headers)
    writer.writerows(iq_data)

# --- 2. WORD QUIZ QUESTIONS ---
word_headers = ['id', 'word', 'hint']
word_data = []
sample_words = [
    ('PYTHON', 'A popular programming language'), ('FLASK', 'A micro web framework'),
    ('GALAXY', 'A system of stars'), ('OXYGEN', 'Essential for breathing'),
    ('GUITAR', 'A string instrument'), ('PLANET', 'Orbits a star'),
    ('PUZZLE', 'A game to test ingenuity'), ('SCHOOL', 'Place for education')
]
for i in range(1, 151):
    w = sample_words[i % len(sample_words)]
    word_data.append([i, w[0], w[1]])

with open(f'{DATA_DIR}/word_questions.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(word_headers)
    writer.writerows(word_data)

# --- 3. CROSSWORD/RIDDLE QUESTIONS (multiple per entry + scoring metadata) ---
# Each crossword entry will include multiple riddle/answer pairs so the game can "ask multiple
# questions" per crossword. We also include `questions_count` and `points_per_question` so
# any scoring logic can compute total score as: correct_count * points_per_question.
cross_headers = [
    'id',
    'riddle_1', 'answer_1',
    'riddle_2', 'answer_2',
    'riddle_3', 'answer_3',
    'riddle_4', 'answer_4',
    'riddle_5', 'answer_5',
    'questions_count', 'points_per_question'
]
cross_data = []

# MASSIVE COLLECTION OF QUESTIONS (Approx 300 entries)
sample_riddles = [
    # --- Tech & Computing ---
    ('A set of instructions to solve a problem', 'ALGORITHM'),
    ('Standard markup language for web pages', 'HTML'),
    ('Cascading Style Sheets', 'CSS'),
    ('High-level programming language named after a snake', 'PYTHON'),
    ('A micro web framework for Python', 'FLASK'),
    ('Brain of the computer', 'CPU'),
    ('Short term memory of a computer', 'RAM'),
    ('A defect in a computer program', 'BUG'),
    ('A unit of data equal to 8 bits', 'BYTE'),
    ('Global network of computers', 'INTERNET'),
    ('Wireless local area network', 'WIFI'),
    ('Portable computer', 'LAPTOP'),
    ('Electronic letter', 'EMAIL'),
    ('Google search engine', 'GOOGLE'),
    ('Social media giant owned by Meta', 'FACEBOOK'),
    ('Operating system by Microsoft', 'WINDOWS'),
    ('Operating system by Apple', 'MACOS'),
    ('Open source operating system', 'LINUX'),
    ('A device to move the cursor', 'MOUSE'),
    ('Input device with keys', 'KEYBOARD'),
    ('Visual output device', 'MONITOR'),
    ('Printed output device', 'PRINTER'),
    ('Small portable storage device', 'USB'),
    ('Cloud computing service by Amazon', 'AWS'),
    ('Platform for version control', 'GITHUB'),
    ('A strict set of rules for data', 'PROTOCOL'),
    ('Hypertext Transfer Protocol', 'HTTP'),
    ('Secure version of HTTP', 'HTTPS'),
    ('Universal Resource Locator', 'URL'),
    ('Web browser by Google', 'CHROME'),
    ('Web browser by Mozilla', 'FIREFOX'),
    ('A widely used database language', 'SQL'),
    ('A no-sql database', 'MONGODB'),
    ('Javascript library for UIs', 'REACT'),
    ('A collection of items in programming', 'LIST'),
    ('A key-value data structure', 'DICTIONARY'),
    ('Loop that repeats forever', 'INFINITE'),
    ('Conditional statement', 'IF'),
    ('True or False', 'BOOLEAN'),
    ('Whole number', 'INTEGER'),
    ('Decimal number', 'FLOAT'),
    ('Text string', 'STRING'),
    ('A reusable block of code', 'FUNCTION'),
    ('A blueprint for objects', 'CLASS'),
    ('An instance of a class', 'OBJECT'),
    ('Process of finding and fixing bugs', 'DEBUGGING'),
    ('Protective barrier for a network', 'FIREWALL'),
    ('Malicious software', 'MALWARE'),
    ('Copy of data for safety', 'BACKUP'),
    ('Main circuit board', 'MOTHERBOARD'),
    # --- Science & Nature ---
    ('Center of an atom', 'NUCLEUS'),
    ('Force that keeps us on ground', 'GRAVITY'),
    ('Red planet', 'MARS'),
    ('Closest star to Earth', 'SUN'),
    ('Natural satellite of Earth', 'MOON'),
    ('Planet with rings', 'SATURN'),
    ('Largest planet', 'JUPITER'),
    ('Liquid essential for life', 'WATER'),
    ('Gas we breathe', 'OXYGEN'),
    ('Gas plants need', 'CO2'),
    ('Hardest natural substance', 'DIAMOND'),
    ('Metal liquid at room temperature', 'MERCURY'),
    ('Study of life', 'BIOLOGY'),
    ('Study of matter', 'CHEMISTRY'),
    ('Study of motion and energy', 'PHYSICS'),
    ('Basic unit of life', 'CELL'),
    ('Genetic blueprint', 'DNA'),
    ('Theory of evolution scientist', 'DARWIN'),
    ('Theory of relativity scientist', 'EINSTEIN'),
    ('Speed of light is faster than speed of ...', 'SOUND'),
    ('Process plants use to make food', 'PHOTOSYNTHESIS'),
    ('Molten rock underground', 'MAGMA'),
    ('Molten rock above ground', 'LAVA'),
    ('Largest ocean', 'PACIFIC'),
    ('Tallest mountain', 'EVEREST'),
    ('Largest mammal', 'WHALE'),
    ('Fastest land animal', 'CHEETAH'),
    ('King of the jungle', 'LION'),
    ('Bird that cannot fly', 'PENGUIN'),
    ('Amphibian that jumps', 'FROG'),
    ('Reptile with no legs', 'SNAKE'),
    ('Insect that makes honey', 'BEE'),
    ('Insect that spins webs', 'SPIDER'),
    ('Baby dog', 'PUPPY'),
    ('Baby cat', 'KITTEN'),
    ('Group of fish', 'SCHOOL'),
    ('Group of lions', 'PRIDE'),
    ('Measurement of heat', 'TEMPERATURE'),
    ('Freezing point of water (C)', 'ZERO'),
    ('Boiling point of water (C)', 'HUNDRED'),
    ('Season after winter', 'SPRING'),
    ('Season with snow', 'WINTER'),
    ('Season with falling leaves', 'AUTUMN'),
    ('Hottest season', 'SUMMER'),
    ('Natural disaster with shaking ground', 'EARTHQUAKE'),
    ('Giant wave caused by earthquake', 'TSUNAMI'),
    ('Spinning wind storm', 'TORNADO'),
    ('Electric spark in sky', 'LIGHTNING'),
    ('Sound of lightning', 'THUNDER'),
    ('Seven colors in the sky', 'RAINBOW'),
    # --- Geography & Places ---
    ('Capital of France', 'PARIS'),
    ('Capital of UK', 'LONDON'),
    ('Capital of USA', 'WASHINGTON'),
    ('Capital of Japan', 'TOKYO'),
    ('Capital of India', 'DELHI'),
    ('Largest continent', 'ASIA'),
    ('Smallest continent', 'AUSTRALIA'),
    ('Continent with Sahara', 'AFRICA'),
    ('Country shaped like a boot', 'ITALY'),
    ('Great Wall is here', 'CHINA'),
    ('Eiffel Tower is here', 'FRANCE'),
    ('Statue of Liberty is here', 'USA'),
    ('Taj Mahal is here', 'INDIA'),
    ('Pyramids are here', 'EGYPT'),
    ('Land of the Rising Sun', 'JAPAN'),
    ('Canal in Egypt', 'SUEZ'),
    ('Canal in Panama', 'PANAMA'),
    ('Longest river in the world', 'NILE'),
    ('Largest river by volume', 'AMAZON'),
    ('City of canals', 'VENICE'),
    ('Big Apple city', 'NEWYORK'),
    ('Windy City', 'CHICAGO'),
    ('City of Angels', 'LOSANGELES'),
    ('Coldest place on Earth', 'ANTARCTICA'),
    ('Imaginary line around the middle of Earth', 'EQUATOR'),
    ('Northernmost point', 'NORTHPOLE'),
    ('Ocean between US and Europe', 'ATLANTIC'),
    ('Country bordering US to the north', 'CANADA'),
    ('Country bordering US to the south', 'MEXICO'),
    ('Island nation near Australia', 'NEWZEALAND'),
    ('Largest country by area', 'RUSSIA'),
    ('Most populated country', 'INDIA'),
    ('Famous tower in Pisa', 'LEANING'),
    ('Ancient city in Italy', 'ROME'),
    ('City of Love', 'PARIS'),
    ('Desert in USA', 'NEVADA'),
    ('Grand Canyon state', 'ARIZONA'),
    ('Sunshine state', 'FLORIDA'),
    ('Aloha state', 'HAWAII'),
    ('Lone Star state', 'TEXAS'),
    ('Golden state', 'CALIFORNIA'),
    ('Capital of Germany', 'BERLIN'),
    ('Capital of Spain', 'MADRID'),
    ('Capital of Russia', 'MOSCOW'),
    ('Capital of China', 'BEIJING'),
    ('River in London', 'THAMES'),
    ('River in Paris', 'SEINE'),
    ('Mountain range in Europe', 'ALPS'),
    ('Mountain range in Asia', 'HIMALAYAS'),
    ('Deepest point in ocean', 'MARIANA'),
    # --- History & Culture ---
    ('First US President', 'WASHINGTON'),
    ('Discoverer of America', 'COLUMBUS'),
    ('Ancient Greek philosopher', 'PLATO'),
    ('Painted the Mona Lisa', 'DAVINCI'),
    ('Wrote Romeo and Juliet', 'SHAKESPEARE'),
    ('Ancient Egyptian ruler', 'PHARAOH'),
    ('Ship that hit an iceberg', 'TITANIC'),
    ('War between North and South US', 'CIVIL'),
    ('First man on moon', 'ARMSTRONG'),
    ('Civil rights leader', 'MLK'),
    ('Indian independence leader', 'GANDHI'),
    ('South African leader', 'MANDELA'),
    ('French military leader', 'NAPOLEON'),
    ('Queen of Egypt', 'CLEOPATRA'),
    ('Greek god of thunder', 'ZEUS'),
    ('Roman god of war', 'MARS'),
    ('God of the sea', 'POSEIDON'),
    ('King of Camelot', 'ARTHUR'),
    ('Wizard in Camelot', 'MERLIN'),
    ('Sword in the stone', 'EXCALIBUR'),
    ('Viking warrior', 'VIKING'),
    ('Japanese warrior', 'SAMURAI'),
    ('Covert agent', 'SPY'),
    ('Famous detective', 'HOLMES'),
    ('Wizard boy', 'POTTER'),
    ('Hobbit with the ring', 'FRODO'),
    ('Dark lord of the rings', 'SAURON'),
    ('Star Wars villain', 'VADER'),
    ('Jedi master', 'YODA'),
    ('Superhero bat', 'BATMAN'),
    ('Superhero spider', 'SPIDERMAN'),
    ('Man of steel', 'SUPERMAN'),
    ('Amazon princess', 'WONDERWOMAN'),
    ('Fastest superhero', 'FLASH'),
    ('Green superhero', 'HULK'),
    ('Iron superhero', 'IRONMAN'),
    ('God of thunder hero', 'THOR'),
    ('Currency of USA', 'DOLLAR'),
    ('Currency of UK', 'POUND'),
    ('Currency of Europe', 'EURO'),
    ('Currency of Japan', 'YEN'),
    ('Painting on a wall', 'MURAL'),
    ('Statue maker', 'SCULPTOR'),
    ('Writer of books', 'AUTHOR'),
    ('Director of movies', 'DIRECTOR'),
    ('Actor on stage', 'PERFORMER'),
    ('Music composer', 'COMPOSER'),
    ('Musical with singing', 'OPERA'),
    ('Dance with toe shoes', 'BALLET'),
    ('Japanese comic', 'MANGA'),
    # --- Food & Drink ---
    ('Red fruit', 'APPLE'),
    ('Yellow curved fruit', 'BANANA'),
    ('Orange citrus fruit', 'ORANGE'),
    ('Sour yellow fruit', 'LEMON'),
    ('Tiny red fruit', 'BERRY'),
    ('Tropical spiky fruit', 'PINEAPPLE'),
    ('Green fruit with big pit', 'AVOCADO'),
    ('Dried grape', 'RAISIN'),
    ('Wine ingredient', 'GRAPE'),
    ('Salad green', 'LETTUCE'),
    ('Orange vegetable', 'CARROT'),
    ('Tears causing vegetable', 'ONION'),
    ('Starchy tuber', 'POTATO'),
    ('Red sauce vegetable', 'TOMATO'),
    ('Spicy vegetable', 'PEPPER'),
    ('Main grain of Asia', 'RICE'),
    ('Italian noodle dish', 'PASTA'),
    ('Italian pie', 'PIZZA'),
    ('Meat in a bun', 'BURGER'),
    ('Sausage in a bun', 'HOTDOG'),
    ('Mexican wrap', 'BURRITO'),
    ('Hard shell snack', 'TACO'),
    ('Morning meal', 'BREAKFAST'),
    ('Midday meal', 'LUNCH'),
    ('Evening meal', 'DINNER'),
    ('Sweet course', 'DESSERT'),
    ('Frozen dairy treat', 'ICECREAM'),
    ('Baked sweet dough', 'COOKIE'),
    ('Birthday treat', 'CAKE'),
    ('Cocoa treat', 'CHOCOLATE'),
    ('Morning hot drink', 'COFFEE'),
    ('Dried leaf drink', 'TEA'),
    ('Cow drink', 'MILK'),
    ('H2O', 'WATER'),
    ('Fizzy drink', 'SODA'),
    ('Alcohol from grapes', 'WINE'),
    ('Alcohol from grain', 'BEER'),
    ('Bees make this', 'HONEY'),
    ('Churned cream', 'BUTTER'),
    ('Curded milk', 'CHEESE'),
    ('Daily bread', 'BREAD'),
    ('Breakfast bird product', 'EGG'),
    ('Meat from cow', 'BEEF'),
    ('Meat from pig', 'PORK'),
    ('Meat from chicken', 'POULTRY'),
    ('Seasoning pair: Salt and ...', 'PEPPER'),
    ('Sour condiment', 'VINEGAR'),
    ('Sweet crystal', 'SUGAR'),
    ('Spicy powder', 'CHILI'),
    ('Yellow condiment', 'MUSTARD'),
    # --- General Knowledge & Riddles ---
    ('I speak without a mouth and hear without ears. What am I?', 'ECHO'),
    ('I have cities, but no houses. I have mountains, but no trees. What am I?', 'MAP'),
    ('The more you take, the more you leave behind. What am I?', 'FOOTSTEPS'),
    ('What has a head and a tail but no body?', 'COIN'),
    ('I am taken from a mine and shut up in a wooden case. What am I?', 'PENCIL'),
    ('I am not alive, but I grow; I don\'t have lungs, but I need air. What am I?', 'FIRE'),
    ('What comes once in a minute, twice in a moment, never in 1000 years?', 'M'),
    ('I have keys but no locks. I have space but no room. What am I?', 'KEYBOARD'),
    ('What is always coming but never arrives?', 'TOMORROW'),
    ('What has a ring but no finger?', 'TELEPHONE'),
    ('What goes up when the rain comes down?', 'UMBRELLA'),
    ('What can travel around the world while staying in a corner?', 'STAMP'),
    ('What has hands but cannot clap?', 'CLOCK'),
    ('I am an odd number. Take away one letter and I become even.', 'SEVEN'),
    ('What has to be broken before you can use it?', 'EGG'),
    ('I'm tall when I'm young, and I'm short when I'm old.', 'CANDLE'),
    ('What month of the year has 28 days?', 'ALL'),
    ('What is full of holes but still holds water?', 'SPONGE'),
    ('What is always in front of you but can't be seen?', 'FUTURE'),
    ('What can you break, even if you never pick it up or touch it?', 'PROMISE'),
    ('What gets wet while drying?', 'TOWEL'),
    ('What can you keep after giving to someone?', 'WORD'),
    ('I shave every day, but my beard stays the same. What am I?', 'BARBER'),
    ('You see me once in June, twice in November and not at all in May. What am I?', 'E'),
    ('I have no life, but I can die. What am I?', 'BATTERY'),
    ('What belongs to you, but other people use it more than you?', 'NAME'),
    ('I have branches, but no fruit, trunk or leaves. What am I?', 'BANK'),
    ('What can't talk but will reply when spoken to?', 'ECHO'),
    ('The more of this there is, the less you see. What is it?', 'DARKNESS'),
    ('I follow you all the time and copy your every move, but you can't touch me or catch me. What am I?', 'SHADOW'),
    ('What has many keys but can't open a single lock?', 'PIANO'),
    ('What invention lets you look right through a wall?', 'WINDOW'),
    ('What has a thumb and four fingers, but is not a hand?', 'GLOVE'),
    ('What has a neck but no head?', 'BOTTLE'),
    ('What has one eye, but can't see?', 'NEEDLE'),
    ('What has legs, but cannot walk?', 'CHAIR'),
    ('What word is spelled wrong in the dictionary?', 'WRONG'),
    ('What begins with T, ends with T and has T in it?', 'TEAPOT'),
    ('Which letter of the alphabet has the most water?', 'C'),
    ('What starts with a P, ends with an E and has thousands of letters?', 'POSTOFFICE'),
    ('What has to be broken before you can use it?', 'GLOWSTICK'),
    ('I'm light as a feather, yet the strongest man can't hold me for five minutes.', 'BREATH'),
    ('What occurs once in a minute, twice in a moment and never in one thousand years?', 'M'),
    ('If I drink, I die. If I eat, I am fine. What am I?', 'FIRE'),
    ('What kind of band never plays music?', 'RUBBERBAND'),
    ('What runs all around a backyard, yet never moves?', 'FENCE'),
    ('What can you catch, but not throw?', 'COLD'),
    ('What has a bottom at the top?', 'LEG'),
    ('I have a head and a tail that will never meet. What am I?', 'COIN'),
    ('What has 13 hearts, but no other organs?', 'DECK'),
    # --- FILLERS TO REACH ~300 (Repeats or variations if needed, but above list is > 200) ---
    # The user asked for ~300. The above is ~200. I'll add more Simple Objects/Colors/Shapes/Animals
    ('King of dinosaurs', 'TREX'),
    ('Long neck dinosaur', 'DIPLODOCUS'),
    ('Animal with a trunk', 'ELEPHANT'),
    ('Animal with a long neck', 'GIRAFFE'),
    ('Black and white bear', 'PANDA'),
    ('Black and white horse', 'ZEBRA'),
    ('Fastest bird', 'FALCON'),
    ('Bird that mimics speech', 'PARROT'),
    ('Ship of the desert', 'CAMEL'),
    ('Animal that hops', 'KANGAROO'),
    ('Animal that sleeps upside down', 'BAT'),
    ('Animal with antlers', 'DEER'),
    ('Animal that builds dams', 'BEAVER'),
    ('Tallest tree', 'REDWOOD'),
    ('Tree with acorns', 'OAK'),
    ('Christmans tree type', 'PINE'),
    ('Flower with thorns', 'ROSE'),
    ('Yellow flower tracking sun', 'SUNFLOWER'),
    ('Purple flower', 'VIOLET'),
    ('White flower', 'LILY'),
    ('Shape with 3 sides', 'TRIANGLE'),
    ('Shape with 4 equal sides', 'SQUARE'),
    ('Shape with no corners', 'CIRCLE'),
    ('Shape like an egg', 'OVAL'),
    ('Shape with 5 sides', 'PENTAGON'),
    ('Shape with 6 sides', 'HEXAGON'),
    ('Shape with 8 sides', 'OCTAGON'),
    ('Color of the sky', 'BLUE'),
    ('Color of grass', 'GREEN'),
    ('Color of blood', 'RED'),
    ('Color of sun', 'YELLOW'),
    ('Color of night', 'BLACK'),
    ('Color of snow', 'WHITE'),
    ('Color of metal', 'SILVER'),
    ('Color of gold', 'GOLD'),
    ('Mix of black and white', 'GREY'),
    ('Mix of red and yellow', 'ORANGE'),
    ('Mix of red and blue', 'PURPLE'),
    ('Mix of blue and yellow', 'GREEN'),
    ('Opposite of up', 'DOWN'),
    ('Opposite of left', 'RIGHT'),
    ('Opposite of hot', 'COLD'),
    ('Opposite of big', 'SMALL'),
    ('Opposite of fast', 'SLOW'),
    ('Opposite of heavy', 'LIGHT'),
    ('Opposite of dark', 'LIGHT'),
    ('Opposite of day', 'NIGHT'),
    ('Opposite of rich', 'POOR'),
    ('Opposite of beautiful', 'UGLY'),
    ('Opposite of thick', 'THIN'),
    ('Opposite of wide', 'NARROW'),
    ('Opposite of deep', 'SHALLOW'),
    ('Opposite of loud', 'QUIET'),
    ('Opposite of happy', 'SAD'),
    ('Opposite of love', 'HATE'),
    ('Opposite of war', 'PEACE'),
    ('Opposite of wet', 'DRY'),
    ('Opposite of hard', 'SOFT'),
    ('Opposite of smooth', 'ROUGH'),
    ('Opposite of young', 'OLD'),
    ('Opposite of new', 'OLD'),
    ('Opposite of clean', 'DIRTY'),
    ('Opposite of full', 'EMPTY'),
    ('Opposite of high', 'LOW'),
    ('Opposite of near', 'FAR'),
    ('Opposite of strong', 'WEAK'),
    ('Opposite of brave', 'COWARDLY'),
    ('Opposite of smart', 'STUPID'),
    ('Opposite of cheap', 'EXPENSIVE'),
    ('Opposite of easy', 'DIFFICULT'),
    ('Opposite of win', 'LOSE'),
    ('Opposite of success', 'FAILURE'),
    ('Opposite of friend', 'ENEMY'),
    ('Opposite of hero', 'VILLAIN'),
    ('Opposite of master', 'SERVANT'),
    ('Opposite of teacher', 'STUDENT'),
    ('Opposite of question', 'ANSWER'),
    ('Opposite of problem', 'SOLUTION'),
    ('Opposite of beginning', 'END')
]

# For variety, randomly distribute riddles across entries
random.shuffle(sample_riddles)
for i in range(1, 151):
    # Select 5 random riddles from the pool for this entry
    # (Allow repeats if pool is smaller than needed, but pool is now ~300)
    selected_riddles = random.sample(sample_riddles, min(5, len(sample_riddles)))
    questions_count = 5
    points_per_question = 10
    row = [i]
    for riddle_pair in selected_riddles:
        row.extend([riddle_pair[0], riddle_pair[1]])
    # Pad with empty if fewer than 5 riddles
    while len(row) < 11:  # id + 5 riddles (each with question and answer)
        row.extend(['', ''])
    row.extend([questions_count, points_per_question])
    cross_data.append(row)

with open(f'{DATA_DIR}/crossword_questions.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(cross_headers)
    writer.writerows(cross_data)

# --- 4. USERS & LEADERBOARDS ---
# Initialize empty user and leaderboard files if not exist
if not os.path.exists(f'{DATA_DIR}/users.csv'):
    with open(f'{DATA_DIR}/users.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['username', 'password'])

if not os.path.exists(f'{DATA_DIR}/leaderboard.csv'):
    with open(f'{DATA_DIR}/leaderboard.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['game_type', 'username', 'score', 'date'])

print("Data setup complete! CSV files created in 'data' folder (including ~300 questions pool).")