<template>
  <ion-app>
    <LanguageSwitcher />
    <!-- Les transitions Ionic peuvent bloquer plusieurs secondes lorsque la
         page suivante monte une grande liste. La navigation reste native,
         mais sans animation coûteuse sur les écrans de données. -->
    <ion-router-outlet :key="currentLocale" :animated="false" />
    <!-- Couche globale après le routeur pour rester visible au-dessus de chaque page. -->
    <NotificationCenter v-if="showGlobalNotificationCenter" />
    <ContextualHelpBot />
  </ion-app>
</template>

<script >
import { IonApp, IonRouterOutlet, useIonRouter, useBackButton } from '@ionic/vue';
import { App } from '@capacitor/app';
import { SplashScreen } from '@capacitor/splash-screen';
import ContextualHelpBot from '@/components/common/ContextualHelpBot.vue';
import LanguageSwitcher from '@/components/common/LanguageSwitcher.vue';
import NotificationCenter from '@/components/NotificationCenter.vue';
import { locale } from '@/i18n';

export default{
 setup() {
    const ionRouter = useIonRouter();
    useBackButton(-1, () => {
      if (!ionRouter.canGoBack()) {
        App.exitApp();
      }
    });
  },
  components:{
    IonApp, IonRouterOutlet, ContextualHelpBot, LanguageSwitcher, NotificationCenter
  },
  computed: {
    currentLocale() {
      return locale.value
    },
    showGlobalNotificationCenter() {
      return true
    },
  },
  watch:{
    "$store.state.user":{
      deep:true,
      handler(new_val){
        if(new_val){
          localStorage.setItem('user', JSON.stringify(new_val));
        } else {
          localStorage.removeItem('user')
        }
      }
    },
    "$store.state.otp_user":{
      deep:true,
      handler(new_val){
        if(new_val){
          localStorage.setItem('otp_user', JSON.stringify(new_val));
        } else {
          localStorage.removeItem('otp_user')
        }
      }
    },
  },
  mounted(){
    console.log("app")
    // Hide splash screen explicitly after Vue app is ready
    SplashScreen.hide().catch(console.error);
    var otp_user = JSON.parse(localStorage.getItem('otp_user'));
    if(otp_user) {
      this.$store.state.otp_user = otp_user;
    }
    var user = JSON.parse(localStorage.getItem('user'));
    if(user) {
      this.$store.state.user = user;
    }
    var shop = JSON.parse(localStorage.getItem('current_shop'));
    if(shop) {
      this.$store.state.shop = shop;
    }
      
  }
}
</script>
