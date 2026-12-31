<!--
  * @file ShopHome.vue
  * @description Page/Composant pour Shop Home.
  * @author Kora Agency
-->
<template>
  <ion-page>
    <ion-header class="ion-no-border">
      <ion-toolbar color="primary">
        <ion-buttons slot="start">
          <ion-button @click="$router.push({name:'home'})" :title="t('shop.changeShop')">
            <ion-icon color="light" size="large" :icon="home"></ion-icon>
          </ion-button>
        </ion-buttons>
        <ion-title color="light">
          <div class="header-title-container">
            <span>{{ t('shop.dashboard') }}</span>
          </div>
        </ion-title>
        <ion-buttons slot="end">
        </ion-buttons>
      </ion-toolbar>
    </ion-header>

    <ion-content class="shop-home-content">
      <!-- BANNIÈRE PREMIUM (Restaurée) -->
      <div v-if="!shop || shop.subscription_plan === 'FREE'" class="premium-banner" @click="$router.push({name: 'payment-methods'})">
        <div class="banner-icon-wrapper">
          <ion-icon :icon="cardOutline"></ion-icon>
        </div>
        <div class="banner-text">
           <span class="banner-title">{{ t('shop.premium') }}</span>
           <p>{{ t('shop.premiumDescription') }}</p>
        </div>
        <ion-icon :icon="addOutline" class="banner-arrow"></ion-icon>
      </div>

      <div class="welcome-header">
        <span class="shop-name-label">{{ t('shop.boutique') }}</span>
        <h2 class="fluid-shop-name">{{ shop?.name || 'AgaShop' }}</h2>
         <p v-if="!shop" class="no-shop-info">{{ t('shop.noShop') }}</p>
      </div>

      <section v-if="shop" class="shop-overview" :aria-label="t('shop.overviewAria')">
         <div class="overview-card"><span>{{ t('shop.turnover') }}</span><strong>{{ money(shopStats.sales?.total_amount || 0) }}</strong></div>
         <div class="overview-card"><span>{{ t('shop.profit') }}</span><strong>{{ money(shopStats.total_profit || 0) }}</strong></div>
         <div class="overview-card"><span>{{ t('shop.remainingStock') }}</span><strong>{{ number(shopStats.stock_volume || 0, { maximumFractionDigits: 0 }) }}</strong></div>
         <div class="overview-card warning" @click="$router.push({ name: 'controls' })"><span>{{ t('shop.toControl') }}</span><strong>{{ controlPendingCount }}</strong><small>{{ t('shop.openControls') }}</small></div>
      </section>

      <ion-button v-if="shop" expand="block" fill="outline" class="daily-report-button" @click="openDailyReport">
         {{ t('shop.dailyReport') }}
      </ion-button>
      <div v-if="shop" class="report-date-picker">
         <label for="report-date">{{ t('shop.reportDate') }}</label>
        <input id="report-date" v-model="reportDate" type="date" @change="loadSelectedReport" />
      </div>
      <div v-if="shop" class="report-range-picker">
         <label>{{ t('shop.period') }}</label>
        <input v-model="reportStart" type="date" :aria-label="t('shop.periodStart')" />
        <span>{{ t('shop.to') }}</span>
        <input v-model="reportEnd" type="date" :aria-label="t('shop.periodEnd')" />
         <ion-button size="small" fill="clear" @click="openPeriodReport">{{ t('shop.view') }}</ion-button>
      </div>
      <div v-if="shop" class="report-actions">
         <ion-button size="small" fill="clear" @click="exportDailyReport">{{ t('shop.exportExcel') }}</ion-button>
         <ion-button size="small" fill="clear" @click="printDailyReport">{{ t('shop.printPdf') }}</ion-button>
      </div>

      <section v-if="shop && controlAlerts.length" class="shop-alerts" :aria-label="t('shop.alertsAria')">
        <div class="alerts-heading">
           <div><span class="shop-name-label">{{ t('shop.todo') }}</span><h3>{{ t('shop.priorities') }}</h3></div>
           <ion-button size="small" fill="clear" @click="$router.push({ name: 'controls' })">{{ t('shop.viewAll') }}</ion-button>
        </div>
        <button v-for="item in controlAlerts.slice(0, 5)" :key="item.product_id" class="shop-alert-row" @click="$router.push({ name: 'controls' })">
          <span class="alert-dot" :class="item.status === 'EN RETARD' ? 'late' : 'stock'"></span>
          <span class="alert-details"><strong>{{ item.name }}</strong><small>{{ alertLabel(item) }}</small></span>
          <span class="alert-stock">{{ number(item.quantity, { maximumFractionDigits: 0 }) }}</span>
        </button>
      </section>

      <ion-grid class="ion-no-padding ion-margin-horizontal">
        <ion-row>
          <ion-col v-for="menu in visibleMenus" :key="menu.labelKey" size="6" size-md="4" class="menu-col">
            <div 
              class="menu-card" 
              :class="{ 'highlight-card': menu.cardColor === 'light', 'logout-card': menu.route === '/logout' }"
              @click="goTo(menu)"
            >
              <div class="icon-wrapper" :style="{ backgroundColor: menu.route === '/logout' ? '#fee2e2' : '#f1f5f9' }">
                <ion-icon :icon="menu.icon" :color="menu.route === '/logout' ? 'danger' : menu.color"></ion-icon>
              </div>
              <span class="menu-label">{{ t(menu.labelKey) }}</span>
              <div v-if="menu.badge !== undefined" class="menu-badge" :class="{'badge-visible': menu.badge > 0}">
                {{ menu.badge }}
              </div>
            </div>
          </ion-col>
        </ion-row>
      </ion-grid>
    </ion-content>
  </ion-page>
