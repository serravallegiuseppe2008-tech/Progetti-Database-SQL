from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from pathlib import Path
from datetime import date, datetime, timedelta
import sqlite3, json, hashlib, hmac, secrets, mimetypes

BASE_DIR=Path(__file__).resolve().parent
DB_PATH=BASE_DIR/'nutriflow.db'
SESSIONS={}
FOODS=[('Avena', 389, 16.9, 66.3, 6.9, 'Colazione', '🥣'), ('Corn flakes', 357, 7.5, 84, 0.8, 'Colazione', '🥣'), ('Muesli', 370, 10, 64, 8, 'Colazione', '🥣'), ('Pane bianco', 265, 9, 49, 3.2, 'Pane e prodotti da forno', '🍞'), ('Pane integrale', 247, 13, 41, 4.2, 'Pane e prodotti da forno', '🍞'), ('Fette biscottate', 395, 11, 75, 6, 'Colazione', '🍞'), ('Brioche semplice', 406, 8, 45, 22, 'Colazione', '🥐'), ('Biscotti secchi', 430, 7, 72, 13, 'Dolci e snack', '🍪'), ('Pancake', 227, 6.4, 28, 10, 'Colazione', '🥞'), ('Riso bianco cotto', 130, 2.7, 28, 0.3, 'Primi e cereali', '🍚'), ('Riso basmati cotto', 121, 3.5, 25, 0.4, 'Primi e cereali', '🍚'), ('Riso integrale cotto', 123, 2.7, 25.6, 1, 'Primi e cereali', '🍚'), ('Pasta cotta', 158, 5.8, 30.9, 0.9, 'Primi e cereali', '🍝'), ('Pasta integrale cotta', 149, 5.5, 30, 1.4, 'Primi e cereali', '🍝'), ('Cous cous cotto', 112, 3.8, 23, 0.2, 'Primi e cereali', '🍲'), ('Quinoa cotta', 120, 4.4, 21.3, 1.9, 'Primi e cereali', '🌾'), ('Farro cotto', 127, 4.3, 26, 0.7, 'Primi e cereali', '🌾'), ('Polenta cotta', 85, 1.7, 18.5, 0.4, 'Primi e cereali', '🌽'), ('Gnocchi di patate', 150, 3.5, 32, 1, 'Primi e cereali', '🥔'), ('Lasagna', 170, 8, 18, 7, 'Primi e cereali', '🍝'), ('Pizza margherita', 266, 11, 33, 10, 'Primi e cereali', '🍕'), ('Petto di pollo', 165, 31, 0, 3.6, 'Carne', '🍗'), ('Tacchino', 135, 29, 0, 1.6, 'Carne', '🦃'), ('Manzo magro', 217, 26, 0, 12, 'Carne', '🥩'), ('Vitello', 172, 29, 0, 6, 'Carne', '🥩'), ('Maiale magro', 242, 27, 0, 14, 'Carne', '🥩'), ('Prosciutto cotto', 145, 20, 1.5, 7, 'Carne', '🥓'), ('Prosciutto crudo', 270, 27, 0.5, 18, 'Carne', '🥓'), ('Bresaola', 151, 32, 0, 2.6, 'Carne', '🥩'), ('Salame', 407, 22, 1, 34, 'Carne', '🥓'), ('Salsiccia', 301, 16, 2, 26, 'Carne', '🌭'), ('Hamburger di manzo', 250, 26, 0, 15, 'Carne', '🍔'), ('Pollo arrosto', 190, 29, 0, 8, 'Carne', '🍗'), ('Salmone', 208, 20, 0, 13, 'Pesce', '🐟'), ('Tonno al naturale', 116, 26, 0, 1, 'Pesce', '🐟'), ("Tonno sott'olio sgocciolato", 198, 29, 0, 8, 'Pesce', '🐟'), ('Merluzzo', 82, 18, 0, 0.7, 'Pesce', '🐟'), ('Orata', 121, 20, 0, 4.8, 'Pesce', '🐟'), ('Branzino', 124, 24, 0, 2.5, 'Pesce', '🐟'), ('Gamberi', 99, 24, 0.2, 0.3, 'Pesce', '🦐'), ('Calamari', 92, 15.6, 3.1, 1.4, 'Pesce', '🦑'), ('Sgombro', 205, 19, 0, 14, 'Pesce', '🐟'), ('Uovo intero', 143, 12.6, 0.7, 9.5, 'Uova e legumi', '🥚'), ('Albume', 52, 11, 0.7, 0.2, 'Uova e legumi', '🥚'), ('Lenticchie cotte', 116, 9, 20, 0.4, 'Uova e legumi', '🫘'), ('Ceci cotti', 164, 8.9, 27, 2.6, 'Uova e legumi', '🫘'), ('Fagioli borlotti cotti', 127, 8.7, 22.8, 0.5, 'Uova e legumi', '🫘'), ('Piselli cotti', 84, 5.4, 15, 0.4, 'Uova e legumi', '🫛'), ('Tofu', 76, 8, 1.9, 4.8, 'Uova e legumi', '◻️'), ('Tempeh', 193, 20, 7.6, 11, 'Uova e legumi', '🫘'), ('Latte intero', 61, 3.2, 4.8, 3.3, 'Latticini', '🥛'), ('Latte parzialmente scremato', 46, 3.3, 4.8, 1.6, 'Latticini', '🥛'), ('Latte scremato', 34, 3.4, 5, 0.1, 'Latticini', '🥛'), ('Yogurt bianco intero', 61, 3.5, 4.7, 3.3, 'Latticini', '🥛'), ('Yogurt greco 0%', 59, 10.3, 3.6, 0.4, 'Latticini', '🥣'), ('Mozzarella', 280, 18, 3, 22, 'Latticini', '🧀'), ('Parmigiano', 402, 32, 0, 30, 'Latticini', '🧀'), ('Ricotta vaccina', 174, 11, 3, 13, 'Latticini', '🧀'), ('Fiocchi di latte', 98, 11, 3.4, 4.3, 'Latticini', '🧀'), ('Mela', 52, 0.3, 13.8, 0.2, 'Frutta', '🍎'), ('Banana', 89, 1.1, 22.8, 0.3, 'Frutta', '🍌'), ('Arancia', 47, 0.9, 11.8, 0.1, 'Frutta', '🍊'), ('Mandarino', 53, 0.8, 13.3, 0.3, 'Frutta', '🍊'), ('Pera', 57, 0.4, 15.2, 0.1, 'Frutta', '🍐'), ('Pesca', 39, 0.9, 9.5, 0.3, 'Frutta', '🍑'), ('Kiwi', 61, 1.1, 14.7, 0.5, 'Frutta', '🥝'), ('Fragole', 32, 0.7, 7.7, 0.3, 'Frutta', '🍓'), ('Mirtilli', 57, 0.7, 14.5, 0.3, 'Frutta', '🫐'), ('Uva', 69, 0.7, 18.1, 0.2, 'Frutta', '🍇'), ('Ananas', 50, 0.5, 13.1, 0.1, 'Frutta', '🍍'), ('Mango', 60, 0.8, 15, 0.4, 'Frutta', '🥭'), ('Anguria', 30, 0.6, 7.6, 0.2, 'Frutta', '🍉'), ('Melone', 34, 0.8, 8.2, 0.2, 'Frutta', '🍈'), ('Avocado', 160, 2, 8.5, 14.7, 'Frutta', '🥑'), ('Pomodoro', 18, 0.9, 3.9, 0.2, 'Verdura', '🍅'), ('Lattuga', 15, 1.4, 2.9, 0.2, 'Verdura', '🥬'), ('Zucchina', 17, 1.2, 3.1, 0.3, 'Verdura', '🥒'), ('Melanzana', 25, 1, 6, 0.2, 'Verdura', '🍆'), ('Peperone', 31, 1, 6, 0.3, 'Verdura', '🫑'), ('Carota', 41, 0.9, 9.6, 0.2, 'Verdura', '🥕'), ('Broccoli', 34, 2.8, 6.6, 0.4, 'Verdura', '🥦'), ('Cavolfiore', 25, 1.9, 5, 0.3, 'Verdura', '🥦'), ('Spinaci', 23, 2.9, 3.6, 0.4, 'Verdura', '🥬'), ('Patata bollita', 87, 1.9, 20, 0.1, 'Verdura', '🥔'), ('Funghi champignon', 22, 3.1, 3.3, 0.3, 'Verdura', '🍄'), ('Mandorle', 579, 21, 22, 50, 'Frutta secca', '🌰'), ('Noci', 654, 15, 14, 65, 'Frutta secca', '🌰'), ('Nocciole', 628, 15, 17, 61, 'Frutta secca', '🌰'), ('Pistacchi', 562, 20, 28, 45, 'Frutta secca', '🌰'), ('Anacardi', 553, 18, 30, 44, 'Frutta secca', '🥜'), ('Arachidi', 567, 26, 16, 49, 'Frutta secca', '🥜'), ('Burro di arachidi', 588, 25, 20, 50, 'Frutta secca', '🥜'), ("Olio extravergine d'oliva", 884, 0, 0, 100, 'Condimenti', '🫒'), ('Burro', 717, 0.9, 0.1, 81, 'Condimenti', '🧈'), ('Maionese', 680, 1, 1, 75, 'Condimenti', '🥫'), ('Ketchup', 112, 1.3, 26, 0.2, 'Condimenti', '🍅'), ('Pesto', 470, 5, 7, 46, 'Condimenti', '🌿'), ('Hummus', 166, 7.9, 14, 9.6, 'Condimenti', '🫘'), ('Zucchero', 387, 0, 100, 0, 'Dolci e snack', '🍬'), ('Miele', 304, 0.3, 82, 0, 'Dolci e snack', '🍯'), ('Cioccolato fondente 70%', 598, 7.8, 46, 43, 'Dolci e snack', '🍫'), ('Cioccolato al latte', 535, 7.6, 59, 30, 'Dolci e snack', '🍫'), ('Gelato alla crema', 207, 3.5, 24, 11, 'Dolci e snack', '🍦'), ('Patatine fritte', 312, 3.4, 41, 15, 'Dolci e snack', '🍟'), ('Popcorn senza burro', 387, 13, 78, 4.5, 'Dolci e snack', '🍿'), ('Cracker', 430, 10, 70, 12, 'Dolci e snack', '🍘'), ('Coca-Cola', 42, 0, 10.6, 0, 'Bevande', '🥤'), ("Succo d'arancia", 45, 0.7, 10.4, 0.2, 'Bevande', '🧃'), ('Cappuccino senza zucchero', 45, 2.4, 4.5, 2.1, 'Bevande', '☕'), ('Caffè espresso', 2, 0.1, 0, 0, 'Bevande', '☕'), ('Tè senza zucchero', 1, 0, 0.2, 0, 'Bevande', '🍵'), ('Acqua', 0, 0, 0, 0, 'Bevande', '💧'), ('Riso venere cotto', 145, 4.1, 31, 1.2, 'Primi e cereali', '🍚'), ('Orzo perlato cotto', 123, 2.3, 28.2, 0.4, 'Primi e cereali', '🌾'), ('Bulgur cotto', 83, 3.1, 18.6, 0.2, 'Primi e cereali', '🌾'), ('Piadina', 330, 8.5, 52, 10, 'Pane e prodotti da forno', '🫓'), ('Focaccia', 285, 8, 48, 7, 'Pane e prodotti da forno', '🥖'), ('Pane di segale', 259, 8.5, 48, 3.3, 'Pane e prodotti da forno', '🍞'), ('Bagel', 250, 10, 49, 1.5, 'Pane e prodotti da forno', '🥯'), ('Petto di anatra', 201, 23.5, 0, 11, 'Carne', '🍗'), ('Coniglio', 173, 33, 0, 3.5, 'Carne', '🍖'), ('Mortadella', 311, 16, 1, 27, 'Carne', '🥓'), ('Speck', 300, 30, 0.5, 20, 'Carne', '🥓'), ('Wurstel', 290, 12, 2, 26, 'Carne', '🌭'), ('Trota', 148, 20.5, 0, 6.5, 'Pesce', '🐟'), ('Pesce spada', 144, 23, 0, 5, 'Pesce', '🐟'), ('Polpo', 82, 15, 2.2, 1, 'Pesce', '🐙'), ('Cozze', 86, 12, 3.7, 2.2, 'Pesce', '🦪'), ('Vongole', 74, 12.8, 2.6, 1, 'Pesce', '🦪'), ('Fagioli cannellini cotti', 114, 7.5, 20.3, 0.5, 'Uova e legumi', '🫘'), ('Edamame', 121, 11.9, 8.9, 5.2, 'Uova e legumi', '🫛'), ('Seitan', 141, 24.7, 12.3, 1.9, 'Uova e legumi', '🌱'), ('Skyr', 63, 11, 4, 0.2, 'Latticini', '🥣'), ('Kefir', 64, 3.5, 4.8, 3.5, 'Latticini', '🥛'), ('Provolone', 351, 26, 2.1, 27, 'Latticini', '🧀'), ('Gorgonzola', 353, 21, 2.3, 29, 'Latticini', '🧀'), ('Feta', 264, 14, 4.1, 21, 'Latticini', '🧀'), ('Albicocca', 48, 1.4, 11.1, 0.4, 'Frutta', '🍑'), ('Prugna', 46, 0.7, 11.4, 0.3, 'Frutta', '🟣'), ('Melograno', 83, 1.7, 18.7, 1.2, 'Frutta', '🔴'), ('Pompelmo', 42, 0.8, 10.7, 0.1, 'Frutta', '🍊'), ('Fico', 74, 0.8, 19.2, 0.3, 'Frutta', '🟣'), ('Datteri', 282, 2.5, 75, 0.4, 'Frutta', '🌴'), ('Cocco fresco', 354, 3.3, 15, 33, 'Frutta', '🥥'), ('Asparagi', 20, 2.2, 3.9, 0.1, 'Verdura', '🌿'), ('Zucca', 26, 1, 6.5, 0.1, 'Verdura', '🎃'), ('Cipolla', 40, 1.1, 9.3, 0.1, 'Verdura', '🧅'), ('Aglio', 149, 6.4, 33, 0.5, 'Verdura', '🧄'), ('Fagiolini', 31, 1.8, 7, 0.2, 'Verdura', '🫛'), ('Rucola', 25, 2.6, 3.7, 0.7, 'Verdura', '🥬'), ('Cavolo cappuccio', 25, 1.3, 5.8, 0.1, 'Verdura', '🥬'), ('Barbabietola', 43, 1.6, 10, 0.2, 'Verdura', '\U0001fadc'), ('Pinoli', 673, 13.7, 13, 68, 'Frutta secca', '🌰'), ('Semi di girasole', 584, 20.8, 20, 51.5, 'Frutta secca', '🌻'), ('Semi di lino', 534, 18.3, 29, 42, 'Frutta secca', '🌱'), ('Tahina', 595, 17, 21, 54, 'Condimenti', '🥜'), ('Salsa di soia', 53, 8.1, 4.9, 0.6, 'Condimenti', '🥫'), ('Senape', 66, 4.4, 5.8, 4, 'Condimenti', '🥫'), ('Aceto balsamico', 88, 0.5, 17, 0, 'Condimenti', '🫙'), ('Tiramisù', 240, 5, 28, 12, 'Dolci e snack', '🍰'), ('Cheesecake', 321, 5.5, 26, 22, 'Dolci e snack', '🍰'), ('Croissant al cioccolato', 421, 7, 45, 24, 'Dolci e snack', '🥐'), ('Wafer', 500, 6, 63, 25, 'Dolci e snack', '🍫'), ('Nutella', 539, 6.3, 57.5, 30.9, 'Dolci e snack', '🍫'), ('Marshmallow', 318, 1.8, 81, 0.2, 'Dolci e snack', '🍬'), ('Latte di mandorla senza zucchero', 15, 0.6, 0.3, 1.2, 'Bevande', '🥛'), ('Latte di soia', 43, 3.6, 2.9, 2, 'Bevande', '🥛'), ('Energy drink', 45, 0, 11, 0, 'Bevande', '🥤'), ('Tè freddo zuccherato', 30, 0, 7.5, 0, 'Bevande', '🧋'), ('Whey protein', 390, 78, 8, 6, 'Integratori alimentari', '🥤'), ('Barretta proteica', 360, 30, 35, 12, 'Integratori alimentari', '🍫'), ('Granola', 471, 10, 64, 20, 'Colazione', '🥣'), ('Crema di riso', 360, 7, 80, 1, 'Colazione', '🥣')]

