<template>
  <div class="owner-layout">
    <div class="notifications-container">
      <NotificationToast
        v-for="item in notifications"
        :key="item.id"
        :message="item.message"
        :type="item.type"
        @close="remove(item.id)"
      />
    </div>

    <nav class="owner-layout__main-nav">
      <NuxtLink to="/owner/dashboard" class="owner-layout__brand" aria-label="Логотип владельца">
        <span class="owner-layout__logo">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M3.5 20.5V9l6.5-4.5L16.5 9v11.5H3.5z" />
            <path d="M9.25 20.5v-5h1.75v5" />
            <path d="M18.5 18.5c1.5 0 2.75-.55 2.75-2.25 0-2.2-2.1-4.55-4.5-6.2v8.1c.55.22 1.15.35 1.75.35z" />
            <path d="M2.5 21.5h19" />
          </svg>
        </span>
      </NuxtLink>

      <div class="owner-layout__main-links">
        <NuxtLink
          v-for="item in mainMenu"
          :key="item.to"
          :to="item.to"
          class="owner-layout__main-link"
          :class="{ 'owner-layout__main-link--active': isMainActive(item.to) }"
        >
          {{ item.label }}
        </NuxtLink>
      </div>

      <div class="owner-layout__main-spacer" />
    </nav>

    <div class="owner-layout__workspace">
      <aside class="owner-layout__submenu">
        <div class="owner-layout__submenu-head">
          <Transition name="submenu-title" mode="out-in">
            <h2 :key="submenuTitle">{{ submenuTitle }}</h2>
          </Transition>
        </div>

        <Transition name="submenu-panel" mode="out-in">
          <div :key="currentSection" class="owner-layout__submenu-links">
            <NuxtLink
              v-for="item in sideMenu"
              :key="item.to"
              :to="item.to"
              class="owner-layout__submenu-link"
              :class="{ 'owner-layout__submenu-link--active': isActive(item.to) }"
            >
              <span class="owner-layout__submenu-icon" />
              <span>{{ item.label }}</span>
            </NuxtLink>
          </div>
        </Transition>

        <footer class="owner-layout__submenu-footer">
          <p>© 2026 Все права защищены</p>
          <div class="owner-layout__submenu-docs">
            <span>Пользовательское соглашение</span>
            <span>Политика конфиденциальности</span>
            <span>Соглашение о рекламе</span>
            <span>Публичная оферта</span>
          </div>
        </footer>
      </aside>

      <section class="owner-layout__content">
        <header class="owner-header">
          <div class="owner-header__search-wrap" :class="{ 'owner-header__search-wrap--expanded': searchWrapExpanded }">
            <label class="owner-header__search">
              <span class="owner-header__search-icon">
                <svg viewBox="0 0 24 24" fill="none">
                  <circle cx="11" cy="11" r="7" />
                  <path d="M20 20l-4-4" />
                </svg>
              </span>
              <input
                v-model.trim="searchQuery"
                type="text"
                name="ownerSearch"
                placeholder="Поиск по разделу"
                aria-label="Поиск"
                autocomplete="off"
                autocapitalize="off"
                autocorrect="off"
                spellcheck="false"
                @focus="searchFocused = true"
                @blur="searchFocused = false"
                @keydown.enter.prevent="submitSearch"
              >
            </label>
            <Transition name="search-button">
              <button
                v-if="showFindButton"
                type="button"
                class="owner-header__find-btn"
                @click="submitSearch"
              >
                Найти
              </button>
            </Transition>
          </div>

          <div class="owner-header__meta" :class="{ 'owner-header__meta--hidden': headerMetaHidden }">
            <div class="owner-header__meta-item">
              <span class="owner-header__meta-icon">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M4 8h16v9a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V8z" />
                  <path d="M16 12h4v3h-4z" />
                  <path d="M7 8V6a2 2 0 0 1 2-2h8" />
                </svg>
              </span>
              <span class="owner-header__meta-text">124 560 ₽</span>
            </div>

            <div class="owner-header__meta-item">
              <span class="owner-header__meta-icon">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M12 3l7 3v6c0 4.42-2.94 7.91-7 9-4.06-1.09-7-4.58-7-9V6l7-3z" />
                  <path d="M9.5 11.5h5M9.5 14.5h5" />
                </svg>
              </span>
              <span class="owner-header__meta-text">Бизнес тариф</span>
            </div>

            <div class="owner-header__meta-item">
              <span class="owner-header__meta-icon">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M7 4v3M17 4v3M4 9h16M6 6h12a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2z" />
                  <path d="M9 14h6" />
                </svg>
              </span>
              <span class="owner-header__meta-text">38 аренд</span>
            </div>
          </div>

          <div ref="menuRoot" class="owner-header__profile">
            <button
              type="button"
              class="owner-header__avatar-btn"
              @click="menuOpen = !menuOpen"
            >
              <span class="owner-header__avatar">{{ userInitials }}</span>
            </button>
            <Transition name="owner-dropdown">
              <div v-if="menuOpen" class="owner-header__dropdown">
                <NuxtLink to="/owner/account" class="owner-header__dropdown-item" @click="menuOpen = false">
                  Личный кабинет
                </NuxtLink>
                <NuxtLink to="/owner/settings" class="owner-header__dropdown-item" @click="menuOpen = false">
                  Настройки
                </NuxtLink>
                <NuxtLink to="/owner/analytics" class="owner-header__dropdown-item" @click="menuOpen = false">
                  Аналитика
                </NuxtLink>
                <button type="button" class="owner-header__dropdown-item owner-header__dropdown-item--danger" @click="logout">
                  Выйти
                </button>
              </div>
            </Transition>
          </div>
        </header>

        <main class="owner-layout__page">
          <slot />
        </main>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { clearAuthSession, getAuthRole, getAuthToken } from '~/services/authService'

