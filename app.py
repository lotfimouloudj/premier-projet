from flask import Flask, render_template, request, redirect, url_for, session
import database

app = Flask(__name__)
app.secret_key = 'Lotfi123'  # Clé pour les sessions

database.init_db()  # Crée les tables et données au démarrage

# ACCUEIL
@app.route('/')
def index():
    return render_template('index.html')

# INSCRIPTION
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        
        id_user = database.new_user(name, email, password)
        
        if id_user != -1:  # Inscription réussie
            session['user_id'] = id_user
            return redirect(request.args.get('next', url_for('index')))
        return redirect(url_for('login'))  # Email existe déjà
    return render_template('register.html')

# CONNEXION
@app.route('/login', methods=['GET', 'POST'])
def login():
    url_retour = request.args.get('next', url_for('index'))
    
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        id_user = database.login(email, password)
        
        if id_user != -1:  # Identifiants corrects
            session['user_id'] = id_user
            return redirect(url_retour)
    
    return render_template('login.html')

# DÉCONNEXION
@app.route('/logout')
def logout():
    session.pop('user_id', None)  # Supprime l'utilisateur de la session
    return redirect(url_for('index'))

# LISTE DES DÉMARCHES
@app.route('/procedures')
def procedures():
    toutes = database.get_all_procedures()
    return render_template('procedures.html', procedures=toutes)

# DÉTAIL D'UNE DÉMARCHE
@app.route('/procedure/<id>')
def procedure(id):
    une_procedure = database.get_procedure(id)
    return render_template('procedure.html', procedure=une_procedure)

# DISCUSSION PUBLIQUE (Affiche et reçoit les messages)
@app.route('/discussion', methods=['GET', 'POST'])
def discussion():
    if 'user_id' not in session:
        return redirect(url_for('login', next=url_for('discussion')))
    
    if request.method == 'POST':
        sujet = request.form.get('sujet', '')
        content = request.form.get('content', '')
        parent_id = request.form.get('parent_id', None)
        
        if sujet.strip() and content.strip(): # strip enleve les espace donc lutilisateur ne peut pas envoyer des message vide
            if parent_id:
                database.new_message(session['user_id'], sujet, content, parent_id)
            else:
                database.new_message(session['user_id'], sujet, content)
        return redirect(url_for('discussion'))
    
    messages = database.get_all_messages()
    return render_template('discussion.html', messages=messages)

# RÉPONDRE À UN MESSAGE
@app.route('/repondre/<message_id>')
def repondre(message_id):
    
    message_original = database.get_message_by_id(message_id)
    return render_template('repondre.html', message=message_original)

# LANCEMENT DE L'APPLICATION
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)