<template>
  <div
    class="notification-center-root relative inline-block text-left"
    :class="[{ 'notification-center-embedded': props.embedded }, bellThemeClass]"
    :style="bellPositionStyle"
  >
    <!-- Bouton Cloche de Notification (appui long pour déplacer) -->
    <button
      @pointerdown="onPointerDown"
      @pointermove="onPointerMove"
      @pointerup="onPointerUp"
      @pointercancel="onPointerUp"
      :title="canUseNotifications ? translate('notifications.title') : translate('notifications.premiumRequired')"
      class="notif-bell-btn"
      :aria-label="translate('notifications.title')"
    >
      <svg
        class="w-6 h-6"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="2"
          d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"
        />
      </svg>
      <!-- Badge non lu -->
      <span
        v-if="unreadCount > 0"
        class="absolute top-1 right-1 inline-flex items-center justify-center px-1.5 py-0.5 text-xs font-bold leading-none text-white transform translate-x-1/4 -translate-y-1/4 bg-red-600 rounded-full"
      >
        {{ unreadCount }}
      </span>
    </button>

    <!-- Overlay sombre + Popup des Notifications -->
    <div v-if="isOpen" class="notif-backdrop" @click.self="isOpen = false">
      <div class="notif-popup" role="dialog" aria-modal="true">
        <div class="notif-header">
          <h3 class="notif-title">
            {{ translate('notifications.title') }}
          </h3>
          <div class="notif-header-actions">
            <button
              v-if="unreadCount > 0"
              @click="markAllAsRead"
              class="notif-mark-all"
            >
              {{ translate('notifications.markAll') }}
            </button>
            <button @click="isOpen = false" class="notif-close" aria-label="Fermer">✕</button>
          </div>
        </div>

        <div v-if="!canUseNotifications" class="notif-empty">
          <strong>{{ translate('notifications.premiumTitle') }}</strong>
          <p>{{ translate('notifications.premiumRequired') }}</p>
        </div>

        <div v-if="canUseNotifications" class="notif-channels">
          <p class="notif-section-label">{{ translate('notifications.channels') }}</p>
          <label v-for="channel in preferenceChannels" :key="channel.key" class="notif-channel-row">
            <span>
              {{ translate(channel.labelKey) }}
              <small v-if="channel.disabled" class="notif-soon">{{ translate('notifications.comingSoon') }}</small>
            </span>
            <input type="checkbox" :checked="preferences[channel.key]" :disabled="channel.disabled" @change="updatePreference(channel.key, $event.target.checked)" />
          </label>
        </div>

        <div v-if="canUseNotifications" class="notif-list">
          <div
            v-for="item in notifications"
            :key="item.id"
            @click="handleNotification(item)"
            :class="['notif-item', !item.is_read ? 'notif-item-unread' : '']"
          >
            <div class="notif-item-top">
              <span class="notif-badge">{{ getTypeLabel(item.notification_type) }}</span>
              <span class="notif-date">{{ formatDate(item.created_at) }}</span>
            </div>
            <h4 class="notif-item-title">{{ item.title }}</h4>
            <p class="notif-item-msg">{{ item.message }}</p>
          </div>

          <div v-if="notifications.length === 0" class="notif-empty">
            {{ translate('notifications.empty') }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useStore } from 'vuex'
import { axiosService } from '../plugins/axios'
import { accountsService } from '../services/api/accounts'
import { translate } from '../i18n'

const isOpen = ref(false)
const bellPos = ref(null)
const isDragging = ref(false)
let dragStartX = 0
let dragStartY = 0
let dragOriginX = 0
let dragOriginY = 0
let dragMoved = false

const bellPositionStyle = computed(() => {
  if (!bellPos.value) return {}
  return {
    left: `${bellPos.value.x}px`,
    top: `${bellPos.value.y}px`,
    right: 'auto',
    bottom: 'auto',
  }
})

const onPointerDown = (e) => {
  isDragging.value = true
  dragMoved = false
  dragStartX = e.clientX
  dragStartY = e.clientY
  const rect = e.currentTarget.getBoundingClientRect()
  dragOriginX = rect.left
  dragOriginY = rect.top
  e.currentTarget.setPointerCapture?.(e.pointerId)
}

const onPointerMove = (e) => {
  if (!isDragging.value) return
  const dx = e.clientX - dragStartX
  const dy = e.clientY - dragStartY
  if (Math.abs(dx) > 6 || Math.abs(dy) > 6) {
    dragMoved = true
  }
  if (!dragMoved) return
  const maxX = window.innerWidth - 48
  const maxY = window.innerHeight - 48
  const nextX = Math.max(8, Math.min(maxX, dragOriginX + dx))
  const nextY = Math.max(8, Math.min(maxY, dragOriginY + dy))
  bellPos.value = { x: Math.round(nextX), y: Math.round(nextY) }
}

