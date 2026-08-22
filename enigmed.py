import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, simpledialog
from datetime import datetime
import sqlite3
import hashlib
import random

# ========== COULEURS (Design Dark "Detective Science" - style site web) ==========
COLORS = {
    'bg_primary': '#0a0a0a',      # Fond noir profond
    'bg_secondary': '#141414',    # Fond secondaire
    'bg_card': '#1a1a1a',         # Fond des cartes
    'bg_card_hover': '#2a2a2a',   # Survol des cartes
    'bg_nav': '#0a0a0a',          # Fond de la barre de navigation
    'bg_header': '#1a2a3a',       # Fond d'en-tête
    'text_primary': '#ffffff',    # Texte principal blanc
    'text_secondary': '#a0a0a0',  # Texte secondaire
    'text_muted': '#6b6b6b',      # Texte grisé
    'text_light': '#ffffff',      # Texte clair
    'accent': '#b91c1c',          # Rouge principal
    'accent_hover': '#991b1b',    # Rouge plus sombre
    'accent_light': '#ff6b6b',    # Rouge clair
    'success': '#22c55e',         # Vert
    'warning': '#facc15',         # Jaune
    'danger': '#b91c1c',          # Rouge
    'gold': '#d4a053',            # Or
    'border': '#2a2a2a',          # Bordure
}

# ========== FONTS ==========
FONTS = {
    'h1': ('Segoe UI', 32, 'bold'),
    'h2': ('Segoe UI', 24, 'bold'),
    'h3': ('Segoe UI', 18, 'bold'),
    'h4': ('Segoe UI', 14, 'bold'),
    'body': ('Segoe UI', 12, 'normal'),
    'small': ('Segoe UI', 11, 'normal'),
    'tiny': ('Segoe UI', 9, 'normal')
}

