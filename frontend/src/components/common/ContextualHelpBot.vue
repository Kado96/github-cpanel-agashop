<!--
  * @file ContextualHelpBot.vue
  * @description Page pour la gestion de Contextual Help Bot.
  * @author Kora Agency
-->
<template>
  <div v-if="visible" class="contextual-help-container" :class="{'has-fab': hasPageFab}">
    <!-- Floating Action Button -->
    <div class="fab-container ion-activatable ripple-parent" @click="toggleChat">
      <div class="fab-circle">
        <ion-icon :icon="helpCircleOutline" class="help-icon"></ion-icon>
      </div>
      <ion-ripple-effect></ion-ripple-effect>
    </div>

    <!-- Chat Modal / Popover -->
    <transition name="pop-up">
      <div v-if="isOpen" class="chat-window">
        <!-- Header -->
        <div class="chat-header">
          <div class="header-info">
            <div class="avatar-circle">
              <ion-icon :icon="personCircleOutline"></ion-icon>
            </div>
            <div class="header-text">
              <h3>{{ t('helpBot.title') }}</h3>
              <span class="status-dot"></span> <span class="status-text">{{ t('helpBot.online') }}</span>
            </div>
          </div>
          <button class="close-btn" @click="toggleChat">
            <ion-icon :icon="closeOutline"></ion-icon>
          </button>
        </div>

        <!-- Body -->
        <!-- Body -->
        <div class="chat-body" ref="chatBody">
          <!-- Initial Welcome -->
          <div class="message bot-message">
            <p>{{ t('helpBot.welcomeMessage') }}</p>
          </div>

          <!-- Dynamic Conversation (Contains the auto-manual and follow-ups) -->
          <div v-for="(msg, index) in messages" :key="index" :ref="el => setMessageElement(el, index)" :class="['message', msg.isUser ? 'user-message' : 'bot-message']">
            <p>{{ msg.text }}</p>
          </div>

          <!-- Persistent Guide (Restored) -->
          <div v-if="showRawContext && pageContext && pageContext.elements && pageContext.elements.length > 0" class="message bot-message help-guide" style="margin-top: 10px;">
             <p style="margin-bottom:6px; color:#666; font-size:11px; text-transform:uppercase; font-weight:700;">{{ t('helpBot.quickAccess') }}</p>
             <ul class="help-list">
                <li v-for="(el, idx) in pageContext.elements" :key="idx" class="help-item" @click="askAbout(el)">
                    <span class="help-badge">{{ el.type }}</span> <span class="font-bold">{{ el.label }}</span>
                </li>
             </ul>
             <p style="font-size:11px; color:#666; margin-top:8px; font-style:italic;">{{ t('helpBot.clickButtonHint') }}</p>
          </div>

          <div v-if="!hasConversation && roleQuestionLibrary.length" class="message bot-message help-guide role-question-library">
            <p style="margin-bottom:6px; color:#666; font-size:11px; text-transform:uppercase; font-weight:700;">{{ t('helpBot.roleQuestionsTitle') }}</p>
            <div v-for="group in roleQuestionLibrary" :key="group.category" class="question-group">
              <div class="question-category">{{ group.category }}</div>
              <button v-for="question in group.questions" :key="question" class="question-chip" @click="askQuestion(question)">{{ question }}</button>
            </div>
          </div>
          
          <div v-if="isTyping" class="message bot-message typing-indicator">
            <span>.</span><span>.</span><span>.</span>
          </div>
        </div>

        <!-- Input Area -->
        <div class="chat-footer">
          <input 
            id="bot-message-input"
            name="bot-message-input"
            type="text" 
            v-model="userQuery" 
            @keyup.enter="sendMessage" 
            :placeholder="t('helpBot.inputPlaceholder')"
          />
          <button class="send-btn" @click="sendMessage" :disabled="!userQuery.trim()">
            <ion-icon :icon="sendOutline"></ion-icon>
          </button>
        </div>
      </div>
    </transition>
  </div>
</template>

