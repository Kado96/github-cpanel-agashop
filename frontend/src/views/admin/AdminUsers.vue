<!--
  * @file AdminUsers.vue
  * @description Page/Composant pour Admin Users.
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
            <span>{{ t('adminUsers.title') }}</span>
          </div>
        </ion-title>

        <ion-buttons slot="end">
          <ion-button @click="exportToExcel">
            <ion-icon color="light" size="large" :icon="downloadOutline"></ion-icon>
          </ion-button>
          <ion-button @click="fetchUsers">
            <ion-icon color="light" size="large" :icon="refreshCircleOutline"></ion-icon>
          </ion-button>
        </ion-buttons>
      </ion-toolbar>

      <!-- Barre de recherche globale -->
      <ion-toolbar color="primary" class="search-toolbar">
        <ion-searchbar
          v-model="searchKeyword"
          :placeholder="t('adminUsers.searchPlaceholder')"
          class="custom-searchbar"
          animated
          @ionClear="searchKeyword = ''"
        ></ion-searchbar>
      </ion-toolbar>
    </ion-header>
  
    <ion-content>
      <div class="admin-table-shell">
        <div class="table-summary">
          <div><strong>{{ filteredUsers.length }}</strong><span>{{ t('adminUsers.usersCount') }}</span></div>
          <div><strong>{{ activeUsersCount }}</strong><span>{{ t('adminUsers.activeCount') }}</span></div>
          <div><strong>{{ superUsersCount }}</strong><span>{{ t('adminUsers.superuserCount') }}</span></div>
        </div>
        <div class="responsive-table" v-if="filteredUsers.length">
          <table class="admin-table">
            <thead><tr><th>{{ t('adminUsers.colUser') }}</th><th>{{ t('adminUsers.colRole') }}</th><th>{{ t('adminUsers.colShops') }}</th><th>{{ t('adminUsers.colStatus') }}</th><th>{{ t('adminUsers.colActions') }}</th></tr></thead>
            <tbody>
              <tr v-for="user in filteredUsers" :key="user.id" @click="openUserActions(user)">
                <td><strong>{{ user.username || user.email }}</strong><small>{{ user.email || t('adminUsers.noEmail') }}</small></td>
                <td><span class="role-pill" :class="roleClass(user)">{{ roleLabel(user) }}</span></td>
                <td>{{ user.shops_count ?? 0 }}</td>
                <td><span class="status-pill" :class="user.is_active ? 'is-active' : 'is-inactive'">{{ user.is_active ? t('adminUsers.active') : t('adminUsers.inactive') }}</span></td>
                <td class="row-actions"><ion-button size="small" fill="clear" @click.stop="editUser(user)">{{ t('common.edit') }}</ion-button><ion-button size="small" color="danger" fill="clear" @click.stop="confirmDelete(user)">{{ t('common.delete') }}</ion-button></td>
              </tr>
            </tbody>
          </table>
        </div>
        <div class="empty-state" v-else>{{ t('adminUsers.noUsersFound') }}</div>
      </div>
    </ion-content>

    <ion-fab vertical="bottom" horizontal="end" slot="fixed" class="ion-margin users-fab">
      <ion-fab-button @click="openCreateModal" color="primary">
        <ion-icon :icon="addOutline"></ion-icon>
      </ion-fab-button>
    </ion-fab>
  </ion-page>
</template>

<script>
import { translate } from '../../i18n';
import {
  IonHeader,
  IonPage,
  IonToolbar,
  IonTitle,
  IonButtons,
  IonButton,
  IonIcon,
  IonContent,
  IonItem,
  IonItemSliding,
  IonItemOptions,
  IonItemOption,
  IonLabel,
  IonList,
  IonListHeader,
  IonAvatar,
  IonBadge,
  IonFab,
  IonFabButton,
  IonSearchbar,
  modalController,
  alertController,
  actionSheetController
} from '@ionic/vue';

import {
  arrowBackOutline,
  refreshCircleOutline,
  addOutline,
  createOutline,
  trashOutline,
  personOutline,
  personCircleOutline,
  downloadOutline
} from 'ionicons/icons';