type SideMenuItem = { label: string; to: string }
type SideSection = 'dashboard' | 'listings' | 'bookings' | 'finance' | 'account'

const router = useRouter()
const route = useRoute()
const { notifications, remove, push: notify } = useNotifications()

const searchQuery = ref('')
const searchFocused = ref(false)
const menuOpen = ref(false)
const menuRoot = ref<HTMLElement | null>(null)

const mainMenu = [
  { label: 'Главная', to: '/owner/dashboard' },
  { label: 'Объекты', to: '/owner/listings' },
  { label: 'Бронирования', to: '/owner/bookings' },
  { label: 'Финансы', to: '/owner/finance' },
]

const sideMenuBySection: Record<SideSection, SideMenuItem[]> = {
  dashboard: [
    { label: 'Сводка', to: '/owner/dashboard' },
    { label: 'Аналитика', to: '/owner/analytics' },
    { label: 'Профиль компании', to: '/owner/profile' },
  ],
  listings: [
    { label: 'Каталог объектов', to: '/owner/listings' },
    { label: 'Единицы инвентаря', to: '/owner/listings/units' },
    { label: 'Филиалы', to: '/owner/listings/branches' },
    { label: 'Параметры категорий', to: '/owner/listings/categories' },
  ],
  bookings: [
    { label: 'Все брони', to: '/owner/bookings' },
    { label: 'Календарь', to: '/owner/bookings/calendar' },
    { label: 'Слоты', to: '/owner/bookings/slots' },
    { label: 'Сотрудники точки', to: '/owner/bookings/staff' },
    { label: 'Клиенты', to: '/owner/bookings/clients' },
  ],
  finance: [
    { label: 'Платежи', to: '/owner/finance' },
    { label: 'Подписка и тарифы', to: '/owner/finance/subscription' },
    { label: 'Комиссии платформы', to: '/owner/finance/commissions' },
    { label: 'Документы', to: '/owner/finance/documents' },
  ],
  account: [
    { label: 'Личный кабинет', to: '/owner/account' },
    { label: 'Профиль', to: '/owner/profile' },
    { label: 'Настройка', to: '/owner/settings' },
    { label: 'Подписка', to: '/owner/subscription' },
  ],
}

