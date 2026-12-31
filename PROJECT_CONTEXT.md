# AgaShop â€” mÃ©moire de projet partagÃ©e

Ce fichier permet de reprendre le travail depuis Codex, Cursor, Antigravity, VS Code ou un autre agent sans dÃ©pendre de lâ€™historique dâ€™un Ã©diteur.

## Ã‰tat fonctionnel connu

- Application de gestion de boutiques, produits, stocks, ventes, achats et abonnements au Burundi.
- Frontend Vue 3/Ionic/Vite ; backend Django REST Framework.
- Langues supportÃ©es : franÃ§ais (`fr`), anglais (`en`) et kirundi (`rn`).
- Le sÃ©lecteur de langue est global, persistant et synchronisÃ© avec le backend pour un utilisateur connectÃ©.
- Les nombres doivent utiliser `formatNumber()` et les montants `formatMoney()` depuis `frontend/src/i18n.js`.
- Les quantitÃ©s physiques doivent Ãªtre affichÃ©es sans dÃ©cimales ; les prix et bÃ©nÃ©fices peuvent afficher une dÃ©cimale avec une virgule.

## Corrections rÃ©centes

- `SupplyProductPicker.vue` expose maintenant `translate`, corrigeant lâ€™erreur `translate is not a function`.
- Le modal Â« Enregistrer un achat Â» est plein Ã©cran, responsive et non dÃ©plaÃ§able.
- Les pages dâ€™achat et dâ€™Ã©dition utilisent les traductions pour les libellÃ©s, validations, dates et bÃ©nÃ©fices.
- Le stock physique de `ShopHome.vue` est affichÃ© sans dÃ©cimales.
- `ManageBasicProducts.vue` rend le catalogue progressivement et importe correctement `IonNote`.
- Les Ã©lÃ©ments PWA Ionic sont chargÃ©s aprÃ¨s le premier rendu.
- Le routeur Ionic nâ€™anime pas les transitions lourdes afin de rÃ©duire les blocages `requestAnimationFrame`.
- Les chunks Vite sÃ©parent Ionic, Ionicons, PWA elements, Vue, HTTP et XLSX.

## Fichiers importants

- `frontend/src/i18n.js` : dictionnaires, langue active, fallback franÃ§ais, formatage des nombres.
- `frontend/src/App.vue` : shell Ionic et sÃ©lecteur de langue global.
- `frontend/src/main.js` : dÃ©marrage et chargement diffÃ©rÃ© PWA.
- `frontend/src/composables/mixins.js` : helpers `money()` et `number()`.
- `frontend/src/views/shop/SupplyProducts.vue` : historique et ouverture du modal dâ€™achat.
- `frontend/src/components/shop/SupplyProductPicker.vue` : sÃ©lection dâ€™un produit.
- `frontend/src/components/shop/SupplyProduct.vue` et `EditSupplyProduct.vue` : saisie/modification dâ€™un achat.
- `backend/api/shops/viewsets/SupplyViewSet.py` : totaux dâ€™achats et pagination.

## Validations dÃ©jÃ  obtenues

- ESLint local frontend : rÃ©ussi avant les derniers ajustements dâ€™affichage.
- Build Vite : rÃ©ussi ; le chunk `ionic-core` reste volumineux mais lâ€™application est dÃ©coupÃ©e par pages.
- `python manage.py check` : rÃ©ussi.
- `python manage.py makemigrations --check --dry-run` : rÃ©ussi aprÃ¨s correction de la dÃ©rive `FileMetadata`.
- Tests Django `api.accounts.tests api.shops.tests` : 14 tests rÃ©ussis.

## Points Ã  surveiller

- Les avertissements `requestAnimationFrame` peuvent encore apparaÃ®tre en dÃ©veloppement avec Vite/HMR et lors du rendu de listes lourdes.
- Le build signale encore un gros chunk Ionic ; une rÃ©duction supplÃ©mentaire nÃ©cessiterait une migration progressive de certains Ã©crans vers des composants HTML lÃ©gers.
- Le lint ciblÃ© a signalÃ© des erreurs prÃ©existantes dans les composants dâ€™achat : imports inutilisÃ©s, composants de modals dynamiques non dÃ©tectÃ©s et ancien code inaccessible. Ne pas masquer ces erreurs ; les traiter sÃ©parÃ©ment avec prudence.

## Dernier Ã©tat automatique

<!-- AGENT_STATUS_START -->
DerniÃ¨re synchronisation : 2026-12-31 06:18:28 +02:00
Branche Git : main