import { usersService, accountsService } from '../../services/api';
import { defineAsyncComponent } from 'vue';
import mixins from '../../composables/mixins';
import { getXlsx } from '../../utils/xlsxLazy';
import { saveWorkbook } from '../../utils/exportExcel';

const UserForm = defineAsyncComponent(() => import('../../components/admin/UserForm.vue'));

/**
 * Composant AdminUsers
 * - Gère l'interface et la logique métier.
 */
export default {
  mixins: [mixins],
  components: {
    IonHeader,
    IonPage,
    IonToolbar,
    IonTitle,
    IonButtons,
    IonButton,
    IonIcon,
    IonContent,
    IonItem,
    IonItemSliding,
    IonItemOptions,
    IonItemOption,
    IonLabel,
    IonList,
    IonListHeader,
    IonAvatar,
    IonBadge,
    IonFab,
    IonFabButton,
    IonSearchbar
  },
  data() {
    return {
      arrowBackOutline,
      refreshCircleOutline,
      addOutline,
      createOutline,
      trashOutline,
      personOutline,
      personCircleOutline,
      downloadOutline,
      users: [],
      searchKeyword: ''
    }
  },
  computed: {
    activeUsersCount() {
      return (this.users || []).filter(user => user.is_active !== false).length;
    },
    superUsersCount() {
      return (this.users || []).filter(user => user.is_superuser).length;
    },
    roleLabel() {
      return (user) => {
        if (user.is_superuser) return 'Super administrateur';
        const groups = (user.groups || []).map(group => (typeof group === 'string' ? group : group.name) || '').filter(Boolean);
        return groups.length ? groups.join(', ') : 'Utilisateur';
      };
    },
    roleClass() {
      return (user) => user.is_superuser ? 'role-super' : ((user.groups || []).length ? 'role-user' : 'role-basic');
    },
    filteredUsers() {
      let list = this.users || [];
      if (this.searchKeyword && this.searchKeyword.trim() !== '') {
        const kw = this.searchKeyword.trim().toLowerCase();
        list = list.filter(u => {
          const name = `${u.first_name || ''} ${u.last_name || ''}`.toLowerCase();
          const email = (u.email || '').toLowerCase();
          const username = (u.username || '').toLowerCase();
          return name.includes(kw) || email.includes(kw) || username.includes(kw);
        });
      }
      return list;
    }
  },
  beforeMount() {
    this.fetchUsers();
  },
  ionViewWillEnter() {
    this.$store.commit('SET_HELP_CONTEXT', {
      title: 'Gestion des Collaborateurs',
      description: 'Cet écran est dédié à la gestion des comptes Agents et Administrateurs. Vous pouvez contrôler qui a accès aux fonctions avancées de la plateforme AgaShop.',
      elements: [
        { type: 'Identité', label: 'Badge Group', desc: 'Indique le niveau d\'accès (Agent, Admin ou Superuser).' },
        { type: 'Activité', label: 'Boutique(s)', desc: 'Affiche le nombre de boutiques rattachées à cet agent.' },
        { type: 'Option', label: 'Actions', desc: 'Glissez un utilisateur pour le modifier, voir son compte ou supprimer son accès.' }
      ],
      faq: [
        { question: 'Comment réinitialiser un mot de passe ?', answer: 'Cliquez sur l\'agent, puis choisissez "Compte" pour accéder à la gestion de ses identifiants.' },
        { question: 'Quelle est la différence entre Agent et Admin ?', answer: 'Un Agent gère les boutiques de terrain. Un Admin peut en plus modifier le catalogue maître et gérer d\'autres utilisateurs.' }
      ]
    });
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
    fetchUsers() {
      usersService.getAllUsers()
        .then((res) => {
          this.users = res.data.results || res.data || [];
        })
        .catch((err) => {
          this.errorOrRefresh(err, () => this.fetchUsers());
        });
    },
    async openCreateModal() {
      const modal = await modalController.create({
        component: UserForm,
        componentProps: { mode: 'create' }
      });
      modal.present();

      const { data, role } = await modal.onWillDismiss();
      if (role === 'confirm') {
        this.fetchUsers();
      }
    },
    async editUser(user) {
      const modal = await modalController.create({
        component: UserForm,
        componentProps: { mode: 'edit', user: user }
      });
      modal.present();

      const { data, role } = await modal.onWillDismiss();
      if (role === 'confirm') {
        this.fetchUsers();
      }
    },
    async openUserActions(user) {
      const sheet = await actionSheetController.create({
        header: user.email || user.username || 'Utilisateur',
        buttons: [
          {
            text: 'Modifier',
            icon: createOutline,
            handler: () => this.editUser(user)
          },
          {
            text: 'Supprimer',
            role: 'destructive',
            icon: trashOutline,
            handler: () => this.confirmDelete(user)
          },
          {
            text: 'Annuler',
            role: 'cancel'
          }
        ]
      });
      await sheet.present();
    },
    async viewAccount(user) {
      // Récupérer le compte associé à cet utilisateur
      accountsService.getAllAccounts()
        .then((res) => {
          const accounts = res.data.results || res.data || [];
          const account = accounts.find(acc => acc.user === user.id);
          if (account) {
            this.$router.push({ name: 'admin-accounts', query: { accountId: account.id } });
          } else {
            this.showTostMsg("Aucun compte associé à cet utilisateur.", "warning", 3000);
          }
        })
        .catch((err) => {
          this.errorOrRefresh(err);
        });
    },
    async confirmDelete(user) {
      const alert = await alertController.create({
        header: 'Confirmer la suppression',
        message: `Êtes-vous sûr de vouloir supprimer l'utilisateur "${user.username}" ? Cette action est irréversible.`,
        buttons: [
          {
            text: 'Annuler',
            role: 'cancel'
          },
          {
            text: 'Supprimer',
            role: 'destructive',
            handler: () => {
              this.deleteUser(user.id);
            }
          }
        ]
      });
      await alert.present();
    },
    async confirmResetPassword(user) {
      const alert = await alertController.create({
        header: 'Réinitialiser le mot de passe',
        message: `Voulez-vous générer un nouveau mot de passe pour l'utilisateur "${user.username}" ? Un e-mail lui sera envoyé avec le nouveau mot de passe.`,
        buttons: [
          {
            text: 'Annuler',
            role: 'cancel'
          },
          {
            text: 'Confirmer',
            handler: () => {
              this.resetPasswordForUser(user);
            }
          }
        ]
      });
      await alert.present();
    },
    resetPasswordForUser(user) {
      // Récupérer le compte associé à cet utilisateur
      accountsService.getAllAccounts()
        .then((res) => {
          const accounts = res.data.results || res.data || [];
          const account = accounts.find(acc => acc.user === user.id);

          if (!account) {
            this.showTostMsg("Aucun compte associé à cet utilisateur.", "warning", 3000);
            return;
          }

          accountsService.resetPasswordForAccount(account.id)
            .then((resp) => {
              const statusMsg = resp.data?.status || "Mot de passe réinitialisé avec succès.";
              const emailSent = resp.data?.email_sent;
              const newPassword = resp.data?.new_password;

              if (emailSent === false) {
                this.showTostMsg(
                  statusMsg ||
                  "Le mot de passe a été réinitialisé, mais l'envoi de l'e-mail a échoué. Contactez l'administrateur pour transmettre le nouveau mot de passe à l'utilisateur.",
                  "warning",
                  10000
                );
              } else {
                this.showTostMsg(statusMsg, "success", 7000);
              }

              // Afficher le nouveau mot de passe dans une alerte réservée à l'admin/agent
              if (newPassword) {
                alertController.create({
                  header: 'Nouveau mot de passe généré',
                  message: `Le nouveau mot de passe pour l'utilisateur "${user.username}" est :\n\n${newPassword}\n\nTransmettez-lui ce mot de passe de manière sécurisée.`,
                  buttons: ['OK']
                }).then(alert => alert.present());
              }
            })
            .catch((err) => {
              this.errorOrRefresh(err, () => this.resetPasswordForUser(user));
            });
        })
        .catch((err) => {
          this.errorOrRefresh(err);
        });
    },
    deleteUser(userId) {
      usersService.deleteUser(userId)
        .then(() => {
          this.showTostMsg('Utilisateur supprimé avec succès.', 'success', 3000);
          this.fetchUsers();
        })
        .catch((err) => {
          this.errorOrRefresh(err, () => this.deleteUser(userId));
        });
    },
    async exportToExcel() {
      const XLSX = await getXlsx();
      if (!this.filteredUsers || this.filteredUsers.length === 0) {
        this.showTostMsg("Aucun agent à exporter.", "warning", 3000);
        return;
      }

      const data = this.filteredUsers.map(u => ({
        "ID": u.id,
        "Nom Prénom": `${u.first_name || ''} ${u.last_name || ''}`.trim(),
        "Email": u.email || 'N/A',
        "Nom d'utilisateur": u.username || 'N/A',
        "Rôle": (u.groups || []).map(g => typeof g === 'string' ? g : g.name).join(', ') || 'N/A',
        "Superviseur": u.is_superuser ? 'Oui' : 'Non',
        "Boutiques gérées": u.shops_count || 0
      }));

      const ws = XLSX.utils.json_to_sheet(data);
      const wb = XLSX.utils.book_new();
      XLSX.utils.book_append_sheet(wb, ws, "Agents");
      await saveWorkbook(wb, `Agents_AgaShop_${new Date().toISOString().split('T')[0]}.xlsx`);

      this.showTostMsg("Liste exportée avec succès.", "success", 2000);
    }
  }
}
</script>

