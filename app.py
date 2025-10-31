from flask import Flask, render_template,request, redirect, url_for, session, flash, jsonify
from flask_mail import Mail, Message
import secrets
from model.repas import *
from model.user import *
from model.commande import *
from methods.fonction import *
from model.config import Config
import os
from datetime import timedelta, datetime

from model.stat import Stat, Reservation
from datetime import date



app = Flask('__name__')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = secrets.token_hex(16)
app.secret_key = secrets.token_hex(16)
app.config['SESSION_TYPE'] = 'filesystem'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)



UPLOAD_FOLDER = 'static/img/repas'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

app.config.from_object(Config)

mail = Mail(app)

visiteurs = []
connexions = []
inscriptions = []



@app.route('/')
def index():  
    global visiteurs
        
    user_agent = request.headers.get('User-Agent')
    ip = request.remote_addr
    if ip not in visiteurs:
        visiteurs.append((ip))
    aujourdhui = date.today()
    stat = Stat(date=aujourdhui, visiteurs=len(visiteurs))
    if stat.Search():
        stat.Update(aujourdhui)
    else:
        visiteurs = []
        stat = Stat(date=aujourdhui, visiteurs = 1)
        stat.Add()
    
    if 'id' not in session:
        session['id'] = 0
        
    if 'nb' not in session:
        session['nb'] = 0
        session['panier'] = []
    r = Repas(type='fast Food')
    repas = r.Get_repas()
    print(repas)
    return render_template('index.html', if_admin = if_admin, if_super_admin = if_super_admin)


@app.route('/menu')
def menu(tpe = 'Fast Food'):
    if 'id' not in session:
        session['id'] = 0
    
    if 'nb' not in session:
        session['nb'] = 0
        session['panier'] = []
    
    all_type = Repas().Get_all_type()
    all_types = ['all']
    for type in all_type:
        all_types.append(type[0])
    
    tpe = 'Fast Food'
    r = Repas(type=tpe)
    try:
        tpe = request.args.get('type')
        r = Repas(type=tpe)
    except:
        pass 
    
    repas = r.Get_repas() 
    if tpe == 'all':
        repas =  r.Get_repas_all()                    
          
    return render_template('menu.html', repas=repas, type=tpe, all_types=all_types, if_admin = if_admin, if_super_admin = if_super_admin)



@app.route('/commande')
def commande():
    if 'id' not in session:
        session['id'] = 0
        
        
    if 'nb' not in session:
        session['nb'] = 0
        session['panier'] = []
        return redirect(url_for('index'))
    
    elif session['panier'] == [] and session['nb'] == 0:
        return redirect(url_for('index'))
    
    else:
        repas = []
        for r in session['panier']:
            repas.append(Repas().Get_repas_by_id(int(r)))
        return render_template('commande.html', repas=repas, all_price = all_price, if_admin = if_admin, if_super_admin = if_super_admin)



@app.route('/reservation')
def reservation():
    
    return render_template('reservation.html', if_admin = if_admin)



@app.route('/information')
def information():
    
    return render_template('information.html', if_admin = if_admin)



@app.route('/dashboard')
def dashboard():
    
    aujourdhui = date.today()
    stat = Stat(aujourdhui).Get_today()
    # Exemple de données dynamiques
    donut_data = [len(Reservation('1 table 5000 FCFA').Get_nb_type()), len(Reservation('2 table 9000 FCFA').Get_nb_type()),
                  len(Reservation('3 table 13500 FCFA').Get_nb_type()), len(Reservation('4 table 18000 FCFA').Get_nb_type()),
                  len(Reservation('Toute la salle 22000 FCFA').Get_nb_type())]
    donut_labels = ['1 table', '2 tables', '3 tables', '4 tables', 'Toute la salle']
    histo_labels = ['Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim']
    histo_data = [5, 8, 12, 7, 10, 15, 9]
    return render_template(
        'dash.html',
        donut_data=donut_data,
        donut_labels=donut_labels,
        histo_labels=histo_labels,
        histo_data=histo_data,
        visiteurs = stat.visiteurs,
        connexions = stat.connexions,
        inscriptions = stat.inscriptions
    )



