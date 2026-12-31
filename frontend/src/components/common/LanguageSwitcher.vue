<template>
  <label class="language-switcher" :aria-label="translate('login.chooseLanguage')">
    <span aria-hidden="true">🌐</span>
    <select :value="locale" @change="changeLanguage($event.target.value)">
      <option v-for="language in supportedLanguages" :key="language.code" :value="language.code">
        {{ language.label }}
      </option>
    </select>
  </label>
</template>

<script>
import { locale, setLanguage, supportedLanguages, translate } from '../../i18n'

export default {
  name: 'LanguageSwitcher',
  data: () => ({ supportedLanguages }),
  computed: {
    locale() {
      return locale.value
    },
  },
  methods: {
    translate,
    changeLanguage(language) {
      setLanguage(language)
    },
  },
}
</script>

<style scoped>
.language-switcher {
  position: fixed;
  bottom: max(12px, env(safe-area-inset-bottom));
  left: 10px;
  right: auto;
  z-index: 9000;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 7px;
  border: 1px solid rgba(148, 163, 184, .45);
  border-radius: 999px;
  background: rgba(255, 255, 255, .94);
  box-shadow: 0 2px 10px rgba(15, 23, 42, .12);
  font-size: .78rem;
}

.language-switcher select {
  max-width: 92px;
  border: 0;
  background: transparent;
  color: #172554;
  font-size: .78rem;
  outline: none;
}
</style>