const onPointerUp = (e) => {
  if (!isDragging.value) return
  isDragging.value = false
  e.currentTarget.releasePointerCapture?.(e.pointerId)
  if (dragMoved) {
    // Ouverture du popup à l'endroit où la cloche a été déposée
    isOpen.value = true
    if (canUseNotifications.value) fetchNotifications()
  } else if (bellPos.value) {
    // Clic simple quand la cloche a été déplacée -> retour à sa place d'origine
    bellPos.value = null
  } else {
    toggleDropdown()
  }
}
const props = defineProps({
  embedded: { type: Boolean, default: false }
})
const notifications = ref([])
const preferences = ref({
  notification_internal_enabled: true,
  notification_email_enabled: true,
  notification_sms_enabled: true
})
const preferenceChannels = [
  { key: 'notification_internal_enabled', labelKey: 'notifications.app' },
  { key: 'notification_email_enabled', labelKey: 'notifications.email', disabled: true },
  { key: 'notification_sms_enabled', labelKey: 'notifications.sms', disabled: true }
]
const router = useRouter()
const store = useStore()
let refreshTimer = null

const bellThemeClass = computed(() => {
  const routeName = router.currentRoute.value?.name || ''
  if (['shop', 'home', 'admin-home', 'agent-home'].includes(routeName)) {
    return 'bell-theme-contrast-dark'
  }
  return 'bell-theme-contrast-orange'
})

const unreadCount = computed(() => {
  return notifications.value.filter(n => !n.is_read).length
})

const canUseNotifications = computed(() => {
  const user = store.state.user || {}
  // L'abonnement n'est pas encore la source de vérité du produit. Les
  // notifications internes restent donc accessibles à tout compte connecté;
  // le Premium pourra limiter plus tard les canaux email/SMS.
  return Boolean(user.id || user.username || user.phone_number)
})

const toggleDropdown = () => {
  isOpen.value = !isOpen.value
  if (isOpen.value && canUseNotifications.value) {
    fetchNotifications()
  }
}

const fetchNotifications = async () => {
  try {
    const res = await axiosService.get('/shops/notifications/')
    notifications.value = res.data.results || res.data
  } catch (err) {
    console.error('Erreur chargement notifications:', err)
  }
  try {
    const response = await accountsService.getNotificationPreferences()
    preferences.value = { ...preferences.value, ...(response.data || {}) }
  } catch (err) {
    console.warn('Préférences de notification indisponibles:', err)
  }
}

const updatePreference = async (key, value) => {
  const previous = preferences.value[key]
  preferences.value[key] = value
  try {
    const response = await accountsService.updateNotificationPreferences({ [key]: value })
    preferences.value = { ...preferences.value, ...(response.data || {}) }
  } catch (err) {
    preferences.value[key] = previous
    console.error('Erreur mise à jour préférence:', err)
  }
}

const markAsRead = async (item) => {
  if (item.is_read) return
  try {
    await axiosService.post(`/shops/notifications/${item.id}/mark_as_read/`)
    item.is_read = true
  } catch (err) {
    console.error('Erreur mark_as_read:', err)
  }
}

const handleNotification = async (item) => {
  await markAsRead(item)
  if (item.notification_type === 'WARNING' && item.shop) {
    router.push({ path: '/admin/shops', query: { shop: item.shop } })
  }
}

const markAllAsRead = async () => {
  try {
    await axiosService.post('/shops/notifications/mark_all_as_read/')
    notifications.value.forEach(n => (n.is_read = true))
  } catch (err) {
    console.error('Erreur mark_all_as_read:', err)
  }
}

const getTypeLabel = (type) => {
  switch (type) {
    case 'CONTROL_DONE': return translate('notifications.control')
    case 'SUBSCRIPTION_ACTIVATED': return translate('notifications.subscription')
    case 'SUBSCRIPTION_EXPIRED': return translate('notifications.expiration')
    case 'WARNING': return translate('notifications.alert')
    default: return translate('notifications.system')
  }
}

const getTypeBadgeClass = (type) => {
  switch (type) {
    case 'CONTROL_DONE': return 'bg-purple-100 text-purple-800'
    case 'SUBSCRIPTION_ACTIVATED': return 'bg-green-100 text-green-800'
    case 'SUBSCRIPTION_EXPIRED': return 'bg-red-100 text-red-800'
    case 'WARNING': return 'bg-yellow-100 text-yellow-800'
    default: return 'bg-blue-100 text-blue-800'
  }
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return d.toLocaleDateString('fr-FR', { hour: '2-digit', minute: '2-digit' })
}