@app.route('/modif/<id>')
def modif(id):
    if 'id' not in session:
        session['id'] = 0
        
    if 'nb' not in session:
        session['nb'] = 0
        session['panier'] = []
        
    repas = Repas().Get_repas_by_id(id)
    composants_repas = ComposantRepas(id).Search_composants_repas()
    composants = []
    for comp in composants_repas:
        composants.append(Composant().Get_name(int(comp[0])))
    
    
    return render_template('modif.html', repas=repas, composants=composants, if_admin = if_admin, if_super_admin = if_super_admin)

@app.route('/update_repas', methods=['POST'])
def update_repas():
    data = request.json  # Récupère les données JSON envoyées par le client
    print(data)  # Affiche les données reçues dans la console

    # Exemple de traitement des données
    repas_name = data.get('name')
    repas_type = data.get('type')
    repas_prix = data.get('prix')
    repas_id   = data.get('id')
    composants = data.get('composants')

    # Vous pouvez ajouter ici la logique pour mettre à jour la base de données
    repas = Repas(name=repas_name, type=repas_type, prix=repas_prix).Update(repas_id)
    print(repas)
    

    return jsonify({'message': 'Données reçues avec succès', 'status': 'success'})



@app.route('/upload_photo', methods=['POST'])
def upload_photo():
    if 'photo' not in request.files:
        return jsonify({'message': 'Aucun fichier reçu', 'status': 'error'}), 400

    file = request.files['photo']
    repas_id = request.form.get('id') # Récupère l'ID du repas

    if file.filename == '':
        return jsonify({'message': 'Aucun fichier sélectionné', 'status': 'error'}), 400

    # Enregistrer le fichier
    file.filename = Repas().Get_repas_by_id(repas_id).photo
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(file_path)

    return jsonify({'message': 'Fichier envoyé avec succès', 'status': 'success', 'file_path': file_path})


@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    data = request.json  # Récupère les données JSON envoyées par le client
    repas_id = data.get('id')  # Récupère l'ID du repas
    
    session['panier'].append(int(repas_id))
    session['nb'] += 1  # Incrémenter le nombre de repas dans le panier

    # Exemple de traitement : Ajouter l'ID à une liste de panier (ou base de données)
    print(f"Repas ajouté au panier : {repas_id}")

    return jsonify({'message': 'Repas ajouté au panier avec succès', 'nb':session['nb'], 'status': 'success'})


@app.route('/delete-item', methods=['POST'])
def delete_item():
    data = request.get_json()
    item_id = data.get('id')
    session['panier'].remove(int(item_id))
    session['nb'] -= 1  # Décrémenter le nombre de repas dans le panier
    session.modified = True

    # Logique pour supprimer l'élément de la base de données
    # Exemple : db.session.query(Item).filter_by(id=item_id).delete()
    # db.session.commit()

    return jsonify({'success': True}), 200


@app.route('/submit-commande', methods=['POST', 'GET'])
def submit_commande():
    if 'id' not in session or session['id'] == 0:
        message = "Veuillez vous inscrire avant de commander"
        return {'error': message}
    data = request.get_json()  # Récupérer les données JSON envoyées par le client

    # Exemple de traitement des données
    
    now = datetime.now()
    date_heure_actuelle = now.strftime("%A %d %B %Y, %H:%M:%S")
    msg = Message("Commande depuis le site KMER FOOD",
                recipients=['kmerfood9@gmail.com']                    
    )
    msg.body = "Commande reçue le : 1111"
    msg.html = "<p style='font-size: 1.2rem; font-weight: bolder;'>KMER <span style='color: red'>FOOD<span></p>"
    msg.html += f"<p style='font-size: 1rem;'> Date : {date_heure_actuelle}</p><p style='font-size: 1.1rem; font-weight: bold;'>Commande</p>"
    
    total = 0
    
    for item in data:
        repas_id = item['id']
        prix = item['prix']
        livraison = item['livraison']
        lieu = item['lieu']
        description = item['description']
        name = Repas().Get_name(int(repas_id))
        print(Repas().Get_name(77))
        msg.html += f"<p style='font-size: 1rem;'> - <span style='color: green; font-weight: bold;'>{name}</span> : {prix} <p>"
        
        total += int(prix)
    
    print(livraison)
        
    if livraison == 'OUI':
        msg.html += f"<p style='font-size: 1rem;'>Lieux de livraison: {lieu}</p>"
    else: 
        msg.html += f"<p style='font-size: 1rem;'>Pas de livraison</p>"
    if description != "":
        msg.html+= f"<p>{description}</p>"
        
    msg.html += f"<p style='font-size: 1rem; font-weight: bold;'>Prix total : {total}</p>"
    
    mail.send(msg)
    print("Email envoyé avec succès !")
    # Retourner une réponse au client
    return {'success': True}