# ========== BASE DE DONNÉES (Inchangée) ==========
class Database:
    def __init__(self):
        self.conn = sqlite3.connect('enigmed.db')
        self.cursor = self.conn.cursor()
        self.create_tables()
        self.init_default_users()
        self.init_default_matieres()
        self.init_default_data()
    
    def create_tables(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                classe TEXT,
                banned INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS matieres (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT UNIQUE NOT NULL,
                description TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS cours (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                matiere TEXT NOT NULL,
                contenu TEXT,
                nbr_suivis INTEGER DEFAULT 0,
                archived INTEGER DEFAULT 0,
                created_by INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (matiere) REFERENCES matieres(nom)
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS qcm (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                matiere TEXT NOT NULL,
                questions TEXT,
                reponses TEXT,
                archived INTEGER DEFAULT 0,
                created_by INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (matiere) REFERENCES matieres(nom)
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS mini_jeux (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                description TEXT,
                matiere TEXT NOT NULL,
                niveau TEXT NOT NULL,
                questions TEXT,
                reponses TEXT,
                created_by INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (matiere) REFERENCES matieres(nom)
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS enquetes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titre TEXT NOT NULL,
                description TEXT,
                matiere TEXT,
                niveau TEXT NOT NULL,
                etapes TEXT,
                solution TEXT,
                created_by INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS progression (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                type TEXT,
                item_id INTEGER,
                score INTEGER,
                total INTEGER,
                completed INTEGER DEFAULT 0,
                date DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS archives (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_type TEXT NOT NULL,
                item_id INTEGER NOT NULL,
                item_data TEXT,
                archived_by INTEGER,
                archived_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.conn.commit()
    
    def init_default_users(self):
        self.cursor.execute("SELECT COUNT(*) FROM users")
        if self.cursor.fetchone()[0] == 0:
            self.cursor.execute('''INSERT INTO users (nom, email, password, role) VALUES (?,?,?,?)''',
                ("Administrateur", "admin@enigmed.com", hashlib.sha256("admin123".encode()).hexdigest(), "admin"))
            self.cursor.execute('''INSERT INTO users (nom, email, password, role) VALUES (?,?,?,?)''',
                ("Dr. Moreau", "moreau@enigmed.com", hashlib.sha256("prof123".encode()).hexdigest(), "prof"))
            self.cursor.execute('''INSERT INTO users (nom, email, password, role, classe) VALUES (?,?,?,?,?)''',
                ("Alice Dupont", "alice@enigmed.com", hashlib.sha256("etudiant123".encode()).hexdigest(), "etudiant", "Terminale S"))
            self.cursor.execute('''INSERT INTO users (nom, email, password, role, classe) VALUES (?,?,?,?,?)''',
                ("Thomas Martin", "thomas@enigmed.com", hashlib.sha256("etudiant123".encode()).hexdigest(), "etudiant", "1ère S"))
            self.conn.commit()
    
    def init_default_matieres(self):
        self.cursor.execute("SELECT COUNT(*) FROM matieres")
        if self.cursor.fetchone()[0] == 0:
            matieres = [
                ("biochimie", "Étude des réactions chimiques dans les organismes vivants"),
                ("chimie", "Étude de la composition et des transformations de la matière"),
                ("biocellulaire", "Étude de la structure et du fonctionnement des cellules"),
                ("physique", "Étude des lois fondamentales de l'univers"),
                ("mathematiques", "Étude des structures, des relations et des quantités"),
                ("informatique", "Étude des systèmes informatiques et de la programmation")
            ]
            for nom, desc in matieres:
                self.cursor.execute('''INSERT INTO matieres (nom, description) VALUES (?,?)''', (nom, desc))
            self.conn.commit()
    
    def init_default_data(self):
        self.cursor.execute("SELECT COUNT(*) FROM cours")
        if self.cursor.fetchone()[0] == 0:
            cours = [
                ("Introduction à la Biochimie", "biochimie", 
                 "La biochimie étudie les réactions chimiques dans les organismes vivants.\n\nChapitre 1 : Les glucides\n• Glucose : C6H12O6\n• Glycogène : réserve d'énergie\n\nChapitre 2 : Les protéines\n• Structure primaire\n• Rôles : catalyse enzymatique"),
                ("Chimie Organique", "chimie",
                 "La chimie organique étudie les composés du carbone.\n\nChapitre 1 : Les alcanes\n• Méthane : CH4\n• Éthane : C2H6"),
                ("Biologie Cellulaire", "biocellulaire",
                 "La biologie cellulaire explore la structure et le fonctionnement des cellules.\n\nChapitre 1 : La membrane cellulaire\n• Bicouche lipidique\n• Protéines membranaires"),
                ("Physique - Mécanique", "physique",
                 "La mécanique étudie le mouvement des corps.\n\nChapitre 1 : La cinématique\n• Position, vitesse, accélération")
            ]
            for nom, matiere, contenu in cours:
                self.cursor.execute('''INSERT INTO cours (nom, matiere, contenu, created_by) VALUES (?,?,?,?)''', (nom, matiere, contenu, 2))
            self.conn.commit()
        
        self.cursor.execute("SELECT COUNT(*) FROM qcm")
        if self.cursor.fetchone()[0] == 0:
            qcm_data = [
                ("QCM Biochimie", "biochimie", "1. Formule glucose ?\n2. Rôle glycogène ?", "C6H12O6\nRéserve d'énergie"),
                ("QCM Chimie Organique", "chimie", "1. Formule méthane ?\n2. C4H10 ?", "CH4\nButane"),
                ("QCM Biologie Cellulaire", "biocellulaire", "1. Où se trouve l'ADN ?\n2. Rôle mitochondries ?", "Noyau\nProduction d'énergie"),
                ("QCM Physique", "physique", "1. Formule vitesse ?\n2. Énergie cinétique ?", "v=d/t\n1/2 mv²")
            ]
            for nom, matiere, questions, reponses in qcm_data:
                self.cursor.execute('''INSERT INTO qcm (nom, matiere, questions, reponses, created_by) VALUES (?,?,?,?,?)''', (nom, matiere, questions, reponses, 2))
            self.conn.commit()

    # ========== AUTHENTIFICATION ==========
    def authenticate(self, email, password):
        hashed = hashlib.sha256(password.encode()).hexdigest()
        self.cursor.execute('''SELECT id, nom, email, role, classe, banned FROM users WHERE email = ? AND password = ?''', (email, hashed))
        user = self.cursor.fetchone()
        if user:
            if user[5] == 1:
                return "banned", None
            return "ok", user
        return "error", None

    # ========== INSCRIPTION ==========
    def register_user(self, nom, email, password, role, classe):
        self.cursor.execute('''SELECT id FROM users WHERE email = ?''', (email,))
        if self.cursor.fetchone():
            return False, "Cet email est déjà utilisé."
        
        hashed = hashlib.sha256(password.encode()).hexdigest()
        self.cursor.execute('''INSERT INTO users (nom, email, password, role, classe) VALUES (?,?,?,?,?)''',
            (nom, email, hashed, role, classe))
        self.conn.commit()
        return True, "Compte créé avec succès !"

    # ========== MATIERES ==========
    def get_matieres(self):
        self.cursor.execute('''SELECT id, nom, description FROM matieres ORDER BY nom''')
        return self.cursor.fetchall()
    def add_matiere(self, nom, description):
        self.cursor.execute('''INSERT INTO matieres (nom, description) VALUES (?,?)''', (nom, description))
        self.conn.commit()
        return self.cursor.lastrowid
    def update_matiere(self, matiere_id, nom, description):
        self.cursor.execute('''UPDATE matieres SET nom = ?, description = ? WHERE id = ?''', (nom, description, matiere_id))
        self.conn.commit()
    def delete_matiere(self, matiere_id):
        self.cursor.execute('''DELETE FROM matieres WHERE id = ?''', (matiere_id,))
        self.conn.commit()
    
    # ========== COURS ==========
    def get_cours(self, archived=False):
        self.cursor.execute('''SELECT id, nom, matiere, contenu, nbr_suivis, archived FROM cours WHERE archived = ? ORDER BY id DESC''', (1 if archived else 0,))
        return self.cursor.fetchall()
    def get_cours_by_id(self, cours_id):
        self.cursor.execute('''SELECT id, nom, matiere, contenu, nbr_suivis FROM cours WHERE id = ?''', (cours_id,))
        return self.cursor.fetchone()
    def add_cours(self, nom, matiere, contenu, user_id):
        self.cursor.execute('''INSERT INTO cours (nom, matiere, contenu, created_by) VALUES (?,?,?,?)''', (nom, matiere, contenu, user_id))
        self.conn.commit()
        return self.cursor.lastrowid
    def update_cours(self, cours_id, contenu):
        self.cursor.execute('''UPDATE cours SET contenu = ? WHERE id = ?''', (contenu, cours_id))
        self.conn.commit()
    def archive_cours(self, cours_id):
        self.cursor.execute('''UPDATE cours SET archived = 1 WHERE id = ?''', (cours_id,))
        self.conn.commit()
    def restore_cours(self, cours_id):
        self.cursor.execute('''UPDATE cours SET archived = 0 WHERE id = ?''', (cours_id,))
        self.conn.commit()
    def delete_cours(self, cours_id):
        self.cursor.execute('''DELETE FROM cours WHERE id = ?''', (cours_id,))
        self.conn.commit()
    def increment_cours_suivi(self, cours_id):
        self.cursor.execute('''UPDATE cours SET nbr_suivis = nbr_suivis + 1 WHERE id = ?''', (cours_id,))
        self.conn.commit()
    
    # ========== QCM ==========
    def get_qcm(self, archived=False):
        self.cursor.execute('''SELECT id, nom, matiere, questions, reponses, archived FROM qcm WHERE archived = ? ORDER BY id DESC''', (1 if archived else 0,))
        return self.cursor.fetchall()
    def add_qcm(self, nom, matiere, questions, reponses, user_id):
        self.cursor.execute('''INSERT INTO qcm (nom, matiere, questions, reponses, created_by) VALUES (?,?,?,?,?)''', (nom, matiere, questions, reponses, user_id))
        self.conn.commit()
        return self.cursor.lastrowid
    def update_qcm(self, qcm_id, nom, matiere, questions, reponses):
        self.cursor.execute('''UPDATE qcm SET nom=?, matiere=?, questions=?, reponses=? WHERE id=?''', (nom, matiere, questions, reponses, qcm_id))
        self.conn.commit()
    def archive_qcm(self, qcm_id):
        self.cursor.execute('''UPDATE qcm SET archived = 1 WHERE id = ?''', (qcm_id,))
        self.conn.commit()
    def restore_qcm(self, qcm_id):
        self.cursor.execute('''UPDATE qcm SET archived = 0 WHERE id = ?''', (qcm_id,))
        self.conn.commit()
    def delete_qcm(self, qcm_id):
        self.cursor.execute('''DELETE FROM qcm WHERE id = ?''', (qcm_id,))
        self.conn.commit()

    # ========== MINI-JEUX ==========
    def get_mini_jeux(self):
        self.cursor.execute('''SELECT id, nom, description, matiere, niveau, questions, reponses FROM mini_jeux ORDER BY id''')
        return self.cursor.fetchall()
    def add_mini_jeu(self, nom, description, matiere, niveau, questions, reponses, user_id):
        self.cursor.execute('''INSERT INTO mini_jeux (nom, description, matiere, niveau, questions, reponses, created_by) VALUES (?,?,?,?,?,?,?)''', (nom, description, matiere, niveau, questions, reponses, user_id))
        self.conn.commit()
    def update_mini_jeu(self, jeu_id, nom, description, matiere, niveau, questions, reponses):
        self.cursor.execute('''UPDATE mini_jeux SET nom=?, description=?, matiere=?, niveau=?, questions=?, reponses=? WHERE id=?''', (nom, description, matiere, niveau, questions, reponses, jeu_id))
        self.conn.commit()
    def delete_mini_jeu(self, jeu_id):
        self.cursor.execute('''DELETE FROM mini_jeux WHERE id = ?''', (jeu_id,))
        self.conn.commit()
    
    # ========== ENQUETES ==========
    def get_enquetes(self):
        self.cursor.execute('''SELECT id, titre, description, matiere, niveau, etapes, solution FROM enquetes ORDER BY id''')
        return self.cursor.fetchall()
    def add_enquete(self, titre, description, matiere, niveau, etapes, solution, user_id):
        self.cursor.execute('''INSERT INTO enquetes (titre, description, matiere, niveau, etapes, solution, created_by) VALUES (?,?,?,?,?,?,?)''', (titre, description, matiere, niveau, etapes, solution, user_id))
        self.conn.commit()
    def update_enquete(self, enquete_id, titre, description, matiere, niveau, etapes, solution):
        self.cursor.execute('''UPDATE enquetes SET titre=?, description=?, matiere=?, niveau=?, etapes=?, solution=? WHERE id=?''', (titre, description, matiere, niveau, etapes, solution, enquete_id))
        self.conn.commit()
    def delete_enquete(self, enquete_id):
        self.cursor.execute('''DELETE FROM enquetes WHERE id = ?''', (enquete_id,))
        self.conn.commit()
    
    # ========== ARCHIVES ==========
    def add_archive(self, item_type, item_id, item_data, user_id):
        self.cursor.execute('''INSERT INTO archives (item_type, item_id, item_data, archived_by) VALUES (?,?,?,?)''', (item_type, item_id, item_data, user_id))
        self.conn.commit()
    def get_archives(self):
        self.cursor.execute('''SELECT id, item_type, item_id, item_data, archived_at FROM archives ORDER BY archived_at DESC''')
        return self.cursor.fetchall()
    def delete_archive(self, archive_id):
        self.cursor.execute('''DELETE FROM archives WHERE id = ?''', (archive_id,))
        self.conn.commit()

    # ========== ADMIN - GESTION UTILISATEURS ==========
    def get_users(self):
        self.cursor.execute('''SELECT id, nom, email, role, classe, banned FROM users ORDER BY id''')
        return self.cursor.fetchall()
    def toggle_ban_user(self, user_id, current_banned_status):
        new_status = 1 if current_banned_status == 0 else 0
        self.cursor.execute('''UPDATE users SET banned = ? WHERE id = ?''', (new_status, user_id))
        self.conn.commit()

    # ========== PROGRESSION ET STATS ==========
    def add_progression(self, user_id, type_item, item_id, score, total, completed=0):
        self.cursor.execute('''INSERT INTO progression (user_id, type, item_id, score, total, completed) VALUES (?,?,?,?,?,?)''', (user_id, type_item, item_id, score, total, completed))
        self.conn.commit()
    def get_stats(self, user_id):
        self.cursor.execute('''SELECT COUNT(DISTINCT item_id) FROM progression WHERE user_id = ? AND type = 'cours' ''', (user_id,))
        cours_suivis = self.cursor.fetchone()[0] or 0
        self.cursor.execute('''SELECT COUNT(DISTINCT item_id) FROM progression WHERE user_id = ? AND type = 'qcm' ''', (user_id,))
        qcm_faits = self.cursor.fetchone()[0] or 0
        self.cursor.execute('''SELECT AVG(score * 100.0 / total) FROM progression WHERE user_id = ? AND type = 'qcm' AND total > 0''', (user_id,))
        avg_score = self.cursor.fetchone()[0] or 0
        self.cursor.execute('''SELECT COUNT(DISTINCT item_id) FROM progression WHERE user_id = ? AND type = 'mini_jeu' ''', (user_id,))
        jeux_faits = self.cursor.fetchone()[0] or 0
        return {'cours_suivis': cours_suivis, 'qcm_faits': qcm_faits, 'avg_score': avg_score, 'jeux_faits': jeux_faits}
    def get_all_etudiants_stats(self):
        self.cursor.execute('''SELECT id, nom, email, classe FROM users WHERE role = 'etudiant' ORDER BY nom''')
        etudiants = self.cursor.fetchall()
        resultats = []
        for e in etudiants:
            stats = self.get_stats(e[0])
            resultats.append({
                'id': e[0], 'nom': e[1], 'email': e[2], 'classe': e[3],
                'cours_suivis': stats['cours_suivis'], 'qcm_faits': stats['qcm_faits'],
                'avg_score': stats['avg_score'], 'jeux_faits': stats['jeux_faits']
            })
        return resultats
    def get_etudiant_stats_by_nom(self, nom):
        self.cursor.execute('''SELECT id, nom, email, classe FROM users WHERE role = 'etudiant' AND nom LIKE ?''', ('%'+nom+'%',))
        etudiants = self.cursor.fetchall()
        resultats = []
        for e in etudiants:
            stats = self.get_stats(e[0])
            resultats.append({
                'id': e[0], 'nom': e[1], 'email': e[2], 'classe': e[3],
                'cours_suivis': stats['cours_suivis'], 'qcm_faits': stats['qcm_faits'],
                'avg_score': stats['avg_score'], 'jeux_faits': stats['jeux_faits']
            })
        return resultats
    def close(self):
        self.conn.close()


# ========== APPLICATION PRINCIPALE ==========
class EnigMedApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Detective Science")
        self.root.geometry("1400x800")
        self.root.configure(bg=COLORS['bg_primary'])
        self.root.minsize(1100, 650)
        
        try:
            self.db = Database()
        except Exception as e:
            messagebox.showerror("Erreur Base de données", f"Impossible de créer/ouvrir la base de données.\nErreur : {e}")
            self.db = None
            return
            
        self.current_user = None
        self.current_user_data = None
        self._previous_page = None
        self._current_tab = None
        self._page_history = []
        
        self.create_login_screen()
    
    # ========== ÉCRAN DE CONNEXION ==========
    def create_login_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        login_frame = tk.Frame(self.root, bg=COLORS['bg_primary'])
        login_frame.pack(expand=True, fill='both')
        
        header_frame = tk.Frame(login_frame, bg=COLORS['bg_header'], height=120)
        header_frame.pack(fill='x', side='top')
        header_frame.pack_propagate(False)
        
        tk.Label(header_frame, text="🔍 Detective Science", font=('Segoe UI', 36, 'bold'), fg=COLORS['text_light'], bg=COLORS['bg_header']).pack(pady=(25,0))
        tk.Label(header_frame, text="Devenez le détective scientifique du siècle.", font=('Segoe UI', 14), fg=COLORS['text_muted'], bg=COLORS['bg_header']).pack()
        
        form_frame = tk.Frame(login_frame, bg=COLORS['bg_primary'])
        form_frame.pack(expand=True, fill='both', pady=40)
        
        card = tk.Frame(form_frame, bg=COLORS['bg_secondary'], relief='flat', bd=0, padx=50, pady=40)
        card.pack()
        card.config(highlightthickness=1, highlightbackground=COLORS['border'])
        
        tk.Label(card, text="🔐 Connexion", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_secondary']).pack(pady=(0, 25))
        
        tk.Label(card, text="Email", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_secondary']).pack(anchor='w')
        self.email_entry = tk.Entry(card, font=FONTS['body'], bg=COLORS['bg_primary'], fg=COLORS['text_primary'],
                                    insertbackground=COLORS['text_primary'], relief='flat', bd=1, width=30, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.email_entry.pack(pady=(5, 15), fill='x')
        
        tk.Label(card, text="Mot de passe", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_secondary']).pack(anchor='w')
        self.pass_entry = tk.Entry(card, font=FONTS['body'], bg=COLORS['bg_primary'], fg=COLORS['text_primary'],
                                   insertbackground=COLORS['text_primary'], relief='flat', bd=1, width=30, show="●", highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.pass_entry.pack(pady=(5, 20), fill='x')
        
        tk.Button(card, text="Se connecter", command=self.do_login, font=FONTS['body'], bg=COLORS['accent'], fg='white', bd=0, padx=50, pady=12, cursor='hand2', activebackground=COLORS['accent_hover']).pack(pady=10)
        tk.Button(card, text="Créer un compte", command=self.create_register_screen, font=FONTS['body'], bg=COLORS['bg_primary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=50, pady=12, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(pady=5)
        
        self.root.bind('<Return>', lambda e: self.do_login())
    
    def do_login(self):
        email = self.email_entry.get().strip()
        password = self.pass_entry.get().strip()
        if not email or not password:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs")
            return
        status, user = self.db.authenticate(email, password)
        if status == "banned":
            messagebox.showerror("Accès refusé", "Votre compte a été bloqué par l'administrateur.")
            return
        if status == "ok":
            self.current_user = user[0]
            self.current_user_data = {'id': user[0], 'nom': user[1], 'email': user[2], 'role': user[3], 'classe': user[4]}
            self._page_history = []
            self.create_main_interface()
        else:
            messagebox.showerror("Erreur", "Email ou mot de passe incorrect")

    # ========== ÉCRAN D'INSCRIPTION ==========
    def create_register_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        register_frame = tk.Frame(self.root, bg=COLORS['bg_primary'])
        register_frame.pack(expand=True, fill='both')
        
        header_frame = tk.Frame(register_frame, bg=COLORS['bg_header'], height=80)
        header_frame.pack(fill='x', side='top')
        header_frame.pack_propagate(False)
        tk.Label(header_frame, text="🔍 Detective Science", font=('Segoe UI', 28, 'bold'), fg=COLORS['text_light'], bg=COLORS['bg_header']).pack(pady=15)
        
        form_frame = tk.Frame(register_frame, bg=COLORS['bg_primary'])
        form_frame.pack(expand=True, fill='both', pady=20)
        
        card = tk.Frame(form_frame, bg=COLORS['bg_secondary'], relief='flat', bd=0, padx=40, pady=30)
        card.pack()
        card.config(highlightthickness=1, highlightbackground=COLORS['border'])
        
        tk.Label(card, text="📝 Créer un compte", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_secondary']).pack(pady=(0, 20))
        
        tk.Label(card, text="Nom complet", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_secondary']).pack(anchor='w')
        self.reg_nom_entry = tk.Entry(card, font=FONTS['body'], bg=COLORS['bg_primary'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, width=30, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.reg_nom_entry.pack(pady=(5, 10), fill='x')
        
        tk.Label(card, text="Email", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_secondary']).pack(anchor='w')
        self.reg_email_entry = tk.Entry(card, font=FONTS['body'], bg=COLORS['bg_primary'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, width=30, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.reg_email_entry.pack(pady=(5, 10), fill='x')
        
        tk.Label(card, text="Mot de passe", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_secondary']).pack(anchor='w')
        self.reg_pass_entry = tk.Entry(card, font=FONTS['body'], bg=COLORS['bg_primary'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, width=30, show="●", highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.reg_pass_entry.pack(pady=(5, 10), fill='x')
        
        tk.Label(card, text="Rôle", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_secondary']).pack(anchor='w')
        self.reg_role_combo = ttk.Combobox(card, values=["etudiant", "prof", "admin"], font=FONTS['body'], state='readonly')
        self.reg_role_combo.set("etudiant")
        self.reg_role_combo.pack(pady=(5, 10), fill='x')
        
        self.classe_label = tk.Label(card, text="Classe (si étudiant)", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_secondary'])
        self.classe_label.pack(anchor='w')
        self.reg_classe_entry = tk.Entry(card, font=FONTS['body'], bg=COLORS['bg_primary'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, width=30, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.reg_classe_entry.pack(pady=(5, 10), fill='x')
        
        btn_frame = tk.Frame(card, bg=COLORS['bg_secondary'])
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="✅ S'inscrire", command=self.do_register, font=FONTS['body'], bg=COLORS['accent'], fg='white', bd=0, padx=30, pady=10, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="❌ Retour", command=self.create_login_screen, font=FONTS['body'], bg=COLORS['bg_primary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=30, pady=10, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
        
        self.root.bind('<Return>', lambda e: self.do_register())
    
    def do_register(self):
        nom = self.reg_nom_entry.get().strip()
        email = self.reg_email_entry.get().strip()
        password = self.reg_pass_entry.get().strip()
        role = self.reg_role_combo.get()
        classe = self.reg_classe_entry.get().strip()
        
        if not nom or not email or not password:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs.")
            return
        
        if role == "etudiant" and not classe:
            messagebox.showerror("Erreur", "Veuillez indiquer votre classe si vous êtes étudiant.")
            return
        
        success, msg = self.db.register_user(nom, email, password, role, classe)
        if success:
            messagebox.showinfo("Succès", msg)
            self.create_login_screen()
        else:
            messagebox.showerror("Erreur", msg)
    
    # ========== INTERFACE PRINCIPALE (NAVBAR EN HAUT) ==========
    def create_main_interface(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self.create_top_navbar()
        self.create_main_content()
        self.create_footer()
        self.show_accueil()
    
    def create_top_navbar(self):
        navbar = tk.Frame(self.root, bg=COLORS['bg_nav'], height=70)
        navbar.pack(fill='x', side='top')
        navbar.pack_propagate(False)
        navbar.config(highlightthickness=1, highlightbackground=COLORS['border'])
        
        logo_frame = tk.Frame(navbar, bg=COLORS['bg_nav'])
        logo_frame.pack(side='left', padx=30)
        tk.Label(logo_frame, text="🔍", font=('Segoe UI', 20), bg=COLORS['bg_nav']).pack(side='left')
        tk.Label(logo_frame, text="Detective", font=('Segoe UI', 18, 'bold'), fg=COLORS['text_primary'], bg=COLORS['bg_nav']).pack(side='left', padx=(5,0))
        tk.Label(logo_frame, text="Science", font=('Segoe UI', 18, 'bold'), fg=COLORS['accent'], bg=COLORS['bg_nav']).pack(side='left')
        
        menu_frame = tk.Frame(navbar, bg=COLORS['bg_nav'])
        menu_frame.pack(side='left', padx=40)
        
        role = self.current_user_data['role']
        
        if role == 'admin':
            self.nav_buttons = [
                ("🏠 Accueil", self.show_accueil),
                ("📚 Matières", self.show_matieres_admin),
                ("📚 Cours", self.show_cours_admin),
                ("📝 QCM", self.show_qcm_admin),
                ("📁 Archives", self.show_archives_admin),
                ("👥 Utilisateurs", self.show_users_admin)
            ]
        elif role == 'prof':
            self.nav_buttons = [
                ("🏠 Accueil", self.show_accueil),
                ("📚 Cours", self.show_cours_prof),
                ("📝 QCM", self.show_qcm_prof),
                ("🎮 Mini-jeux", self.show_mini_jeux_prof),
                ("🕵️ Enquêtes", self.show_enquetes_prof),
                ("📊 Stats Étudiants", self.show_stats_prof)
            ]
        else:
            self.nav_buttons = [
                ("🏠 Accueil", self.show_accueil),
                ("📚 Cours", self.show_cours_etudiant),
                ("📝 QCM", self.show_qcm_etudiant),
                ("🎮 Mini-jeux", self.show_mini_jeux_etudiant),
                ("🕵️ Enquêtes", self.show_enquetes_etudiant),
                ("🌍 Explorer", self.show_explorer),
                ("📧 Mails", self.show_mails),
                ("📊 Statistiques", self.show_stats_etudiant)
            ]
        
        self.nav_btn_widgets = {}
        for text, cmd in self.nav_buttons:
            btn = tk.Button(menu_frame, text=text, command=lambda c=cmd: self._navigate(c),
                            font=FONTS['small'], bg=COLORS['bg_nav'], fg=COLORS['text_secondary'],
                            bd=0, padx=12, pady=8, cursor='hand2',
                            activebackground=COLORS['bg_card'], activeforeground=COLORS['accent'])
            btn.pack(side='left', padx=2)
            self.nav_btn_widgets[text] = btn
        
        # Déconnexion plus grande avec texte visible
        logout_btn = tk.Button(navbar, text="🚪 Déconnexion", command=self.do_logout, 
                               font=('Segoe UI', 12, 'bold'), bg=COLORS['accent'], fg='white', 
                               bd=0, padx=25, pady=10, cursor='hand2', width=12)
        logout_btn.pack(side='right', padx=30)

    def _navigate(self, cmd):
        if self._current_page:
            self._page_history.append(self._current_page)
        for text, btn in self.nav_btn_widgets.items():
            btn.configure(bg=COLORS['bg_nav'], fg=COLORS['text_secondary'])
        self._previous_page = None
        self.clear_main()
        cmd()

    def create_main_content(self):
        self.main_canvas = tk.Canvas(self.root, bg=COLORS['bg_primary'], highlightthickness=0)
        self.main_canvas.pack(side='left', fill='both', expand=True, padx=30, pady=20)
        
        self.main_scrollbar_v = tk.Scrollbar(self.root, orient='vertical', command=self.main_canvas.yview)
        self.main_scrollbar_v.pack(side='right', fill='y')
        self.main_scrollbar_h = tk.Scrollbar(self.root, orient='horizontal', command=self.main_canvas.xview)
        self.main_scrollbar_h.pack(side='bottom', fill='x')
        
        self.main_canvas.configure(yscrollcommand=self.main_scrollbar_v.set, xscrollcommand=self.main_scrollbar_h.set)
        
        self.main_frame = tk.Frame(self.main_canvas, bg=COLORS['bg_primary'])
        self.main_canvas.create_window((0, 0), window=self.main_frame, anchor='nw')
        
        self.main_frame.bind('<Configure>', lambda e: self.main_canvas.configure(scrollregion=self.main_canvas.bbox('all')))
        self.root.bind('<MouseWheel>', self._on_mousewheel)
        self.root.bind('<Button-4>', self._on_mousewheel)
        self.root.bind('<Button-5>', self._on_mousewheel)

    def _on_mousewheel(self, event):
        if event.num == 5 or event.delta == -120:
            self.main_canvas.yview_scroll(1, 'units')
        elif event.num == 4 or event.delta == 120:
            self.main_canvas.yview_scroll(-1, 'units')

    def create_footer(self):
        footer = tk.Frame(self.root, bg=COLORS['bg_primary'], height=30)
        footer.pack(side='bottom', fill='x')
        footer.pack_propagate(False)
        tk.Label(footer, text="© 2026 Detective Science. Tous droits réservés.", font=FONTS['tiny'], fg=COLORS['text_muted'], bg=COLORS['bg_primary']).pack(side='right', padx=20)
    
    def clear_main(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()
        self.main_canvas.yview_moveto(0)
        self.main_canvas.xview_moveto(0)
    
    def do_logout(self):
        if messagebox.askyesno("Déconnexion", "Voulez-vous vraiment vous déconnecter ?"):
            self.current_user = None
            self.current_user_data = None
            self._page_history = []
            self.create_login_screen()
            messagebox.showinfo("Déconnexion", "Vous êtes déconnecté")
    
    def add_back_button(self):
        back_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        back_frame.pack(fill='x', pady=(0, 10))
        
        if self._page_history:
            tk.Button(back_frame, text="⬅ Retour", command=self.go_back, 
                     font=FONTS['small'], bg=COLORS['bg_card'], fg=COLORS['text_primary'],
                     bd=1, relief='solid', padx=15, pady=5, cursor='hand2',
                     highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left')
        
        if self.current_user_data:
            tk.Label(back_frame, text=f"👤 {self.current_user_data['nom']} ({self.current_user_data['role']})",
                    font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_primary']).pack(side='right')
    
    def go_back(self):
        if self._page_history:
            last_page = self._page_history.pop()
            self._previous_page = None
            self.clear_main()
            last_page()
    
    # ========== ACCUEIL ==========
    def show_accueil(self):
        self.clear_main()
        self._previous_page = None
        self._current_page = self.show_accueil
        
        self.add_back_button()
        
        header_frame = tk.Frame(self.main_frame, bg=COLORS['bg_header'], padx=30, pady=30)
        header_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(header_frame, text="🔍 Bienvenue, Détective", font=FONTS['h1'], fg=COLORS['text_light'], bg=COLORS['bg_header']).pack(anchor='w')
        tk.Label(header_frame, text="Résolvez des mystères captivants tout en maîtrisant les concepts scientifiques.", font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_header']).pack(anchor='w', pady=(5,0))
        
        stats_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        stats_frame.pack(fill='x', pady=20)
        
        cours = self.db.get_cours()
        qcm = self.db.get_qcm()
        jeux = self.db.get_mini_jeux()
        enquetes = self.db.get_enquetes()
        matieres = self.db.get_matieres()
        stats_user = self.db.get_stats(self.current_user)
        
        stats = [
            ("📚", f"{len(cours)}", "Cours", self.show_cours_etudiant, COLORS['bg_card']),
            ("📝", f"{len(qcm)}", "QCM", self.show_qcm_etudiant, COLORS['bg_card']),
            ("🎮", f"{len(jeux)}", "Mini-jeux", self.show_mini_jeux_etudiant, COLORS['bg_card']),
            ("🕵️", f"{len(enquetes)}", "Enquêtes", self.show_enquetes_etudiant, COLORS['bg_card'])
        ]
        
        grid_frame = tk.Frame(stats_frame, bg=COLORS['bg_primary'])
        grid_frame.pack()
        
        for i, (icon, value, label, command, color) in enumerate(stats):
            row = i // 2
            col = i % 2
            card = tk.Frame(grid_frame, bg=color, relief='flat', bd=0, width=200, height=100, cursor='hand2')
            card.grid(row=row, column=col, padx=15, pady=10, sticky='nsew')
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            card.grid_propagate(False)
            
            def make_callback(cmd):
                return lambda e: self._navigate_with_history(cmd)
            
            card.bind("<Button-1>", make_callback(command))
            card.bind("<Enter>", lambda e, c=card: c.configure(bg=COLORS['bg_card_hover']))
            card.bind("<Leave>", lambda e, c=card: c.configure(bg=color))
            
            tk.Label(card, text=icon, font=('Segoe UI', 28), bg=color).place(relx=0.15, rely=0.5, anchor='center')
            tk.Label(card, text=value, font=('Segoe UI', 24, 'bold'), fg=COLORS['text_primary'], bg=color).place(relx=0.55, rely=0.35, anchor='center')
            tk.Label(card, text=label, font=FONTS['small'], fg=COLORS['text_secondary'], bg=color).place(relx=0.55, rely=0.70, anchor='center')
        
        personal_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        personal_frame.pack(fill='x', pady=20)
        
        tk.Label(personal_frame, text="📊 Votre progression", font=FONTS['h3'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0,10))
        
        personal_stats = [
            ("📈 Cours suivis", f"{stats_user['cours_suivis']}", self.show_stats_etudiant),
            ("📝 QCM faits", f"{stats_user['qcm_faits']}", self.show_stats_etudiant),
            ("🎯 Score moyen", f"{stats_user['avg_score']:.1f}%", self.show_stats_etudiant),
            ("🎮 Jeux faits", f"{stats_user['jeux_faits']}", self.show_stats_etudiant)
        ]
        
        personal_grid = tk.Frame(personal_frame, bg=COLORS['bg_primary'])
        personal_grid.pack(fill='x')
        
        for i, (label, value, command) in enumerate(personal_stats):
            card = tk.Frame(personal_grid, bg=COLORS['bg_card'], relief='flat', bd=0, width=180, height=70, cursor='hand2')
            card.grid(row=0, column=i, padx=10, pady=5, sticky='nsew')
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            card.grid_propagate(False)
            
            card.bind("<Button-1>", make_callback(command))
            card.bind("<Enter>", lambda e, c=card: c.configure(bg=COLORS['bg_card_hover']))
            card.bind("<Leave>", lambda e, c=card: c.configure(bg=COLORS['bg_card']))
            
            tk.Label(card, text=value, font=('Segoe UI', 20, 'bold'), fg=COLORS['accent'], bg=COLORS['bg_card']).place(relx=0.5, rely=0.35, anchor='center')
            tk.Label(card, text=label, font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card']).place(relx=0.5, rely=0.75, anchor='center')

    def _navigate_with_history(self, cmd):
        if self._current_page:
            self._page_history.append(self._current_page)
        self._previous_page = None
        self.clear_main()
        cmd()

    # ========== ADMIN - GESTION MATIÈRES ==========
    def show_matieres_admin(self):
        self.clear_main()
        self._current_page = self.show_matieres_admin
        self.add_back_button()
        
        header_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        header_frame.pack(fill='x', pady=(0, 20))
        tk.Label(header_frame, text="📋 Gestion des matières", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(side='left')
        tk.Button(header_frame, text="+ Ajouter une matière", command=self.afficher_form_ajout_matiere, font=FONTS['small'], bg=COLORS['accent'], fg='white', bd=0, padx=15, pady=8, cursor='hand2').pack(side='right')
        self.matieres_container = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        self.matieres_container.pack(fill='both', expand=True)
        self.afficher_liste_matieres()
    
    def afficher_liste_matieres(self):
        for widget in self.matieres_container.winfo_children(): widget.destroy()
        matieres = self.db.get_matieres()
        if not matieres:
            tk.Label(self.matieres_container, text="Aucune matière disponible", font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_primary']).pack(pady=50)
            return
        for m in matieres:
            card = tk.Frame(self.matieres_container, bg=COLORS['bg_card'], relief='flat', bd=0)
            card.pack(fill='x', pady=5)
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            content_frame = tk.Frame(card, bg=COLORS['bg_card'])
            content_frame.pack(fill='x', padx=15, pady=10)
            tk.Label(content_frame, text=m[1], font=FONTS['h3'], fg=COLORS['text_primary'], bg=COLORS['bg_card']).pack(anchor='w')
            tk.Label(content_frame, text=m[2] or "Aucune description", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card']).pack(anchor='w')
            btn_frame = tk.Frame(content_frame, bg=COLORS['bg_card'])
            btn_frame.pack(anchor='w', pady=(10,0))
            tk.Button(btn_frame, text="✏️ Modifier", command=lambda mid=m[0], nom=m[1], desc=m[2]: self.afficher_form_modifier_matiere(mid, nom, desc), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
            tk.Button(btn_frame, text="🗑️ Supprimer", command=lambda mid=m[0], nom=m[1]: self.supprimer_matiere(mid, nom), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
    
    def afficher_form_ajout_matiere(self):
        for widget in self.matieres_container.winfo_children(): widget.destroy()
        form_frame = tk.Frame(self.matieres_container, bg=COLORS['bg_primary'])
        form_frame.pack(fill='both', expand=True, padx=20)
        tk.Label(form_frame, text="➕ Ajouter une matière", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 15))
        tk.Label(form_frame, text="Nom de la matière:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.matiere_nom_entry = tk.Entry(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.matiere_nom_entry.pack(fill='x', pady=(5, 10))
        tk.Label(form_frame, text="Description:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.matiere_desc_entry = tk.Entry(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.matiere_desc_entry.pack(fill='x', pady=(5, 10))
        btn_frame = tk.Frame(form_frame, bg=COLORS['bg_primary'])
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="✅ Ajouter", command=self.sauvegarder_matiere, font=FONTS['body'], bg=COLORS['accent'], fg='white', bd=0, padx=30, pady=10, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="❌ Annuler", command=self.show_matieres_admin, font=FONTS['body'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=30, pady=10, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
    
    def afficher_form_modifier_matiere(self, matiere_id, nom, description):
        for widget in self.matieres_container.winfo_children(): widget.destroy()
        self.matiere_edit_id = matiere_id
        form_frame = tk.Frame(self.matieres_container, bg=COLORS['bg_primary'])
        form_frame.pack(fill='both', expand=True, padx=20)
        tk.Label(form_frame, text=f"✏️ Modifier la matière: {nom}", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 15))
        tk.Label(form_frame, text="Nom de la matière:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.matiere_nom_edit = tk.Entry(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.matiere_nom_edit.pack(fill='x', pady=(5, 10))
        self.matiere_nom_edit.insert(0, nom)
        tk.Label(form_frame, text="Description:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.matiere_desc_edit = tk.Entry(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.matiere_desc_edit.pack(fill='x', pady=(5, 10))
        self.matiere_desc_edit.insert(0, description or "")
        btn_frame = tk.Frame(form_frame, bg=COLORS['bg_primary'])
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="💾 Enregistrer", command=self.sauvegarder_matiere_edit, font=FONTS['body'], bg=COLORS['accent'], fg='white', bd=0, padx=30, pady=10, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="❌ Annuler", command=self.show_matieres_admin, font=FONTS['body'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=30, pady=10, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
    
    def sauvegarder_matiere(self):
        nom = self.matiere_nom_entry.get().strip()
        description = self.matiere_desc_entry.get().strip()
        if not nom:
            messagebox.showerror("Erreur", "Le nom de la matière est obligatoire.")
            return
        self.db.add_matiere(nom, description)
        messagebox.showinfo("Succès", f"Matière '{nom}' ajoutée avec succès !")
        self.show_matieres_admin()
    
    def sauvegarder_matiere_edit(self):
        nom = self.matiere_nom_edit.get().strip()
        description = self.matiere_desc_edit.get().strip()
        if not nom:
            messagebox.showerror("Erreur", "Le nom de la matière est obligatoire.")
            return
        self.db.update_matiere(self.matiere_edit_id, nom, description)
        messagebox.showinfo("Succès", f"Matière '{nom}' modifiée avec succès !")
        self.show_matieres_admin()
    
    def supprimer_matiere(self, matiere_id, nom):
        if messagebox.askyesno("Supprimer", f"Voulez-vous vraiment supprimer la matière '{nom}' ?"):
            self.db.delete_matiere(matiere_id)
            messagebox.showinfo("Succès", f"Matière '{nom}' supprimée.")
            self.show_matieres_admin()
    
    # ========== ADMIN - COURS ==========
    def show_cours_admin(self):
        self.clear_main()
        self._current_page = self.show_cours_admin
        self.add_back_button()
        
        header_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        header_frame.pack(fill='x', pady=(0, 20))
        tk.Label(header_frame, text="📚 Gestion des cours (Admin)", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(side='left')
        self.cours_admin_container = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        self.cours_admin_container.pack(fill='both', expand=True)
        cours = self.db.get_cours()
        if not cours:
            tk.Label(self.cours_admin_container, text="Aucun cours disponible", font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_primary']).pack(pady=50)
            return
        for c in cours:
            card = tk.Frame(self.cours_admin_container, bg=COLORS['bg_card'], relief='flat', bd=0)
            card.pack(fill='x', pady=5)
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            content_frame = tk.Frame(card, bg=COLORS['bg_card'])
            content_frame.pack(fill='x', padx=15, pady=10)
            tk.Label(content_frame, text=c[1], font=FONTS['h3'], fg=COLORS['text_primary'], bg=COLORS['bg_card']).pack(anchor='w')
            tk.Label(content_frame, text=f"Matière: {c[2]} | Suivis: {c[4]}", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card']).pack(anchor='w')
            btn_frame = tk.Frame(content_frame, bg=COLORS['bg_card'])
            btn_frame.pack(anchor='w', pady=(10,0))
            tk.Button(btn_frame, text="📁 Archiver", command=lambda cid=c[0], nom=c[1]: self.archiver_cours_admin(cid, nom), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
            tk.Button(btn_frame, text="🗑️ Supprimer déf.", command=lambda cid=c[0], nom=c[1]: self.supprimer_cours_admin(cid, nom), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)

    def archiver_cours_admin(self, cours_id, nom):
        if messagebox.askyesno("Archiver", f"Voulez-vous archiver le cours '{nom}' ? Il sera déplacé dans les archives."):
            self.db.archive_cours(cours_id)
            self.db.add_archive('cours', cours_id, f"Cours archivé: {nom}", self.current_user)
            messagebox.showinfo("Succès", f"Cours '{nom}' archivé.")
            self.show_cours_admin()
    
    def supprimer_cours_admin(self, cours_id, nom):
        if messagebox.askyesno("Supprimer définitivement", f"Voulez-vous SUPPRIMER DÉFINITIVEMENT le cours '{nom}' ? Cette action est irréversible."):
            self.db.delete_cours(cours_id)
            messagebox.showinfo("Succès", f"Cours '{nom}' supprimé définitivement.")
            self.show_cours_admin()

    # ========== ADMIN - QCM ==========
    def show_qcm_admin(self):
        self.clear_main()
        self._current_page = self.show_qcm_admin
        self.add_back_button()
        
        header_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        header_frame.pack(fill='x', pady=(0, 20))
        tk.Label(header_frame, text="📝 Gestion des QCM (Admin)", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(side='left')
        self.qcm_admin_container = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        self.qcm_admin_container.pack(fill='both', expand=True)
        qcm = self.db.get_qcm()
        if not qcm:
            tk.Label(self.qcm_admin_container, text="Aucun QCM disponible", font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_primary']).pack(pady=50)
            return
        for q in qcm:
            card = tk.Frame(self.qcm_admin_container, bg=COLORS['bg_card'], relief='flat', bd=0)
            card.pack(fill='x', pady=5)
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            content_frame = tk.Frame(card, bg=COLORS['bg_card'])
            content_frame.pack(fill='x', padx=15, pady=10)
            tk.Label(content_frame, text=q[1], font=FONTS['h3'], fg=COLORS['text_primary'], bg=COLORS['bg_card']).pack(anchor='w')
            tk.Label(content_frame, text=f"Matière: {q[2]}", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card']).pack(anchor='w')
            btn_frame = tk.Frame(content_frame, bg=COLORS['bg_card'])
            btn_frame.pack(anchor='w', pady=(10,0))
            tk.Button(btn_frame, text="📁 Archiver", command=lambda qid=q[0], nom=q[1]: self.archiver_qcm_admin(qid, nom), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
            tk.Button(btn_frame, text="🗑️ Supprimer déf.", command=lambda qid=q[0], nom=q[1]: self.supprimer_qcm_admin(qid, nom), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)

    def archiver_qcm_admin(self, qcm_id, nom):
        if messagebox.askyesno("Archiver", f"Voulez-vous archiver le QCM '{nom}' ? Il sera déplacé dans les archives."):
            self.db.archive_qcm(qcm_id)
            self.db.add_archive('qcm', qcm_id, f"QCM archivé: {nom}", self.current_user)
            messagebox.showinfo("Succès", f"QCM '{nom}' archivé.")
            self.show_qcm_admin()
    
    def supprimer_qcm_admin(self, qcm_id, nom):
        if messagebox.askyesno("Supprimer définitivement", f"Voulez-vous SUPPRIMER DÉFINITIVEMENT le QCM '{nom}' ? Cette action est irréversible."):
            self.db.delete_qcm(qcm_id)
            messagebox.showinfo("Succès", f"QCM '{nom}' supprimé définitivement.")
            self.show_qcm_admin()

    # ========== ADMIN - GESTION UTILISATEURS ==========
    def show_users_admin(self):
        self.clear_main()
        self._current_page = self.show_users_admin
        self.add_back_button()
        
        tk.Label(self.main_frame, text="👥 Gestion des utilisateurs", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 20))
        
        users_container = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        users_container.pack(fill='both', expand=True)
        
        users = self.db.get_users()
        if not users:
            tk.Label(users_container, text="Aucun utilisateur trouvé.", font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_primary']).pack(pady=50)
            return
        
        header_frame = tk.Frame(users_container, bg=COLORS['bg_card'])
        header_frame.pack(fill='x', pady=(0, 5))
        header_frame.config(highlightthickness=1, highlightbackground=COLORS['border'])
        tk.Label(header_frame, text="ID", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card'], width=5, anchor='w').pack(side='left', padx=10)
        tk.Label(header_frame, text="Nom", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card'], width=15, anchor='w').pack(side='left', padx=5)
        tk.Label(header_frame, text="Email", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card'], width=25, anchor='w').pack(side='left', padx=5)
        tk.Label(header_frame, text="Rôle", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card'], width=10, anchor='w').pack(side='left', padx=5)
        tk.Label(header_frame, text="Statut", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card'], width=10, anchor='w').pack(side='left', padx=5)
        tk.Label(header_frame, text="Action", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card'], width=15, anchor='w').pack(side='left', padx=5)
        
        for u in users:
            if u[0] == self.current_user: continue
            
            card = tk.Frame(users_container, bg=COLORS['bg_card'], relief='flat', bd=0)
            card.pack(fill='x', pady=2)
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            content_frame = tk.Frame(card, bg=COLORS['bg_card'])
            content_frame.pack(fill='x', padx=10, pady=5)
            
            tk.Label(content_frame, text=str(u[0]), font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card'], width=5, anchor='w').pack(side='left', padx=5)
            tk.Label(content_frame, text=u[1], font=FONTS['small'], fg=COLORS['text_primary'], bg=COLORS['bg_card'], width=15, anchor='w').pack(side='left', padx=5)
            tk.Label(content_frame, text=u[2], font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card'], width=25, anchor='w').pack(side='left', padx=5)
            tk.Label(content_frame, text=u[3], font=FONTS['small'], fg=COLORS['text_secondary'], bg=COLORS['bg_card'], width=10, anchor='w').pack(side='left', padx=5)
            
            status_text = "🚫 Bloqué" if u[5] == 1 else "✅ Actif"
            status_color = COLORS['danger'] if u[5] == 1 else COLORS['success']
            tk.Label(content_frame, text=status_text, font=FONTS['small'], fg=status_color, bg=COLORS['bg_card'], width=10, anchor='w').pack(side='left', padx=5)
            
            btn_text = "🔓 Débloquer" if u[5] == 1 else "🚫 Bloquer"
            btn_color = COLORS['success'] if u[5] == 1 else COLORS['danger']
            tk.Button(content_frame, text=btn_text, command=lambda uid=u[0], status=u[5]: self.basculer_blocage_user(uid, status), font=FONTS['tiny'], bg=btn_color, fg='white', bd=0, padx=10, pady=3, cursor='hand2').pack(side='left', padx=5)

    def basculer_blocage_user(self, user_id, current_status):
        self.db.toggle_ban_user(user_id, current_status)
        messagebox.showinfo("Mise à jour", "Le statut de l'utilisateur a été modifié.")
        self.show_users_admin()

    # ========== PROF - COURS ==========
    def show_cours_prof(self):
        self.clear_main()
        self._current_page = self.show_cours_prof
        self.add_back_button()
        
        header_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        header_frame.pack(fill='x', pady=(0, 20))
        tk.Label(header_frame, text="📚 Gestion des cours", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(side='left')
        tk.Button(header_frame, text="+ Ajouter un cours", command=self.afficher_form_ajout_cours_prof, font=FONTS['small'], bg=COLORS['accent'], fg='white', bd=0, padx=15, pady=8, cursor='hand2').pack(side='right')
        self.cours_prof_container = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        self.cours_prof_container.pack(fill='both', expand=True)
        self.afficher_liste_cours_prof()
    
    def afficher_liste_cours_prof(self):
        for widget in self.cours_prof_container.winfo_children(): widget.destroy()
        cours = self.db.get_cours()
        if not cours:
            tk.Label(self.cours_prof_container, text="Aucun cours disponible", font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_primary']).pack(pady=50)
            return
        for c in cours:
            card = tk.Frame(self.cours_prof_container, bg=COLORS['bg_card'], relief='flat', bd=0)
            card.pack(fill='x', pady=5)
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            content_frame = tk.Frame(card, bg=COLORS['bg_card'])
            content_frame.pack(fill='x', padx=15, pady=10)
            tk.Label(content_frame, text=c[1], font=FONTS['h3'], fg=COLORS['text_primary'], bg=COLORS['bg_card']).pack(anchor='w')
            tk.Label(content_frame, text=f"Matière: {c[2]} | Suivis: {c[4]}", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card']).pack(anchor='w')
            btn_frame = tk.Frame(content_frame, bg=COLORS['bg_card'])
            btn_frame.pack(anchor='w', pady=(10,0))
            tk.Button(btn_frame, text="✏️ Modifier", command=lambda cid=c[0], contenu=c[3]: self.afficher_form_modifier_cours_prof(cid, contenu), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
            tk.Button(btn_frame, text="📁 Archiver", command=lambda cid=c[0], nom=c[1]: self.archiver_cours_prof(cid, nom), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
            tk.Button(btn_frame, text="🗑️ Supprimer déf.", command=lambda cid=c[0], nom=c[1]: self.supprimer_cours_prof(cid, nom), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
    
    def afficher_form_ajout_cours_prof(self):
        for widget in self.cours_prof_container.winfo_children(): widget.destroy()
        form_frame = tk.Frame(self.cours_prof_container, bg=COLORS['bg_primary'])
        form_frame.pack(fill='both', expand=True, padx=20)
        tk.Label(form_frame, text="➕ Ajouter un cours", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 15))
        tk.Label(form_frame, text="Nom du cours:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.cours_prof_nom_entry = tk.Entry(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.cours_prof_nom_entry.pack(fill='x', pady=(5, 10))
        tk.Label(form_frame, text="Matière:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        matieres = [m[1] for m in self.db.get_matieres()]
        self.cours_prof_matiere_combo = ttk.Combobox(form_frame, values=matieres, font=FONTS['body'], state='readonly')
        self.cours_prof_matiere_combo.pack(fill='x', pady=(5, 10))
        tk.Label(form_frame, text="Contenu du cours:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.cours_prof_contenu_text = scrolledtext.ScrolledText(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'], height=10)
        self.cours_prof_contenu_text.pack(fill='x', pady=(5, 10))
        btn_frame = tk.Frame(form_frame, bg=COLORS['bg_primary'])
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="✅ Ajouter", command=self.sauvegarder_ajout_cours_prof, font=FONTS['body'], bg=COLORS['accent'], fg='white', bd=0, padx=30, pady=10, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="❌ Annuler", command=self.show_cours_prof, font=FONTS['body'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=30, pady=10, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
    
    def sauvegarder_ajout_cours_prof(self):
        nom = self.cours_prof_nom_entry.get().strip()
        matiere = self.cours_prof_matiere_combo.get()
        contenu = self.cours_prof_contenu_text.get('1.0', tk.END).strip()
        if not nom or not matiere or not contenu:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs")
            return
        self.db.add_cours(nom, matiere, contenu, self.current_user)
        messagebox.showinfo("Succès", f"Cours '{nom}' ajouté avec succès !")
        self.show_cours_prof()
    
    def afficher_form_modifier_cours_prof(self, cours_id, contenu):
        for widget in self.cours_prof_container.winfo_children(): widget.destroy()
        self.cours_prof_edit_id = cours_id
        form_frame = tk.Frame(self.cours_prof_container, bg=COLORS['bg_primary'])
        form_frame.pack(fill='both', expand=True, padx=20)
        tk.Label(form_frame, text="✏️ Modifier le contenu du cours", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 15))
        tk.Label(form_frame, text="Contenu du cours:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.cours_prof_contenu_edit = scrolledtext.ScrolledText(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'], height=15)
        self.cours_prof_contenu_edit.pack(fill='x', pady=(5, 10))
        self.cours_prof_contenu_edit.insert('1.0', contenu)
        btn_frame = tk.Frame(form_frame, bg=COLORS['bg_primary'])
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="💾 Enregistrer", command=self.sauvegarder_modif_cours_prof, font=FONTS['body'], bg=COLORS['accent'], fg='white', bd=0, padx=30, pady=10, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="❌ Annuler", command=self.show_cours_prof, font=FONTS['body'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=30, pady=10, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
    
    def sauvegarder_modif_cours_prof(self):
        contenu = self.cours_prof_contenu_edit.get('1.0', tk.END).strip()
        if not contenu:
            messagebox.showerror("Erreur", "Le contenu ne peut pas être vide")
            return
        self.db.update_cours(self.cours_prof_edit_id, contenu)
        messagebox.showinfo("Succès", "Cours modifié avec succès !")
        self.show_cours_prof()
    
    def archiver_cours_prof(self, cours_id, nom):
        if messagebox.askyesno("Archiver", f"Voulez-vous archiver le cours '{nom}' ? Il sera déplacé dans les archives de l'administrateur."):
            self.db.archive_cours(cours_id)
            self.db.add_archive('cours', cours_id, f"Cours archivé: {nom}", self.current_user)
            messagebox.showinfo("Succès", f"Cours '{nom}' archivé.")
            self.show_cours_prof()
    
    def supprimer_cours_prof(self, cours_id, nom):
        if messagebox.askyesno("Supprimer définitivement", f"Voulez-vous SUPPRIMER DÉFINITIVEMENT le cours '{nom}' ? Cette action est irréversible."):
            self.db.delete_cours(cours_id)
            messagebox.showinfo("Succès", f"Cours '{nom}' supprimé définitivement.")
            self.show_cours_prof()

    # ========== PROF - QCM ==========
    def show_qcm_prof(self):
        self.clear_main()
        self._current_page = self.show_qcm_prof
        self.add_back_button()
        
        header_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        header_frame.pack(fill='x', pady=(0, 20))
        tk.Label(header_frame, text="📝 Gestion des QCM", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(side='left')
        tk.Button(header_frame, text="+ Ajouter un QCM", command=self.afficher_form_ajout_qcm_prof, font=FONTS['small'], bg=COLORS['accent'], fg='white', bd=0, padx=15, pady=8, cursor='hand2').pack(side='right')
        self.qcm_prof_container = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        self.qcm_prof_container.pack(fill='both', expand=True)
        self.afficher_liste_qcm_prof()
    
    def afficher_liste_qcm_prof(self):
        for widget in self.qcm_prof_container.winfo_children(): widget.destroy()
        qcm = self.db.get_qcm()
        if not qcm:
            tk.Label(self.qcm_prof_container, text="Aucun QCM disponible", font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_primary']).pack(pady=50)
            return
        for q in qcm:
            card = tk.Frame(self.qcm_prof_container, bg=COLORS['bg_card'], relief='flat', bd=0)
            card.pack(fill='x', pady=5)
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            content_frame = tk.Frame(card, bg=COLORS['bg_card'])
            content_frame.pack(fill='x', padx=15, pady=10)
            tk.Label(content_frame, text=q[1], font=FONTS['h3'], fg=COLORS['text_primary'], bg=COLORS['bg_card']).pack(anchor='w')
            tk.Label(content_frame, text=f"Matière: {q[2]}", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card']).pack(anchor='w')
            btn_frame = tk.Frame(content_frame, bg=COLORS['bg_card'])
            btn_frame.pack(anchor='w', pady=(10,0))
            tk.Button(btn_frame, text="✏️ Modifier", command=lambda qid=q[0], nom=q[1], mat=q[2], qs=q[3], rs=q[4]: self.afficher_form_modifier_qcm_prof(qid, nom, mat, qs, rs), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
            tk.Button(btn_frame, text="📁 Archiver", command=lambda qid=q[0], nom=q[1]: self.archiver_qcm_prof(qid, nom), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
            tk.Button(btn_frame, text="🗑️ Supprimer déf.", command=lambda qid=q[0], nom=q[1]: self.supprimer_qcm_prof(qid, nom), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)

    def afficher_form_ajout_qcm_prof(self):
        for widget in self.qcm_prof_container.winfo_children(): widget.destroy()
        form_frame = tk.Frame(self.qcm_prof_container, bg=COLORS['bg_primary'])
        form_frame.pack(fill='both', expand=True, padx=20)
        tk.Label(form_frame, text="➕ Ajouter un QCM", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 15))
        tk.Label(form_frame, text="Nom du QCM:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.qcm_prof_nom_entry = tk.Entry(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.qcm_prof_nom_entry.pack(fill='x', pady=(5, 10))
        tk.Label(form_frame, text="Matière:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        matieres = [m[1] for m in self.db.get_matieres()]
        self.qcm_prof_matiere_combo = ttk.Combobox(form_frame, values=matieres, font=FONTS['body'], state='readonly')
        self.qcm_prof_matiere_combo.pack(fill='x', pady=(5, 10))
        tk.Label(form_frame, text="Questions (une par ligne):", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.qcm_prof_questions_text = scrolledtext.ScrolledText(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'], height=5)
        self.qcm_prof_questions_text.pack(fill='x', pady=(5, 10))
        tk.Label(form_frame, text="Réponses (une par ligne, même ordre):", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.qcm_prof_reponses_text = scrolledtext.ScrolledText(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'], height=5)
        self.qcm_prof_reponses_text.pack(fill='x', pady=(5, 10))
        btn_frame = tk.Frame(form_frame, bg=COLORS['bg_primary'])
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="✅ Ajouter", command=self.sauvegarder_ajout_qcm_prof, font=FONTS['body'], bg=COLORS['accent'], fg='white', bd=0, padx=30, pady=10, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="❌ Annuler", command=self.show_qcm_prof, font=FONTS['body'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=30, pady=10, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
    
    def sauvegarder_ajout_qcm_prof(self):
        nom = self.qcm_prof_nom_entry.get().strip()
        matiere = self.qcm_prof_matiere_combo.get()
        questions = self.qcm_prof_questions_text.get('1.0', tk.END).strip()
        reponses = self.qcm_prof_reponses_text.get('1.0', tk.END).strip()
        if not nom or not matiere or not questions or not reponses:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs")
            return
        self.db.add_qcm(nom, matiere, questions, reponses, self.current_user)
        messagebox.showinfo("Succès", f"QCM '{nom}' ajouté avec succès !")
        self.show_qcm_prof()
    
    def afficher_form_modifier_qcm_prof(self, qcm_id, nom, matiere, questions, reponses):
        for widget in self.qcm_prof_container.winfo_children(): widget.destroy()
        self.qcm_prof_edit_id = qcm_id
        form_frame = tk.Frame(self.qcm_prof_container, bg=COLORS['bg_primary'])
        form_frame.pack(fill='both', expand=True, padx=20)
        tk.Label(form_frame, text=f"✏️ Modifier: {nom}", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 15))
        tk.Label(form_frame, text="Nom du QCM:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.qcm_prof_nom_edit = tk.Entry(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.qcm_prof_nom_edit.pack(fill='x', pady=(5, 10))
        self.qcm_prof_nom_edit.insert(0, nom)
        tk.Label(form_frame, text="Matière:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        matieres = [m[1] for m in self.db.get_matieres()]
        self.qcm_prof_matiere_edit = ttk.Combobox(form_frame, values=matieres, font=FONTS['body'], state='readonly')
        self.qcm_prof_matiere_edit.pack(fill='x', pady=(5, 10))
        self.qcm_prof_matiere_edit.set(matiere)
        tk.Label(form_frame, text="Questions (une par ligne):", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.qcm_prof_questions_edit = scrolledtext.ScrolledText(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'], height=5)
        self.qcm_prof_questions_edit.pack(fill='x', pady=(5, 10))
        self.qcm_prof_questions_edit.insert('1.0', questions)
        tk.Label(form_frame, text="Réponses (une par ligne, même ordre):", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.qcm_prof_reponses_edit = scrolledtext.ScrolledText(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'], height=5)
        self.qcm_prof_reponses_edit.pack(fill='x', pady=(5, 10))
        self.qcm_prof_reponses_edit.insert('1.0', reponses)
        btn_frame = tk.Frame(form_frame, bg=COLORS['bg_primary'])
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="💾 Enregistrer", command=self.sauvegarder_modif_qcm_prof, font=FONTS['body'], bg=COLORS['accent'], fg='white', bd=0, padx=30, pady=10, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="❌ Annuler", command=self.show_qcm_prof, font=FONTS['body'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=30, pady=10, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
    
    def sauvegarder_modif_qcm_prof(self):
        nom = self.qcm_prof_nom_edit.get().strip()
        matiere = self.qcm_prof_matiere_edit.get()
        questions = self.qcm_prof_questions_edit.get('1.0', tk.END).strip()
        reponses = self.qcm_prof_reponses_edit.get('1.0', tk.END).strip()
        if not nom or not matiere or not questions or not reponses:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs")
            return
        self.db.update_qcm(self.qcm_prof_edit_id, nom, matiere, questions, reponses)
        messagebox.showinfo("Succès", f"QCM '{nom}' modifié avec succès !")
        self.show_qcm_prof()

    def archiver_qcm_prof(self, qcm_id, nom):
        if messagebox.askyesno("Archiver", f"Voulez-vous archiver le QCM '{nom}' ? Il sera déplacé dans les archives de l'administrateur."):
            self.db.archive_qcm(qcm_id)
            self.db.add_archive('qcm', qcm_id, f"QCM archivé: {nom}", self.current_user)
            messagebox.showinfo("Succès", f"QCM '{nom}' archivé.")
            self.show_qcm_prof()
    
    def supprimer_qcm_prof(self, qcm_id, nom):
        if messagebox.askyesno("Supprimer définitivement", f"Voulez-vous SUPPRIMER DÉFINITIVEMENT le QCM '{nom}' ? Cette action est irréversible."):
            self.db.delete_qcm(qcm_id)
            messagebox.showinfo("Succès", f"QCM '{nom}' supprimé définitivement.")
            self.show_qcm_prof()

    # ========== PROF - MINI-JEUX ==========
    def show_mini_jeux_prof(self):
        self.clear_main()
        self._current_page = self.show_mini_jeux_prof
        self.add_back_button()
        
        header_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        header_frame.pack(fill='x', pady=(0, 20))
        tk.Label(header_frame, text="🎮 Gestion des mini-jeux", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(side='left')
        tk.Button(header_frame, text="+ Ajouter un mini-jeu", command=self.afficher_form_ajout_mini_jeu, font=FONTS['small'], bg=COLORS['accent'], fg='white', bd=0, padx=15, pady=8, cursor='hand2').pack(side='right')
        self.mini_jeux_container = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        self.mini_jeux_container.pack(fill='both', expand=True)
        self.afficher_liste_mini_jeux_prof()
    
    def afficher_liste_mini_jeux_prof(self):
        for widget in self.mini_jeux_container.winfo_children(): widget.destroy()
        jeux = self.db.get_mini_jeux()
        if not jeux:
            tk.Label(self.mini_jeux_container, text="Aucun mini-jeu disponible", font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_primary']).pack(pady=50)
            return
        for jeu in jeux:
            card = tk.Frame(self.mini_jeux_container, bg=COLORS['bg_card'], relief='flat', bd=0)
            card.pack(fill='x', pady=5)
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            content_frame = tk.Frame(card, bg=COLORS['bg_card'])
            content_frame.pack(fill='x', padx=15, pady=10)
            tk.Label(content_frame, text=jeu[1], font=FONTS['h3'], fg=COLORS['text_primary'], bg=COLORS['bg_card']).pack(anchor='w')
            tk.Label(content_frame, text=f"{jeu[2]} | Matière: {jeu[3]} | Niveau: {jeu[4]}", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card']).pack(anchor='w')
            btn_frame = tk.Frame(content_frame, bg=COLORS['bg_card'])
            btn_frame.pack(anchor='w', pady=(10,0))
            tk.Button(btn_frame, text="✏️ Modifier", command=lambda jid=jeu[0], nom=jeu[1], desc=jeu[2], mat=jeu[3], niv=jeu[4], q=jeu[5], r=jeu[6]: self.afficher_form_modifier_mini_jeu(jid, nom, desc, mat, niv, q, r), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
            tk.Button(btn_frame, text="🗑️ Supprimer", command=lambda jid=jeu[0], nom=jeu[1]: self.supprimer_mini_jeu(jid, nom), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
    
    def afficher_form_ajout_mini_jeu(self):
        for widget in self.mini_jeux_container.winfo_children(): widget.destroy()
        form_frame = tk.Frame(self.mini_jeux_container, bg=COLORS['bg_primary'])
        form_frame.pack(fill='both', expand=True, padx=20)
        tk.Label(form_frame, text="➕ Ajouter un mini-jeu", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 15))
        tk.Label(form_frame, text="Nom du mini-jeu:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.mini_jeu_nom_entry = tk.Entry(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.mini_jeu_nom_entry.pack(fill='x', pady=(5, 10))
        tk.Label(form_frame, text="Description:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.mini_jeu_desc_entry = tk.Entry(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.mini_jeu_desc_entry.pack(fill='x', pady=(5, 10))
        tk.Label(form_frame, text="Matière:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        matieres = [m[1] for m in self.db.get_matieres()]
        self.mini_jeu_matiere_combo = ttk.Combobox(form_frame, values=matieres, font=FONTS['body'], state='readonly')
        self.mini_jeu_matiere_combo.pack(fill='x', pady=(5, 10))
        tk.Label(form_frame, text="Niveau:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.mini_jeu_niveau_combo = ttk.Combobox(form_frame, values=["Facile", "Moyen", "Difficile"], font=FONTS['body'], state='readonly')
        self.mini_jeu_niveau_combo.pack(fill='x', pady=(5, 10))
        tk.Label(form_frame, text="Questions (une par ligne):", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.mini_jeu_questions_text = scrolledtext.ScrolledText(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'], height=5)
        self.mini_jeu_questions_text.pack(fill='x', pady=(5, 10))
        tk.Label(form_frame, text="Réponses (une par ligne, même ordre):", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.mini_jeu_reponses_text = scrolledtext.ScrolledText(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'], height=5)
        self.mini_jeu_reponses_text.pack(fill='x', pady=(5, 10))
        btn_frame = tk.Frame(form_frame, bg=COLORS['bg_primary'])
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="✅ Ajouter", command=self.sauvegarder_mini_jeu, font=FONTS['body'], bg=COLORS['accent'], fg='white', bd=0, padx=30, pady=10, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="❌ Annuler", command=self.show_mini_jeux_prof, font=FONTS['body'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=30, pady=10, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
    
    def sauvegarder_mini_jeu(self):
        nom = self.mini_jeu_nom_entry.get().strip()
        description = self.mini_jeu_desc_entry.get().strip()
        matiere = self.mini_jeu_matiere_combo.get()
        niveau = self.mini_jeu_niveau_combo.get()
        questions = self.mini_jeu_questions_text.get('1.0', tk.END).strip()
        reponses = self.mini_jeu_reponses_text.get('1.0', tk.END).strip()
        if not nom or not matiere or not niveau or not questions or not reponses:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs.")
            return
        q_list = [q.strip() for q in questions.split('\n') if q.strip()]
        r_list = [r.strip() for r in reponses.split('\n') if r.strip()]
        if len(q_list) != len(r_list):
            messagebox.showerror("Erreur", "Le nombre de questions doit être égal au nombre de réponses.")
            return
        self.db.add_mini_jeu(nom, description, matiere, niveau, questions, reponses, self.current_user)
        messagebox.showinfo("Succès", f"Mini-jeu '{nom}' ajouté avec succès !")
        self.show_mini_jeux_prof()
    
    def afficher_form_modifier_mini_jeu(self, jeu_id, nom, description, matiere, niveau, questions, reponses):
        for widget in self.mini_jeux_container.winfo_children(): widget.destroy()
        self.mini_jeu_edit_id = jeu_id
        form_frame = tk.Frame(self.mini_jeux_container, bg=COLORS['bg_primary'])
        form_frame.pack(fill='both', expand=True, padx=20)
        tk.Label(form_frame, text=f"✏️ Modifier: {nom}", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 15))
        tk.Label(form_frame, text="Nom du mini-jeu:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.mini_jeu_nom_edit = tk.Entry(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.mini_jeu_nom_edit.pack(fill='x', pady=(5, 10))
        self.mini_jeu_nom_edit.insert(0, nom)
        tk.Label(form_frame, text="Description:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.mini_jeu_desc_edit = tk.Entry(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.mini_jeu_desc_edit.pack(fill='x', pady=(5, 10))
        self.mini_jeu_desc_edit.insert(0, description)
        tk.Label(form_frame, text="Matière:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        matieres = [m[1] for m in self.db.get_matieres()]
        self.mini_jeu_matiere_edit = ttk.Combobox(form_frame, values=matieres, font=FONTS['body'], state='readonly')
        self.mini_jeu_matiere_edit.pack(fill='x', pady=(5, 10))
        self.mini_jeu_matiere_edit.set(matiere)
        tk.Label(form_frame, text="Niveau:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.mini_jeu_niveau_edit = ttk.Combobox(form_frame, values=["Facile", "Moyen", "Difficile"], font=FONTS['body'], state='readonly')
        self.mini_jeu_niveau_edit.pack(fill='x', pady=(5, 10))
        self.mini_jeu_niveau_edit.set(niveau)
        tk.Label(form_frame, text="Questions (une par ligne):", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.mini_jeu_questions_edit = scrolledtext.ScrolledText(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'], height=5)
        self.mini_jeu_questions_edit.pack(fill='x', pady=(5, 10))
        self.mini_jeu_questions_edit.insert('1.0', questions)
        tk.Label(form_frame, text="Réponses (une par ligne, même ordre):", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.mini_jeu_reponses_edit = scrolledtext.ScrolledText(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'], height=5)
        self.mini_jeu_reponses_edit.pack(fill='x', pady=(5, 10))
        self.mini_jeu_reponses_edit.insert('1.0', reponses)
        btn_frame = tk.Frame(form_frame, bg=COLORS['bg_primary'])
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="💾 Enregistrer", command=self.sauvegarder_mini_jeu_edit, font=FONTS['body'], bg=COLORS['accent'], fg='white', bd=0, padx=30, pady=10, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="❌ Annuler", command=self.show_mini_jeux_prof, font=FONTS['body'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=30, pady=10, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
    
    def sauvegarder_mini_jeu_edit(self):
        nom = self.mini_jeu_nom_edit.get().strip()
        description = self.mini_jeu_desc_edit.get().strip()
        matiere = self.mini_jeu_matiere_edit.get()
        niveau = self.mini_jeu_niveau_edit.get()
        questions = self.mini_jeu_questions_edit.get('1.0', tk.END).strip()
        reponses = self.mini_jeu_reponses_edit.get('1.0', tk.END).strip()
        if not nom or not matiere or not niveau or not questions or not reponses:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs.")
            return
        q_list = [q.strip() for q in questions.split('\n') if q.strip()]
        r_list = [r.strip() for r in reponses.split('\n') if r.strip()]
        if len(q_list) != len(r_list):
            messagebox.showerror("Erreur", "Le nombre de questions doit être égal au nombre de réponses.")
            return
        self.db.update_mini_jeu(self.mini_jeu_edit_id, nom, description, matiere, niveau, questions, reponses)
        messagebox.showinfo("Succès", f"Mini-jeu '{nom}' modifié avec succès !")
        self.show_mini_jeux_prof()
    
    def supprimer_mini_jeu(self, jeu_id, nom):
        if messagebox.askyesno("Supprimer", f"Voulez-vous vraiment supprimer le mini-jeu '{nom}' ?"):
            self.db.delete_mini_jeu(jeu_id)
            messagebox.showinfo("Succès", f"Mini-jeu '{nom}' supprimé.")
            self.show_mini_jeux_prof()

    # ========== PROF - ENQUÊTES ==========
    def show_enquetes_prof(self):
        self.clear_main()
        self._current_page = self.show_enquetes_prof
        self.add_back_button()
        
        header_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        header_frame.pack(fill='x', pady=(0, 20))
        tk.Label(header_frame, text="🕵️ Gestion des enquêtes", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(side='left')
        tk.Button(header_frame, text="+ Ajouter une enquête", command=self.afficher_form_ajout_enquete, font=FONTS['small'], bg=COLORS['accent'], fg='white', bd=0, padx=15, pady=8, cursor='hand2').pack(side='right')
        self.enquetes_container = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        self.enquetes_container.pack(fill='both', expand=True)
        self.afficher_liste_enquetes_prof()
    
    def afficher_liste_enquetes_prof(self):
        for widget in self.enquetes_container.winfo_children(): widget.destroy()
        enquetes = self.db.get_enquetes()
        if not enquetes:
            tk.Label(self.enquetes_container, text="Aucune enquête disponible", font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_primary']).pack(pady=50)
            return
        for e in enquetes:
            card = tk.Frame(self.enquetes_container, bg=COLORS['bg_card'], relief='flat', bd=0)
            card.pack(fill='x', pady=5)
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            content_frame = tk.Frame(card, bg=COLORS['bg_card'])
            content_frame.pack(fill='x', padx=15, pady=10)
            tk.Label(content_frame, text=e[1], font=FONTS['h3'], fg=COLORS['text_primary'], bg=COLORS['bg_card']).pack(anchor='w')
            tk.Label(content_frame, text=f"{e[2]} | Matière: {e[3] or 'Toutes'} | Niveau: {e[4]}", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card']).pack(anchor='w')
            btn_frame = tk.Frame(content_frame, bg=COLORS['bg_card'])
            btn_frame.pack(anchor='w', pady=(10,0))
            tk.Button(btn_frame, text="✏️ Modifier", command=lambda eid=e[0], titre=e[1], desc=e[2], mat=e[3], niv=e[4], etapes=e[5], sol=e[6]: self.afficher_form_modifier_enquete(eid, titre, desc, mat, niv, etapes, sol), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
            tk.Button(btn_frame, text="🗑️ Supprimer", command=lambda eid=e[0], titre=e[1]: self.supprimer_enquete(eid, titre), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
    
    def afficher_form_ajout_enquete(self):
        for widget in self.enquetes_container.winfo_children(): widget.destroy()
        form_frame = tk.Frame(self.enquetes_container, bg=COLORS['bg_primary'])
        form_frame.pack(fill='both', expand=True, padx=20)
        tk.Label(form_frame, text="➕ Ajouter une enquête", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 15))
        tk.Label(form_frame, text="Titre:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.enquete_titre_entry = tk.Entry(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.enquete_titre_entry.pack(fill='x', pady=(5, 10))
        tk.Label(form_frame, text="Description:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.enquete_desc_entry = tk.Entry(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.enquete_desc_entry.pack(fill='x', pady=(5, 10))
        tk.Label(form_frame, text="Matière (optionnelle):", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        matieres = ["Toutes"] + [m[1] for m in self.db.get_matieres()]
        self.enquete_matiere_combo = ttk.Combobox(form_frame, values=matieres, font=FONTS['body'], state='readonly')
        self.enquete_matiere_combo.pack(fill='x', pady=(5, 10))
        self.enquete_matiere_combo.set("Toutes")
        tk.Label(form_frame, text="Niveau:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.enquete_niveau_combo = ttk.Combobox(form_frame, values=["Facile", "Moyen", "Difficile"], font=FONTS['body'], state='readonly')
        self.enquete_niveau_combo.pack(fill='x', pady=(5, 10))
        tk.Label(form_frame, text="Étapes (une par ligne):", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.enquete_etapes_text = scrolledtext.ScrolledText(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'], height=8)
        self.enquete_etapes_text.pack(fill='x', pady=(5, 10))
        tk.Label(form_frame, text="Solution (mot-clé):", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.enquete_solution_entry = tk.Entry(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.enquete_solution_entry.pack(fill='x', pady=(5, 10))
        btn_frame = tk.Frame(form_frame, bg=COLORS['bg_primary'])
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="✅ Ajouter", command=self.sauvegarder_enquete, font=FONTS['body'], bg=COLORS['accent'], fg='white', bd=0, padx=30, pady=10, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="❌ Annuler", command=self.show_enquetes_prof, font=FONTS['body'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=30, pady=10, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
    
    def sauvegarder_enquete(self):
        titre = self.enquete_titre_entry.get().strip()
        description = self.enquete_desc_entry.get().strip()
        matiere = self.enquete_matiere_combo.get()
        niveau = self.enquete_niveau_combo.get()
        etapes = self.enquete_etapes_text.get('1.0', tk.END).strip()
        solution = self.enquete_solution_entry.get().strip()
        if not titre or not description or not niveau or not etapes or not solution:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs.")
            return
        if matiere == "Toutes":
            matiere = None
        self.db.add_enquete(titre, description, matiere, niveau, etapes, solution, self.current_user)
        messagebox.showinfo("Succès", f"Enquête '{titre}' ajoutée avec succès !")
        self.show_enquetes_prof()
    
    def afficher_form_modifier_enquete(self, enquete_id, titre, description, matiere, niveau, etapes, solution):
        for widget in self.enquetes_container.winfo_children(): widget.destroy()
        self.enquete_edit_id = enquete_id
        form_frame = tk.Frame(self.enquetes_container, bg=COLORS['bg_primary'])
        form_frame.pack(fill='both', expand=True, padx=20)
        tk.Label(form_frame, text=f"✏️ Modifier: {titre}", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 15))
        tk.Label(form_frame, text="Titre:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.enquete_titre_edit = tk.Entry(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.enquete_titre_edit.pack(fill='x', pady=(5, 10))
        self.enquete_titre_edit.insert(0, titre)
        tk.Label(form_frame, text="Description:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.enquete_desc_edit = tk.Entry(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.enquete_desc_edit.pack(fill='x', pady=(5, 10))
        self.enquete_desc_edit.insert(0, description)
        tk.Label(form_frame, text="Matière:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        matieres = ["Toutes"] + [m[1] for m in self.db.get_matieres()]
        self.enquete_matiere_edit = ttk.Combobox(form_frame, values=matieres, font=FONTS['body'], state='readonly')
        self.enquete_matiere_edit.pack(fill='x', pady=(5, 10))
        self.enquete_matiere_edit.set(matiere if matiere else "Toutes")
        tk.Label(form_frame, text="Niveau:", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.enquete_niveau_edit = ttk.Combobox(form_frame, values=["Facile", "Moyen", "Difficile"], font=FONTS['body'], state='readonly')
        self.enquete_niveau_edit.pack(fill='x', pady=(5, 10))
        self.enquete_niveau_edit.set(niveau)
        tk.Label(form_frame, text="Étapes (une par ligne):", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.enquete_etapes_edit = scrolledtext.ScrolledText(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'], height=8)
        self.enquete_etapes_edit.pack(fill='x', pady=(5, 10))
        self.enquete_etapes_edit.insert('1.0', etapes)
        tk.Label(form_frame, text="Solution (mot-clé):", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        self.enquete_solution_edit = tk.Entry(form_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
        self.enquete_solution_edit.pack(fill='x', pady=(5, 10))
        self.enquete_solution_edit.insert(0, solution)
        btn_frame = tk.Frame(form_frame, bg=COLORS['bg_primary'])
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="💾 Enregistrer", command=self.sauvegarder_enquete_edit, font=FONTS['body'], bg=COLORS['accent'], fg='white', bd=0, padx=30, pady=10, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="❌ Annuler", command=self.show_enquetes_prof, font=FONTS['body'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=30, pady=10, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
    
    def sauvegarder_enquete_edit(self):
        titre = self.enquete_titre_edit.get().strip()
        description = self.enquete_desc_edit.get().strip()
        matiere = self.enquete_matiere_edit.get()
        niveau = self.enquete_niveau_edit.get()
        etapes = self.enquete_etapes_edit.get('1.0', tk.END).strip()
        solution = self.enquete_solution_edit.get().strip()
        if not titre or not description or not niveau or not etapes or not solution:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs.")
            return
        if matiere == "Toutes":
            matiere = None
        self.db.update_enquete(self.enquete_edit_id, titre, description, matiere, niveau, etapes, solution)
        messagebox.showinfo("Succès", f"Enquête '{titre}' modifiée avec succès !")
        self.show_enquetes_prof()
    
    def supprimer_enquete(self, enquete_id, titre):
        if messagebox.askyesno("Supprimer", f"Voulez-vous vraiment supprimer l'enquête '{titre}' ?"):
            self.db.delete_enquete(enquete_id)
            messagebox.showinfo("Succès", f"Enquête '{titre}' supprimée.")
            self.show_enquetes_prof()

    # ========== PROF - STATS ÉTUDIANTS ==========
    def show_stats_prof(self):
        self.clear_main()
        self._current_page = self.show_stats_prof
        self.add_back_button()
        
        tk.Label(self.main_frame, text="📊 Statistiques des étudiants", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 20))
        search_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        search_frame.pack(fill='x', pady=(0, 15))
        tk.Label(search_frame, text="Rechercher un étudiant :", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(side='left', padx=(0,10))
        search_entry = tk.Entry(search_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'], width=25)
        search_entry.pack(side='left')
        def rechercher():
            nom = search_entry.get().strip()
            if nom:
                self.afficher_stats_etudiants(nom)
            else:
                self.afficher_stats_etudiants()
        tk.Button(search_frame, text="🔍 Rechercher", command=rechercher, font=FONTS['small'], bg=COLORS['accent'], fg='white', bd=0, padx=15, pady=6, cursor='hand2').pack(side='left', padx=5)
        tk.Button(search_frame, text="📊 Tous", command=lambda: self.afficher_stats_etudiants(), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=15, pady=6, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
        self.stats_container = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        self.stats_container.pack(fill='both', expand=True)
        self.afficher_stats_etudiants()
    
    def afficher_stats_etudiants(self, nom_recherche=None):
        for widget in self.stats_container.winfo_children(): widget.destroy()
        if nom_recherche:
            resultats = self.db.get_etudiant_stats_by_nom(nom_recherche)
        else:
            resultats = self.db.get_all_etudiants_stats()
        if not resultats:
            tk.Label(self.stats_container, text="Aucun étudiant trouvé", font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_primary']).pack(pady=50)
            return
        header_frame = tk.Frame(self.stats_container, bg=COLORS['bg_card'])
        header_frame.pack(fill='x', pady=(0, 5))
        header_frame.config(highlightthickness=1, highlightbackground=COLORS['border'])
        headers = ["👤 Nom", "📧 Email", "📚 Cours", "📝 QCM", "🎯 Score", "🎮 Jeux"]
        for i, h in enumerate(headers):
            tk.Label(header_frame, text=h, font=FONTS['h4'], fg=COLORS['text_primary'], bg=COLORS['bg_card'], width=15 if i==0 else 12).pack(side='left', padx=5, pady=5)
        for e in resultats:
            card = tk.Frame(self.stats_container, bg=COLORS['bg_card'], relief='flat', bd=0)
            card.pack(fill='x', pady=2)
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            content_frame = tk.Frame(card, bg=COLORS['bg_card'])
            content_frame.pack(fill='x', padx=10, pady=5)
            tk.Label(content_frame, text=e['nom'], font=FONTS['body'], fg=COLORS['text_primary'], bg=COLORS['bg_card'], width=15, anchor='w').pack(side='left', padx=5)
            tk.Label(content_frame, text=e['email'], font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card'], width=12, anchor='w').pack(side='left', padx=5)
            tk.Label(content_frame, text=str(e['cours_suivis']), font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_card'], width=12, anchor='center').pack(side='left', padx=5)
            tk.Label(content_frame, text=str(e['qcm_faits']), font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_card'], width=12, anchor='center').pack(side='left', padx=5)
            tk.Label(content_frame, text=f"{e['avg_score']:.1f}%", font=FONTS['body'], fg=COLORS['success'], bg=COLORS['bg_card'], width=12, anchor='center').pack(side='left', padx=5)
            tk.Label(content_frame, text=str(e['jeux_faits']), font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_card'], width=12, anchor='center').pack(side='left', padx=5)

    # ========== ADMIN - ARCHIVES ==========
    def show_archives_admin(self):
        self.clear_main()
        self._current_page = self.show_archives_admin
        self.add_back_button()
        
        tk.Label(self.main_frame, text="📁 Gestion des archives", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 20))
        archives_container = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        archives_container.pack(fill='both', expand=True)
        archives = self.db.get_archives()
        if not archives:
            tk.Label(archives_container, text="Aucun élément archivé", font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_primary']).pack(pady=50)
            return
        for arch in archives:
            card = tk.Frame(archives_container, bg=COLORS['bg_card'], relief='flat', bd=0)
            card.pack(fill='x', pady=5)
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            content_frame = tk.Frame(card, bg=COLORS['bg_card'])
            content_frame.pack(fill='x', padx=15, pady=10)
            type_icon = "📚" if arch[1]=='cours' else "📝" if arch[1]=='qcm' else "🎮" if arch[1]=='mini_jeu' else "🕵️"
            type_label = arch[1].capitalize()
            tk.Label(content_frame, text=f"{type_icon} {arch[3]}", font=FONTS['body'], fg=COLORS['text_primary'], bg=COLORS['bg_card']).pack(anchor='w')
            tk.Label(content_frame, text=f"{type_label} - Archivé le {arch[4]}", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card']).pack(anchor='w')
            btn_frame = tk.Frame(content_frame, bg=COLORS['bg_card'])
            btn_frame.pack(anchor='w', pady=(5,0))
            tk.Button(btn_frame, text="↩️ Restaurer", command=lambda aid=arch[0], item_type=arch[1], item_id=arch[2]: self.restaurer_archive_admin(aid, item_type, item_id), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
            tk.Button(btn_frame, text="🗑️ Supprimer définitivement", command=lambda aid=arch[0], item_type=arch[1], item_id=arch[2]: self.supprimer_archive_def(aid, item_type, item_id), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=4, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
    
    def restaurer_archive_admin(self, archive_id, item_type, item_id):
        if item_type == 'cours':
            self.db.restore_cours(item_id)
        elif item_type == 'qcm':
            self.db.restore_qcm(item_id)
        self.db.delete_archive(archive_id)
        messagebox.showinfo("Succès", f"{item_type.capitalize()} restauré et retiré des archives.")
        self.show_archives_admin()
    
    def supprimer_archive_def(self, archive_id, item_type, item_id):
        if messagebox.askyesno("Suppression définitive", "Voulez-vous vraiment supprimer définitivement cet élément ? Cette action est irréversible."):
            if item_type == 'cours':
                self.db.delete_cours(item_id)
            elif item_type == 'qcm':
                self.db.delete_qcm(item_id)
            self.db.delete_archive(archive_id)
            messagebox.showinfo("Supprimé", f"{item_type.capitalize()} supprimé définitivement.")
            self.show_archives_admin()

    # ========== EXPLORER ==========
    def show_explorer(self):
        self.clear_main()
        self._current_page = self.show_explorer
        self.add_back_button()
        
        tk.Label(self.main_frame, text="🌍 Explorer", font=FONTS['h1'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 20))
        
        map_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        map_frame.pack(fill='both', expand=True)
        
        matieres_visuelles = [
            ("🔬 Biochimie", "Étude des réactions chimiques dans les organismes vivants.\n\n• Analyse des protéines et enzymes.\n• Métabolisme cellulaire.\n• Structure de l'ADN.", self.show_cours_etudiant),
            ("🧪 Chimie", "Étude de la composition et des transformations de la matière.\n\n• Réactions organiques et inorganiques.\n• Tableau périodique et formules.\n• Équilibres chimiques.", self.show_qcm_etudiant),
            ("🦠 Biologie Cellulaire", "Explorez la structure et le fonctionnement des cellules.\n\n• Membrane et organites.\n• Division cellulaire (Mitose/Méiose).\n• Génétique et hérédité.", self.show_enquetes_etudiant),
            ("🌌 Physique", "Étude des lois fondamentales de l'univers.\n\n• Mécanique et cinématique.\n• Énergie et thermodynamique.\n• Optique et électricité.", self.show_mini_jeux_etudiant)
        ]
        
        grid_frame = tk.Frame(map_frame, bg=COLORS['bg_primary'])
        grid_frame.pack(fill='both', expand=True, pady=10)
        
        for icon_nom, desc, command in matieres_visuelles:
            icon, nom = icon_nom.split(" ", 1)
            
            card = tk.Frame(grid_frame, bg=COLORS['bg_card'], relief='flat', bd=0, height=130, cursor='hand2')
            card.pack(fill='x', pady=8, padx=20)
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            
            def make_callback(cmd):
                return lambda e: self._navigate_with_history(cmd)
            card.bind("<Button-1>", make_callback(command))
            card.bind("<Enter>", lambda e, c=card: c.configure(bg=COLORS['bg_card_hover']))
            card.bind("<Leave>", lambda e, c=card: c.configure(bg=COLORS['bg_card']))
            
            content_inner = tk.Frame(card, bg=COLORS['bg_card'])
            content_inner.pack(fill='both', expand=True, padx=15, pady=10)
            
            left_frame = tk.Frame(content_inner, bg=COLORS['bg_card'])
            left_frame.pack(side='left', padx=(0, 15))
            tk.Label(left_frame, text=icon, font=('Segoe UI', 36), fg=COLORS['text_primary'], bg=COLORS['bg_card']).pack()
            tk.Label(left_frame, text=nom, font=FONTS['h3'], fg=COLORS['text_primary'], bg=COLORS['bg_card']).pack()
            
            right_frame = tk.Frame(content_inner, bg=COLORS['bg_card'])
            right_frame.pack(side='left', fill='both', expand=True)
            tk.Label(right_frame, text=desc, font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card'], justify='left').pack(anchor='w', expand=True)

    # ========== ÉTUDIANT - COURS ==========
    def show_cours_etudiant(self):
        self.clear_main()
        self._current_page = self.show_cours_etudiant
        self.add_back_button()
        
        header_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        header_frame.pack(fill='x', pady=(0, 20))
        tk.Label(header_frame, text="📚 Cours disponibles", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(side='left')
        cours_container = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        cours_container.pack(fill='both', expand=True)
        cours = self.db.get_cours()
        if not cours:
            tk.Label(cours_container, text="Aucun cours disponible", font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_primary']).pack(pady=50)
            return
        for c in cours:
            card = tk.Frame(cours_container, bg=COLORS['bg_card'], relief='flat', bd=0)
            card.pack(fill='x', pady=5)
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            content_frame = tk.Frame(card, bg=COLORS['bg_card'])
            content_frame.pack(fill='x', padx=15, pady=10)
            tk.Label(content_frame, text=c[1], font=FONTS['h3'], fg=COLORS['text_primary'], bg=COLORS['bg_card']).pack(anchor='w')
            tk.Label(content_frame, text=f"Matière: {c[2]} | Suivis: {c[4]}", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card']).pack(anchor='w')
            btn_frame = tk.Frame(content_frame, bg=COLORS['bg_card'])
            btn_frame.pack(anchor='w', pady=(10,0))
            tk.Button(btn_frame, text="📖 Suivre ce cours", command=lambda cid=c[0]: self.suivre_cours(cid), font=FONTS['small'], bg=COLORS['accent'], fg='white', bd=0, padx=12, pady=5, cursor='hand2').pack(side='left', padx=(0,10))
            tk.Button(btn_frame, text="📄 Voir détails", command=lambda cid=c[0], matiere=c[2]: self.afficher_detail_cours_lie(cid, matiere), font=FONTS['small'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=12, pady=5, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left')
    
    def suivre_cours(self, cours_id):
        self.db.increment_cours_suivi(cours_id)
        self.db.add_progression(self.current_user, 'cours', cours_id, 1, 1, 1)
        messagebox.showinfo("Succès", "Cours suivi avec succès !")
        self.show_cours_etudiant()
    
    def afficher_detail_cours_lie(self, cours_id, matiere):
        cours = self.db.get_cours_by_id(cours_id)
        if not cours:
            messagebox.showerror("Erreur", "Cours introuvable")
            return
        self.clear_main()
        self._current_page = lambda: self.afficher_detail_cours_lie(cours_id, matiere)
        self.add_back_button()
        
        header_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        header_frame.pack(fill='x', pady=(0, 20))
        tk.Label(header_frame, text=cours[1], font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(10,0))
        tk.Label(header_frame, text=f"Matière: {cours[2]} | Suivis: {cours[4]}", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack(anchor='w')
        
        text_area = scrolledtext.ScrolledText(self.main_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'], wrap=tk.WORD, height=10)
        text_area.pack(fill='both', expand=True, pady=15)
        text_area.insert('1.0', cours[3] or "Aucun contenu")
        text_area.config(state='disabled')
        
        tk.Label(self.main_frame, text="📌 Associés à ce cours", font=FONTS['h3'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(10, 5))
        
        qcm_list = self.db.get_qcm()
        qcm_lies = [q for q in qcm_list if q[2] == matiere]
        enquetes_list = self.db.get_enquetes()
        enquetes_lies = [e for e in enquetes_list if e[3] == matiere]
        
        if not qcm_lies and not enquetes_lies:
            tk.Label(self.main_frame, text="Aucun QCM ou enquête n'est associé à cette matière pour le moment.", font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_primary']).pack(anchor='w', pady=10)
        else:
            container_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
            container_frame.pack(fill='x')
            
            for q in qcm_lies:
                btn_qcm = tk.Button(container_frame, text=f"📝 {q[1]} (QCM)", command=lambda qid=q[0], nom=q[1], questions=q[3], reponses=q[4]: self.repondre_qcm(qid, nom, questions, reponses), font=FONTS['small'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=15, pady=5, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border'])
                btn_qcm.pack(side='left', padx=5)
            
            for e in enquetes_lies:
                btn_enq = tk.Button(container_frame, text=f"🕵️ {e[1]} (Enquête)", command=lambda e=e: self.afficher_enquete_detail_pleine_page(e), font=FONTS['small'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=15, pady=5, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border'])
                btn_enq.pack(side='left', padx=5)

    # ========== ÉTUDIANT - QCM ==========
    def show_qcm_etudiant(self):
        self.clear_main()
        self._current_page = self.show_qcm_etudiant
        self.add_back_button()
        
        header_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        header_frame.pack(fill='x', pady=(0, 20))
        tk.Label(header_frame, text="📝 QCM disponibles", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(side='left')
        qcm_container = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        qcm_container.pack(fill='both', expand=True)
        qcm = self.db.get_qcm()
        if not qcm:
            tk.Label(qcm_container, text="Aucun QCM disponible", font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_primary']).pack(pady=50)
            return
        for q in qcm:
            card = tk.Frame(qcm_container, bg=COLORS['bg_card'], relief='flat', bd=0)
            card.pack(fill='x', pady=5)
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            content_frame = tk.Frame(card, bg=COLORS['bg_card'])
            content_frame.pack(fill='x', padx=15, pady=10)
            tk.Label(content_frame, text=q[1], font=FONTS['h3'], fg=COLORS['text_primary'], bg=COLORS['bg_card']).pack(anchor='w')
            tk.Label(content_frame, text=f"Matière: {q[2]}", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card']).pack(anchor='w')
            btn_frame = tk.Frame(content_frame, bg=COLORS['bg_card'])
            btn_frame.pack(anchor='w', pady=(10,0))
            tk.Button(btn_frame, text="📝 Répondre", command=lambda qid=q[0], nom=q[1], questions=q[3], reponses=q[4]: self.repondre_qcm(qid, nom, questions, reponses), font=FONTS['small'], bg=COLORS['accent'], fg='white', bd=0, padx=12, pady=5, cursor='hand2').pack(side='left')
    
    def repondre_qcm(self, qcm_id, nom, questions_str, reponses_str):
        questions = [q.strip() for q in questions_str.split('\n') if q.strip()] if questions_str else []
        reponses = [r.strip() for r in reponses_str.split('\n') if r.strip()] if reponses_str else []
        if not questions:
            messagebox.showerror("Erreur", "Ce QCM n'a pas de questions.")
            return
        qcm_window = tk.Toplevel(self.root)
        qcm_window.title(nom)
        qcm_window.geometry("600x500")
        qcm_window.configure(bg=COLORS['bg_primary'])
        tk.Label(qcm_window, text=nom, font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(pady=(20,10))
        question_frame = tk.Frame(qcm_window, bg=COLORS['bg_primary'])
        question_frame.pack(fill='both', expand=True, padx=20, pady=15)
        answers = {}
        for i, question in enumerate(questions):
            q_frame = tk.Frame(question_frame, bg=COLORS['bg_card'], relief='flat', bd=0)
            q_frame.pack(fill='x', pady=5)
            q_frame.config(highlightthickness=1, highlightbackground=COLORS['border'])
            tk.Label(q_frame, text=f"Q{i+1}: {question}", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_card'], wraplength=500, justify='left').pack(anchor='w', padx=10, pady=(10,5))
            reponse = tk.Entry(q_frame, font=FONTS['body'], bg=COLORS['bg_primary'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
            reponse.pack(padx=10, pady=(0,10), fill='x')
            answers[i] = reponse
        def valider():
            score = 0
            for i in range(len(questions)):
                if i < len(reponses) and answers[i].get().strip().lower() == reponses[i].lower():
                    score += 1
            total = len(questions)
            messagebox.showinfo("Résultat", f"Score: {score}/{total}\n{(score/total)*100:.1f}%")
            self.db.add_progression(self.current_user, 'qcm', qcm_id, score, total, 1 if score == total else 0)
            qcm_window.destroy()
            self.show_qcm_etudiant()
        tk.Button(qcm_window, text="Valider", command=valider, font=FONTS['body'], bg=COLORS['accent'], fg='white', bd=0, padx=30, pady=10, cursor='hand2').pack(pady=15)
    
    # ========== ÉTUDIANT - MINI-JEUX ==========
    def show_mini_jeux_etudiant(self):
        self.clear_main()
        self._current_page = self.show_mini_jeux_etudiant
        self.add_back_button()
        
        tk.Label(self.main_frame, text="🎮 Mini-jeux disponibles", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 20))
        jeux_container = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        jeux_container.pack(fill='both', expand=True)
        jeux = self.db.get_mini_jeux()
        if not jeux:
            tk.Label(jeux_container, text="Aucun mini-jeu disponible", font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_primary']).pack(pady=50)
            return
        for jeu in jeux:
            card = tk.Frame(jeux_container, bg=COLORS['bg_card'], relief='flat', bd=0)
            card.pack(fill='x', pady=5)
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            content_frame = tk.Frame(card, bg=COLORS['bg_card'])
            content_frame.pack(fill='x', padx=15, pady=10)
            tk.Label(content_frame, text=jeu[1], font=FONTS['h3'], fg=COLORS['text_primary'], bg=COLORS['bg_card']).pack(anchor='w')
            tk.Label(content_frame, text=f"{jeu[2]} | Matière: {jeu[3]} | Niveau: {jeu[4]}", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card']).pack(anchor='w')
            btn_frame = tk.Frame(content_frame, bg=COLORS['bg_card'])
            btn_frame.pack(anchor='w', pady=(10,0))
            tk.Button(btn_frame, text="🎮 Jouer", command=lambda jid=jeu[0], nom=jeu[1]: self.lancer_mini_jeu(jid, nom), font=FONTS['small'], bg=COLORS['accent'], fg='white', bd=0, padx=12, pady=5, cursor='hand2').pack(side='left')
    
    def lancer_mini_jeu(self, jeu_id, nom):
        self.db.cursor.execute('''SELECT questions, reponses FROM mini_jeux WHERE id = ?''', (jeu_id,))
        result = self.db.cursor.fetchone()
        if not result:
            messagebox.showerror("Erreur", "Jeu introuvable")
            return
        questions_str, reponses_str = result
        questions = [q.strip() for q in questions_str.split('\n') if q.strip()]
        reponses = [r.strip() for r in reponses_str.split('\n') if r.strip()]
        if not questions:
            messagebox.showerror("Erreur", "Ce jeu n'a pas de questions.")
            return
        jeu_window = tk.Toplevel(self.root)
        jeu_window.title(nom)
        jeu_window.geometry("650x550")
        jeu_window.configure(bg=COLORS['bg_primary'])
        tk.Label(jeu_window, text=f"🎮 {nom}", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(pady=(20,10))
        tk.Label(jeu_window, text=f"Répondez aux {len(questions)} questions !", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_primary']).pack()
        question_frame = tk.Frame(jeu_window, bg=COLORS['bg_primary'])
        question_frame.pack(fill='both', expand=True, padx=20, pady=15)
        answers = {}
        for i, q in enumerate(questions):
            q_frame = tk.Frame(question_frame, bg=COLORS['bg_card'], relief='flat', bd=0)
            q_frame.pack(fill='x', pady=5)
            q_frame.config(highlightthickness=1, highlightbackground=COLORS['border'])
            tk.Label(q_frame, text=f"Q{i+1}: {q}", font=FONTS['body'], fg=COLORS['text_secondary'], bg=COLORS['bg_card'], wraplength=550, justify='left').pack(anchor='w', padx=10, pady=(10,5))
            rep = tk.Entry(q_frame, font=FONTS['body'], bg=COLORS['bg_primary'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'])
            rep.pack(padx=10, pady=(0,10), fill='x')
            answers[i] = rep
        def valider_jeu():
            score = 0
            for i in range(len(questions)):
                if i < len(reponses) and answers[i].get().strip().lower() == reponses[i].lower():
                    score += 1
            total = len(questions)
            messagebox.showinfo("Résultat", f"Score: {score}/{total}\n{(score/total)*100:.1f}%")
            self.db.add_progression(self.current_user, 'mini_jeu', jeu_id, score, total, 1 if score == total else 0)
            jeu_window.destroy()
            self.show_mini_jeux_etudiant()
        tk.Button(jeu_window, text="✅ Valider", command=valider_jeu, font=FONTS['body'], bg=COLORS['accent'], fg='white', bd=0, padx=30, pady=10, cursor='hand2').pack(pady=15)
    
    # ========== ÉTUDIANT - ENQUÊTES ==========
    def show_enquetes_etudiant(self):
        self.clear_main()
        self._current_page = self.show_enquetes_etudiant
        self.add_back_button()
        
        tk.Label(self.main_frame, text="🕵️ Enquêtes disponibles", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 20))
        enquetes_container = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        enquetes_container.pack(fill='both', expand=True)
        enquetes = self.db.get_enquetes()
        if not enquetes:
            tk.Label(enquetes_container, text="Aucune enquête disponible", font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_primary']).pack(pady=50)
            return
        for e in enquetes:
            card = tk.Frame(enquetes_container, bg=COLORS['bg_card'], relief='flat', bd=0)
            card.pack(fill='x', pady=5)
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            content_frame = tk.Frame(card, bg=COLORS['bg_card'])
            content_frame.pack(fill='x', padx=15, pady=10)
            tk.Label(content_frame, text=f"📧 {e[1]}", font=FONTS['h3'], fg=COLORS['text_primary'], bg=COLORS['bg_card']).pack(anchor='w')
            tk.Label(content_frame, text=f"{e[2]} | Matière: {e[3] or 'Toutes'} | Niveau: {e[4]}", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card']).pack(anchor='w')
            btn_frame = tk.Frame(content_frame, bg=COLORS['bg_card'])
            btn_frame.pack(anchor='w', pady=(10,0))
            tk.Button(btn_frame, text="🔍 Commencer", command=lambda e=e: self.afficher_enquete_detail_pleine_page(e), font=FONTS['small'], bg=COLORS['accent'], fg='white', bd=0, padx=12, pady=5, cursor='hand2').pack(side='left')
    
    def afficher_enquete_detail_pleine_page(self, enquete):
        self.clear_main()
        self._current_page = lambda: self.afficher_enquete_detail_pleine_page(enquete)
        self.add_back_button()
        
        header_frame = tk.Frame(self.main_frame, bg=COLORS['bg_header'], padx=30, pady=25)
        header_frame.pack(fill='x', pady=(0, 20))
        tk.Label(header_frame, text=f"🕵️ {enquete[1]}", font=FONTS['h2'], fg=COLORS['text_light'], bg=COLORS['bg_header']).pack(anchor='w')
        tk.Label(header_frame, text=f"{enquete[2]} | Matière: {enquete[3] or 'Toutes'} | Niveau: {enquete[4]}", font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_header']).pack(anchor='w')
        
        steps_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        steps_frame.pack(fill='both', expand=True, padx=20, pady=15)
        text_area = scrolledtext.ScrolledText(steps_frame, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], insertbackground=COLORS['text_primary'], relief='flat', bd=1, highlightthickness=1, highlightcolor=COLORS['accent'], highlightbackground=COLORS['border'], wrap=tk.WORD)
        text_area.pack(fill='both', expand=True)
        text_area.insert('1.0', enquete[5] or "Aucune étape définie")
        text_area.config(state='disabled')
        
        actions_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        actions_frame.pack(pady=15)
        
        def afficher_indices():
            if "biochimie" in str(enquete[3]):
                msg = "🔎 Indices:\n1. Empreinte de pas\n2. Flacon étiqueté 'X'\n3. Note avec des formules\n4. Témoin: 'J'ai vu une personne vers minuit'"
            elif "chimie" in str(enquete[3]):
                msg = "🔎 Indices:\n1. Bouteilles d'alcanes manquantes\n2. Note avec des formules: CH4, C2H6, C3H8\n3. Empreinte vers la sortie\n4. Témoin: 'L'assistant était nerveux'"
            else:
                msg = "🔎 Indices:\n1. Cellule mystérieuse au microscope\n2. ADN inconnu\n3. Structure inhabituelle\n4. Témoin: 'C'est une découverte majeure'"
            messagebox.showinfo("Indices", msg)
        
        tk.Button(actions_frame, text="🔍 Indices", command=afficher_indices, font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=15, pady=8, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
        tk.Button(actions_frame, text="📋 Tableau", command=lambda: messagebox.showinfo("Tableau", "📋 Rassemblez vos indices !"), font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=15, pady=8, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
        tk.Button(actions_frame, text="🔬 Labo", command=lambda: messagebox.showinfo("Laboratoire", "🔬 Tests disponibles:\n• Analyse chimique\n• Test ADN\n• Examen microscopique"), font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=15, pady=8, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
        
        btn_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="✅ Résoudre", command=lambda: self.resoudre_enquete_pleine_page(enquete[0], enquete[1], enquete[6]), font=FONTS['body'], bg=COLORS['success'], fg='white', bd=0, padx=20, pady=10, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="❌ Fermer l'enquête", command=self.show_enquetes_etudiant, font=FONTS['body'], bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], bd=1, relief='solid', padx=20, pady=10, cursor='hand2', highlightthickness=1, highlightbackground=COLORS['border']).pack(side='left', padx=5)
    
    def resoudre_enquete_pleine_page(self, enquete_id, titre, solution):
        reponse = simpledialog.askstring("Résoudre l'enquête", f"Qui est le coupable de l'enquête '{titre}' ?", parent=self.root)
        if reponse and reponse.strip().lower() == solution.lower():
            messagebox.showinfo("Succès", f"🎉 Félicitations ! Le coupable était : {solution}")
            self.db.add_progression(self.current_user, 'enquete', enquete_id, 1, 1, 1)
            self.show_enquetes_etudiant()
        elif reponse is not None:
            messagebox.showerror("Erreur", "❌ Mauvaise réponse. Réessayez !")
    
    # ========== ÉTUDIANT - MAILS ==========
    def show_mails(self):
        self.clear_main()
        self._current_page = self.show_mails
        self.add_back_button()
        
        tk.Label(self.main_frame, text="📧 Boîte mail", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 20))
        mails = [
            ("Dr. Moreau", "Demande d'assistance", "Il y a 2h", "urgent"),
            ("Prof. Dubois", "Rapport d'analyse", "Il y a 1j", "normal"),
            ("Labo Central", "Résultats des tests", "Il y a 3j", "normal"),
            ("Ministère", "Nouvelle enquête", "Il y a 5j", "important")
        ]
        for expediteur, objet, date, priorite in mails:
            card = tk.Frame(self.main_frame, bg=COLORS['bg_card'], relief='flat', bd=0)
            card.pack(fill='x', pady=5)
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            content_frame = tk.Frame(card, bg=COLORS['bg_card'])
            content_frame.pack(fill='x', padx=15, pady=10)
            color = COLORS['danger'] if priorite == "urgent" else COLORS['text_primary'] if priorite == "important" else COLORS['text_muted']
            tk.Label(content_frame, text="●", font=('Segoe UI', 12), fg=color, bg=COLORS['bg_card']).pack(side='left', padx=(0,8))
            tk.Label(content_frame, text=f"📨 {objet}", font=FONTS['body'], fg=COLORS['text_primary'], bg=COLORS['bg_card']).pack(anchor='w')
            tk.Label(content_frame, text=f"De: {expediteur} | {date}", font=FONTS['small'], fg=COLORS['text_muted'], bg=COLORS['bg_card']).pack(anchor='w')
    
    # ========== ÉTUDIANT - STATISTIQUES ==========
    def show_stats_etudiant(self):
        self.clear_main()
        self._current_page = self.show_stats_etudiant
        self.add_back_button()
        
        tk.Label(self.main_frame, text="📊 Mes statistiques", font=FONTS['h2'], fg=COLORS['text_primary'], bg=COLORS['bg_primary']).pack(anchor='w', pady=(0, 20))
        stats = self.db.get_stats(self.current_user)
        stats_frame = tk.Frame(self.main_frame, bg=COLORS['bg_primary'])
        stats_frame.pack(fill='x', pady=10)
        cours_total = len(self.db.get_cours())
        qcm_total = len(self.db.get_qcm())
        jeux_total = len(self.db.get_mini_jeux())
        data = [
            ("📚 Cours suivis", f"{stats['cours_suivis']}/{cours_total}", f"{(stats['cours_suivis']/cours_total*100):.0f}%" if cours_total>0 else "0%"),
            ("📝 QCM faits", f"{stats['qcm_faits']}/{qcm_total}", f"{(stats['qcm_faits']/qcm_total*100):.0f}%" if qcm_total>0 else "0%"),
            ("🎯 Score moyen", f"{stats['avg_score']:.1f}%", "QCM"),
            ("🎮 Mini-jeux", f"{stats['jeux_faits']}/{jeux_total}", f"{(stats['jeux_faits']/jeux_total*100):.0f}%" if jeux_total>0 else "0%")
        ]
        for titre, valeur, pourcent in data:
            card = tk.Frame(stats_frame, bg=COLORS['bg_card'], relief='flat', bd=0, width=200, height=100)
            card.pack(side='left', padx=10)
            card.config(highlightthickness=1, highlightbackground=COLORS['border'])
            card.pack_propagate(False)
            tk.Label(card, text=titre, font=FONTS['body'], fg=COLORS['text_muted'], bg=COLORS['bg_card']).pack(pady=(10,0))
            tk.Label(card, text=valeur, font=FONTS['h3'], fg=COLORS['text_primary'], bg=COLORS['bg_card']).pack()
            tk.Label(card, text=pourcent, font=FONTS['body'], fg=COLORS['accent'], bg=COLORS['bg_card']).pack()

# ========== MAIN ==========
if __name__ == "__main__":
    root = tk.Tk()
    try:
        app = EnigMedApp(root)
        root.mainloop()
    except Exception as e:
        import traceback
        traceback.print_exc()
        messagebox.showerror("Erreur Critique", f"Le programme a planté au démarrage.\nErreur : {e}")