const sideSectionTitles: Record<SideSection, string> = {
  dashboard: 'Главная',
  listings: 'Объекты',
  bookings: 'Бронирования',
  finance: 'Финансы',
  account: 'Личный кабинет',
}

const userInitials = computed(() => 'ВЛ')
const searchWrapExpanded = ref(false)
const headerMetaHidden = ref(false)
const showFindButton = ref(false)
const isSearchTriggered = computed(() => searchFocused.value || searchQuery.value.length > 0)

let hideMetaTimer: ReturnType<typeof setTimeout> | null = null
let shrinkSearchTimer: ReturnType<typeof setTimeout> | null = null
let showFindButtonTimer: ReturnType<typeof setTimeout> | null = null

const currentSection = computed<SideSection>(() => {
  if (route.path.startsWith('/owner/listings')) return 'listings'
  if (route.path.startsWith('/owner/bookings')) return 'bookings'
  if (route.path.startsWith('/owner/finance')) return 'finance'
  if (
    route.path.startsWith('/owner/account')
    || route.path.startsWith('/owner/profile')
    || route.path.startsWith('/owner/settings')
    || route.path.startsWith('/owner/analytics')
    || route.path.startsWith('/owner/subscription')
  ) return 'account'
  return 'dashboard'
})

const sideMenu = computed(() => sideMenuBySection[currentSection.value])
const submenuTitle = computed(() => {
  const path = route.path

  if (path.startsWith('/owner/listings/units')) return 'Инвентарь'
  if (path.startsWith('/owner/listings/branches')) return 'Филиалы'
  if (path.startsWith('/owner/listings/categories')) return 'Категории'
  if (path.startsWith('/owner/listings')) return 'Объекты'

  if (path.startsWith('/owner/bookings/calendar')) return 'Календарь'
  if (path.startsWith('/owner/bookings/slots')) return 'Слоты'
  if (path.startsWith('/owner/bookings/staff')) return 'Сотрудники'
  if (path.startsWith('/owner/bookings/clients')) return 'Клиенты'
  if (path.startsWith('/owner/bookings')) return 'Брони'

  if (path.startsWith('/owner/finance/subscription')) return 'Подписка'
  if (path.startsWith('/owner/finance/commissions')) return 'Комиссии'
  if (path.startsWith('/owner/finance/documents')) return 'Документы'
  if (path.startsWith('/owner/finance')) return 'Финансы'

  if (path.startsWith('/owner/account')) return 'Кабинет'
  if (path.startsWith('/owner/profile')) return 'Профиль'
  if (path.startsWith('/owner/settings')) return 'Настройки'
  if (path.startsWith('/owner/analytics')) return 'Аналитика'
  if (path.startsWith('/owner/subscription')) return 'Подписка'

  return sideSectionTitles[currentSection.value]
})

function isActive(target: string) {
  return route.path === target || route.path.startsWith(`${target}/`)
}

function isMainActive(target: string) {
  if (target === '/owner/dashboard') {
    return route.path === '/owner/dashboard'
      || route.path.startsWith('/owner/account')
      || route.path.startsWith('/owner/profile')
      || route.path.startsWith('/owner/settings')
      || route.path.startsWith('/owner/analytics')
      || route.path.startsWith('/owner/subscription')
  }
  return route.path === target || route.path.startsWith(`${target}/`)
}

function submitSearch() {
  if (!searchQuery.value) return
  notify(`Поиск: ${searchQuery.value}`, 'info')
}

function onWindowClick(event: MouseEvent) {
  if (!menuRoot.value) return
  const node = event.target as Node
  if (!menuRoot.value.contains(node)) menuOpen.value = false
}

function clearSearchTimers() {
  if (hideMetaTimer) {
    clearTimeout(hideMetaTimer)
    hideMetaTimer = null
  }
  if (shrinkSearchTimer) {
    clearTimeout(shrinkSearchTimer)
    shrinkSearchTimer = null
  }
  if (showFindButtonTimer) {
    clearTimeout(showFindButtonTimer)
    showFindButtonTimer = null
  }
}

