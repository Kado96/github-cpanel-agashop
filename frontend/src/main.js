import { createApp } from 'vue'
import App from './App.vue'
import router from './router';
import store from './store';

import { IonicVue } from '@ionic/vue';

/* Core CSS required for Ionic components to work properly */
import '@ionic/vue/css/core.css';

/* Basic CSS for apps built with Ionic */
import '@ionic/vue/css/normalize.css';
import '@ionic/vue/css/structure.css';
import '@ionic/vue/css/typography.css';

/* Optional CSS utils that can be commented out */
import '@ionic/vue/css/padding.css';
import '@ionic/vue/css/float-elements.css';
import '@ionic/vue/css/text-alignment.css';
import '@ionic/vue/css/text-transformation.css';
import '@ionic/vue/css/flex-utils.css';
import '@ionic/vue/css/display.css';

/**
 * Ionic Dark Mode
 * -----------------------------------------------------
 * For more info, please see:
 * https://ionicframework.com/docs/theming/dark-mode
 */

/* @import '@ionic/vue/css/palettes/dark.always.css'; */
/* @import '@ionic/vue/css/palettes/dark.class.css'; */
// import '@ionic/vue/css/palettes/dark.system.css';

/* Theme variables */
import './theme/variables.css';

import { axiosService, axiosOtp } from './plugins/axios'
import mixins from './composables/mixins';

window.axios = axiosService;
window.axiosOtp = axiosOtp;

const app = createApp(App)
  .use(IonicVue)
  .use(store)
  .mixin(mixins)
  .use(router);

router.isReady().then(() => {
  app.mount('#app');

  // Les éléments PWA (sélecteur de fichiers/caméra) ne sont pas nécessaires
  // pour afficher la première page. Leur chargement différé évite de bloquer
  // le premier rendu et les navigations initiales.
  const loadPwaElements = () => {
    import('@ionic/pwa-elements/loader')
      .then(({ defineCustomElements }) => defineCustomElements(window))
      .catch(() => undefined);
  };

  if (typeof window.requestIdleCallback === 'function') {
    window.requestIdleCallback(loadPwaElements, { timeout: 2000 });
  } else {
    window.setTimeout(loadPwaElements, 1000);
  }
});
