<!--
  * @file AdminSettings.vue
  * @description Page/Composant pour Admin Settings.
  * @author Kora Agency
-->
<template>
  <ion-page>
    <ion-header class="ion-no-border">
      <ion-toolbar color="primary">
        <ion-buttons slot="start">
          <ion-button @click="goHome">
            <ion-icon color="light" size="large" :icon="arrowBackOutline"></ion-icon>
          </ion-button>
        </ion-buttons>
        <ion-title color="light">
          <div class="header-title-container">
            <span>{{ t('adminSettings.title') }}</span>
          </div>
        </ion-title>
      </ion-toolbar>
    </ion-header>
  
    <ion-content>
      <ion-list class="ion-margin">
        <ion-list-header>
          <ion-label>{{ t('adminSettings.appSettings') }}</ion-label>
        </ion-list-header>

        <!-- Section Général -->
        <ion-item-group>
          <ion-item-divider>
            <ion-label>{{ t('adminSettings.general') }}</ion-label>
          </ion-item-divider>

          <ion-item>
            <ion-icon slot="start" :icon="informationCircleOutline" color="primary"></ion-icon>
            <ion-label>
              <h2>{{ t('adminSettings.appVersion') }}</h2>
              <p>1.0.0</p>
            </ion-label>
          </ion-item>

          <ion-item>
            <ion-icon slot="start" :icon="serverOutline" color="primary"></ion-icon>
            <ion-label>
              <h2>{{ t('adminSettings.apiServer') }}</h2>
              <p>{{ apiUrl }}</p>
            </ion-label>
          </ion-item>
        </ion-item-group>

        <!-- Section Compte -->
        <ion-item-group>
          <ion-item-divider>
            <ion-label>{{ t('adminSettings.account') }}</ion-label>
          </ion-item-divider>

          <ion-item button @click="viewProfile">
            <ion-icon slot="start" :icon="personOutline" color="primary"></ion-icon>
            <ion-label>
              <h2>{{ t('adminSettings.myProfile') }}</h2>
              <p>{{ t('adminSettings.myProfileDesc') }}</p>
            </ion-label>
            <ion-icon slot="end" :icon="chevronForwardOutline"></ion-icon>
          </ion-item>

          <ion-item button @click="changePassword">
            <ion-icon slot="start" :icon="lockClosedOutline" color="primary"></ion-icon>
            <ion-label>
              <h2>{{ t('adminSettings.changePassword') }}</h2>
              <p>{{ t('adminSettings.changePasswordDesc') }}</p>
            </ion-label>
            <ion-icon slot="end" :icon="chevronForwardOutline"></ion-icon>
          </ion-item>
        </ion-item-group>

        <!-- Section Notifications -->
        <ion-item-group>
          <ion-item-divider>
            <ion-label>{{ t('adminSettings.notifications') }}</ion-label>
          </ion-item-divider>

          <ion-item>
            <ion-icon slot="start" :icon="notificationsOutline" color="primary"></ion-icon>
            <ion-label>
              <h2>{{ t('adminSettings.pushNotifications') }}</h2>
              <p>{{ t('adminSettings.pushNotificationsDesc') }}</p>
            </ion-label>
            <ion-toggle v-model="settings.pushNotifications" @ionChange="saveSettings"></ion-toggle>
          </ion-item>

          <ion-item>
            <ion-icon slot="start" :icon="mailOutline" color="primary"></ion-icon>
            <ion-label>
              <h2>{{ t('adminSettings.emailNotifications') }}</h2>
              <p>{{ t('adminSettings.emailNotificationsDesc') }}</p>
            </ion-label>
            <ion-toggle v-model="settings.emailNotifications" @ionChange="saveSettings"></ion-toggle>
          </ion-item>
        </ion-item-group>

        <!-- Section Sécurité -->
        <ion-item-group>
          <ion-item-divider>
            <ion-label>{{ t('adminSettings.security') }}</ion-label>
          </ion-item-divider>

          <ion-item button @click="clearCache">
            <ion-icon slot="start" :icon="trashOutline" color="warning"></ion-icon>
            <ion-label>
              <h2>{{ t('adminSettings.clearCache') }}</h2>
              <p>{{ t('adminSettings.clearCacheDesc') }}</p>
            </ion-label>
            <ion-icon slot="end" :icon="chevronForwardOutline"></ion-icon>
          </ion-item>

          <ion-item button @click="logout">
            <ion-icon slot="start" :icon="logOutOutline" color="danger"></ion-icon>
            <ion-label>
              <h2>{{ t('adminSettings.logout') }}</h2>
              <p>{{ t('adminSettings.logoutDesc') }}</p>
            </ion-label>
            <ion-icon slot="end" :icon="chevronForwardOutline"></ion-icon>
          </ion-item>
        </ion-item-group>

        <!-- Section Aide -->
        <ion-item-group>
          <ion-item-divider>
            <ion-label>{{ t('adminSettings.help') }}</ion-label>
          </ion-item-divider>

          <ion-item button @click="showHelp">
            <ion-icon slot="start" :icon="helpCircleOutline" color="primary"></ion-icon>
            <ion-label>
              <h2>{{ t('adminSettings.help') }}</h2>
              <p>{{ t('adminSettings.helpDesc') }}</p>
            </ion-label>
            <ion-icon slot="end" :icon="chevronForwardOutline"></ion-icon>
          </ion-item>

          <ion-item button @click="showAbout">
            <ion-icon slot="start" :icon="informationCircleOutline" color="primary"></ion-icon>
            <ion-label>
              <h2>{{ t('adminSettings.about') }}</h2>
              <p>{{ t('adminSettings.aboutDesc') }}</p>
            </ion-label>
            <ion-icon slot="end" :icon="chevronForwardOutline"></ion-icon>
          </ion-item>
        </ion-item-group>
      </ion-list>
    </ion-content>
  </ion-page>