@app.route('/submit-reservation', methods=['POST'])
def submit_reservation():
    if 'id' not in session or session['id'] == 0:
        message = "Veuillez vous connecter avant de Reserver"
        return {'error': message}
        
    data = request.get_json()
    offer = data.get('offer')
    date = data.get('date')
    question = data.get('question')
    
    reserv = Reservation(type=offer)
    reserv.Add()
    
    now = datetime.now()
    date_heure_actuelle = now.strftime("%A %d %B %Y, %H:%M:%S")
    msg = Message("Reservation depuis le site KMER FOOD",
                recipients=['kmerfood9@gmail.com']                    
    )
    msg.body = f"Commande reçue le : {now}"
    msg.html = "<p style='font-size: 1.2rem; font-weight: bolder;'>KMER <span style='color: red'>FOOD<span></p>"
    msg.html += f"<p style='font-size: 1rem;'> Date : {date_heure_actuelle}</p><p style='font-size: 1.1rem; font-weight: bold;'>Resrvation</p>"
    
        
    msg.html += f"<p style='font-size: 1rem;'>Format de reservation {offer}</p>"
        
    msg.html += f"<p style='font-size: 1rem; font-weight: bold;'>Date de la reservation : {date}</p>"
    
    msg.html += f"<p style='font-size: 1rem; font-weight: bold;'>preoccupation du client : {question}</p>"
    
    mail.send(msg)
    print("Email envoyé avec succès !")
    # Ici tu peux enregistrer en base ou envoyer un mail
    return jsonify({'success': True})



@app.route('/connexion', methods=['POST', 'GET'])
def connexion():
    global connexions
    if request.method == "POST":
        donnees = request.form
        username = donnees['username']
        password = donnees['password']
        
        if User(username, password= password).Connexion():
            session['id'] = User(username, password=password).Get_id()
            session['username'] = username
            user_agent = request.headers.get('User-Agent')
            
            ip = request.remote_addr
            if ip not in connexions:
                connexions.append((ip))
                aujourdhui = date.today()
                stat = Stat(date=aujourdhui, connexions = len(connexions))
                if stat.Search():
                    stat.Update(aujourdhui)
                else:
                    connexions = []
                    stat = Stat(date=aujourdhui, connexions = 1)
                    stat.Add()
                
            return redirect(url_for('index'))
        else:
            message = "Nom d'utilisateur ou mot de passe incorrect."
            return redirect(url_for('error', message=message, target = 'connexion'))

        
    return render_template('connexion.html')



@app.route('/inscription', methods=['POST', 'GET'])
def inscription():
    global inscriptions
    if request.method == "POST":
        donnees = request.form
        username = donnees['username']
        email = donnees['email']
        tel = donnees['tel']
        password = donnees['password']
        confirm = donnees['confirm']      
                
        
        if password != confirm:
            message = "Les mots de passe ne correspondent pas."
            return redirect(url_for('error', message=message, target = 'inscription'))
        
        User(username, email, tel, password).Add_user()
        session['id'] = User(username, password=password).Get_id()
        session['username'] = username
        
        ip = request.remote_addr
        if ip not in inscriptions:
            inscriptions.append((ip)) 
            aujourdhui = date.today()
            stat = Stat(date=aujourdhui, inscriptions = len(inscriptions))
            if stat.Search():
                stat.Update(aujourdhui)
            else:
                inscriptions = []
                stat = Stat(date=aujourdhui, inscriptions = 1)
                stat.Add()       
        
        return redirect(url_for('index'))

        
    return render_template('inscription.html')




@app.route('/success')
def success():
    
    message = request.args.get('message')
    target = request.args.get('target')
    
    flash(message, 'success')  # Message de succès
    return redirect(url_for(target))

@app.route('/error')
def error():
    
    message = request.args.get('message')
    target = request.args.get('target')
    
    flash(message, 'error')  # Message d'erreur
    return redirect(url_for(target))



if __name__ == '__main__':
    
    app.run(app, host='0.0.0.0', port=5000, debug=True)