# AgaShop

Application de gestion de boutiques et de produits pour le Burundi.

## Architecture

- `backend/` : API Django 5 + Django REST Framework + JWT.
- `frontend/` : Vue 3 + Ionic + Vite + Capacitor.
- `afripay/` : intégration de paiement séparée.
- Base locale : SQLite pour le développement.
- Production : PostgreSQL via `DATABASE_URL`.
- Médias : `ProductMedia` comme référence canonique ; stockage local, Supabase S3 ou Google Drive selon l’environnement.

## Pré-requis

- Python 3.11+
- Node.js 18+
- npm
- Git
- PostgreSQL en production

## 1. Installation du backend

Depuis la racine du projet :

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Créer `backend/.env` à partir de `backend/.env.example`. Ne jamais copier de clé réelle dans Git. En local, SQLite est utilisé si `DATABASE_URL` et `DB_HOST` ne sont pas configurés.

Appliquer les migrations :

```powershell
python manage.py migrate
python manage.py check
```

Créer un administrateur si nécessaire :

```powershell
python manage.py createsuperuser
```

Démarrer l’API :

```powershell
python manage.py runserver 127.0.0.1:8000
```

API locale : `http://127.0.0.1:8000/api/`

## 2. Installation du frontend

Dans un deuxième terminal :

```powershell
cd frontend
npm ci
```

Pour l’API locale :

```powershell
"VITE_API_URL=http://127.0.0.1:8000/api" | Set-Content .env
npm run dev
```

Pour tester l’API de production :

```powershell
"VITE_API_URL=https://api.agashop.bi/api" | Set-Content .env
npm run dev
```

Interface locale : `http://localhost:5173`

## 3. Workflow recommandé

1. démarrer le backend ;
2. vérifier `http://127.0.0.1:8000/api/` ;
3. démarrer le frontend ;
4. tester avec des données locales ;
5. lancer le build avant déploiement :

```powershell
npm run build
npm run preview
```

## 4. Images et produits

Une image est téléversée une seule fois dans la bibliothèque média. Le backend calcule son SHA-256 :

```text
fichier uploadé → hash SHA-256 → ProductMedia unique → media_id réutilisable
```

Si un administrateur renvoie une image identique, AgaShop réutilise le média existant et supprime uniquement la nouvelle copie temporaire créée par cet upload. Les anciens fichiers historiques ne sont pas supprimés automatiquement sans sauvegarde.

Les produits doivent utiliser :

- `BasicProduct.media` comme référence ;
- `image_url` comme URL canonique ;
- `file_url` pour afficher un média dans la bibliothèque.

Les fichiers CSV/Excel peuvent contenir une colonne `image`, mais une même URL doit être importée une seule fois puis réutilisée par son `media_id`.

## 5. Nettoyage de l’espace disque

Les dossiers suivants sont régénérables et peuvent être supprimés avant une nouvelle installation :

- `frontend/node_modules/` ;
- `frontend/android/.gradle/` ;
- `frontend/android/app/build/` ;
- `frontend/dist/` lorsqu’aucun déploiement cPanel n’est en cours.

Après nettoyage :

```powershell
cd frontend
npm ci
npm run build
```

Ne pas supprimer sans sauvegarde :

- `backend/db.sqlite3` ;
- `backend/media/` ;
- les exports de sauvegarde ;
- les clés de signature Android ;
- les fichiers de configuration de production.

## 6. Déploiement cPanel

Le fichier `.cpanel.yml` publie :

- `backend/` vers `/home/agashopb/api/` ;
- `frontend/dist/` vers `/home/agashopb/public_html/`.

Avant déploiement :

```powershell
cd frontend
npm run build
```

Sur cPanel, configurer l’application Python avec :

- le répertoire `backend/` ;
- le point d’entrée WSGI `agashop.wsgi:application` ;
- les variables `.env` de production dans le gestionnaire de secrets cPanel ;
- `DEBUG=False` ;
- `ALLOWED_HOSTS` limité au domaine API ;
- `DATABASE_URL` PostgreSQL ;
- les paramètres du stockage média.

Après publication backend :

```bash
python manage.py migrate
python manage.py collectstatic --noinput
```

Redémarrer ensuite l’application Python dans cPanel.

## 7. Sécurité obligatoire avant production

- révoquer toutes les clés qui ont déjà été écrites dans un fichier du projet ;
- ne jamais utiliser `CORS_ALLOW_ALL_ORIGINS=True` en production ;
- supprimer `*` de `ALLOWED_HOSTS` ;
- ne pas désactiver CSRF globalement ;
- limiter les médias par utilisateur/boutique ;
- ne pas commiter `.env`, `db.sqlite3`, `media/` ou des builds ;
- utiliser des mots de passe et tokens différents entre local et production ;
- sauvegarder la base avant toute migration média ou suppression.

## 8. Tests

Backend :

