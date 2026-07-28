# Torobex Clone — Gestion de Colis (Django + MySQL)

Plateforme de gestion de colis/livraison inspirée du dashboard vendeur
(Accueil, Statistiques, Nouveau Colis, Ramassage, Gestion des colis,
Bons de livraison, Bon de retour, Factures).

## 1. Prérequis

- Python 3.10+
- MySQL Server 8+ (ou MariaDB)
- pip / virtualenv

## 2. Installation

```bash
# 1. Créer et activer un environnement virtuel
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# 2. Installer les dépendances
pip install -r requirements.txt
```

> Sur Windows, si `mysqlclient` échoue à s'installer, télécharge le wheel
> précompilé correspondant à ta version de Python depuis
> https://www.lfd.uci.edu/~gohlke/pythonlibs/#mysqlclient
> ou utilise `pip install pymysql` et ajoute en haut de `torobex/__init__.py` :
> ```python
> import pymysql
> pymysql.install_as_MySQLdb()
> ```

## 3. Créer la base de données MySQL

```sql
CREATE DATABASE torobex_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'torobex_user'@'localhost' IDENTIFIED BY 'ton_mot_de_passe';
GRANT ALL PRIVILEGES ON torobex_db.* TO 'torobex_user'@'localhost';
FLUSH PRIVILEGES;
```

## 4. Activer MySQL dans le projet

Par défaut le projet tourne avec **SQLite** (pratique pour tester vite).
Pour utiliser MySQL, définis ces variables d'environnement avant de lancer le serveur :

```bash
export USE_MYSQL=True
export DB_NAME=torobex_db
export DB_USER=torobex_user
export DB_PASSWORD=ton_mot_de_passe
export DB_HOST=localhost
export DB_PORT=3306
```

(Sur Windows PowerShell : `$env:USE_MYSQL="True"` etc.)

Ou modifie directement `torobex/settings.py` si tu préfères des valeurs en dur.

## 5. Migrations + super utilisateur

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

## 6. Lancer le serveur

```bash
python manage.py runserver
```

Ouvre http://127.0.0.1:8000/ — connecte-toi avec ton compte, ou crée un
nouveau compte vendeur via "Créer un compte".

L'admin Django est disponible sur http://127.0.0.1:8000/admin/

## 7. Structure du projet

```
torobex_clone/
├── manage.py
├── requirements.txt
├── torobex/            # config du projet (settings, urls)
├── colis/              # app principale
│   ├── models.py       # Client, Colis, BonLivraison, Facture
│   ├── views.py        # dashboard, CRUD colis, ramassage, documents
│   ├── forms.py
│   ├── urls.py
│   ├── admin.py
│   └── templates/colis/
├── templates/base.html # layout général (sidebar + topbar)
└── static/css/style.css
```

## 8. Fonctionnalités incluses

- Authentification (connexion / inscription / déconnexion)
- Dashboard "Accueil" avec statistiques (total colis, en attente, livrés, retournés, CA)
- Page "Statistiques" avec graphes (Chart.js) : répartition par statut, par ville, évolution 7 jours
- "Nouveau Colis" : formulaire client + colis en une seule page
- "Ramassage" : sélection multiple de colis en attente → marquer ramassé
- "Gestion des colis" : liste filtrable/recherchable, voir/modifier/supprimer
- "Bons de livraison" : génération + impression d'un bon par colis
- "Bon de retour" : liste des colis retournés
- "Liste Factures" : factures liées aux colis

## 9. Prochaines améliorations possibles

- Export PDF réel des bons/factures (ex: WeasyPrint ou ReportLab)
- Génération automatique de factures groupées par période
- Rôles utilisateurs (admin plateforme vs vendeur)
- API REST (Django REST Framework) pour une éventuelle app mobile
- Notifications SMS/WhatsApp au client lors du changement de statut