const updateAppBadge = (count) => {
  if (typeof navigator === 'undefined') return
  if (count > 0 && typeof navigator.setAppBadge === 'function') {
    navigator.setAppBadge(count).catch(() => {})
  } else if (count === 0 && typeof navigator.clearAppBadge === 'function') {
    navigator.clearAppBadge().catch(() => {})
  }
}

watch(unreadCount, updateAppBadge, { immediate: true })

onMounted(() => {
  if (canUseNotifications.value) fetchNotifications()
  refreshTimer = window.setInterval(() => {
    if (canUseNotifications.value) fetchNotifications()
  }, 60000)
})

onBeforeUnmount(() => {
  if (refreshTimer) window.clearInterval(refreshTimer)
})
</script>

<style scoped>
.notification-center-root {
  position: fixed;
  top: calc(env(safe-area-inset-top, 0px) + 64px);
  right: 12px;
  z-index: 10010;
}

.notification-center-root > button {
  width: 40px;
  height: 40px;
  padding: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 9999px;
  border: 2px solid #ea580c;
  color: #ea580c;
  background: rgba(255, 255, 255, 0.94);
  backdrop-filter: blur(6px);
  box-shadow: 0 3px 10px rgba(15, 23, 42, 0.22);
  cursor: pointer;
}

.notification-center-root.bell-theme-contrast-dark > button {
  border-color: #0f172a;
  color: #0f172a;
  background: rgba(255, 255, 255, 0.95);
}

.notification-center-root.bell-theme-contrast-dark > button:hover {
  background: #e2e8f0;
}

.notification-center-root.bell-theme-contrast-orange > button {
  border-color: #ea580c;
  color: #ffffff;
  background: #ea580c;
}

.notification-center-root.bell-theme-contrast-orange > button:hover {
  background: #c2410c;
}

.notification-center-root > button svg {
  width: 22px;
  height: 22px;
  display: block;
}

.notif-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(2, 6, 23, 0.82);
  backdrop-filter: blur(4px);
  z-index: 10020;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
}

.notif-bell-btn {
  touch-action: none;
  user-select: none;
}

.notif-popup {
  width: min(92vw, 400px);
  max-height: 75vh;
  background: #0f172a;
  color: #f8fafc;
  border: 1px solid #334155;
  border-radius: 16px;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.6);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.notif-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 16px;
  background: #1e293b;
  border-bottom: 1px solid #334155;
}

.notif-title {
  margin: 0;
  font-size: 15px;
  font-weight: 700;
  color: #ffffff;
}

.notif-header-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.notif-mark-all {
  background: transparent;
  border: none;
  color: #fb923c;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

.notif-close {
  width: 28px;
  height: 28px;
  border-radius: 9999px;
  border: 1px solid #475569;
  background: #0f172a;
  color: #f8fafc;
  font-size: 13px;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.notif-channels {
  padding: 12px 16px;
  border-bottom: 1px solid #334155;
  background: #0f172a;
}

.notif-section-label {
  margin: 0 0 8px 0;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: #94a3b8;
}

.notif-channel-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 0;
  font-size: 13px;
  color: #e2e8f0;
}

.notif-soon {
  margin-left: 6px;
  font-size: 11px;
  color: #94a3b8;
}

.notif-list {
  overflow-y: auto;
  flex: 1;
}

.notif-item {
  padding: 12px 16px;
  border-bottom: 1px solid #1e293b;
  cursor: pointer;
}

.notif-item:hover {
  background: #1e293b;
}

.notif-item-unread {
  background: rgba(234, 88, 12, 0.14);
}

.notif-item-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 4px;
}

.notif-badge {
  font-size: 11px;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: 9999px;
  background: #ea580c;
  color: #ffffff;
}

.notif-date {
  font-size: 11px;
  color: #94a3b8;
}

.notif-item-title {
  margin: 2px 0;
  font-size: 13px;
  font-weight: 600;
  color: #ffffff;
}

.notif-item-msg {
  margin: 0;
  font-size: 12px;
  color: #cbd5e1;
}

.notif-empty {
  padding: 24px 16px;
  text-align: center;
  font-size: 13px;
  color: #cbd5e1;
}

.notification-center-embedded {
  position: static;
  display: contents;
}

.notification-center-embedded > button {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #ffffff;
  background: #c2410c;
}

@media (max-width: 480px) {
  .notification-center-root {
    right: 8px;
    top: calc(env(safe-area-inset-top, 0px) + 8px);
  }
}
</style>