```powershell
cd backend
python manage.py check
python manage.py test
```

Frontend :

```powershell
cd frontend
npm run lint
npm run build
```

## 9. Android

```powershell
cd frontend
npm ci
npm run build
npx cap sync android
npx cap open android
```

Les builds Android sont régénérables. Ne pas conserver les dossiers `build/` et `.gradle/` dans une archive de livraison.

## 10. Diagnostic rapide

Backend inaccessible :

```powershell
cd backend
python manage.py check
python manage.py runserver 127.0.0.1:8000
```

Frontend sans données : vérifier `frontend/.env`, le token JWT et que l’URL finit par `/api`.

Images absentes : vérifier `image_url`, `file_url`, `MEDIA_URL`, le fournisseur de stockage et les permissions du bucket.

Erreur migration : sauvegarder la base, vérifier `python manage.py showmigrations`, puis exécuter `python manage.py migrate`.

## 11. Règle de maintenance

Le code source, les migrations et la documentation sont versionnés. Les dépendances, builds, caches, bases locales et uploads ne le sont pas. Toute suppression d’images historiques doit commencer par un rapport SHA-256, un backup et une validation des références en base.

## 12. Rapport quotidien des boutiques

La commande suivante génère le rapport du jour, l'envoie par email aux administrateurs actifs et prépare l'envoi SMS si `SMS_PROVIDER_URL` et `SMS_API_TOKEN` sont configurés :

```powershell
cd backend
python manage.py send_daily_shop_report
```

Pour tester sans envoyer de message :

```powershell
python manage.py send_daily_shop_report --dry-run
```

Programmer cette commande à 18:00 avec le Planificateur de tâches Windows ou le cron du serveur. Le SMS reste désactivé tant que le fournisseur n'est pas configuré.

## 15. Tests rapides

```powershell
cd backend
python manage.py test api.shops.tests
```

Ces tests vérifient les calculs de durée et le parsing des dates utilisés par les rappels de contrôle, sans modifier les données commerciales.

## 16. Rapport par période et contrôle production

Rapport sécurisé d'une période :

```text
GET /api/shops/shops/{id}/period-report/?start=2026-12-01&end=2026-12-31
```

Contrôle local de la configuration avant mise en production :

```powershell
python manage.py check_production_config
```

Une ligne `À CONFIGURER` n'est pas une erreur de code : elle indique qu'une variable de déploiement, SMTP ou SMS manque. Les secrets doivent rester dans `.env` ou dans le gestionnaire de secrets du serveur, jamais dans Git.

## 13. Rappels intelligents de contrôle

Les rappels utilisent l'intervalle de contrôle de chaque boutique (`jours`, `heures`, `minutes`) et la date du dernier contrôle enregistré sur ses produits. Ils créent une notification interne pour le propriétaire et l'agent, avec trois niveaux : `J-1`, `H-1` et `EN RETARD`. Un même rappel n'est pas recréé pendant 23 heures.

Tester sans créer de notification ni envoyer de message :

```powershell
cd backend
python manage.py send_control_reminders --dry-run
```

Lancer réellement le traitement :

```powershell
python manage.py send_control_reminders
```

Le fichier `backend/run_control_reminders.bat` peut être lancé par le Planificateur de tâches Windows, idéalement toutes les heures. Les emails et SMS suivent les variables `EMAIL_*` et `SMS_*` du fichier `.env`; si elles sont absentes, les notifications internes continuent de fonctionner et aucun envoi externe n'est forcé.

## 17. Configuration et test SMTP/SMS

Copier `backend/.env.example` vers `backend/.env`, puis renseigner les valeurs fournies par l'hébergeur email et le fournisseur SMS. Ne jamais mettre ces valeurs dans Git.

Pour cPanel en SSL :

```env
EMAIL_HOST=mail.votre-domaine.tld
EMAIL_PORT=465
EMAIL_HOST_USER=notifications@votre-domaine.tld
EMAIL_HOST_PASSWORD=mot-de-passe-fourni-par-cpanel
EMAIL_USE_SSL=True
EMAIL_USE_TLS=False
DEFAULT_FROM_EMAIL=Agashop <notifications@votre-domaine.tld>
```

Pour le fournisseur SMS HTTP générique :

```env
SMS_PROVIDER_URL=https://fournisseur.example/messages
SMS_API_TOKEN=jeton-fourni-par-le-fournisseur
SMS_SENDER=AgaShop
SMS_TIMEOUT=20
```

Tester sans envoyer :

```powershell
python manage.py test_notifications --email votre-adresse@example.com --phone +25770000000 --dry-run
```

Tester réellement après avoir vérifié les destinataires :

```powershell
python manage.py test_notifications --email votre-adresse@example.com --phone +25770000000
```

La commande n'utilise aucun destinataire implicite. Elle bloque proprement si un paramètre SMTP/SMS est manquant.