<style lang="scss" scoped>
ion-content {
  --background: #f8fafc;
}

.admin-table-shell { padding: 18px; }
.table-summary { display: flex; gap: 12px; margin-bottom: 14px; }
.table-summary > div { flex: 1; background: #fff; border-radius: 14px; padding: 12px 14px; box-shadow: 0 3px 12px rgba(15, 23, 42, .06); }
.table-summary strong, .table-summary span { display: block; }
.table-summary strong { font-size: 1.25rem; color: var(--ion-color-primary); }
.table-summary span { color: #64748b; font-size: .78rem; }
.responsive-table { overflow-x: auto; background: #fff; border-radius: 16px; box-shadow: 0 4px 18px rgba(15, 23, 42, .07); }
.admin-table { width: 100%; border-collapse: collapse; min-width: 720px; }
.admin-table th, .admin-table td { padding: 14px 16px; text-align: left; border-bottom: 1px solid #eef2f7; }
.admin-table th { background: #f8fafc; color: #475569; font-size: .76rem; text-transform: uppercase; letter-spacing: .04em; }
.admin-table tbody tr { cursor: pointer; transition: background .18s ease, transform .18s ease; }
.admin-table tbody tr:hover { background: #fff7ed; transform: translateX(2px); }
.admin-table td small { display: block; color: #64748b; margin-top: 3px; }
.role-pill, .status-pill { display: inline-flex; border-radius: 999px; padding: 4px 9px; font-size: .72rem; font-weight: 700; }
.role-super { color: #991b1b; background: #fee2e2; }
.role-user { color: #1d4ed8; background: #dbeafe; }
.role-basic { color: #475569; background: #e2e8f0; }
.is-active { color: #166534; background: #dcfce7; }
.is-inactive { color: #991b1b; background: #fee2e2; }
.row-actions { white-space: nowrap; }
.empty-state { background: #fff; border-radius: 14px; padding: 32px; text-align: center; color: #64748b; }

ion-avatar {
  background: #f1f5f9;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--ion-color-primary);
}

ion-badge {
  margin-right: 6px;
  margin-top: 4px;
}

ion-fab.users-fab {
  bottom: 72px;
}

// Styles du dashboard (pour cohérence avec ShopProducts)
.header-title-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  line-height: 1.2;
}

.search-toolbar {
  --padding-top: 0;
  --padding-bottom: 8px;
}

.custom-searchbar {
  --background: rgba(255, 255, 255, 0.15);
  --color: white;
  --placeholder-color: rgba(255, 255, 255, 0.6);
  --icon-color: white;
  --clear-button-color: white;
  --border-radius: 12px;
  padding: 0 16px;
  height: 44px;
}
</style>
