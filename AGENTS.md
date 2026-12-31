# AgaShop — contexte partagé des agents

Avant toute modification, lire [`PROJECT_CONTEXT.md`](PROJECT_CONTEXT.md). Ce fichier est la mémoire commune du projet pour Codex, Cursor, VS Code/Continue, Antigravity et les autres agents.

## Règles impératives

- Travailler uniquement dans ce dépôt.
- Ne jamais supprimer `.git`, la base de données, les photos ou les migrations.
- Ne jamais exécuter `git reset --hard`.
- Préserver les identifiants SMTP/SMS et les permissions existantes.
- Utiliser `apply_patch` pour les modifications ciblées.
- Vérifier les changements avec `git diff` et `git status --short`.
- Ne pas considérer `frontend/dist/`, `node_modules/` ou les environnements virtuels comme du code source.

## Architecture

- `backend/` : Django 5 + Django REST Framework + JWT.
- `frontend/` : Vue 3 + Ionic + Vite + Capacitor.
- `afripay/` : intégration de paiement séparée.
- Langues : `fr`, `en`, `rn`, sauvegardées dans `localStorage` et synchronisées via `preferred_language`.
- Format numérique : utiliser `formatNumber()` pour quantités/stocks et `formatMoney()` pour montants.

## Reprise rapide

1. Lire `PROJECT_CONTEXT.md`.
2. Exécuter `powershell -ExecutionPolicy Bypass -File tools/sync-agent-context.ps1`.
3. Examiner le diff et les fichiers marqués modifiés avant d’éditer.
4. Lancer les validations adaptées au changement.