async function logout() {
  clearAuthSession()
  menuOpen.value = false
  notify('Вы вышли из аккаунта', 'info')
  await router.push('/auth/login')
}

watch(() => route.fullPath, () => {
  menuOpen.value = false
})

watch(isSearchTriggered, (active) => {
  clearSearchTimers()

  if (active) {
    showFindButton.value = false
    searchWrapExpanded.value = true
    hideMetaTimer = setTimeout(() => {
      headerMetaHidden.value = true
      hideMetaTimer = null
    }, 280)
    showFindButtonTimer = setTimeout(() => {
      showFindButton.value = true
      showFindButtonTimer = null
    }, 640)
    return
  }

  showFindButton.value = false
  headerMetaHidden.value = false
  if (!searchWrapExpanded.value) return

  shrinkSearchTimer = setTimeout(() => {
    searchWrapExpanded.value = false
    shrinkSearchTimer = null
  }, 260)
})

onMounted(() => {
  window.addEventListener('click', onWindowClick)
  if (!getAuthToken() || getAuthRole() !== 'owner') {
    clearAuthSession()
    router.replace('/auth/login')
  }
})

onBeforeUnmount(() => {
  clearSearchTimers()
  window.removeEventListener('click', onWindowClick)
})
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.owner-layout {
  min-height: 100vh;
  background: t.$color-bg;
  color: #373737;

  &__main-nav {
    position: sticky;
    top: 0;
    z-index: 20;
    display: grid;
    grid-template-columns: 56px 1fr 56px;
    align-items: center;
    column-gap: 20px;
    padding: 12px 24px;
    background: t.$color-primary;
    border-bottom: 1px solid rgba(255, 255, 255, 0.16);
  }

  &__brand {
    width: 56px;
    height: 56px;
    display: inline-grid;
    place-items: center;
  }

  &__logo {
    width: 44px;
    height: 44px;
    border-radius: 12px;
    background: rgba(255, 255, 255, 0.14);
    display: grid;
    place-items: center;
    transition: all 0.3s ease;

    svg {
      width: 26px;
      height: 26px;
      stroke: #fff;
      stroke-width: 1.8;
    }

    &:hover {
      background: rgba(255, 255, 255, 0.26);
    }
  }

  &__main-links {
    justify-self: center;
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
  }

  &__main-link {
    padding: 10px 18px;
    border-radius: 12px;
    color: #f6f8f7;
    font-family: t.$font-heading;
    font-size: 15px;
    font-weight: 600;
    transition: all 0.3s ease;

    &:hover {
      background: rgba(255, 255, 255, 0.16);
      color: #fff;
    }

    &--active {
      background: t.$color-primary-active;
      color: #fff;
    }
  }

  &__main-spacer {
    width: 56px;
    height: 56px;
  }

  &__workspace {
    max-width: 1920px;
    margin: 0 auto;
    padding: 40px 86px 52px;
    display: grid;
    grid-template-columns: 256px minmax(0, 1fr);
    gap: 48px;
  }

  &__submenu {
    position: sticky;
    top: 108px;
    align-self: start;
    background: #fff;
    padding: 12px;
    border-radius: 16px;
    box-shadow: t.$shadow-card;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  &__submenu-head {
    padding: 10px 8px 8px;

    h2 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 20px;
      font-weight: 700;
      color: t.$color-primary;
      line-height: 24px;
    }
  }

  &__submenu-links {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  &__submenu-link {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 14px;
    border-radius: 12px;
    font-family: t.$font-heading;
    font-size: 15px;
    font-weight: 500;
    color: #373737;
    transition: all 0.3s ease;

    &:hover {
      background: #f0f0f0;
      color: t.$color-primary;
    }

    &--active {
      background: t.$color-primary;
      color: #fff;

      .owner-layout__submenu-icon {
        background: rgba(255, 255, 255, 0.32);
      }
    }
  }

  &__submenu-icon {
    width: 24px;
    height: 24px;
    border-radius: 8px;
    background: #f0f0f0;
    position: relative;
    transition: all 0.3s ease;

    &::before {
      content: '';
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: t.$color-primary;
      position: absolute;
      inset: 0;
      margin: auto;
    }
  }

  &__submenu-footer {
    margin-top: 8px;
    padding: 12px 8px 4px;
    border-top: 1px solid #ececec;
    display: flex;
    flex-direction: column;
    gap: 8px;

    p {
      margin: 0;
      color: #5d5c5c;
      font-size: 12px;
      line-height: 16px;
      font-family: t.$font-body;
    }
  }

  &__submenu-docs {
    display: flex;
    flex-direction: column;
    gap: 4px;

    span {
      color: #6a6a6a;
      font-size: 12px;
      line-height: 16px;
      font-family: t.$font-body;
    }
  }

  &__content {
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  &__page {
    min-height: 620px;
    padding: 44px 62px;
    border-radius: 16px;
    background: #fff;
    box-shadow: t.$shadow-card;
  }
}

.owner-header {
  display: flex;
  align-items: center;
  gap: 14px;
  min-height: 74px;
  padding: 14px 10px 14px 18px;
  border-radius: 16px;
  background: #fff;
  box-shadow: t.$shadow-card;

  &__search-wrap {
    width: 58%;
    min-width: 300px;
    max-width: 58%;
    display: flex;
    align-items: center;
    gap: 10px;
    transition: max-width 0.35s ease, width 0.35s ease;

    &--expanded {
      width: 100%;
      max-width: calc(100% - 52px);
    }
  }

  &__search {
    height: 44px;
    display: flex;
    align-items: center;
    gap: 8px;
    border: 1px solid t.$color-border;
    border-radius: 12px;
    padding: 0 8px 0 12px;
    transition: border-color 0.3s ease;
    flex: 1;

    &:focus-within {
      border-color: t.$color-primary-hover;
    }

    input {
      flex: 1;
      border: none;
      outline: none;
      height: 100%;
      font-size: 15px;
      color: #373737;
      background: transparent;
    }
  }

  &__search-icon {
    width: 20px;
    height: 20px;
    display: grid;
    place-items: center;
    flex-shrink: 0;

    svg {
      width: 18px;
      height: 18px;
      stroke: #7b7b7b;
      stroke-width: 1.8;
    }
  }

  &__find-btn {
    height: 32px;
    min-width: 66px;
    border: none;
    border-radius: 9px;
    padding: 0 12px;
    background: t.$color-primary;
    color: #fff;
    font-family: t.$font-heading;
    font-size: 13px;
    font-weight: 600;
    transition: all 0.3s ease;

    &:hover {
      background: t.$color-primary-hover;
    }
  }

  &__meta {
    flex-shrink: 0;
    display: flex;
    align-items: center;
    gap: 8px;
    margin-left: auto;
    max-width: 560px;
    opacity: 1;
    overflow: hidden;
    transition: max-width 0.32s ease, opacity 0.24s ease, transform 0.26s ease;

    &--hidden {
      opacity: 0;
      max-width: 0;
      transform: translateX(10px);
      pointer-events: none;
      transition-delay: 220ms, 220ms, 220ms;

      .owner-header__meta-item {
        opacity: 0;
        transform: translateX(10px);
      }

      .owner-header__meta-item:nth-child(1) { transition-delay: 0ms; }
      .owner-header__meta-item:nth-child(2) { transition-delay: 90ms; }
      .owner-header__meta-item:nth-child(3) { transition-delay: 180ms; }
    }
  }

  &__meta-item {
    height: 32px;
    border-radius: 9px;
    border: 1px solid #ececec;
    background: #fbfbfb;
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 0 10px;
    opacity: 1;
    transform: translateX(0);
    transition: opacity 0.2s ease, transform 0.24s ease, border-color 0.3s ease, background 0.3s ease;
  }

  &__meta-item:nth-child(1) { transition-delay: 180ms; }
  &__meta-item:nth-child(2) { transition-delay: 90ms; }
  &__meta-item:nth-child(3) { transition-delay: 0ms; }

  &__meta-icon {
    width: 16px;
    height: 16px;
    display: grid;
    place-items: center;
    flex-shrink: 0;

    svg {
      width: 16px;
      height: 16px;
      stroke: #6a6a6a;
      stroke-width: 1.8;
    }
  }

  &__meta-text {
    max-width: 145px;
    white-space: nowrap;
    color: #5d5c5c;
    font-family: t.$font-heading;
    font-size: 13px;
    font-weight: 600;
    line-height: 16px;
    transition: all 0.28s ease;
  }

  &__profile {
    position: relative;
    flex-shrink: 0;
    margin-right: 0;
  }

  &__avatar-btn {
    border: none;
    background: transparent;
    padding: 0;
  }

  &__avatar {
    width: 42px;
    height: 42px;
    display: grid;
    place-items: center;
    border-radius: 50%;
    background: t.$color-primary;
    color: #fff;
    font-family: t.$font-heading;
    font-size: 14px;
    font-weight: 700;
  }

  &__dropdown {
    position: absolute;
    right: 0;
    top: calc(100% + 10px);
    width: 220px;
    border-radius: 14px;
    background: #fff;
    box-shadow: t.$shadow-card-hover;
    border: 1px solid #eaeaea;
    overflow: hidden;
    z-index: 30;
  }

  &__dropdown-item {
    width: 100%;
    border: none;
    background: transparent;
    text-align: left;
    display: block;
    padding: 12px 14px;
    font-family: t.$font-heading;
    font-size: 14px;
    color: #373737;
    transition: all 0.3s ease;

    &:hover {
      background: #f0f0f0;
      color: t.$color-primary;
    }

    &--danger {
      color: t.$color-error;
    }
  }
}

.notifications-container {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 50;
  display: flex;
  flex-direction: column;
  gap: 10px;
  max-width: 360px;
}

.owner-dropdown-enter-active,
.owner-dropdown-leave-active,
.search-button-enter-active,
.search-button-leave-active {
  transition: all 0.2s ease;
}

.owner-dropdown-enter-from,
.owner-dropdown-leave-to,
.search-button-enter-from,
.search-button-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

.submenu-title-enter-active,
.submenu-title-leave-active {
  transition: opacity 0.22s ease, transform 0.22s ease;
}

.submenu-title-enter-from,
.submenu-title-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

.submenu-panel-enter-active,
.submenu-panel-leave-active {
  transition: opacity 0.28s ease, transform 0.28s ease;
}

.submenu-panel-enter-from,
.submenu-panel-leave-to {
  opacity: 0;
  transform: translateY(8px);
}

@media (max-width: 1180px) {
  .owner-layout {
    &__workspace {
      grid-template-columns: 1fr;
    }

    &__submenu {
      position: static;
    }
  }
}

@media (max-width: 768px) {
  .owner-layout {
    &__main-nav {
      grid-template-columns: 1fr;
      row-gap: 12px;
      padding: 14px 16px;
    }

    &__brand {
      display: none;
    }

    &__main-spacer {
      display: none;
    }

    &__workspace {
      padding: 16px;
      gap: 16px;
    }

    &__page {
      padding: 16px;
      min-height: 540px;
    }
  }

  .owner-header {
    flex-wrap: wrap;
    gap: 10px;

    &__search,
    &__search-wrap,
    &__search-wrap--expanded {
      width: 100%;
      max-width: 100%;
    }

    &__meta {
      width: calc(100% - 52px);
      margin-left: 0;
      overflow: hidden;
    }

    &__search-wrap {
      min-width: 0;
    }

    &__meta-item {
      min-width: 0;
    }

    &__meta-text {
      max-width: 120px;
    }
  }
}
</style>