Fichiers modifiÃ©s/non suivis :
`
 M .gitignore
 M backend/.env.example
 M backend/.gitignore
 M backend/agashop/settings.py
 M backend/api/accounts/__pycache__/models.cpython-311.pyc
 M backend/api/accounts/models.py
 M backend/api/accounts/serializers/AccountSerializer.py
 M backend/api/accounts/serializers/__pycache__/AccountSerializer.cpython-311.pyc
 M backend/api/accounts/viewsets/AccountViewSet.py
 M backend/api/shops/models.py
 M backend/api/shops/serializers/ProductSerializer.py
 M backend/api/shops/tests.py
 M backend/api/shops/viewsets/HistoryViewSet.py
 M backend/api/shops/viewsets/MediaViewSet.py
 M backend/api/shops/viewsets/NotificationViewSet.py
 M backend/api/shops/viewsets/ProductViewSet.py
 M backend/api/shops/viewsets/ShopViewSet.py
 M frontend/.env.production
 M frontend/src/App.vue
 M frontend/src/components/NotificationCenter.vue
 M frontend/src/components/admin/BasicProductForm.vue
 M frontend/src/components/common/ContextualHelpBot.vue
 M frontend/src/components/common/MediaLibrary.vue
 M frontend/src/components/shop/ControlProduct.vue
 M frontend/src/components/shop/CreateProduct.vue
 M frontend/src/components/shop/EditSupplyProduct.vue
 M frontend/src/components/shop/ExpenseForm.vue
 M frontend/src/components/shop/ProductSupplyHistory.vue
 M frontend/src/components/shop/StockProduct.vue
 M frontend/src/components/shop/SupplyProduct.vue
 M frontend/src/components/shop/SupplyProductPicker.vue
 M frontend/src/composables/mixins.js
 M frontend/src/main.js
 M frontend/src/plugins/axios.js
 M frontend/src/router/index.js
 M frontend/src/services/api/accounts.js
 M frontend/src/services/api/basicProducts.js
 M frontend/src/services/api/media.js
 M frontend/src/services/api/shops.js
 M frontend/src/theme/variables.css
 M frontend/src/utils/exportExcel.js
 M frontend/src/views/HomePage.vue
 M frontend/src/views/ProfilPage.vue
 M frontend/src/views/ShopHome.vue
 M frontend/src/views/admin/AdminHome.vue
 M frontend/src/views/admin/AdminSettings.vue
 M frontend/src/views/admin/AdminShops.vue
 M frontend/src/views/admin/AdminUsers.vue
 M frontend/src/views/admin/AgentHome.vue
 M frontend/src/views/admin/ManageBasicProducts.vue
 M frontend/src/views/agent/AgentCommissions.vue
 M frontend/src/views/auth/ForgotPasswordPage.vue
 M frontend/src/views/auth/ForgotPasswordSuccessPage.vue
 M frontend/src/views/auth/LoginPage.vue
 M frontend/src/views/auth/OTPPage.vue
 M frontend/src/views/auth/RegisterPage.vue
 M frontend/src/views/home/ShopPage.vue
 M frontend/src/views/home/ShopsList.vue
 M frontend/src/views/shop/ActiveArticlesDashboard.vue
 M frontend/src/views/shop/ActiveArticlesList.vue
 M frontend/src/views/shop/ControlProducts.vue
 M frontend/src/views/shop/CriticalArticlesDashboard.vue
 M frontend/src/views/shop/CriticalArticlesList.vue
 M frontend/src/views/shop/ExpensesDashboard.vue
 M frontend/src/views/shop/ExpensesList.vue
 M frontend/src/views/shop/FreeStats.vue
 M frontend/src/views/shop/PaymentMethods.vue
 M frontend/src/views/shop/ProfitsDashboard.vue
 M frontend/src/views/shop/ProfitsList.vue
 M frontend/src/views/shop/SalesDashboard.vue
 M frontend/src/views/shop/SalesList.vue
 M frontend/src/views/shop/ShopProducts.vue
 M frontend/src/views/shop/ShopStats.vue
 M frontend/src/views/shop/StockVolumeDashboard.vue
 M frontend/src/views/shop/StockVolumeList.vue
 M frontend/src/views/shop/SupplyProductActions.vue
 M frontend/src/views/shop/SupplyProducts.vue
 M frontend/vite.config.ts
?? .cursor/
?? AGENTS.md
?? PROJECT_CONTEXT.md
?? README.md
?? afripay/
?? backend/api/accounts/migrations/0005_account_notification_preferences.py
?? backend/api/accounts/migrations/0006_account_preferred_language.py
?? backend/api/shops/management/commands/check_production_config.py
?? backend/api/shops/management/commands/send_control_reminders.py
?? backend/api/shops/management/commands/send_daily_shop_report.py
?? backend/api/shops/management/commands/test_notifications.py
?? backend/api/shops/migrations/0020_alter_history_created_at_alter_shop_is_active_and_more.py
?? backend/api/shops/migrations/0021_alter_category_options_and_more.py
?? backend/api/shops/migrations/0022_history_sale_price.py
?? backend/api/shops/migrations/0023_productmedia_basicproduct_media.py
?? backend/api/shops/migrations/0024_filemetadata.py
?? backend/api/shops/migrations/0025_controlnotification_lumicashtransaction_and_more.py
?? backend/api/shops/migrations/0026_productmedia_dedup_metadata.py
?? backend/api/shops/subscription_policy.py
?? backend/copy_sdk.py
?? backend/diag_images.py
?? frontend/src/components/common/LanguageSwitcher.vue
?? frontend/src/i18n.js
?? frontend/src/utils/xlsxLazy.js
?? tools/
`
<!-- AGENT_STATUS_END -->


