<!--
  * @file ControlProducts.vue
  * @description Page pour la gestion de Control Products.
  * @author Kora Agency
-->
<template>
    <ion-page>
   <ion-header class="ion-no-border">
     <ion-toolbar color="secondary">
       <ion-buttons slot="start">
         <ion-button @click="$router.push({name:'shop'})">
           <ion-icon color="light" size="large" :icon="arrowBackOutline"></ion-icon>
         </ion-button>
       </ion-buttons>

        <ion-title color="light">
          <div class="header-title-container">
            <span>{{ translate('controls.title') }}</span>
          </div>
        </ion-title>

       <ion-buttons slot="end">
         <ion-button @click="fetchProducts">
           <ion-icon color="light" size="large" :icon="refreshCircleOutline"></ion-icon>
         </ion-button>
         <ion-button @click="openControlHistory" :title="translate('controls.controlHistoryTitle')">
           <ion-icon color="light" size="large" :icon="receiptOutline"></ion-icon>
         </ion-button>
         <ion-button @click="openControlFrequency">
           <ion-icon color="light" size="large" :icon="timer"></ion-icon>
         </ion-button>
       </ion-buttons>
     </ion-toolbar>
   </ion-header>
 
 <ion-content>
    <ion-searchbar 
      v-model="searchTerm" 
      :placeholder="translate('controls.searchPlaceholder')" 
      animated="true"
      class="ion-padding-horizontal"
      style="--background: #f1f5f9; --border-radius: 12px; margin-top: 10px;"
    ></ion-searchbar>

   <ion-list-header v-if="filteredControlledProducts.length>0">
     {{ translate('controls.alreadyControlled') }} ({{ filteredControlledProducts.length }})
   </ion-list-header>
 
   <div class="scroll-container ion-margin" v-if="filteredControlledProducts.length>0">
     <div class="controlled-card" v-for="product in filteredControlledProducts" :key="product.id">
       <!-- Badge Check (En haut à droite) -->
       <div class="card-action-badge top-right success">
         <ion-icon color="success" :icon="checkmarkCircle"></ion-icon>
       </div>
       <!-- Badge Cancel (En haut à gauche) -->
       <div class="card-action-badge top-left danger" @click.stop="confirmCancelControl(product)">
         <ion-icon color="danger" :icon="closeCircle"></ion-icon>
       </div>
       <!-- Badge Historique (En bas à droite) -->
       <div class="card-action-badge bottom-right primary" @click.stop="openSupplyHistory(product)">
         <ion-icon color="primary" :icon="receiptOutline"></ion-icon>
       </div>
       
       <!-- Image Container -->
       <div class="controlled-card-img-container">
         <ion-img :src="productImage(product)" @ionError="(e) => e.target.src = '/placeholder.png'"></ion-img>
       </div>
       
       <!-- Infos Produit -->
       <div class="controlled-card-info">
         <div class="controlled-card-name">{{ product.name }}</div>
         <p class="controlled-card-cat">{{ getCategoryLabel(product) }}</p>
       </div>
     </div>
   </div>

    <ion-list-header> {{ translate('controls.uncontrolled') }} ({{ filteredUnControlledProducts.length }}) </ion-list-header>

    <div class="ion-margin" v-if="filteredUnControlledProducts.length>0">
      <ion-item
        v-for="product in filteredUnControlledProducts"
        :key="product.id"
        @click="performControlProduct(product)"
        >
        <ion-thumbnail slot="start">
          <ion-img :src="productImage(product)" @ionError="(e) => e.target.src = '/placeholder.png'"></ion-img>
        </ion-thumbnail>

        <ion-label>
          {{product.name}}
          <p class="art-cat">{{ getCategoryLabel(product) }}</p>
          <p>{{ translate('controls.quantityLabel') }} {{product?.quantity}}</p>
            <p>
              <ion-text color="primary">{{ translate('controls.totalPriceLabel') }} {{money(product?.sale_price*product.quantity)}}</ion-text>
            </p>
            <p>
              <ion-text color="secondary">{{ translate('controls.profitLabel') }} {{
                money(
                product?.sale_price*product.quantity-
                product?.buy_price*product.quantity
                )
              }}</ion-text>
            </p>
        </ion-label>
        <ion-buttons slot="end">
          <ion-button fill="clear" @click.stop="openSupplyHistory(product)" :title="translate('controls.purchaseHistoryTitle')">
            <ion-icon color="primary" :icon="receiptOutline"></ion-icon>
          </ion-button>
          <ion-icon size="large" color="danger" :icon="close"></ion-icon>
        </ion-buttons>
      </ion-item>
    </div>
    <div v-else class="ion-padding ion-text-center">
       <ion-text color="medium">{{ translate('controls.noProductFound') }}</ion-text>
    </div>

    <!-- Modal Tableau Historique des contrôles -->
    <div v-if="showHistoryModal" class="history-backdrop" @click.self="showHistoryModal = false">
      <div class="history-modal" role="dialog" aria-modal="true">
        <div class="history-modal-header">
          <h3>{{ translate('controls.controlHistoryTitle') }}</h3>
          <div class="history-header-actions">
            <button class="history-export-btn excel" @click="exportHistoryExcel" :disabled="!controlHistoryItems.length">Excel</button>
            <button class="history-export-btn pdf" @click="exportHistoryPdf" :disabled="!controlHistoryItems.length">PDF</button>
            <button class="history-close-btn" @click="showHistoryModal = false" aria-label="Fermer">✕</button>
          </div>
        </div>
        <div class="history-table-wrap">
          <table class="history-table" v-if="controlHistoryItems.length">
            <thead>
              <tr>
                <th>{{ translate('controls.dateCol') }}</th>
                <th>{{ translate('controls.productCol') }}</th>
                <th>{{ translate('controls.actionCol') }}</th>
                <th>{{ translate('controls.qtyCol') }}</th>
                <th>{{ translate('controls.remainingCol') || 'Reste' }}</th>
                <th>{{ translate('controls.priceCol') || 'Prix' }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(item, idx) in controlHistoryItems" :key="item.id || idx">
                <td>{{ item.created_at ? new Date(item.created_at).toLocaleDateString('fr-FR') : '—' }}</td>
                <td class="history-product-cell">{{ item.product_name || '—' }}</td>
                <td>{{ item.action || '—' }}</td>
                <td class="history-num">{{ item.quantity ?? 0 }}</td>
                <td class="history-num">{{ item.remaining_quantity ?? '—' }}</td>
                <td class="history-num">{{ item.total_price != null ? money(item.total_price) : (item.unity_price != null ? money(item.unity_price) : '—') }}</td>
              </tr>
            </tbody>
          </table>
          <div v-else class="history-empty">{{ translate('controls.noControlRecorded') || 'Aucun contrôle enregistré' }}</div>
        </div>
      </div>
    </div>

 </ion-content>
</ion-page>
 </template>
 
 <script>
 import {
   IonHeader,
   IonPage,
   modalController,
   alertController,
   IonToolbar,
   IonButtons,
   IonButton,
   IonIcon,
   IonBadge,
   IonText,
   IonContent,
   IonItem,
   IonLabel,
   IonThumbnail,
   IonListHeader,
   IonRow,
   IonCol,
   IonCard,
   IonTitle,
   IonFab,
   IonFabButton,
   IonList,
   IonPopover,
   IonSearchbar,
   IonImg
   
 } from '@ionic/vue';
 import { translate } from '../../i18n';
 
 import {
   cartOutline,
   exitOutline,
   home,
   addOutline,
   fastFoodOutline,
   personOutline,
   ellipsisVertical,
   arrowBackOutline,
   refreshCircleOutline,
   checkmarkCircle,
   star,
   close,
   closeCircle,
   timer,
   receiptOutline,
 } from 'ionicons/icons'
import ControlProduct from '../../components/shop/ControlProduct.vue';
import ControlFrequency from '../../components/shop/ControlFrequency.vue';
import ProductSupplyHistory from '../../components/shop/ProductSupplyHistory.vue';
import { productsService, categoriesService, subCategoriesService, shopsService } from '../../services/api';
import globalMixins from '../../composables/mixins';
 
 /**
 * Composant ControlProducts
 * - Gère l'interface et la logique métier de Control Products.
 */
export default {
   mixins: [globalMixins],
   components:{
     IonHeader,
     IonPage,
     IonToolbar,
     IonButtons,
     IonButton,
     IonIcon,
     IonBadge,
     IonText,
     IonContent,
     IonItem,
     IonLabel,
     IonThumbnail,
     IonListHeader,
     IonRow,
     IonCol,
     IonCard,
     IonTitle,
     IonFab,
     IonFabButton,
     IonList,
     IonPopover,
     IonSearchbar,
     IonImg
   },
   data(){
     return{
       cartOutline,
       home,
       exitOutline,
       addOutline,
       ellipsisVertical,
       personOutline,
       fastFoodOutline,
       shop:this.$store.state.shop,
       arrowBackOutline,
       refreshCircleOutline,
       checkmarkCircle,
       controlledProducts:[],
       unControlledProducts:[],
       star,
       close,
       closeCircle,
       timer,
       receiptOutline,
       categories: [],
       searchTerm: "",
       searchTimeout: null,
       showHistoryModal: false,
       controlHistoryItems: [],
     }
   },

   computed:{
        shopId(){
            return this.shop ? this.shop.id : null
        },
          filteredControlledProducts() {
              if (!this.searchTerm) return this.controlledProducts;
              const search = this.searchTerm.toLowerCase();
              return this.controlledProducts.filter(p => 
                  (p.name || '').toLowerCase().includes(search) || 
                  (p.product && (p.product.name || '').toLowerCase().includes(search))
              );
          },
          filteredUnControlledProducts() {
              if (!this.searchTerm) return this.unControlledProducts;
              const search = this.searchTerm.toLowerCase();
              return this.unControlledProducts.filter(p => 
                  (p.name || '').toLowerCase().includes(search) || 
                  (p.product && (p.product.name || '').toLowerCase().includes(search))
              );
          }
    },
    beforeMount(){
        this.$store.state.shop = this.getShopFromLocalStorage()
        this.shop = this.$store.state.shop
        this.checkCurrentShop()
    },
    ionViewWillEnter(){
        this.fetchProducts();
        this.fetchCategories();
    },

   methods:{
       fetchProducts(){
           if (!this.shopId) return;
           const allProducts = [];
           const fetchPage = (page = 1) => {
               productsService.getProducts(this.shopId, { page, page_size: 500 })
               .then((res)=>{
                   const results = res.data.results || res.data || [];
                   allProducts.push(...results);
                   
                   if (res.data.next) {
                       fetchPage(page + 1);
                   } else {
                       this.$store.state.products = allProducts;
                       this.controlledProducts = this.$store.state.products.filter(x=>x.controlled);
                       this.unControlledProducts = this.$store.state.products.filter(x=>x.controlled==false && x.quantity>0);
                   }
               }).catch((err)=>{
                   this.errorOrRefresh(err, () => this.fetchProducts())
               })
           };
           fetchPage(1);
       },
       async fetchCategories() {
         try {
           const res = await categoriesService.getCategories();
           this.categories = res.data.results || res.data || [];
         } catch (err) {
           console.error("[ControlProducts] Erreur catégories:", err);
         }
       },
       controlProduct(product){
        if(product.quantity<=0)
          this.showTostMsg("Kontrole ntikunda, stoke ingana na 0", "danger",5000)
        else
          this.performControlProduct(product)
       },
       async performControlProduct(product) {
           const modal = await modalController.create({
               initialBreakpoint:1,
               component: ControlProduct,
               componentProps:{productProp:product}
           });
           modal.present();

           const { data, role } = await modal.onWillDismiss();

           if (role === 'confirm') {
                this.fetchProducts()
           }        
       },

       async openControlFrequency() {
           const modal = await modalController.create({
               initialBreakpoint: 1,
               component: ControlFrequency,
           });
           modal.present();
           const { data, role } = await modal.onWillDismiss();
           if (role === 'confirm') this.fetchProducts();
       },
       translate,
       async openControlHistory() {
           if (!this.shopId) return;
           try {
               const response = await shopsService.getControlHistory(this.shopId, 80);
               this.controlHistoryItems = response.data?.items || [];
               this.showHistoryModal = true;
           } catch (error) {
               this.showTostMsg('Impossible de charger l’historique des contrôles.', 'danger', 2500);
           }
       },
       exportHistoryExcel() {
           if (!this.controlHistoryItems.length) return;
           const headers = ['Date', 'Produit', 'Action', 'Quantité', 'Reste', 'Prix'];
           const rows = this.controlHistoryItems.map(item => [
               item.created_at ? new Date(item.created_at).toLocaleDateString('fr-FR') : '',
               `"${String(item.product_name || '').replace(/"/g, '""')}"`,
               `"${String(item.action || '').replace(/"/g, '""')}"`,
               item.quantity ?? 0,
               item.remaining_quantity ?? '',
               item.total_price ?? item.unity_price ?? '',
           ].join(';'));
           const csv = '\uFEFF' + [headers.join(';'), ...rows].join('\n');
           const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
           const url = URL.createObjectURL(blob);
           const a = document.createElement('a');
           a.href = url;
           a.download = `historique-controles-${new Date().toISOString().slice(0, 10)}.csv`;
           a.click();
           URL.revokeObjectURL(url);
       },
       exportHistoryPdf() {
           if (!this.controlHistoryItems.length) return;
           const win = window.open('', '_blank');
           if (!win) return;
           const esc = (v) => String(v ?? '—').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
           const rows = this.controlHistoryItems.map(item => `
             <tr>
               <td>${item.created_at ? new Date(item.created_at).toLocaleDateString('fr-FR') : '—'}</td>
               <td>${esc(item.product_name)}</td>
               <td>${esc(item.action)}</td>
               <td style="text-align:right">${esc(item.quantity ?? 0)}</td>
               <td style="text-align:right">${esc(item.remaining_quantity ?? '—')}</td>
               <td style="text-align:right">${esc(item.total_price != null ? this.money(item.total_price) : (item.unity_price != null ? this.money(item.unity_price) : '—'))}</td>
             </tr>`).join('');
           win.document.write(`<!doctype html><html><head><meta charset="utf-8"><title>Historique des contrôles</title>
             <style>body{font-family:Arial,sans-serif;padding:20px;color:#0f172a}h2{color:#ea580c}table{width:100%;border-collapse:collapse;margin-top:12px}th,td{border:1px solid #cbd5e1;padding:8px;font-size:12px}th{background:#f1f5f9;text-align:left}</style>
             </head><body><h2>Historique des contrôles — ${esc(this.shop?.name || 'AgaShop')}</h2>
             <table><thead><tr><th>Date</th><th>Produit</th><th>Action</th><th>Qté</th><th>Reste</th><th>Prix</th></tr></thead><tbody>${rows}</tbody></table>
             <script>window.onload=function(){window.print();}<\/script></body></html>`);
           win.document.close();
       },
       async confirmCancelControl(product) {
           const alert = await alertController.create({
               header: this.translate('controls.cancelControlHeader'),
               message: `${this.translate('controls.cancelControlMsgPrefix')}${product.name}${this.translate('controls.cancelControlMsgSuffix')}`,
               buttons: [
                   {
                       text: this.translate('controls.no'),
                       role: 'cancel'
                   },
                   {
                       text: this.translate('controls.yesCancel'),
                       role: 'confirm',
                       handler: () => {
                           this.cancelControl(product);
                       }
                   }
               ]
           });
           await alert.present();
       },
       async openSupplyHistory(product) {
            const modal = await modalController.create({
                component: ProductSupplyHistory,
                componentProps: { productProp: product },
                initialBreakpoint: 0.85,
                breakpoints: [0, 0.85, 1],
            });
            await modal.present();
        },
       cancelControl(product) {
           productsService.cancelControl(product.id)
               .then(() => {
                   this.showTostMsg("Contrôle annulé avec succès", "success", 3000);
                   this.fetchProducts();
               })
               .catch((err) => {
                   this.errorOrRefresh(err, () => this.cancelControl(product));
               });
       },
   }
}
</script>

<style lang="scss" scoped>
ion-header {
  ion-toolbar {
    --background: white;
    ion-badge {
      position: absolute;
      top: 0;
      right: 0;
      border-radius: 50%;
      margin: 0 -0.3rem 0 0;
      display: flex;
      align-items: center;
      justify-content: center;
      ion-text {
        font-size: 0.6rem;
        font-weight: bold;
      }
      ion-icon{
       font-size:44px;
      }
    }
  }
}

ion-item {
  ion-label {
    font-size: 1.4rem;
    font-weight: bold;

    .art-cat {
      font-size: 0.8rem;
      color: #64748b;
      font-weight: 600;
      margin-top: 2px;
      display: block;
    }

    p {
      margin-top: 5px;
      font-size: 0.9rem;
      font-weight: normal;
    }
  }
}

img {
  margin-bottom: 0px;
  border-radius: 10px;
   width: 100%;
}

ion-list-header {
  font-size: 1.1rem;
  font-weight: normal;
}

ion-card {
  box-shadow: none;
  margin: 10px 5px;
  height: 15vh;
  flex-direction: column;
  ion-thumbnail {
    border-radius: 10px;
    width: 3rem;
    height: 3rem;
    margin-bottom: 1.3vh;
    ion-icon {
      font-size: 2rem;
    }
  }
  ion-label {
    font-size: 1rem;
    font-weight: 500;
  }
}

ion-card, ion-thumbnail {
  display: flex;
  align-items: center;
  justify-content: center;
}

ion-fab{
    position:absolute;
    bottom:72px !important;
    right: 1em !important; z-index: 10001 !important;
    ion-fab-button{
      ion-icon{
        color:white
      }
      
    }
}

ion-buttons {
    ion-icon{
    font-size:24px;
    color: white;
    }
}

.scroll-container {
  display: flex;
  overflow-x: auto;
  gap: 15px;
  padding: 10px 5px;
  white-space: nowrap;
  -webkit-overflow-scrolling: touch;
  scroll-snap-type: x mandatory;
}

.scroll-container::-webkit-scrollbar {
  display: none;
}

.controlled-card {
  position: relative;
  flex: 0 0 135px;
  width: 135px;
  height: 185px;
  scroll-snap-align: start;
  background: #ffffff;
  border-radius: 16px;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.05);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: space-between;
  padding: 12px 8px;
  border: 1px solid rgba(0, 0, 0, 0.04);
}