def db():
    c=sqlite3.connect(DB_PATH); c.row_factory=sqlite3.Row; return c

def hash_password(password, salt=None):
    salt=salt or secrets.token_bytes(16)
    h=hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 200000)
    return salt.hex(), h.hex()

def verify_password(password,salt_hex,hash_hex):
    _,calc=hash_password(password,bytes.fromhex(salt_hex)); return hmac.compare_digest(calc,hash_hex)

def column_names(c, table):
    return {r['name'] for r in c.execute(f'PRAGMA table_info({table})')}

def ensure_column(c, table, definition):
    name=definition.split()[0]
    if name not in column_names(c,table): c.execute(f'ALTER TABLE {table} ADD COLUMN {definition}')

def init_db():
    c=db(); c.executescript("""
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,username TEXT UNIQUE NOT NULL,salt TEXT NOT NULL,password_hash TEXT NOT NULL,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS profiles(user_id INTEGER PRIMARY KEY,sex TEXT DEFAULT 'male',age INTEGER DEFAULT 18,weight REAL DEFAULT 70,height REAL DEFAULT 175,activity REAL DEFAULT 1.55,goal INTEGER DEFAULT 0,bmr REAL DEFAULT 0,tdee REAL DEFAULT 0,target_calories INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS foods(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,kcal REAL,protein REAL,carbs REAL,fat REAL,category TEXT,icon TEXT);
    CREATE TABLE IF NOT EXISTS custom_foods(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER,name TEXT,kcal REAL,protein REAL,carbs REAL,fat REAL,category TEXT,icon TEXT);
    CREATE TABLE IF NOT EXISTS entries(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER,day TEXT,meal TEXT,food_name TEXT,kcal REAL,protein REAL,carbs REAL,fat REAL,grams REAL,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS weight_logs(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL,day TEXT NOT NULL,weight REAL NOT NULL,created_at TEXT DEFAULT CURRENT_TIMESTAMP,UNIQUE(user_id,day));
    CREATE INDEX IF NOT EXISTS idx_entries_user_day ON entries(user_id,day);
    CREATE INDEX IF NOT EXISTS idx_weight_user_day ON weight_logs(user_id,day);
    """)
    ensure_column(c,'profiles',"display_name TEXT DEFAULT ''")
    ensure_column(c,'profiles',"target_mode TEXT DEFAULT 'auto'")
    ensure_column(c,'profiles',"custom_target INTEGER DEFAULT 2000")
    ensure_column(c,'profiles',"protein_goal REAL DEFAULT 0")
    ensure_column(c,'profiles',"carbs_goal REAL DEFAULT 0")
    ensure_column(c,'profiles',"fat_goal REAL DEFAULT 0")
    ensure_column(c,'profiles',"theme TEXT DEFAULT 'emerald'")
    # Le colonne *_goal conservano il valore EFFETTIVO usato dal diario.
    # Le colonne *_goal_custom conservano solo il valore scelto manualmente.
    # NULL significa: calcolo automatico.
    ensure_column(c,'profiles',"protein_goal_custom REAL")
    ensure_column(c,'profiles',"carbs_goal_custom REAL")
    ensure_column(c,'profiles',"fat_goal_custom REAL")

    # Migrazione dalle versioni precedenti: se un vecchio valore coincide con
    # il calcolo automatico, resta automatico; altrimenti viene conservato
    # come obiettivo personalizzato.
    rows=c.execute('SELECT * FROM profiles').fetchall()
    for row in rows:
        d=dict(row); target=float(d.get('target_calories') or 0)
        expected={
            'protein': round(target*.25/4,1) if target else 0,
            'carbs': round(target*.45/4,1) if target else 0,
            'fat': round(target*.30/9,1) if target else 0,
        }
        updates=[]; values=[]
        for key,col in [('protein','protein_goal'),('carbs','carbs_goal'),('fat','fat_goal')]:
            custom_col=col+'_custom'
            if d.get(custom_col) is None:
                old=float(d.get(col) or 0)
                if old>0 and expected[key]>0 and abs(old-expected[key])>1.0:
                    updates.append(custom_col+'=?'); values.append(old)
        if updates:
            values.append(d['user_id'])
            c.execute('UPDATE profiles SET '+','.join(updates)+' WHERE user_id=?',values)

    # Inserisce solo gli alimenti mancanti, così gli aggiornamenti aggiungono
    # nuovi cibi anche a database già esistenti.
    present={r['name'].lower() for r in c.execute('SELECT name FROM foods')}
    missing=[x for x in FOODS if x[0].lower() not in present]
    if missing:
        c.executemany('INSERT INTO foods(name,kcal,protein,carbs,fat,category,icon) VALUES(?,?,?,?,?,?,?)',missing)
    c.commit(); c.close()


