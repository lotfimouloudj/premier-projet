import sqlite3

# INITIALISATION DE LA BASE DE DONNÉES
def init_db():
    conn = sqlite3.connect('etuplus.db')
    cur = conn.cursor()

    # Table des utilisateurs
    cur.execute('''
        CREATE TABLE IF NOT EXISTS utilisateur(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
        )
    ''')

    # Table des messages avec sujet
    cur.execute('''
        CREATE TABLE IF NOT EXISTS message (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL,
            sujet TEXT NOT NULL,
            content TEXT NOT NULL,
            parent_id INTEGER DEFAULT NULL,
            date_envoi TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (parent_id) REFERENCES message(id)
        )
    ''')

    # Table des procédures
    cur.execute('''
        CREATE TABLE IF NOT EXISTS procedure (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            template_file TEXT NOT NULL
        )
    ''')

    # Insertion des 8 procédures par défaut
    cur.execute("SELECT COUNT(*) FROM procedure")
    if cur.fetchone()[0] == 0:
        procedures = [
            ("Demande de visa étudiant", "Demande de visa pour étudier en France", "Administratif", "visa.html"),
            ("Inscription à la sécurité sociale", "Inscription à la CPAM pour les soins", "Santé", "securite.html"),
            ("Ouverture d'un compte bancaire", "Ouvrir un compte en tant qu'étudiant", "Finances", "banque.html"),
            ("Demande d'APL", "Aide au logement", "Logement", "apl.html"),
            ("Renouvellement du titre de séjour", "Renouvellement annuel", "Administratif", "titre_sejour.html"),
            ("Inscription à l'université", "S'inscrire dans un établissement", "Études", "universite.html"),
            ("Demande de bourse", "Bourse du CROUS", "Finances", "bourse.html"),
            ("Carte de séjour étudiant", "Première demande de carte", "Administratif", "carte_sejour.html"),
        ]
        cur.executemany("INSERT INTO procedure (title, description, category, template_file) VALUES (?, ?, ?, ?)", procedures)
    
    conn.commit()
    conn.close()

# ==================== GESTION DES UTILISATEURS ====================

def user_exists(email):
    """Vérifie si un email existe déjà"""
    conn = sqlite3.connect('etuplus.db')
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM utilisateur WHERE email = ?", (email,))
    nombre = cur.fetchone()[0]
    conn.close()
    return nombre > 0

def new_user(name, email, password):
    """Ajoute un utilisateur, retourne -1 si email existe"""
    if user_exists(email):
        return -1
    conn = sqlite3.connect('etuplus.db')
    cur = conn.cursor()
    cur.execute("INSERT INTO utilisateur (name, email, password) VALUES (?, ?, ?)", (name, email, password))
    conn.commit()
    nouvel_id = cur.lastrowid
    conn.close()
    return nouvel_id

def login(email, password):
    """Retourne l'id utilisateur si identifiants corrects, sinon -1"""
    conn = sqlite3.connect('etuplus.db')
    cur = conn.cursor()
    cur.execute("SELECT id FROM utilisateur WHERE email = ? AND password = ?", (email, password))
    resultat = cur.fetchone()
    conn.close()
    return resultat[0] if resultat else -1

# ==================== GESTION DES PROCÉDURES ====================

def get_all_procedures():
    """Retourne toutes les procédures"""
    conn = sqlite3.connect('etuplus.db')
    cur = conn.cursor()
    cur.execute("SELECT id, title, description, category, template_file FROM procedure")
    resultat = cur.fetchall()
    conn.close()
    return resultat

def get_procedure(procedure_id):
    """Retourne une procédure par son id"""
    conn = sqlite3.connect('etuplus.db')
    cur = conn.cursor()
    cur.execute("SELECT id, title, description, category, template_file FROM procedure WHERE id = ?", (procedure_id,))
    resultat = cur.fetchone()
    conn.close()
    return resultat

# ==================== GESTION DES MESSAGES ====================

def new_message(sender_id, sujet, content, parent_id=None):
    """Ajoute un nouveau message ou une réponse"""
    conn = sqlite3.connect('etuplus.db')
    cur = conn.cursor()
    cur.execute("INSERT INTO message (sender_id, sujet, content, parent_id) VALUES (?, ?, ?, ?)", 
                (sender_id, sujet, content, parent_id))
    conn.commit()
    conn.close()

def get_all_messages():
    """Retourne tous les messages avec les réponses"""
    conn = sqlite3.connect('etuplus.db')
    cur = conn.cursor()
    cur.execute("""
        SELECT message.id, utilisateur.name, message.sujet, message.content, message.date_envoi, message.parent_id
        FROM message 
        JOIN utilisateur ON message.sender_id = utilisateur.id 
        ORDER BY message.id ASC
    """)
    resultat = cur.fetchall()
    conn.close()
    return resultat

def get_message_by_id(message_id):
    """Retourne un message spécifique"""
    conn = sqlite3.connect('etuplus.db')
    cur = conn.cursor()
    cur.execute("SELECT id, sujet, content FROM message WHERE id = ?", (message_id,))
    resultat = cur.fetchone()
    conn.close()
    return resultat

def get_reponses(parent_id):
    """Retourne toutes les réponses d'un message"""
    conn = sqlite3.connect('etuplus.db')
    cur = conn.cursor()
    cur.execute("""
        SELECT message.id, utilisateur.name, message.content, message.date_envoi
        FROM message 
        JOIN utilisateur ON message.sender_id = utilisateur.id 
        WHERE message.parent_id = ?
        ORDER BY message.id ASC
    """, (parent_id,))
    resultat = cur.fetchall()
    conn.close()
    return resultat