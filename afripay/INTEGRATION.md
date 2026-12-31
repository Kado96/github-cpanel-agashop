# Processus AfriPay — intégration sur tous tes projets

Module : `jarvis-universal-afripay`  
Chemin : `E:\Application\jarvis-starter-kit\deliverables\application\jarvis-universal-afripay`

Compatible : **Kaspersky Sales Suite**, **Kukasoko / Isoko**, **Agashop**, WooCommerce/headless, tout backend Node/Express + frontend React.

---

## 1. Comment AfriPay paie (flux réel)

```text
Client (ton site)
   │  email + montant
   ▼
POST /api/payment/initiate   ← ton backend (secrets app_id/app_secret)
   │  renvoie checkoutFormData
   ▼
POST https://www.afripay.africa/checkout/index.php
   │  choix moyen: LumiCash / EcoCash / Bancobu / carte…
   ▼
Téléphone client  ← confirmation OUI / NON / solde insuffisant
   │
   ├─ success ──► AfriPay POST webhook form-data → ton API
   │                 status, amount, currency, transaction_ref,
   │                 payment_method, client_token
   │              → tu délivres le produit (lien, licence, commande)
   │
   └─ error ────► webhook status=error → marque FAILED
```

**Important :** tu ne reconstruis pas l’UI des moyens de paiement. AfriPay + le téléphone s’en chargent. Ton app fait : initiate → attendre → succès/échec + download.

---

## 2. Checklist (tout nouveau projet)

1. [ ] `node .../jarvis-universal-afripay/src/cli.js init <projet>`
2. [ ] Remplir `AFRIPAY_APP_ID` + `AFRIPAY_APP_SECRET` + `FRONTEND_URL`
3. [ ] Monter les routes Express (`express-mount.snippet.js`)
4. [ ] Activer `express.json()` **et** `express.urlencoded({ extended: true })`
5. [ ] Brancher `PaymentButton` + page `/paiement/resultat` (polling)
6. [ ] Déclarer le webhook dans le dashboard AfriPay :
   `https://TON-API/api/payment/webhook/afripay`
7. [ ] `onSuccess` : délivrer produit (lien Drive, activer commande, stock…)
8. [ ] `node .../cli.js test-callback` avant prod
9. [ ] Paiement réel test (ex. 500 BIF)

---

## 3. Par projet

### Kaspersky Sales Suite
- Mode : `single_product`
- `onSuccess` : email + `PRODUCT_DOWNLOAD_URL` (installateur)
- Return URL : `/paiement/resultat`
- Déjà validé en simulation locale

### Kukasoko / Isoko (marketplace)
- Mode : `marketplace`
- `items[]` avec `vendorId` pour séparer les vendeurs
- `onSuccess` : passer la commande en `paid`, notifier vendeur + acheteur
- Metadata utile : `{ orderId, buyerId, cartId }`

### Agashop (e-commerce)
- Mode : `single_product` ou panier agrégé
- `onSuccess` : `order.status = paid`, décrémenter stock, email facture
- Metadata : `{ orderId, sku[] }`

### Autre projet
```bash
node E:\Application\jarvis-starter-kit\deliverables\application\jarvis-universal-afripay\src\cli.js init E:\Application\MonProjet
```

---

## 4. Endpoints fournis

| Méthode | Route | Rôle |
|---------|-------|------|
| POST | `/api/payment/initiate` | Crée txn + formulaire AfriPay |
| POST | `/api/payment/webhook/afripay` | Signal AfriPay success/error |
| GET | `/api/payment/:clientToken/status` | Polling UI (SUCCESS → downloadUrl) |
| POST | `/api/callback` | Alias legacy |

Payload webhook AfriPay (form-urlencoded) :

```text
status=success|error
amount=...
currency=BIF
transaction_ref=...
payment_method=Lumicash|EcoCash|...
client_token=<ton txn id>
```

---

## 5. Sécurité

- `app_secret` **jamais** dans le frontend
- Valider le produit **uniquement** après webhook `status=success` (pas seulement return_url)
- Idempotence : un 2e webhook success ne re-délivre pas
- HTTPS obligatoire en prod pour le webhook

---

## 6. Commandes

```bash
node E:\Application\jarvis-starter-kit\deliverables\application\jarvis-universal-afripay\src\cli.js init
node E:\Application\jarvis-starter-kit\deliverables\application\jarvis-universal-afripay\src\cli.js guide
node E:\Application\jarvis-starter-kit\deliverables\application\jarvis-universal-afripay\src\cli.js status
node E:\Application\jarvis-starter-kit\deliverables\application\jarvis-universal-afripay\src\cli.js test-callback
```