def user_from_cookie(handler):
    cookie=handler.headers.get('Cookie','')
    for part in cookie.split(';'):
        if '=' in part:
            k,v=part.strip().split('=',1)
            if k=='nf_session' and v in SESSIONS: return SESSIONS[v]
    return None

def html_page(name): return (BASE_DIR/'templates'/name).read_bytes()

def profile_dict(c,u):
    row=c.execute('SELECT * FROM profiles WHERE user_id=?',(u,)).fetchone()
    if not row:
        c.execute('INSERT INTO profiles(user_id) VALUES(?)',(u,)); c.commit(); row=c.execute('SELECT * FROM profiles WHERE user_id=?',(u,)).fetchone()
    return dict(row)

def _number(value, fallback=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return float(fallback)


def _custom_macro(d, old, name):
    # Nei form 0 / vuoto = automatico. Se il campo non viene inviato,
    # manteniamo il valore personalizzato già salvato (se presente).
    custom_col=name+'_custom'
    if name in d:
        value=_number(d.get(name),0)
        return value if value>0 else None
    old_custom=old.get(custom_col)
    return _number(old_custom,0) if old_custom not in (None,'') and _number(old_custom,0)>0 else None


def calc_profile(d, old=None):
    old=old or {}
    sex=d.get('sex',old.get('sex','male'))
    sex=sex if sex in ('male','female') else 'male'
    age=max(14,min(100,int(_number(d.get('age',old.get('age',18)),18))))
    weight=max(30,min(350,_number(d.get('weight',old.get('weight',70)),70)))
    height=max(120,min(240,_number(d.get('height',old.get('height',175)),175)))
    activity=_number(d.get('activity',old.get('activity',1.55)),1.55)
    if activity not in (1.2,1.375,1.55,1.725,1.9): activity=1.55
    goal=int(_number(d.get('goal',old.get('goal',0)),0))

    bmr=10*weight+6.25*height-5*age+(5 if sex=='male' else -161)
    tdee=bmr*activity

    target_mode=d.get('target_mode',old.get('target_mode','auto'))
    target_mode=target_mode if target_mode in ('auto','custom') else 'auto'
    custom_target=max(800,min(8000,int(_number(d.get('custom_target',old.get('custom_target',2000) or 2000),2000))))
    target=custom_target if target_mode=='custom' else max(1200,round(tdee+goal))

    protein_custom=_custom_macro(d,old,'protein_goal')
    carbs_custom=_custom_macro(d,old,'carbs_goal')
    fat_custom=_custom_macro(d,old,'fat_goal')

    protein_effective=round(protein_custom if protein_custom is not None else target*.25/4,1)
    carbs_effective=round(carbs_custom if carbs_custom is not None else target*.45/4,1)
    fat_effective=round(fat_custom if fat_custom is not None else target*.30/9,1)

    return dict(
        sex=sex, age=age, weight=weight, height=height, activity=activity,
        goal=goal, bmr=bmr, tdee=tdee, target_calories=target,
        target_mode=target_mode, custom_target=custom_target,
        protein_goal=protein_effective, carbs_goal=carbs_effective, fat_goal=fat_effective,
        protein_goal_custom=protein_custom, carbs_goal_custom=carbs_custom, fat_goal_custom=fat_custom,
    )


def store_profile_calculations(c,u,p,display_name=None,theme=None):
    fields="""sex=?,age=?,weight=?,height=?,activity=?,goal=?,bmr=?,tdee=?,target_calories=?,target_mode=?,custom_target=?,protein_goal=?,carbs_goal=?,fat_goal=?,protein_goal_custom=?,carbs_goal_custom=?,fat_goal_custom=?"""
    vals=[p['sex'],p['age'],p['weight'],p['height'],p['activity'],p['goal'],p['bmr'],p['tdee'],p['target_calories'],p['target_mode'],p['custom_target'],p['protein_goal'],p['carbs_goal'],p['fat_goal'],p['protein_goal_custom'],p['carbs_goal_custom'],p['fat_goal_custom']]
    if display_name is not None:
        fields+=',display_name=?'; vals.append(display_name)
    if theme is not None:
        fields+=',theme=?'; vals.append(theme)
    vals.append(u)
    c.execute('UPDATE profiles SET '+fields+' WHERE user_id=?',vals)


def recalc_saved_profile(c,u,overrides=None):
    old=profile_dict(c,u)
    p=calc_profile(overrides or {},old)
    store_profile_calculations(c,u,p)
    return p


def profile_api_view(row, username=None, created_at=None):
    p=dict(row)
    # Nel profilo mostriamo 0 per un macro automatico, ma forniamo anche
    # il valore effettivo che il diario usa nelle barre.
    p['effective_protein_goal']=p.get('protein_goal') or 0
    p['effective_carbs_goal']=p.get('carbs_goal') or 0
    p['effective_fat_goal']=p.get('fat_goal') or 0
    p['protein_goal']=p.get('protein_goal_custom') or 0
    p['carbs_goal']=p.get('carbs_goal_custom') or 0
    p['fat_goal']=p.get('fat_goal_custom') or 0
    if p.get('weight') and p.get('height'):
        p['bmi']=round(p['weight']/((p['height']/100)**2),1)
    else:
        p['bmi']=0
    if username is not None: p['username']=username
    if created_at is not None: p['created_at']=created_at
    return p


class Handler(BaseHTTPRequestHandler):
    def log_message(self,fmt,*args): pass
    def send_bytes(self,data,ctype='text/html; charset=utf-8',status=200,headers=None):
        self.send_response(status); self.send_header('Content-Type',ctype); self.send_header('Content-Length',str(len(data)))
        if headers:
            for k,v in headers.items(): self.send_header(k,v)
        self.end_headers(); self.wfile.write(data)
    def send_json(self,obj,status=200): self.send_bytes(json.dumps(obj,ensure_ascii=False).encode(),'application/json; charset=utf-8',status)
    def redirect(self,path,cookie=None):
        self.send_response(302); self.send_header('Location',path)
        if cookie:self.send_header('Set-Cookie',cookie)
        self.end_headers()
    def body(self):
        n=int(self.headers.get('Content-Length','0') or 0); return self.rfile.read(n)
    def json_body(self): return json.loads(self.body() or b'{}')
    def form_body(self): return {k:v[0] for k,v in parse_qs(self.body().decode()).items()}
    def require_user(self):
        u=user_from_cookie(self)
        if not u:self.send_json({'error':'unauthorized'},401);return None
        return u
    def serve_auth_page(self,name,u):
        if not u:return self.redirect('/login')
        data=html_page(name).replace(b'__TODAY__',date.today().isoformat().encode()); return self.send_bytes(data)
    def do_GET(self):
        u=user_from_cookie(self); url=urlparse(self.path); path=url.path
        if path=='/': return self.redirect('/dashboard' if u else '/login')
        if path=='/login': return self.send_bytes(html_page('login.html'))
        if path=='/register': return self.send_bytes(html_page('register.html'))
        if path=='/dashboard': return self.serve_auth_page('dashboard.html',u)
        if path=='/profile': return self.serve_auth_page('profile.html',u)
        if path=='/logout':
            cookie=self.headers.get('Cookie',''); tok=None
            for part in cookie.split(';'):
                if part.strip().startswith('nf_session='): tok=part.strip().split('=',1)[1]
            if tok: SESSIONS.pop(tok,None)
            return self.redirect('/login','nf_session=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax')
        if path.startswith('/static/'):
            f=(BASE_DIR/path.lstrip('/')).resolve()
            if not str(f).startswith(str(BASE_DIR)) or not f.exists(): return self.send_bytes(b'not found','text/plain',404)
            return self.send_bytes(f.read_bytes(),mimetypes.guess_type(str(f))[0] or 'application/octet-stream')
        if path=='/api/me':
            if not u:return self.send_json({'error':'unauthorized'},401)
            c=db(); row=c.execute('SELECT username FROM users WHERE id=?',(u,)).fetchone(); p=profile_dict(c,u); c.close(); return self.send_json({'username':row['username'],'display_name':p.get('display_name') or row['username'],'theme':p.get('theme','emerald')})
        if path=='/api/profile':
            if not u:return self.send_json({'error':'unauthorized'},401)
            c=db(); recalc_saved_profile(c,u); c.commit(); p=profile_dict(c,u); user=c.execute('SELECT username,created_at FROM users WHERE id=?',(u,)).fetchone(); view=profile_api_view(p,user['username'],user['created_at']); c.close(); return self.send_json(view)
        if path=='/api/foods':
            if not u:return self.send_json({'error':'unauthorized'},401)
            qs=parse_qs(url.query); q=qs.get('q',[''])[0].lower().strip(); cat=qs.get('category',['Tutti'])[0]
            c=db(); base=[dict(r)|{'source':'base'} for r in c.execute('SELECT * FROM foods ORDER BY name')]; custom=[dict(r)|{'source':'custom'} for r in c.execute('SELECT * FROM custom_foods WHERE user_id=? ORDER BY name',(u,))]; c.close(); items=base+custom
            if cat!='Tutti':items=[x for x in items if x['category']==cat]
            if q:items=[x for x in items if q in x['name'].lower() or q in x['category'].lower()]
            return self.send_json(items)
        if path.startswith('/api/day/'):
            if not u:return self.send_json({'error':'unauthorized'},401)
            day=path.split('/')[-1]
            try:datetime.strptime(day,'%Y-%m-%d')
            except:return self.send_json({'error':'bad date'},400)
            c=db(); rows=[dict(r) for r in c.execute('SELECT * FROM entries WHERE user_id=? AND day=? ORDER BY id',(u,day))]; prof=profile_dict(c,u); w=c.execute('SELECT weight FROM weight_logs WHERE user_id=? AND day=?',(u,day)).fetchone(); c.close(); return self.send_json({'entries':rows,'profile':prof,'weight':w['weight'] if w else None})
        if path=='/api/history':
            if not u:return self.send_json({'error':'unauthorized'},401)
            qs=parse_qs(url.query); days=max(7,min(90,int(qs.get('days',['14'])[0]))); end_s=qs.get('end',[date.today().isoformat()])[0]
            try:end=datetime.strptime(end_s,'%Y-%m-%d').date()
            except:end=date.today()
            start=end-timedelta(days=days-1); c=db(); rows=c.execute('SELECT day,ROUND(SUM(kcal),1) kcal,ROUND(SUM(protein),1) protein,ROUND(SUM(carbs),1) carbs,ROUND(SUM(fat),1) fat FROM entries WHERE user_id=? AND day BETWEEN ? AND ? GROUP BY day ORDER BY day',(u,start.isoformat(),end.isoformat())).fetchall(); prof=profile_dict(c,u); c.close(); by={r['day']:dict(r) for r in rows}; data=[]
            for i in range(days):
                ds=(start+timedelta(days=i)).isoformat(); data.append(by.get(ds,{'day':ds,'kcal':0,'protein':0,'carbs':0,'fat':0}))
            vals=[x['kcal'] for x in data if x['kcal']>0]; avg=round(sum(vals)/len(vals),1) if vals else 0
            return self.send_json({'days':data,'target':prof['target_calories'],'average':avg,'total':round(sum(x['kcal'] for x in data),1)})
        if path=='/api/weights':
            if not u:return self.send_json({'error':'unauthorized'},401)
            qs=parse_qs(url.query); days=max(7,min(365,int(qs.get('days',['30'])[0]))); end=date.today(); start=end-timedelta(days=days-1); c=db(); rows=[dict(r) for r in c.execute('SELECT day,weight FROM weight_logs WHERE user_id=? AND day BETWEEN ? AND ? ORDER BY day',(u,start.isoformat(),end.isoformat()))]; c.close(); return self.send_json({'weights':rows})
        return self.send_bytes(b'Not found','text/plain',404)
    def do_POST(self):
        path=urlparse(self.path).path
        if path in ('/login','/register'):
            f=self.form_body(); username=f.get('username','').strip(); password=f.get('password','')
            if path=='/register':
                if len(username)<3 or len(password)<6:return self.redirect('/register?error=1')
                salt,ph=hash_password(password); c=db()
                try:
                    cur=c.execute('INSERT INTO users(username,salt,password_hash) VALUES(?,?,?)',(username,salt,ph)); uid=cur.lastrowid; c.execute('INSERT INTO profiles(user_id,display_name) VALUES(?,?)',(uid,username)); c.commit()
                except sqlite3.IntegrityError:c.close();return self.redirect('/register?error=exists')
                c.close()
            else:
                c=db(); row=c.execute('SELECT * FROM users WHERE username=?',(username,)).fetchone(); c.close()
                if not row or not verify_password(password,row['salt'],row['password_hash']):return self.redirect('/login?error=1')
                uid=row['id']
            tok=secrets.token_urlsafe(32); SESSIONS[tok]=uid; return self.redirect('/dashboard',f'nf_session={tok}; Path=/; HttpOnly; SameSite=Lax')
        u=self.require_user()
        if not u:return
        if path=='/api/profile':
            d=self.json_body(); c=db(); old=profile_dict(c,u); p=calc_profile(d,old)
            display=(d.get('display_name',old.get('display_name','')) or '').strip()[:60]
            theme=d.get('theme',old.get('theme','emerald')); theme=theme if theme in ('emerald','ocean','sunset','violet') else 'emerald'
            store_profile_calculations(c,u,p,display,theme); c.commit()
            row=profile_dict(c,u); user=c.execute('SELECT username,created_at FROM users WHERE id=?',(u,)).fetchone(); view=profile_api_view(row,user['username'],user['created_at']); c.close(); return self.send_json(view)
        if path=='/api/custom-food':
            d=self.json_body(); name=d.get('name','').strip()
            if not name:return self.send_json({'error':'name'},400)
            c=db();cur=c.execute('INSERT INTO custom_foods(user_id,name,kcal,protein,carbs,fat,category,icon) VALUES(?,?,?,?,?,?,?,?)',(u,name,float(d.get('kcal',0)),float(d.get('protein',0)),float(d.get('carbs',0)),float(d.get('fat',0)),d.get('category','Personalizzati'),d.get('icon','🍽️')));c.commit();fid=cur.lastrowid;c.close();return self.send_json({'ok':True,'id':fid})
        if path=='/api/entry':
            d=self.json_body(); grams=max(1,float(d.get('grams',100))); fac=grams/100; f=d['food']; meal=d.get('meal','lunch') if d.get('meal') in ('breakfast','lunch','snack','dinner') else 'lunch'; day=d.get('day',date.today().isoformat()); c=db();cur=c.execute('INSERT INTO entries(user_id,day,meal,food_name,kcal,protein,carbs,fat,grams) VALUES(?,?,?,?,?,?,?,?,?)',(u,day,meal,f['name'],float(f['kcal'])*fac,float(f['protein'])*fac,float(f['carbs'])*fac,float(f['fat'])*fac,grams));c.commit();eid=cur.lastrowid;c.close();return self.send_json({'ok':True,'id':eid})
        if path=='/api/weight':
            d=self.json_body(); day=d.get('day',date.today().isoformat())
            try: datetime.strptime(day,'%Y-%m-%d')
            except: return self.send_json({'error':'bad date'},400)
            weight=max(30,min(350,_number(d.get('weight',0),0)))
            c=db(); c.execute('INSERT INTO weight_logs(user_id,day,weight) VALUES(?,?,?) ON CONFLICT(user_id,day) DO UPDATE SET weight=excluded.weight',(u,day,weight))
            # Il peso appena salvato diventa il peso corrente e ricalcola subito
            # BMR, TDEE, BMI, calorie e macro automatici.
            recalc_saved_profile(c,u,{'weight':weight}); c.commit()
            row=profile_dict(c,u); user=c.execute('SELECT username,created_at FROM users WHERE id=?',(u,)).fetchone(); view=profile_api_view(row,user['username'],user['created_at']); c.close(); return self.send_json({'ok':True,'weight':weight,'profile':view})
        return self.send_json({'error':'not found'},404)
    def do_PATCH(self):
        u=self.require_user()
        if not u:return
        path=urlparse(self.path).path
        if path.startswith('/api/entry/'):
            eid=int(path.split('/')[-1]); d=self.json_body(); c=db(); row=c.execute('SELECT * FROM entries WHERE id=? AND user_id=?',(eid,u)).fetchone()
            if not row:c.close();return self.send_json({'error':'not found'},404)
            grams=max(1,float(d.get('grams',row['grams']))); ratio=grams/(row['grams'] or 100); meal=d.get('meal',row['meal']); meal=meal if meal in ('breakfast','lunch','snack','dinner') else row['meal']
            c.execute('UPDATE entries SET grams=?,meal=?,kcal=kcal*?,protein=protein*?,carbs=carbs*?,fat=fat*? WHERE id=?',(grams,meal,ratio,ratio,ratio,ratio,eid));c.commit();c.close();return self.send_json({'ok':True})
        return self.send_json({'error':'not found'},404)
    def do_DELETE(self):
        u=self.require_user()
        if not u:return
        path=urlparse(self.path).path; c=db()
        if path.startswith('/api/entry/'):
            eid=int(path.split('/')[-1]);c.execute('DELETE FROM entries WHERE id=? AND user_id=?',(eid,u));c.commit();c.close();return self.send_json({'ok':True})
        if path.startswith('/api/day/'):
            day=path.split('/')[-1];c.execute('DELETE FROM entries WHERE user_id=? AND day=?',(u,day));c.commit();c.close();return self.send_json({'ok':True})
        if path.startswith('/api/weight/'):
            day=path.split('/')[-1]; c.execute('DELETE FROM weight_logs WHERE user_id=? AND day=?',(u,day))
            latest=c.execute('SELECT weight FROM weight_logs WHERE user_id=? ORDER BY day DESC LIMIT 1',(u,)).fetchone()
            profile_view=None
            if latest:
                recalc_saved_profile(c,u,{'weight':latest['weight']})
                row=profile_dict(c,u); user=c.execute('SELECT username,created_at FROM users WHERE id=?',(u,)).fetchone(); profile_view=profile_api_view(row,user['username'],user['created_at'])
            c.commit(); c.close(); return self.send_json({'ok':True,'profile':profile_view})
        c.close();return self.send_json({'error':'not found'},404)

if __name__=='__main__':
    init_db(); print('NutriFlow avviato su http://127.0.0.1:5000'); ThreadingHTTPServer(('127.0.0.1',5000),Handler).serve_forever()