</template>

<script>
import {
  IonPage,
  IonHeader,
  IonToolbar,
  IonButtons,
  IonButton,
  IonIcon,
  IonContent,
  IonGrid,
  IonRow,
  IonCol,
  IonTitle,
  alertController
} from '@ionic/vue';

import {
  listOutline,
  home,
  moveOutline,
  cardOutline,
  statsChartOutline,
  cartOutline,
  addOutline,
  fastFoodOutline,
  logOut as logOutIcon,
  walletOutline,
  cashOutline,
  briefcaseOutline,
  personCircleOutline
} from 'ionicons/icons'
import { shopsService } from '@/services/api'
import { saveWorkbook } from '../utils/exportExcel'
import { translate } from '../i18n'

/**
 * Composant ShopHome
 * - Gère l'interface et la logique métier.
 */
export default {
  components:{
    IonPage,
    IonHeader,
    IonToolbar,
    IonButtons,
    IonButton,
    IonIcon,
    IonContent,
    IonGrid,
    IonRow,
    IonCol,
    IonTitle,
  },
  data(){
    return{
      menus:[
        {labelKey:"shop.products", route:"/products", routeName:"products", icon:listOutline, color: "tertiary"},
        {labelKey:"shop.purchases", route:"/supplies", routeName:"supplies", icon:cartOutline, color: "secondary"},
        {labelKey:"shop.sales", route:"/sales-list", routeName:"sales-list", icon:cardOutline, color: "success"},
        {labelKey:"shop.controls", route:"/controls", routeName:"controls", icon:moveOutline, color: "warning"},
        {labelKey:"shop.expenses", route:"/expenses-list", routeName:"expenses-list", icon:cashOutline, color: "danger"},
        {labelKey:"shop.profits", route:"/profits-list", routeName:"profits-list", icon:cashOutline, color: "success"},
        {labelKey:"shop.stats", route:"/stats", routeName:"stats", icon:statsChartOutline, color: "tertiary", cardColor:"light"},
        {labelKey:"shop.subscription", route:"/payment-methods", routeName:"payment-methods", icon:walletOutline, color: "primary"},
        {labelKey:"shop.catalogue", route:"/admin/basic-products", routeName:"manage-basic-products", icon:fastFoodOutline, color: "primary", requiresAdmin:true},
        {labelKey:"shop.admin", route:"/admin", routeName:"admin-home", icon:personCircleOutline, color: "dark", requiresAdminOnly:true},
        {labelKey:"shop.agentSpace", route:"/agent", routeName:"agent-home", icon:briefcaseOutline, color: "secondary", requiresAdmin:true},
        {labelKey:"shop.logout", route:"/logout", routeName:null, icon:logOutIcon, color: "danger"},
      ],
      shop: this.$store.state.shop,
      home,
      cardOutline,
      addOutline
      ,shopStats: {},
      controlItems: [],
      dailyReport: null,
      reportDate: new Date().toISOString().slice(0, 10)
      ,reportStart: new Date(new Date().getFullYear(), new Date().getMonth(), 1).toISOString().slice(0, 10)
      ,reportEnd: new Date().toISOString().slice(0, 10)
    }
  },
  watch: {
    reportStart() {
      this.syncPeriodKpis()
    },
    reportEnd() {
      this.syncPeriodKpis()
    },
  },
  computed: {
    visibleMenus() {
      const user = this.active_user;
      const groups = user?.groups;
      let isAdmin = false;
      let isStrictAdmin = false;
      
      if (Array.isArray(groups) && groups.length) {
         if (typeof groups[0] === 'string') {
             isAdmin = this.active_user_is('admin', 'agent', 'superuser');
             isStrictAdmin = this.active_user_is('admin', 'superuser');
         } else {
             isAdmin = true;
             isStrictAdmin = true;
         }
      }
      
      return this.menus.filter(menu => {
        // Filtre Admin / Agent
        if (menu.requiresAdminOnly) {
          if (!isStrictAdmin) return false;
        }
        if (menu.requiresAdmin) {
          if (!isAdmin) return false;
        }

        return true;
      });
    },
    active_user() {
      return this.$store.state.user;
    },
    controlPendingCount() {
      return this.controlItems.filter(item => item.status !== 'À JOUR').length;
    },
    controlAlerts() {
      return this.controlItems
        .filter(item => item.status !== 'À JOUR' || Number(item.quantity || 0) <= 5)
        .sort((a, b) => (a.status === 'EN RETARD' ? -1 : 1) - (b.status === 'EN RETARD' ? -1 : 1));
    }
  },
  async beforeMount(){
    this.$store.state.shop = this.getShopFromLocalStorage()
    
    if(!this.$store.state.shop){
      const user = this.$store.state.user;
      if (user && user.access) {
        // Détecter le rôle pour adapter les messages (pas de warning pour admin/agent)
        const groups = user.groups || [];
        const groupNames = Array.isArray(groups) 
          ? groups.map(g => typeof g === 'string' ? g : (g.name || ''))
          : [];
        const isAdminOrAgent = groupNames.includes('admin') || groupNames.includes('superuser') || groupNames.includes('agent');

        try {
          const res = await shopsService.getShops();
          const data = res.data;
          const shops = data.results || (Array.isArray(data) ? data : []);
          
          if (shops.length > 0) {
            this.$store.state.shop = shops[0];
            localStorage.setItem('current_shop', JSON.stringify(shops[0]));
            this.shop = this.$store.state.shop;
            console.log("[ShopHome] Boutique récupérée et activée:", this.shop.name);
          } else if (!isAdminOrAgent) {
            // Redirection vers l'accueil (liste/création) si aucune boutique n'est trouvée
            console.log("[ShopHome] Aucune boutique trouvée. Redirection vers la liste...");
            this.$router.push("/");
          }
        } catch (error) {
          console.error("[ShopHome] Erreur récupération boutique:", error);
        }
      } else {
        this.$store.state.user = null
        this.$router.push("/login")
      }
    }
    this.shop = this.getShopFromLocalStorage()
    this.checkCurrentShop()
    await this.loadShopOverview()
  },

  ionViewWillEnter() {
    this.loadShopOverview()
    // Initialiser l'aide contextuelle pour le menu principal
    this.$store.commit('SET_HELP_CONTEXT', {
      title: 'Menu Principal AgaShop',
      description: 'Bienvenue dans votre espace de gestion. Ce menu est votre point de départ pour toutes les opérations de votre boutique.',
      elements: [
        { type: 'Navigation', label: 'Produits', desc: 'Gérez votre base de données produits (ajout, modification, prix).' },
        { type: 'Action', label: 'Achats', desc: 'Enregistrez les nouveaux arrivages de marchandise pour augmenter votre stock.' },
        { type: 'Commerce', label: 'Ventes', desc: 'Accédez au terminal de vente pour encaisser vos clients.' },
        { type: 'Analyse', label: 'Stats', desc: 'Consultez vos indicateurs de performance et votre rentabilité (Dashboard).' },
        { type: 'Finance', label: 'Dépenses', desc: 'Notez vos frais (loyer, transport) pour calculer votre bénéfice net.' }
      ],
      faq: [
        { question: 'Par quoi dois-je commencer ?', answer: 'Si c\'est votre première utilisation, commencez par créer vos "Produits", puis enregistrez un "Achat" pour avoir du stock à vendre.' },
        { question: 'Comment voir mes gains ?', answer: 'Cliquez sur le bouton "Stats" pour voir votre bénéfice du jour et vos graphiques de performance.' }
      ]
    });
  },
  methods:{
    t(key) {
      return translate(key)
    },
    menuLabel(menu) {
      const labels = { Produits: 'products', Achats: 'purchases', Ventes: 'sales', Contrôle: 'controls', Dépenses: 'expenses', Bénéfices: 'profits', Stats: 'stats', Paiements: 'payments', Catalogue: 'catalogue', Admin: 'admin', 'Espace Agent': 'agentSpace', 'Déconnexion': 'logout' }
      return translate(`shop.${labels[menu.name] || menu.name}`)
    },
    money(value) {
      return this.number(value);
    },
    escapeHtml(value) {
      return String(value ?? '').replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' }[char]));
    },
    alertLabel(item) {
      if (item.status === 'EN RETARD') return translate('shop.controlLate');
      if (item.status === 'JAMAIS CONTRÔLÉ') return translate('shop.neverControlled');
      if (Number(item.quantity || 0) <= 5) return translate('shop.criticalStock');
      return item.status;
    },
    async openDailyReport() {
      try {
        const response = await shopsService.getDailyReport(this.shop.id, this.reportDate)
        const report = response.data || {}
        this.dailyReport = report
        const critical = report.critical_products?.length || 0
        const alert = await alertController.create({
          header: `Rapport — ${report.shop_name}`,
          message: `CA : ${this.money(report.sales?.amount)}\nBénéfice estimé : ${this.money(report.profit)}\nDépenses : ${this.money(report.expenses)}\nAchats : ${this.money(report.purchase?.amount)}\nStock restant : ${this.number(report.stock, { maximumFractionDigits: 0 })}\nArticles critiques : ${critical}`,
          buttons: ['Fermer']
        })
        await alert.present()
      } catch (error) {
        this.showTostMsg('Le rapport du jour est indisponible.', 'danger', 2500)
      }
    },
    async ensureDailyReport() {
      if (this.dailyReport) return this.dailyReport
      const response = await shopsService.getDailyReport(this.shop.id, this.reportDate)
      this.dailyReport = response.data || {}
      return this.dailyReport
    },
    async loadSelectedReport() {
      this.dailyReport = null
      await this.openDailyReport()
    },
    async syncPeriodKpis() {
      if (!this.shop?.id || !this.reportStart || !this.reportEnd || this.reportStart > this.reportEnd) return
      try {
        const response = await shopsService.getPeriodReport(this.shop.id, this.reportStart, this.reportEnd)
        const report = response.data || {}
        this.shopStats = {
          ...this.shopStats,
          sales: {
            ...(this.shopStats.sales || {}),
            total_amount: report.sales?.amount ?? 0,
          },
          total_profit: report.profit ?? 0,
          stock_volume: report.stock ?? this.shopStats.stock_volume ?? 0,
        }
      } catch (error) {
        console.warn('[ShopHome] Sync KPI période indisponible:', error)
      }
    },
    async openPeriodReport() {
      if (!this.reportStart || !this.reportEnd || this.reportStart > this.reportEnd) {
        this.showTostMsg('La période sélectionnée est invalide.', 'warning', 2500)
        return
      }
      try {
        const response = await shopsService.getPeriodReport(this.shop.id, this.reportStart, this.reportEnd)
        const report = response.data || {}
        this.shopStats = {
          ...this.shopStats,
          sales: {
            ...(this.shopStats.sales || {}),
            total_amount: report.sales?.amount ?? 0,
          },
          total_profit: report.profit ?? 0,
          stock_volume: report.stock ?? this.shopStats.stock_volume ?? 0,
        }
        const alert = await alertController.create({
          header: `Rapport de période — ${report.shop_name}`,
          message: `Période : ${report.period?.start} → ${report.period?.end}\nCA : ${this.money(report.sales?.amount)}\nBénéfice estimé : ${this.money(report.profit)}\nDépenses : ${this.money(report.expenses)}\nAchats : ${this.money(report.purchase?.amount)}\nStock actuel : ${this.number(report.stock, { maximumFractionDigits: 0 })}`,
          buttons: ['Fermer']
        })
        await alert.present()
      } catch (error) {
        this.showTostMsg('Le rapport de période est indisponible.', 'danger', 2500)
      }
    },
    async exportDailyReport() {
      try {
        const report = await this.ensureDailyReport()
        const xlsxModule = await import('xlsx').then(module => module.default || module)
        const rows = [{
          Boutique: report.shop_name,
          Date: report.date,
          'Chiffre d’affaires (FBU)': report.sales?.amount || 0,
          'Bénéfice estimé (FBU)': report.profit || 0,
          'Dépenses (FBU)': report.expenses || 0,
          'Achats (FBU)': report.purchase?.amount || 0,
          'Stock restant': Math.round(Number(report.stock) || 0),
          'Articles critiques': report.critical_products?.length || 0
        }]
        const workbook = xlsxModule.utils.book_new()
        xlsxModule.utils.book_append_sheet(workbook, xlsxModule.utils.json_to_sheet(rows), 'Rapport')
        const safeName = String(report.shop_name || 'boutique').replace(/[^a-z0-9-_]/gi, '_')
        await saveWorkbook(workbook, `Rapport_${safeName}_${report.date}.xlsx`, xlsxModule)
        this.showTostMsg('Rapport Excel téléchargé.', 'success', 2500)
      } catch (error) {
        this.showTostMsg('Export Excel indisponible.', 'danger', 2500)
      }
    },
    async printDailyReport() {
      try {
        const report = await this.ensureDailyReport()
        const critical = this.escapeHtml((report.critical_products || []).map(item => item.name).join(', ') || 'Aucun')
        const shopName = this.escapeHtml(report.shop_name)
        const reportDate = this.escapeHtml(report.date)
        const printWindow = window.open('', '_blank', 'width=900,height=700')
        if (!printWindow) throw new Error('Fenêtre d’impression bloquée')
        printWindow.document.write(`<html><head><title>Rapport AgaShop</title><style>body{font-family:Arial;padding:32px;color:#172554}table{border-collapse:collapse;width:100%;margin-top:20px}td,th{border:1px solid #cbd5e1;padding:10px;text-align:left}th{background:#eef2ff}</style></head><body><h1>${shopName}</h1><p>Rapport du ${reportDate}</p><table><tr><th>Indicateur</th><th>Valeur</th></tr><tr><td>Chiffre d’affaires</td><td>${this.money(report.sales?.amount)}</td></tr><tr><td>Bénéfice estimé</td><td>${this.money(report.profit)}</td></tr><tr><td>Dépenses</td><td>${this.money(report.expenses)}</td></tr><tr><td>Achats</td><td>${this.money(report.purchase?.amount)}</td></tr><tr><td>Stock restant</td><td>${this.number(report.stock, { maximumFractionDigits: 0 })}</td></tr></table><p><strong>Articles critiques :</strong> ${critical}</p></body></html>`)
        printWindow.document.close()
        printWindow.focus()
        printWindow.print()
      } catch (error) {
        this.showTostMsg('Impression PDF indisponible.', 'danger', 2500)
      }
    },
    async loadShopOverview() {
      const activeShop = this.shop || this.$store.state.shop || this.getShopFromLocalStorage()
      if (!activeShop?.id) return
      try {
        const [statsResponse, controlsResponse] = await Promise.all([
          shopsService.getShopStats(activeShop.id),
          shopsService.getControlDetails(activeShop.id)
        ])
        this.shopStats = statsResponse.data || {}
        this.controlItems = controlsResponse.data?.items || []
      } catch (error) {
        console.warn('[ShopHome] résumé de boutique indisponible', error)
      }
    },
    goTo(menu){
      if(menu.name === "Déconnexion" || menu.name === "Deconnexion"){
        this.exit();
        return;
      }
      if(menu.routeName){
        this.$router.push({ name: menu.routeName });
      } else {
        this.$router.push(menu.route);
      }
    },
    async exit() {
      const alert = await alertController
        .create({
          header: 'Déconnexion',
          message: 'Voulez-vous vous déconnecter ?',
          buttons: [
            { text: 'Non', role: 'cancel' },
            {
              text: 'Oui',
              handler:()=>{
                this.$store.state.user = null
                this.$store.state.shop = null
                localStorage.removeItem('user')
                localStorage.removeItem('current_shop')
                window.location = "/login"
              }
            }
          ],
        });
      await alert.present()
    }
  },
}
</script>