<script>
import { IonIcon, IonRippleEffect } from '@ionic/vue';
import { helpCircleOutline, closeOutline, personCircleOutline, sendOutline } from 'ionicons/icons';
import { axiosService } from '../../plugins/axios';
import { locale, translate } from '../../i18n';

/**
 * Composant ContextualHelpBot
 * - Gère l'interface et la logique métier de Contextual Help Bot.
 */
export default {
  name: 'ContextualHelpBot',
  components: { IonIcon, IonRippleEffect },
  data() {
    return {
      helpCircleOutline,
      closeOutline,
      personCircleOutline,
      sendOutline,
      isOpen: false,
      visible: true,
      userQuery: '',
      messages: [],
      messageElements: [],
      isTyping: false
    };
  },
  computed: {
    currentLocale() {
      return locale.value;
    },
    hasConversation() {
      return this.messages.some(message => message.isUser);
    },
    showRawContext() {
      return locale.value === 'fr';
    },
    helpContext() {
      return this.$store.state.helpContext;
    },
    pageContext() {
      return this.helpContext || {
        title: this.t('helpBot.defaultTitle'),
        description: this.t('helpBot.defaultDescription')
      };
    },
    hasPageFab() {
      // Pages known to have elements at the bottom (FAB or large primary buttons)
      const fabRoutes = [
        'expenses-list', 'active-articles-list', 'manage-basic-products',
        'profits-dashboard', 'sales-dashboard', 'expenses-dashboard', 
        'stock-volume-dashboard', 'active-articles-dashboard', 'critical-articles-dashboard'
      ];
      const currentRoute = this.$route.name;
      return fabRoutes.includes(currentRoute) || (this.pageContext && this.pageContext.elements && this.pageContext.elements.some(el => el.type === 'Bouton (+)' || el.desc.includes('Flottant')));
    },
    roleQuestionLibrary() {
      const user = this.$store.state.user || {};
      const groups = (user.groups || []).map(group => (typeof group === 'string' ? group : group.name) || '').map(name => name.toLowerCase());
      const isSuper = !!user.is_superuser || groups.includes('superuser');
      const isAdmin = isSuper || groups.includes('admin');
      const isAgent = groups.includes('agent');
      const common = [
        { category: this.t('helpBot.catUsage'), questions: [this.t('helpBot.qRecordSale'), this.t('helpBot.qRecordPurchase'), this.t('helpBot.qFixStock')] },
        { category: this.t('helpBot.catFinance'), questions: [this.t('helpBot.qTurnover'), this.t('helpBot.qCalcProfit'), this.t('helpBot.qProfitDrop')] }
      ];
      const groupsForRole = [...common];
      if (isAgent) groupsForRole.push({ category: this.t('helpBot.catField'), questions: [this.t('helpBot.qAgentShops'), this.t('helpBot.qDoControl'), this.t('helpBot.qShopIntervention')] });
      if (!isAgent && !isAdmin) groupsForRole.push({ category: this.t('helpBot.catMyShop'), questions: [this.t('helpBot.qCriticalStock'), this.t('helpBot.qRestock'), this.t('helpBot.qImproveSales')] });
      if (isAdmin) groupsForRole.push({ category: this.t('helpBot.catAdmin'), questions: [this.t('helpBot.qTopAgents'), this.t('helpBot.qAlertShops'), this.t('helpBot.qDailyReport')] });
      if (isSuper) groupsForRole.push({ category: this.t('helpBot.catSupervision'), questions: [this.t('helpBot.qProfitableShops'), this.t('helpBot.qInactiveUsers'), this.t('helpBot.qManagePermissions')] });
      return groupsForRole;
    }
  },
  watch: {
    currentLocale() {
      // Les anciens messages peuvent avoir été générés dans une autre langue.
      // On les reconstruit immédiatement pour éviter tout mélange français /
      // anglais / kirundi après un changement de langue.
      this.initContextualGuide();
    },
    helpContext: {
      immediate: true,
      handler(newVal, oldVal) {
        if (newVal?.title !== oldVal?.title) {
          this.initContextualGuide();
        }
      }
    }
  },
  methods: {
    t: translate,
    localizedContextText(value, fallbackKey) {
      return locale.value === 'fr' ? value : this.t(fallbackKey);
    },
    initContextualGuide() {
      const ctx = this.pageContext;
      this.messages = [];
      this.messageElements = [];
      const contextTitle = locale.value === 'fr' ? ctx.title : this.t('helpBot.currentScreen');
      
      // On génère immédiatement le guide de référence complet
      let fullGuide = `${this.t('helpBot.guideIntroPrefix')} "${contextTitle}" ${this.t('helpBot.guideIntroSuffix')}\n\n`;
      fullGuide += `${this.t('helpBot.guideWhatToKnow')}\n${this.localizedContextText(ctx.description, 'helpBot.contextGenericDescription')}\n\n`;
      
      if (locale.value === 'fr' && ctx.elements && ctx.elements.length > 0) {
          fullGuide += `${this.t('helpBot.guideKeyFeatures')}\n`;
          ctx.elements.forEach(el => {
              fullGuide += `\n• ${el.label} : ${el.desc}`;
          });
      }
      
      if (locale.value === 'fr' && ctx.faq && ctx.faq.length > 0) {
          fullGuide += `\n\n${this.t('helpBot.guideTips')}\n`;
          ctx.faq.forEach(f => {
              fullGuide += `\n- ${f.question} : ${f.answer}`;
          });
      }

      fullGuide += `\n\n${this.t('helpBot.guideOutro')}`;
      
      this.messages.push({ text: fullGuide, isUser: false });
    },
    toggleChat() {
      this.isOpen = !this.isOpen;
      if (this.isOpen) {
        // Au lieu de défiler vers le bas, on s'assure de voir le début du guide
        this.$nextTick(() => {
            const el = this.$refs.chatBody;
            if (el) el.scrollTop = 0;
        });
      }
    },
    scrollToLastMessage() {
      const scrollLogic = () => {
        const el = this.$refs.chatBody;
        if (el) {
          const lastIndex = this.messages.length - 1;
          const lastMessage = this.messages[lastIndex];
          // Quand une réponse vient d'arriver, cadrer la question juste au-
          // dessus permet de voir la question et sa réponse dans le même écran.
          const targetIndex = !lastMessage?.isUser && lastIndex > 0 && this.messages[lastIndex - 1]?.isUser
            ? lastIndex - 1
            : lastIndex;
          const targetMsg = this.messageElements[targetIndex];
          if (targetMsg) {
            targetMsg.scrollIntoView({
              behavior: 'smooth',
              block: 'start'
            });
            el.scrollTop = Math.max(0, targetMsg.offsetTop - 8);
            setTimeout(() => {
              el.scrollTop = Math.max(0, targetMsg.offsetTop - 8);
            }, 80);
          }
        }
      };
      this.$nextTick(scrollLogic);
      setTimeout(scrollLogic, 50);
    },
    setMessageElement(element, index) {
      if (element) this.messageElements[index] = element;
    },
    askAbout(element) {
        // Trigger a deep dive for the specific element
        this.userQuery = `${this.t('helpBot.askAboutPrefix')} "${element.label}"`;
        this.sendMessage();
    },
    askQuestion(question) {
      this.userQuery = question;
      this.sendMessage();
    },
    sendMessage() {
      if (!this.userQuery || !this.userQuery.trim()) return;

      const query = this.userQuery;
      this.messages.push({ text: query, isUser: true });
      this.userQuery = '';
      
      this.$nextTick(() => {
        this.scrollToLastMessage();
      });

      this.isTyping = true;

      // Simulate AI response with a more "thinking" delay
      setTimeout(async () => {
        const response = await this.getAnswerFor(query);
        this.messages.push({ text: response, isUser: false });
        this.isTyping = false;
        this.$nextTick(() => {
          this.scrollToLastMessage();
        });
      }, 1000);
    },
    async getAnswerFor(query) {
      const lowerQ = query.toLowerCase().trim();
      const ctx = this.pageContext;

      // Réponses opérationnelles préparées : elles expliquent l'action
      // demandée au lieu de répondre par erreur avec les statistiques.
      if (['enregistrer une vente', 'record a sale', 'nagurishije', 'nagurishije gute', 'nandika gute ivyo nagurishije'].some(term => lowerQ.includes(term))) {
        return this.t('helpBot.answerRecordSale');
      }
      if (['enregistrer un achat', 'record a purchase', 'naguze', 'nandika gute ivyo naguze'].some(term => lowerQ.includes(term))) {
        return this.t('helpBot.answerRecordPurchase');
      }
      if (['corriger le stock', 'fix stock', 'nkosora gute', 'igenzura'].some(term => lowerQ.includes(term))) {
        return this.t('helpBot.answerFixStock');
      }
      if (['comment calculer mon bénéfice', 'how is my profit calculated', 'inyungu iharurwa', 'benefice', 'bénéfice'].some(term => lowerQ.includes(term))) {
        const live = await this.getLiveShopAnswer(lowerQ);
        return `${this.t('helpBot.answerProfitFormula')}\n\n${live}`;
      }
      if (['pourquoi mon bénéfice a diminué', 'why did my profit decrease', 'kubera iki inyungu yagabanutse'].some(term => lowerQ.includes(term))) {
        const live = await this.getLiveShopAnswer(lowerQ);
        return `${this.t('helpBot.answerProfitDrop')}\n\n${live}`;
      }
      const preparedAnswers = [
        [['quelles boutiques me sont affectées', 'which shops are assigned', 'ayahe maduka nshinzwe'], 'answerAgentShops'],
        [['quelle boutique nécessite mon intervention', 'which shop needs my intervention', 'irih duka rikeneye'], 'answerShopIntervention'],
        [['quels produits sont en stock critique', 'which products are in critical stock', 'ibidandazwa bigiye guhera'], 'answerCriticalStock'],
        [['quels produits dois-je réapprovisionner', 'which products should i restock', 'ibicuruzwa nkwiye kurangura'], 'answerRestock'],
        [['quels sont les meilleurs agents', 'top agents', 'bakozi beza'], 'answerTopAgents'],
        [['quelles boutiques sont en alerte', 'quelles boutiques ont des alertes', 'shops are in alert', 'which shops have alerts', 'maduka ari mu ngorane', 'ni ayahe maduka afise ibibazo'], 'answerAlertShops'],
        [['comment voir le rapport quotidien', 'daily report', 'raporo y’umusi'], 'answerDailyReport'],
        [['comment gérer les permissions', 'manage permissions', 'gucungera uburenganzira'], 'answerManagePermissions']
      ];
      for (const [terms, answerKey] of preparedAnswers) {
        if (terms.some(term => lowerQ.includes(term))) {
          if (answerKey === 'answerAlertShops') return this.getAdminAlertsAnswer();
          return this.t(`helpBot.${answerKey}`);
        }
      }

      if (lowerQ.includes('prévoir') || lowerQ.includes('prevoir') || lowerQ.includes('prévision') || lowerQ.includes('prevision') || lowerQ.includes('rupture')) {
        const forecastAnswer = await this.getForecastAnswer();
        if (forecastAnswer) return forecastAnswer;
      }
      if (['chiffre', 'bénéfice', 'benefice', 'profit', 'perte', 'stock', 'statistique', 'stats', 'vente', 'achat', 'amafaranga', 'inyungu', 'ibicuruzwa', 'ububiko', 'ibiharuro', 'ibharuro', 'vyagurishijwe', 'vyaguzwe', 'kurangura', 'bigeye guhera'].some(word => lowerQ.includes(word))) {
        const liveAnswer = await this.getLiveShopAnswer(lowerQ);
        if (liveAnswer) return liveAnswer;
      }

      // --- 1. CORE PERSONALITY & SMALL TALK (ChatGPT Style) ---
      
      const greetings = ['bonjour', 'salut', 'coucou', 'hello', 'hey'];
      if (greetings.some(g => lowerQ === g || lowerQ.startsWith(g + ' '))) {
        return this.t('helpBot.greetingAnswer');
      }

      if (lowerQ.includes('qui es-tu') || lowerQ.includes('ton nom') || lowerQ.includes('who are you') || lowerQ.includes('your name')) {
        return this.t('helpBot.identityAnswer');
      }

      if (lowerQ === 'merci' || lowerQ.includes('merci beaucoup') || lowerQ.includes('thank') || lowerQ.includes('murakoze')) {
        return this.t('helpBot.thanksAnswer');
      }

      if (lowerQ.includes('ca va') || lowerQ.includes('comment vas-tu') || lowerQ.includes('how are you')) {
        return this.t('helpBot.howAreYouAnswer');
      }

      // --- 2. AGASHOP GLOBAL KNOWLEDGE (Universal Fallbacks) ---
      
      const knowledgeBase = [
        {
          keys: ['stock', 'produit', 'article', 'inventaire', 'product', 'inventory', 'ibidandazwa', 'ibicuruzwa', 'ububiko', 'igenzura', 'naguze', 'nagura'],
          answer: this.t('helpBot.kbStock')
        },
        {
          keys: ['vente', 'vendre', 'caisse', 'encaissement', 'sale', 'sell', 'pos', 'nagurishije', 'gurisha', 'vyagurishije'],
          answer: this.t('helpBot.kbSales')
        },
        {
          keys: ['argent', 'bénéfice', 'profit', 'perte', 'statistique', 'stats', 'money', 'loss', 'amafaranga', 'inyungu', 'ibharuro'],
          answer: this.t('helpBot.kbStats')
        },
        {
          keys: ['dépense', 'charge', 'frais', 'loyer', 'facture', 'expense', 'rent', 'yakoreshejwe', 'ipango', 'umuyagankuba'],
          answer: this.t('helpBot.kbExpenses')
        },
        {
          keys: ['premium', 'abonnement', 'payer', 'essai', 'gratuit', 'subscription', 'trial'],
          answer: this.t('helpBot.kbPremium')
        }
      ];

      // --- 3. CONTEXTUAL MATCHING (Page Specific) ---

      // Deep dive request
      if (lowerQ.includes('explique tout') || lowerQ.includes('tous les détails') || lowerQ.includes('aide moi') || lowerQ.includes('explain everything')) {
          const contextTitle = locale.value === 'fr' ? ctx.title : this.t('helpBot.currentScreen');
          let fullGuide = `${this.t('helpBot.deepDiveIntro')} "${contextTitle}".\n\n`;
          fullGuide += `${this.t('helpBot.deepDiveGoal')} ${this.localizedContextText(ctx.description, 'helpBot.contextGenericDescription')}\n\n`;
          
          if (locale.value === 'fr' && ctx.elements && ctx.elements.length > 0) {
              fullGuide += `${this.t('helpBot.deepDiveTools')}\n`;
              ctx.elements.forEach(el => {
                  fullGuide += `\n• ${el.label} : ${el.desc}`;
              });
          }
          
          if (locale.value === 'fr' && ctx.faq && ctx.faq.length > 0) {
              fullGuide += `\n\n${this.t('helpBot.deepDiveFaq')}\n`;
              ctx.faq.forEach(f => {
                  fullGuide += `\n- ${f.question} : ${f.answer}`;
              });
          }

          fullGuide += `\n\n${this.t('helpBot.deepDiveOutro')}`;
          return fullGuide;
      }

      // Specific Element Search
      if (ctx.elements) {
        const foundEl = ctx.elements.find(el => lowerQ.includes(el.label.toLowerCase()));
        if (foundEl) {
            if (locale.value !== 'fr') {
              return `${this.t('helpBot.elementDetailsPrefix')} "${this.t('helpBot.currentScreen')}" :\n\n${this.t('helpBot.contextGenericDescription')}\n\n${this.t('helpBot.elementDetailsSuffix')}`;
            }
            return `${this.t('helpBot.elementDetailsPrefix')} "${foundEl.label}" : \n\n${foundEl.desc}\n\n${this.t('helpBot.elementDetailsSuffix')}`;
        }
      }

      // --- 4. GLOBAL KNOWLEDGE MATCHING ---
      const globalMatch = knowledgeBase.find(k => k.keys.some(key => lowerQ.includes(key)));
      if (globalMatch) return globalMatch.answer;

      // --- 5. FALLBACK (ChatGPT Style) ---
      return this.t('helpBot.fallbackAnswer');
    },
    async getLiveShopAnswer(lowerQ) {
      const shop = this.$store.state.shop || (() => {
        try { return JSON.parse(localStorage.getItem('current_shop') || 'null'); } catch { return null; }
      })();
      if (!shop?.id) return this.t('helpBot.selectShopForStats');
      try {
        const response = await axiosService.get(`/shops/shops/${shop.id}/stats/`);
        const stats = response.data || {};
        const revenue = Number(stats.sales?.total_amount || 0);
        const profit = Number(stats.total_profit || stats.b_sales || 0);
        const expenses = Number(stats.total_expenses || 0);
        const stock = Number(stats.stock_volume || 0);
        const critical = Number(stats.critical_articles || 0);
        if (lowerQ.includes('stock') && !lowerQ.includes('vente') && !lowerQ.includes('bénéfice') && !lowerQ.includes('benefice')) {
          return `${this.t('helpBot.liveFor')} ${shop.name || this.t('helpBot.yourShop')} ${this.t('helpBot.today')} :\n\n• ${this.t('helpBot.remainingStock')} : ${this.number(stock, { maximumFractionDigits: 0 })} ${this.t('helpBot.units')}\n• ${this.t('helpBot.criticalStockItems')} : ${this.number(critical, { maximumFractionDigits: 0 })}\n\n${critical ? this.t('helpBot.criticalAdvice') : this.t('helpBot.noCriticalItems')}`;
        }
        return `${this.t('helpBot.liveStatsFor')} ${shop.name || this.t('helpBot.yourShop')} ${this.t('helpBot.today')} :\n\n• ${this.t('helpBot.turnover')} : ${this.money(revenue)} FBU\n• ${this.t('helpBot.estimatedProfit')} : ${this.money(profit)} FBU\n• ${this.t('helpBot.expenses')} : ${this.money(expenses)} FBU\n• ${this.t('helpBot.remainingStock')} : ${this.number(stock, { maximumFractionDigits: 0 })} ${this.t('helpBot.units')}\n• ${this.t('helpBot.criticalItems')} : ${this.number(critical, { maximumFractionDigits: 0 })}\n\n${this.t('helpBot.profitFormulaNote')}`;
      } catch (error) {
        console.error('[AgaShop assistant] statistiques indisponibles', error);
        return this.t('helpBot.statsUnavailable');
      }
    }
    ,async getAdminAlertsAnswer() {
      try {
        const response = await axiosService.get('/shops/shops/control-summary/');
        const rows = response.data?.items || [];
        const alerts = rows.filter(row => row.status && row.status !== 'À JOUR');
        if (!alerts.length) return this.t('helpBot.noAlertShops');

        const statusLabels = {
          'EN RETARD': this.t('helpBot.alertStatusOverdue'),
          'H-1': this.t('helpBot.alertStatusSoon'),
          'J-1': this.t('helpBot.alertStatusTomorrow'),
          'NON CONFIGURÉ': this.t('helpBot.alertStatusUnconfigured')
        };
        const lines = alerts.map(row => `• ${row.shop_name || this.t('helpBot.unknownShop')} — ${statusLabels[row.status] || row.status}`);
        return `${this.t('helpBot.alertShopsLiveIntro')}\n\n${lines.join('\n')}`;
      } catch (error) {
        console.error('[AgaShop assistant] alertes administrateur indisponibles', error);
        return this.t('helpBot.alertShopsUnavailable');
      }
    }
    ,async getForecastAnswer() {
      const shop = this.$store.state.shop || (() => {
        try { return JSON.parse(localStorage.getItem('current_shop') || 'null'); } catch { return null; }
      })();
      if (!shop?.id) return this.t('helpBot.selectShopForForecast');
      try {
        const response = await axiosService.get(`/shops/shops/${shop.id}/forecast/`);
        const data = response.data || {};
        const forecast = data.forecast || {};
        const alerts = data.stock_alerts || [];
        const alertText = alerts.length
          ? `\n\n${this.t('helpBot.productsToWatch')}\n${alerts.slice(0, 5).map(item => `• ${item.product} : ${this.t('helpBot.about')} ${item.estimated_days_remaining} ${this.t('helpBot.daysOfStock')}`).join('\n')}`
          : `\n\n${this.t('helpBot.noStockout7Days')}`;
        return `${this.t('helpBot.forecastFor')} ${shop.name || this.t('helpBot.yourShop')} ${this.t('helpBot.basedOn7Days')} :\n\n• ${this.t('helpBot.avgSale')} : ${this.number(forecast.average_daily_quantity, { maximumFractionDigits: 0 })} ${this.t('helpBot.unitsPerDay')}\n• ${this.t('helpBot.avgTurnover')} : ${this.money(forecast.average_daily_amount)} FBU/${this.t('helpBot.day')}\n• ${this.t('helpBot.method')} : ${this.t('helpBot.movingAvg7Days')}${alertText}\n\n${this.t('helpBot.forecastNote')}`;
      } catch (error) {
        console.error('[AgaShop assistant] prévision indisponible', error);
        return this.t('helpBot.forecastUnavailable');
      }
    }
  }
};
</script>

