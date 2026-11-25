# Prise de rendez-vous — Django / Python / SQLite

## Interfaces incluses
1. Accueil.
2. Formulaire de réservation.
3. Confirmation et suivi avec référence unique.
4. Connexion administrateur.
5. Tableau de bord avec recherche (nom/téléphone), filtre par date/statut, confirmation, refus et annulation.

Le client peut modifier une demande encore en attente et annuler une demande ou un rendez-vous. Horaires : lundi-vendredi, 08:00 à 15:00, créneaux d'une heure. Deux rendez-vous confirmés ne peuvent pas occuper le même créneau.

## Installation sous Windows 11 dans VS Code

1. Décompressez le ZIP, puis ouvrez le dossier `prise_rendez_vous` dans VS Code.
2. Dans VS Code, choisissez Terminal > Nouveau terminal.
3. Vérifiez Python :
   `py --version`
   Python 3.11 ou plus récent est conseillé. Si Python manque, installez-le depuis https://www.python.org/downloads/ et cochez « Add Python to PATH ».
4. Créez l'environnement :
   `py -m venv .venv`
5. Activez-le :
   `.venv\\Scripts\\Activate.ps1`
   Si PowerShell bloque :
   `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
   puis relancez l'activation.
6. Installez Django :
   `python -m pip install --upgrade pip`
   `python -m pip install -r requirements.txt`
   `python -m django --version`
7. Créez les tables :
   `python manage.py makemigrations appointments`
   `python manage.py migrate`
8. Créez l'administrateur :
   `python manage.py createsuperuser`
9. Lancez :
   `python manage.py runserver`
10. Ouvrez http://127.0.0.1:8000/

## Adresses
- Accueil/client : http://127.0.0.1:8000/
- Connexion administrateur : http://127.0.0.1:8000/rendez-vous/administration/connexion/
- Administration Django : http://127.0.0.1:8000/django-admin/

## SQLite
SQLite est inclus avec Python. Il n'est pas nécessaire d'installer un serveur SQLite séparément. Django crée le fichier `db.sqlite3` après la commande `migrate`.

## Tests
`python manage.py test`

## Arborescence
- `config/` : paramètres Django.
- `appointments/` : modèle, formulaire, vues, URL et tests.
- `templates/appointments/` : pages HTML utilisant le moteur de templates Django.
- `static/css/` : styles CSS.
- `static/js/` : validation complémentaire côté navigateur.
- `manage.py` : commandes du projet.

Note : les pages HTML contiennent la syntaxe de templates Django (`{% ... %}`, `{{ ... }}`). Il faut donc lancer le projet avec Django ; ouvrir directement ces fichiers avec un double-clic ne suffit pas.

Avant une mise en production, désactivez DEBUG, remplacez SECRET_KEY, configurez ALLOWED_HOSTS, HTTPS, sauvegardes et politique de confidentialité.