.controlled-card-img-container {
  width: 75px;
  height: 75px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 10px;
}

.controlled-card-img-container ion-img {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
}

.controlled-card-info {
  width: 100%;
  text-align: center;
}

.controlled-card-name {
  font-size: 0.9rem;
  font-weight: 700;
  color: #0f172a;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.controlled-card-cat {
  font-size: 0.75rem;
  color: #64748b;
  margin: 2px 0 0 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.card-action-badge {
  position: absolute;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #ffffff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  cursor: pointer;
  z-index: 10;
  border: 1px solid rgba(0, 0, 0, 0.03);
}

.card-action-badge ion-icon {
  font-size: 22px;
}

.card-action-badge.top-right {
  top: -4px;
  right: -4px;
}

.card-action-badge.top-left {
  top: -4px;
  left: -4px;
}

.card-action-badge.bottom-right {
  bottom: 6px;
  right: 6px;
  width: 26px;
  height: 26px;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.1);
}

.card-action-badge.bottom-right ion-icon {
  font-size: 16px;
}

.history-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(2, 6, 23, 0.78);
  backdrop-filter: blur(4px);
  z-index: 10030;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 12px;
}

.history-modal {
  width: min(96vw, 760px);
  max-height: 85vh;
  background: #ffffff;
  color: #0f172a;
  border-radius: 14px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45);
}