<style scoped>
.contextual-help-container {
  position: fixed;
  bottom: 15px; /* Légèrement plus bas pour laisser de la place au FAB au-dessus */
  right: 15px;
  z-index: 10000;
  font-family: 'Outfit', sans-serif;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  pointer-events: none;
}

.contextual-help-container * {
  pointer-events: auto;
}

/* FAB Styling - Premium & Subtle */
.fab-container {
  position: relative;
  width: 56px;
  height: 56px;
  cursor: pointer;
  border-radius: 18px;
  background: #1e293b;
  box-shadow: 0 10px 15px -3px rgba(15, 23, 42, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  overflow: hidden;
}

.fab-container:hover {
  transform: translateY(-4px) scale(1.05);
  background: #0f172a;
}

.help-icon {
  font-size: 28px;
  color: white;
}

/* Chat Window Styling - Matching Dashboard Cards */
.chat-window {
  position: absolute;
  bottom: 70px; /* S'ouvre juste au-dessus du bouton d'aide */
  right: 0;
  width: calc(100vw - 40px);
  max-width: 380px;
  height: calc(100vh - 120px);
  max-height: 580px;
  background: #ffffff;
  border-radius: 28px;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border: 1.5px solid #e2e8f0;
  transform-origin: bottom right;
}

/* Header - Modern & Clean */
.chat-header {
  background: white;
  padding: 18px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1.5px solid #f1f5f9;
}

.header-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.avatar-circle {
  width: 38px;
  height: 38px;
  background: #f1f5f9;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #64748b;
}

.header-text h3 {
  margin: 0;
  font-size: 0.95rem;
  font-weight: 800;
  color: #0f172a;
  letter-spacing: -0.01em;
}

.status-dot {
  display: inline-block;
  width: 7px;
  height: 7px;
  background: #10b981;
  border-radius: 50%;
  margin-right: 6px;
}

.status-text {
  font-size: 11px;
  color: #64748b;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.close-btn {
  background: #f8fafc;
  border: none;
  color: #94a3b8;
  width: 32px;
  height: 32px;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
}
.close-btn:hover { background: #fee2e2; color: #ef4444; }

/* Body - Soft Contrast */
.chat-body {
  flex: 1;
  padding: 20px 16px;
  overflow-y: auto;
  background: #f8fafc;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.message {
  max-width: 88%;
  padding: 14px 18px;
  font-size: 0.9rem;
  line-height: 1.6;
  white-space: pre-wrap;
}

.bot-message {
  align-self: flex-start;
  background: white;
  color: #334155;
  border: 1.5px solid #e2e8f0;
  border-radius: 20px 20px 20px 6px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
  font-weight: 500;
}

.user-message {
  align-self: flex-end;
  background: #1e293b;
  color: white;
  border-radius: 20px 20px 6px 20px;
  font-weight: 600;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}

/* Help Guide - Matching Dashboard Styles */
.help-guide {
  background: #f1f5f9 !important;
  border-color: #cbd5e1 !important;
  padding: 16px !important;
}

.help-list {
  list-style: none;
  padding: 0;
  margin: 12px 0 0 0;
}

.help-item {
  padding: 0 16px;
  height: 52px;
  background: white;
  border: 1.5px solid #e2e8f0;
  cursor: pointer;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 0.9rem;
  border-radius: 14px; /* Matching btn-rect */
  margin-bottom: 8px;
  font-weight: 700;
  color: #334155;
  box-shadow: 0 1px 2px rgba(0,0,0,0.05);
}

.help-item:hover {
  transform: translateX(4px);
  border-color: var(--ion-color-secondary);
  color: var(--ion-color-secondary);
}

.help-item:active {
  transform: scale(0.98);
  background: #f8fafc;
}

.help-badge {
  background: #f1f5f9;
  color: #64748b;
  padding: 4px 10px;
  border-radius: 8px;
  font-size: 10px;
  text-transform: uppercase;
  font-weight: 800;
  min-width: 50px;
  text-align: center;
  border: 1px solid #e2e8f0;
}

.role-question-library { margin-top: 10px; }
.question-group { margin-top: 10px; }
.question-category { color: #475569; font-size: .72rem; font-weight: 800; margin-bottom: 6px; text-transform: uppercase; }
.question-chip { display: block; width: 100%; text-align: left; border: 1px solid #e2e8f0; background: #fff; color: #334155; border-radius: 10px; padding: 8px 10px; margin: 5px 0; font: inherit; font-size: .78rem; cursor: pointer; transition: transform .18s ease, background .18s ease, border-color .18s ease; }
.question-chip:hover { transform: translateX(3px); background: #fff7ed; border-color: #fdba74; }

.typing-indicator {
  display: flex;
  gap: 5px;
  padding: 12px 16px;
}

.typing-indicator span {
  width: 7px;
  height: 7px;
  background: #cbd5e1;
  border-radius: 50%;
  animation: bounce 1.4s infinite ease-in-out both;
}

@keyframes bounce {
  0%, 80%, 100% { transform: scale(0.3); opacity: 0.3; }
  40% { transform: scale(1.0); opacity: 1; }
}

/* Footer - Clean Input */
.chat-footer {
  padding: 16px 20px;
  background: white;
  border-top: 1.5px solid #f1f5f9;
  display: flex;
  gap: 12px;
  align-items: center;
}

.chat-footer input {
  flex: 1;
  border: 1.5px solid #e2e8f0;
  padding: 12px 18px;
  border-radius: 16px;
  outline: none;
  background: #f8fafc;
  color: #0f172a;
  font-size: 0.95rem;
  transition: all 0.2s;
  font-family: inherit;
  font-weight: 500;
}

.chat-footer input:focus {
  border-color: #1e293b;
  background: white;
  box-shadow: 0 0 0 3px rgba(30, 41, 59, 0.05);
}

.send-btn {
  background: #1e293b;
  color: white;
  border: none;
  width: 46px;
  height: 46px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s;
}

.send-btn:hover { background: #0f172a; transform: scale(1.05); }
.send-btn:disabled { background: #f1f5f9; color: #cbd5e1; cursor: not-allowed; }

/* Transitions */
.pop-up-enter-active, .pop-up-leave-active {
  transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.pop-up-enter-from, .pop-up-leave-to {
  opacity: 0;
  transform: scale(0.85) translate(20px, 60px);
}

.chat-body::-webkit-scrollbar { width: 5px; }
.chat-body::-webkit-scrollbar-thumb { background: #e2e8f0; border-radius: 10px; }

.font-bold { font-weight: 800; }
</style>