<style lang="scss" scoped>
.shop-home-content {
  --background: linear-gradient(180deg, #f5f0ff 0%, #e8d5ff 50%, #d4b3ff 100%);
  background: linear-gradient(180deg, #f5f0ff 0%, #e8d5ff 50%, #d4b3ff 100%);
}

.welcome-header {
  padding: 24px 20px 16px 20px;
  text-align: center;

  .shop-name-label {
    font-size: 0.8rem;
    color: #475569;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    display: block;
    margin-bottom: 4px;
  }

  .fluid-shop-name {
    font-size: clamp(1.5rem, 6vw, 2.2rem);
    font-weight: 800;
    color: #0f172a;
    margin: 0;
    letter-spacing: -0.03em;
    line-height: 1.1;
  }
}

.shop-overview {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
  padding: 0 16px 16px;
}

.overview-card {
  background: rgba(255, 255, 255, .88);
  border: 1px solid rgba(255, 255, 255, .9);
  border-radius: 15px;
  padding: 12px;
  box-shadow: 0 5px 14px rgba(76, 29, 149, .08);
}

.overview-card span, .overview-card small { display: block; color: #64748b; font-size: .72rem; }
.overview-card strong { display: block; color: #172554; font-size: .98rem; margin-top: 5px; }
.overview-card.warning { cursor: pointer; border-color: #fcd34d; }
.overview-card.warning strong { color: #b45309; }
.overview-card.warning small { color: #b45309; margin-top: 4px; }

.shop-alerts {
  margin: 0 16px 18px;
  background: rgba(255, 255, 255, .9);
  border-radius: 18px;
  padding: 14px;
  box-shadow: 0 5px 14px rgba(76, 29, 149, .08);
}
.daily-report-button { margin: 0 16px 16px; --border-radius: 14px; }
.report-actions { display: flex; justify-content: center; gap: 8px; margin: -10px 16px 12px; }
.report-date-picker { display: flex; align-items: center; justify-content: center; gap: 8px; margin: -4px 16px 14px; color: #475569; font-size: .78rem; }
.report-date-picker input { border: 1px solid #cbd5e1; border-radius: 9px; padding: 7px 9px; background: rgba(255,255,255,.9); color: #172554; }
.report-range-picker { display: flex; align-items: center; justify-content: center; gap: 6px; margin: -6px 16px 14px; color: #475569; font-size: .75rem; flex-wrap: wrap; }
.report-range-picker input { border: 1px solid #cbd5e1; border-radius: 8px; padding: 6px; background: rgba(255,255,255,.9); color: #172554; }
.alerts-heading { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.alerts-heading h3 { margin: 2px 0 10px; color: #172554; font-size: 1.05rem; }
.shop-alert-row { width: 100%; display: flex; align-items: center; gap: 10px; border: 0; border-top: 1px solid #eef2f7; background: transparent; padding: 11px 2px; text-align: left; }
.alert-dot { width: 9px; height: 9px; border-radius: 50%; flex: 0 0 auto; background: #f59e0b; }
.alert-dot.late { background: #dc2626; }
.alert-details { flex: 1; min-width: 0; }
.alert-details strong, .alert-details small { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.alert-details strong { color: #1e293b; font-size: .88rem; }
.alert-details small { color: #64748b; font-size: .75rem; margin-top: 2px; }
.alert-stock { color: #b45309; font-weight: 800; font-size: .84rem; }

@media (min-width: 768px) {
  .shop-overview { grid-template-columns: repeat(4, minmax(0, 1fr)); }
}

.premium-banner {
  margin: 16px;
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
  border-radius: 20px;
  padding: 16px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 10px 15px -3px rgba(217, 119, 6, 0.3);
  color: white;
  animation: fadeInUp 0.5s ease-out;
  
  .banner-icon-wrapper {
    width: 48px;
    height: 48px;
    background: rgba(255, 255, 255, 0.2);
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    ion-icon {
      font-size: 24px;
    }
  }
  
  .banner-text {
    flex: 1;
    .banner-title {
      font-size: 1.1rem;
      font-weight: 800;
      display: block;
      margin-bottom: 2px;
    }
    p {
      margin: 0;
      font-size: 0.85rem;
      opacity: 0.9;
      line-height: 1.2;
    }
  }

  .banner-arrow {
    font-size: 20px;
    opacity: 0.8;
  }
}

.menu-col {
  padding: 8px;
  animation: fadeInUp 0.5s ease-out both;

  @for $i from 1 through 12 {
    &:nth-child(#{$i}) {
      animation-delay: #{$i * 0.05}s;
    }
  }
}

.menu-card {
  background: white;
  border-radius: 20px;
  padding: 24px 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  border: 1px solid rgba(255, 255, 255, 0.8);
  height: 100%;

  &:active {
    transform: scale(0.95);
    background: #f8fafc;
  }

  .icon-wrapper {
    width: 60px;
    height: 60px;
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 14px;
    box-shadow: inset 0 2px 4px rgba(0,0,0,0.02);
    
    ion-icon {
      font-size: 30px;
    }
  }

  .menu-label {
    font-size: clamp(0.9rem, 2.5vw, 1rem);
    font-weight: 800;
    color: #1e293b;
    line-height: 1.1;
    letter-spacing: -0.01em;
  }

  .menu-badge {
    position: absolute;
    top: 12px;
    right: 12px;
    background: var(--ion-color-secondary);
    color: white;
    font-size: 0.75rem;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 12px;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    opacity: 0;
    transform: scale(0.5);
    transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
    
    &.badge-visible {
      opacity: 1;
      transform: scale(1);
    }
  }
}

.highlight-card {
  background: rgba(255, 255, 255, 0.7);
  backdrop-filter: blur(8px);
  border: 1px solid var(--ion-color-primary);
}

.logout-card {
  .menu-label {
    color: var(--ion-color-danger);
  }
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@media (min-width: 768px) {
  .menu-card {
    padding: 40px 24px;
    .icon-wrapper {
      width: 72px;
      height: 72px;
      ion-icon {
        font-size: 36px;
      }
    }
    .menu-label {
      font-size: 1.2rem;
    }
  }
}
</style>