.history-modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  background: #0f172a;
  color: #ffffff;
  gap: 8px;
}

.history-modal-header h3 {
  margin: 0;
  font-size: 15px;
  font-weight: 700;
}

.history-header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.history-export-btn {
  border: none;
  border-radius: 8px;
  padding: 5px 10px;
  font-size: 12px;
  font-weight: 700;
  color: #ffffff;
  cursor: pointer;
}

.history-export-btn.excel {
  background: #16a34a;
}

.history-export-btn.pdf {
  background: #ea580c;
}

.history-export-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.history-close-btn {
  width: 28px;
  height: 28px;
  border-radius: 9999px;
  border: 1px solid #64748b;
  background: transparent;
  color: #ffffff;
  cursor: pointer;
}

.history-table-wrap {
  overflow: auto;
  flex: 1;
}

.history-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}

.history-table th,
.history-table td {
  padding: 9px 10px;
  border-bottom: 1px solid #e2e8f0;
  text-align: left;
  white-space: nowrap;
}

.history-table th {
  position: sticky;
  top: 0;
  background: #f1f5f9;
  color: #0f172a;
  font-weight: 700;
}

.history-product-cell {
  white-space: normal;
  min-width: 130px;
  font-weight: 600;
}

.history-num {
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.history-empty {
  padding: 28px;
  text-align: center;
  color: #64748b;
}

</style>