</template>

<script>
import {
  IonPage,
  IonHeader,
  IonToolbar,
  IonTitle,
  IonButtons,
  IonIcon,
  IonContent,
  IonList,
  IonListHeader,
  IonItem,
  IonItemGroup,
  IonItemDivider,
  IonLabel,
  IonToggle,
  IonButton,
  alertController
} from '@ionic/vue';

import {
  arrowBackOutline,
  informationCircleOutline,
  serverOutline,
  personOutline,
  lockClosedOutline,
  notificationsOutline,
  mailOutline,
  trashOutline,
  logOutOutline,
  helpCircleOutline,
  chevronForwardOutline
} from 'ionicons/icons';

import { authService } from '../../services/api';
import { Capacitor } from '@capacitor/core';
import { translate } from '../../i18n';

/**
 * Composant AdminSettings
 * - Gère l'interface et la logique métier.
 */
export default {
  components: {
    IonPage,
    IonHeader,
    IonToolbar,
    IonTitle,
    IonButtons,
    IonIcon,
    IonContent,
    IonList,
    IonListHeader,
    IonItem,
    IonItemGroup,
    IonItemDivider,
    IonLabel,
    IonToggle,
    IonButton
  },
  computed: {
    apiUrl() {
      // En mode natif, toujours afficher l'API en ligne
      if (Capacitor.isNativePlatform()) {
        return 'https://api.agashop.bi/api'
      }
      // Sinon, utiliser la variable d'environnement ou localhost par défaut
      return import.meta.env.VITE_API_URL || 'http://localhost:8000/api'
    }
  },
  data() {
    return {
      arrowBackOutline,
      informationCircleOutline,
      serverOutline,
      personOutline,
      lockClosedOutline,
      notificationsOutline,
      mailOutline,
      trashOutline,
      logOutOutline,
      helpCircleOutline,
      chevronForwardOutline,
      settings: {
        pushNotifications: true,
        emailNotifications: true
      }
    }
  },
  beforeMount() {
    this.loadSettings();
  },
  methods: {
    t: translate,
    goHome() {
      const user = this.$store.state.user;
      const groups = user?.groups || [];
      const hasAdmin = groups.some(g => {
        const name = typeof g === 'string' ? g : g.name;
        return name === 'admin' || name === 'superuser';
      });
      if (hasAdmin) {
        this.$router.push('/admin');
      } else {
        this.$router.push('/agent');
      }
    },
    loadSettings() {
      const savedSettings = localStorage.getItem('app_settings');
      if (savedSettings) {
        try {
          this.settings = { ...this.settings, ...JSON.parse(savedSettings) };
        } catch (e) {
          console.error('Erreur lors du chargement des paramètres:', e);
        }
      }
    },
    saveSettings() {
      localStorage.setItem('app_settings', JSON.stringify(this.settings));
      this.showTostMsg(this.t('adminSettings.settingsSaved'), 'success', 2000);
    },
    async viewProfile() {
      const user = this.active_user;
      const fullname = `${user?.first_name || ''} ${user?.last_name || ''}`.trim();
      const email = user?.email || user?.username || this.t('adminSettings.undefined');

      const alert = await alertController.create({
        header: this.t('adminSettings.myProfile'),
        message: `${this.t('adminSettings.nameLabel')} : ${fullname || this.t('adminSettings.undefined')}\n${this.t('adminSettings.emailLabel')} : ${email}`,
        buttons: [this.t('common.ok')]
      });
      await alert.present();
    },
    async changePassword() {
      const user = this.active_user;
      const email = user?.email || user?.username || null;

      if (!email) {
        const alert = await alertController.create({
          header: this.t('adminSettings.changePassword'),
          message: this.t('adminSettings.emailNotFound'),
          buttons: [this.t('common.ok')]
        });
        await alert.present();
        return;
      }

      const alert = await alertController.create({
        header: this.t('adminSettings.changePassword'),
        message: `${this.t('adminSettings.resetPasswordConfirmPrefix')}\n\n${email}\n\n${this.t('adminSettings.resetPasswordConfirmSuffix')}`,
        buttons: [
          {
            text: this.t('common.cancel'),
            role: 'cancel'
          },
          {
            text: this.t('common.confirm'),
            handler: () => {
              this.performSelfPasswordReset(email);
            }
          }
        ]
      });
      await alert.present();
    },
    async performSelfPasswordReset(email) {
      try {
        const res = await authService.resetPassword(email.trim());
        const statusMsg = res.data?.status || this.t('adminSettings.resetPasswordSent');
        const emailSent = res.data?.email_sent;

        if (emailSent === false) {
          this.showTostMsg(
            statusMsg ||
            this.t('adminSettings.resetPasswordEmailFailed'),
            "warning",
            10000
          );
        } else {
          this.showTostMsg(statusMsg, "success", 7000);
        }
      } catch (err) {
        // En cas d'erreur spécifique, on délègue à la gestion générique
        if (typeof this.errorOrRefresh === 'function') {
          this.errorOrRefresh(err, () => this.performSelfPasswordReset(email));
        } else {
          console.error('Erreur lors de la réinitialisation du mot de passe:', err);
          this.showTostMsg(
            this.t('adminSettings.resetPasswordError'),
            "danger",
            7000
          );
        }
      }
    },
    async clearCache() {
      const alert = await alertController.create({
        header: this.t('adminSettings.clearCache'),
        message: this.t('adminSettings.clearCacheConfirm'),
        buttons: [
          {
            text: this.t('common.cancel'),
            role: 'cancel'
          },
          {
            text: this.t('adminSettings.clearAction'),
            role: 'destructive',
            handler: () => {
              localStorage.removeItem('app_settings');
              this.showTostMsg(this.t('adminSettings.cacheCleared'), 'success', 2000);
            }
          }
        ]
      });
      await alert.present();
    },
    async logout() {
      const alert = await alertController.create({
        header: this.t('adminSettings.logout'),
        message: this.t('adminSettings.logoutConfirm'),
        buttons: [
          {
            text: this.t('common.cancel'),
            role: 'cancel'
          },
          {
            text: this.t('adminSettings.logout'),
            role: 'destructive',
            handler: () => {
              localStorage.removeItem('access_token');
              localStorage.removeItem('refresh_token');
              localStorage.removeItem('current_user');
              localStorage.removeItem('current_shop');
              this.$router.push('/login');
            }
          }
        ]
      });
      await alert.present();
    },
    async showHelp() {
      const alert = await alertController.create({
        header: this.t('adminSettings.help'),
        message: this.t('adminSettings.helpMessage'),
        buttons: [this.t('common.ok')]
      });
      await alert.present();
    },
    async showAbout() {
      const alert = await alertController.create({
        header: this.t('adminSettings.about'),
        message: this.t('adminSettings.aboutMessage'),
        buttons: [this.t('common.ok')]
      });
      await alert.present();
    }
  }
}
</script>

<style lang="scss" scoped>
ion-header {
  ion-toolbar {
    --background: white;
  }
}

ion-item {
  ion-label {
    h2 {
      font-size: 1.1rem;
      font-weight: 500;
    }
    p {
      margin-top: 5px;
      font-size: 0.9rem;
      font-weight: normal;
      color: var(--ion-color-medium);
    }
  }
}

ion-item-divider {
  --background: var(--ion-color-light);
  --color: var(--ion-color-dark);
  font-weight: 600;
  margin-top: 1rem;
}
</style>
