<template>
  <aside id="app-sidebar" class="sidebar" :class="{ collapsed }">
    <div class="brand">
      <div class="brand-mark" aria-hidden="true">CC</div>
      <div class="brand-text">
        <span class="brand-name">{{ t('nav.companyName') }}</span>
        <span class="brand-subtitle">{{ t('nav.subtitle') }}</span>
      </div>
    </div>

    <button
      type="button"
      class="collapse-toggle"
      aria-controls="app-sidebar"
      :aria-expanded="!collapsed"
      :aria-label="collapsed ? t('nav.expandSidebar') : t('nav.collapseSidebar')"
      :title="collapsed ? t('nav.expandSidebar') : t('nav.collapseSidebar')"
      @click="toggle"
    >
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M15 18l-6-6 6-6" />
      </svg>
    </button>

    <nav class="sidebar-nav">
      <router-link
        v-for="item in navItems"
        :key="item.to"
        :to="item.to"
        class="nav-item"
        :title="collapsed ? labelOf(item) : null"
        :exact-active-class="item.to === '/' ? 'active' : ''"
        :active-class="item.to === '/' ? '' : 'active'"
      >
        <svg
          class="nav-icon"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="1.75"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path v-for="(d, i) in icons[item.icon]" :key="i" :d="d" />
        </svg>
        <span class="nav-label">{{ labelOf(item) }}</span>
      </router-link>
    </nav>

    <div class="sidebar-footer">
      <LanguageSwitcher />
      <ProfileMenu
        @show-profile-details="emit('show-profile-details')"
        @show-tasks="emit('show-tasks')"
      />
    </div>
  </aside>
</template>

<script setup>
import { useI18n } from '../composables/useI18n'
import LanguageSwitcher from './LanguageSwitcher.vue'
import ProfileMenu from './ProfileMenu.vue'
import { useSidebar } from '../composables/useSidebar'

const emit = defineEmits(['show-profile-details', 'show-tasks'])
const { t } = useI18n()
const { collapsed, toggle } = useSidebar()

// Ajouter une page = ajouter une ligne ici (et sa route dans main.js)
const navItems = [
  { to: '/', labelKey: 'nav.overview', icon: 'overview' },
  { to: '/inventory', labelKey: 'nav.inventory', icon: 'inventory' },
  { to: '/orders', labelKey: 'nav.orders', icon: 'orders' },
  { to: '/spending', labelKey: 'nav.finance', icon: 'finance' },
  { to: '/demand', labelKey: 'nav.demandForecast', icon: 'demand' },
  { to: '/restocking', labelKey: 'nav.restocking', icon: 'restocking' },
  { to: '/reports', label: 'Reports', icon: 'reports' }
]

const labelOf = (item) => (item.labelKey ? t(item.labelKey) : item.label)

const icons = {
  overview: ['M3 3h7v9H3z', 'M14 3h7v5h-7z', 'M14 12h7v9h-7z', 'M3 16h7v5H3z'],
  inventory: ['M21 8l-9-5-9 5 9 5 9-5z', 'M3 8v8l9 5 9-5V8', 'M12 13v8'],
  orders: ['M9 4h6a1 1 0 0 1 1 1v1H8V5a1 1 0 0 1 1-1z', 'M16 5h2a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1h2', 'M9 12h6', 'M9 16h4'],
  finance: ['M12 2v20', 'M17 6H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6'],
  demand: ['M3 17l6-6 4 4 8-8', 'M15 7h6v6'],
  restocking: ['M1 4h14v12H1z', 'M15 9h4l3 3v4h-7', 'M5.5 19a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3z', 'M18.5 19a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3z'],
  reports: ['M4 20V10', 'M10 20V4', 'M16 20v-7', 'M22 20H2']
}
</script>

<style scoped>
.sidebar {
  width: var(--sidebar-width);
  transition: width 0.2s ease-out;
  position: sticky;
  top: 0;
  z-index: 100; /* au-dessus de la FilterBar (90), sous les modales */
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--color-sidebar);
  color: var(--color-sidebar-text);
  border-right: 1px solid #1e293b;
}

.brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-5) var(--space-5) var(--space-6);
}

.brand-mark {
  flex-shrink: 0;
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-md);
  background: var(--color-accent);
  color: #fff;
  font-weight: 700;
  font-size: 0.813rem;
}

.brand-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.brand-name {
  color: #fff;
  font-weight: 600;
  font-size: 0.938rem;
  white-space: nowrap;
}

.brand-subtitle {
  color: #64748b;
  font-size: 0.75rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-nav {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  padding: 0 var(--space-3);
  overflow-y: auto;
}

.nav-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: 10px var(--space-3);
  border-radius: var(--radius-sm);
  color: var(--color-sidebar-text);
  text-decoration: none;
  font-size: 0.875rem;
  font-weight: 500;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.nav-item:hover {
  background: #1e293b;
  color: #e2e8f0;
}

.nav-item:focus-visible {
  outline: 2px solid var(--color-accent);
  outline-offset: 2px;
}

.nav-item.active {
  background: rgba(37, 99, 235, 0.16);
  color: #fff;
}

.nav-item.active::before {
  content: '';
  position: absolute;
  left: calc(-1 * var(--space-3));
  top: 8px;
  bottom: 8px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--color-accent);
}

.nav-icon {
  flex-shrink: 0;
  width: 20px;
  height: 20px;
}

.nav-label {
  white-space: nowrap;
}

.collapse-toggle {
  position: absolute;
  top: 26px;
  right: -12px;
  z-index: 10;
  width: 24px;
  height: 24px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  border: 1px solid var(--color-border);
  background: var(--color-surface);
  color: var(--color-text-muted);
  box-shadow: var(--shadow-card);
  cursor: pointer;
}

.collapse-toggle:hover {
  color: var(--color-text);
}

.collapse-toggle:focus-visible {
  outline: 2px solid var(--color-accent);
  outline-offset: 2px;
}

.collapse-toggle svg {
  width: 14px;
  height: 14px;
  transition: transform 0.2s ease-out;
}

.sidebar-footer {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding: var(--space-4) var(--space-3);
  border-top: 1px solid #1e293b;
}

/* Mode icônes : les libellés restent dans le DOM pour les lecteurs d'écran */
.sidebar.collapsed {
  width: var(--sidebar-width-collapsed);
}

.collapsed .collapse-toggle svg {
  transform: rotate(180deg);
}

.collapsed .brand {
  padding-left: 18px;
  padding-right: 18px;
}

.collapsed .brand-text,
.collapsed .nav-label {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
}

.collapsed .nav-item {
  justify-content: center;
  padding-left: 0;
  padding-right: 0;
}

.collapsed .sidebar-footer :deep(.language-label),
.collapsed .sidebar-footer :deep(.profile-name),
.collapsed .sidebar-footer :deep(.chevron) {
  display: none;
}

.collapsed .sidebar-footer :deep(.language-button),
.collapsed .sidebar-footer :deep(.profile-button) {
  justify-content: center;
}

@media (prefers-reduced-motion: reduce) {
  .sidebar,
  .collapse-toggle svg {
    transition: none;
  }
}
</style>
