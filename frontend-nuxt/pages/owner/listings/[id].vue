<template>
  <section class="owner-listing-detail">
    <header class="owner-listing-detail__header">
      <NuxtLink to="/owner/listings" class="owner-listing-detail__back-link">← Вернуться в каталог</NuxtLink>
    </header>

    <div v-if="loading" class="owner-listing-detail__loading">Загружаем карточку объекта...</div>

    <div v-else-if="listing" class="owner-listing-detail__content">
      <section class="owner-listing-detail__intro">
        <h1>{{ listing.title }}</h1>
        <div class="owner-listing-detail__intro-meta">
          <span>Филиал: {{ listing.branchLabel }}</span>
          <span>Категория: {{ listing.categoryLabel }}</span>
        </div>
      </section>

      <section class="owner-listing-detail__gallery">
        <div
          v-if="visiblePhotos.length"
          class="owner-listing-detail__mosaic"
          :class="`owner-listing-detail__mosaic--${layoutCount}`"
        >
          <button
            v-for="(photo, index) in visiblePhotos"
            :key="`photo-${index}`"
            type="button"
            :class="['owner-listing-detail__tile', `owner-listing-detail__tile--${index + 1}`]"
            @click="openGallery(index)"
          >
            <img
              class="owner-listing-detail__tile-image"
              :src="photo"
              :alt="`Фото объекта ${index + 1}`"
              :class="{ 'owner-listing-detail__tile-image--blur': hasMorePhotos && index === 4 }"
            >
            <span v-if="hasMorePhotos && index === 4" class="owner-listing-detail__more-overlay">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M4 7a2 2 0 0 1 2-2h5l2 2h7a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V7Z" />
                <path d="m8 15 2.2-2.2L13 15l1.8-1.8L18 16.5" />
              </svg>
              <strong>Еще {{ extraPhotosCount }}</strong>
            </span>
          </button>
        </div>

        <div v-else class="owner-listing-detail__empty-photos">
          Фотографии пока не добавлены
        </div>
      </section>

      <section class="owner-listing-detail__workspace">
        <article class="owner-listing-detail__primary-card">
          <div class="owner-listing-detail__tabs-dock">
            <div class="owner-listing-detail__tabs-rail">
              <button
                v-for="tab in detailTabs"
                :key="tab.value"
                type="button"
                class="owner-listing-detail__tab-btn"
                :class="{ 'owner-listing-detail__tab-btn--active': activeDetailTab === tab.value }"
                @click="activeDetailTab = tab.value"
              >
                {{ tab.label }}
              </button>
            </div>

            <NuxtLink
              v-if="activeDetailTab === 'info'"
              :to="editListingLink"
              class="owner-listing-detail__edit-btn"
            >
              <svg viewBox="0 0 24 24" fill="none">
                <path d="m15 5 4 4M7 17l2.5-.5L19 7l-2-2-9.5 9.5L7 17Z" />
              </svg>
              Редактировать
            </NuxtLink>
          </div>

          <Transition name="detail-panel" mode="out-in">
            <div v-if="activeDetailTab === 'info'" key="tab-info" class="owner-listing-detail__panel owner-listing-detail__panel--info">
              <section class="owner-listing-detail__info-block owner-listing-detail__info-block--base">
                <h3>Основа карточки</h3>
                <p class="owner-listing-detail__base-title">{{ listing?.title || '—' }}</p>
                <div class="owner-listing-detail__base-row">
                  <span>{{ listing?.categoryLabel || '—' }}</span>
                  <span>{{ listingBranchLabel }}</span>
                </div>
                <div class="owner-listing-detail__base-row owner-listing-detail__base-row--address">
                  <span>{{ listingAddress }}</span>
                  <button type="button" class="owner-listing-detail__map-btn-inline" @click="openMapPreview">
                    Показать на карте
                  </button>
                </div>
                <article class="owner-listing-detail__description-inline">
                  <p>{{ shownDescription }}</p>
                  <button v-if="hasLongDescription" type="button" @click="toggleDescription">
                    {{ descriptionExpanded ? 'Свернуть' : 'Показать полностью' }}
                  </button>
                </article>
              </section>

              <section class="owner-listing-detail__info-block owner-listing-detail__info-block--booking">
                <h3>Условия бронирования</h3>
                <div class="owner-listing-detail__booking-rhythm">
                  <article>
                    <span>{{ formatDuration(listingDetails?.minDuration?.value, listingDetails?.minDuration?.unit) }}</span>
                  </article>
                  <article>
                    <span>{{ formatStep(listingDetails?.bookingStepMinutes) }}</span>
                  </article>
                  <article>
                    <span>{{ formatDuration(listingDetails?.maxDuration?.value, listingDetails?.maxDuration?.unit) }}</span>
                  </article>
                </div>
                <div class="owner-listing-detail__booking-extra">
                  <span>{{ formatSeason(listingDetails?.allYearSeason, listingDetails?.seasonStart, listingDetails?.seasonEnd) }}</span>
                  <span>{{ listingDetails?.licenseRequired ? 'Требуются права / лицензия' : 'Без лицензии' }}</span>
                </div>
              </section>

              <section class="owner-listing-detail__info-block owner-listing-detail__info-block--params">
                <h3>{{ listing?.kind === 'yacht' ? 'Параметры яхты' : 'Параметры квартиры' }}</h3>
                <div class="owner-listing-detail__params-list">
                  <article v-for="item in parameterItems" :key="item.label">
                    <span>{{ item.label }}</span>
                    <strong>{{ item.value }}</strong>
                  </article>
                </div>
              </section>

              <section class="owner-listing-detail__info-block owner-listing-detail__info-block--price">
                <h3>Стоимость</h3>
                <div class="owner-listing-detail__price-line">
                  <strong>{{ formatMoney(listingDetails?.pricePerDay) }}</strong>
                  <span>за сутки</span>
                </div>
                <div class="owner-listing-detail__price-line owner-listing-detail__price-line--deposit">
                  <strong>{{ formatMoney(listingDetails?.securityDeposit, true) }}</strong>
                  <span>депозит</span>
                </div>
                <div class="owner-listing-detail__price-rules">
                  {{ listingDetails?.usageRules || 'Правила использования пока не заполнены.' }}
                </div>
              </section>
            </div>

            <div v-else-if="activeDetailTab === 'stats'" key="tab-stats" class="owner-listing-detail__panel owner-listing-detail__panel--mock">
              <div class="owner-listing-detail__mock owner-listing-detail__mock--stats">
                <div class="owner-listing-detail__mock-card owner-listing-detail__mock-card--big" />
                <div class="owner-listing-detail__mock-row">
                  <div class="owner-listing-detail__mock-card" />
                  <div class="owner-listing-detail__mock-card" />
                  <div class="owner-listing-detail__mock-card" />
                </div>
                <div class="owner-listing-detail__mock-chart">
                  <span />
                  <span />
                  <span />
                  <span />
                  <span />
                  <span />
                </div>
              </div>
              <div class="owner-listing-detail__mvp-overlay">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M3 19h18M6 15l3-3 3 2 5-6 1 1" />
                </svg>
                <strong>Статистика появится на стадии MVP</strong>
              </div>
            </div>

            <div v-else key="tab-calendar" class="owner-listing-detail__panel owner-listing-detail__panel--mock">
              <div class="owner-listing-detail__mock owner-listing-detail__mock--calendar">
                <div class="owner-listing-detail__mock-calendar-head" />
                <div class="owner-listing-detail__mock-calendar-grid">
                  <span v-for="n in 35" :key="`calendar-mock-${n}`" />
                </div>
              </div>
              <div class="owner-listing-detail__mvp-overlay">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M7 3v3M17 3v3M4 9h16M5 6h14a1 1 0 0 1 1 1v12a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V7a1 1 0 0 1 1-1Z" />
                </svg>
                <strong>Календарь аренды появится на стадии MVP</strong>
              </div>
            </div>
          </Transition>
        </article>

        <aside class="owner-listing-detail__side-column">
          <section class="owner-listing-detail__calendar-card">
            <header class="owner-listing-detail__calendar-toolbar">
              <button type="button" class="owner-listing-detail__calendar-nav" :disabled="plannerCalendarLoading" @click="shiftPlannerMonth(-1)">‹</button>

              <div class="owner-listing-detail__calendar-pickers">
                <select v-model.number="plannerMonth" :disabled="plannerCalendarLoading">
                  <option v-for="month in monthOptions" :key="month.value" :value="month.value">
                    {{ month.label }}
                  </option>
                </select>
                <select v-model.number="plannerYear" :disabled="plannerCalendarLoading">
                  <option v-for="year in plannerYearOptions" :key="year" :value="year">
                    {{ year }}
                  </option>
                </select>
              </div>

              <button type="button" class="owner-listing-detail__calendar-nav" :disabled="plannerCalendarLoading" @click="shiftPlannerMonth(1)">›</button>
            </header>

            <div class="owner-listing-detail__calendar-weekdays">
              <span v-for="day in plannerWeekdays" :key="day">{{ day }}</span>
            </div>

            <div class="owner-listing-detail__calendar-grid">
              <button
                v-for="cell in plannerCalendarCells"
                :key="cell.key"
                type="button"
                class="owner-listing-detail__calendar-cell"
                :class="{
                  'owner-listing-detail__calendar-cell--outside': !cell.inCurrentMonth,
                  'owner-listing-detail__calendar-cell--today': cell.isToday,
                  'owner-listing-detail__calendar-cell--booked': cell.dealIds.length > 0,
                }"
                :disabled="!cell.inCurrentMonth || cell.dealIds.length === 0"
                @click="openCalendarDeal(cell)"
              >
                {{ cell.day }}
              </button>
            </div>

            <div v-if="selectedCalendarDeals.length" class="owner-listing-detail__calendar-deal-list">
              <article
                v-for="dealItem in selectedCalendarDeals"
                :key="`calendar-deal-${dealItem.id}`"
                class="owner-listing-detail__calendar-deal-card"
              >
                <header>
                  <h4>{{ dealItem.agentLabel }}</h4>
                  <span class="owner-listing-detail__calendar-deal-status">{{ statusLabel(dealItem.status) }}</span>
                </header>
                <div class="owner-listing-detail__calendar-deal-grid">
                  <div>
                    <span>Заезд</span>
                    <strong>{{ formatDate(dealItem.startDate) }}</strong>
                  </div>
                  <div>
                    <span>Выезд</span>
                    <strong>{{ formatDate(dealItem.endDate) }}</strong>
                  </div>
                  <div>
                    <span>Сумма</span>
                    <strong>{{ formatMoney(dealItem.totalAmount) }}</strong>
                  </div>
                  <div>
                    <span>Гостей / Ночей</span>
                    <strong>{{ dealItem.residentsCount }} / {{ dealItem.nights }}</strong>
                  </div>
                </div>
                <footer>
                  <small>{{ dealItem.paymentMethod === 'secure_platform' ? 'Безопасная сделка' : 'Внесистемная оплата' }}</small>
                  <button type="button" @click="goToDealDetail(dealItem.id)">Подробнее</button>
                </footer>
              </article>
            </div>
          </section>

          <section class="owner-listing-detail__quick-actions">
            <button
              v-for="action in quickActions"
              :key="action.title"
              type="button"
              :class="['owner-listing-detail__quick-line-btn', `owner-listing-detail__quick-line-btn--${action.tone}`]"
            >
              <span class="owner-listing-detail__quick-line" />
              <span class="owner-listing-detail__quick-line-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none">
                  <path v-if="action.icon === 'discount'" d="M4 7a2 2 0 0 1 2-2h12l2 3.5L12 21 4 8.5V7Z" />
                  <path v-else-if="action.icon === 'promo'" d="M9 9h.01M15 15h.01M10 14l4-4" />
                  <path v-else-if="action.icon === 'slot'" d="M5 12h14M12 5v14" />
                  <path v-else-if="action.icon === 'exclude'" d="M6 6l12 12M18 6 6 18" />
                  <path v-else d="M12 5v14M5 12h14" />
                </svg>
              </span>
              <span class="owner-listing-detail__quick-line-label">{{ action.title }}</span>
            </button>
          </section>
        </aside>
      </section>
    </div>

    <div v-else class="owner-listing-detail__empty">
      <h2>Объявление не найдено</h2>
      <NuxtLink to="/owner/listings" class="owner-listing-detail__back-link">Вернуться в каталог</NuxtLink>
    </div>

    <Transition name="modal-fade">
      <div v-if="galleryModal.open && listing" class="owner-listing-detail__modal-overlay">
        <div class="owner-listing-detail__modal">
          <button type="button" class="owner-listing-detail__modal-close" @click="closeGallery">×</button>
          <button type="button" class="owner-listing-detail__modal-nav owner-listing-detail__modal-nav--prev" @click="prevPhoto">‹</button>
          <img
            :src="listing.photos[galleryModal.index]"
            :alt="`Фото ${galleryModal.index + 1}`"
            class="owner-listing-detail__modal-image"
          >
          <button type="button" class="owner-listing-detail__modal-nav owner-listing-detail__modal-nav--next" @click="nextPhoto">›</button>
          <div class="owner-listing-detail__modal-counter">{{ galleryModal.index + 1 }} / {{ listing.photos.length }}</div>
        </div>
      </div>
    </Transition>

    <Transition name="modal-fade">
      <div v-if="mapPreview.open" class="owner-listing-detail__modal-overlay">
        <div class="owner-listing-detail__map-modal">
          <header>
            <h3>Локация объекта</h3>
            <button type="button" aria-label="Закрыть карту" @click="closeMapPreview">×</button>
          </header>
          <div ref="mapPreviewRef" class="owner-listing-detail__map-canvas" />
        </div>
      </div>
    </Transition>
  </section>
</template>

<script setup lang="ts">
import 'leaflet/dist/leaflet.css'

import { getOwnerListingCalendar } from '~/services/dealsService'
import { getOwnerListingBySlug, searchOwnerGeo } from '~/services/listingsService'
import type { ListingDetail, OwnerListingCalendar } from '~/types/listings'
import { createMapTileLayer, MOSCOW_MAP_CENTER, MOSCOW_MAP_ZOOM } from '~/utils/mapCoordinates'

definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})

const route = useRoute()
const { push: notify } = useNotifications()

const loading = ref(true)
const listing = ref<ListingDetail | null>(null)
const galleryModal = reactive({
  open: false,
  index: 0,
})
const mapPreview = reactive({
  open: false,
  address: '',
  lat: '',
  lon: '',
})
const mapPreviewRef = ref<HTMLElement | null>(null)
const mapPreviewGeoCache: Record<string, { lat: string; lon: string } | null> = {}
let mapPreviewLeaflet: typeof import('leaflet') | null = null
let mapPreviewMap: import('leaflet').Map | null = null
let mapPreviewMarker: import('leaflet').Marker | null = null

const DEFAULT_MAP_POINT = MOSCOW_MAP_CENTER
const activeDetailTab = ref<'info' | 'stats' | 'calendar'>('info')
const plannerCursor = ref(new Date())
const plannerCalendarData = ref<OwnerListingCalendar | null>(null)
const plannerCalendarLoading = ref(false)
const selectedCalendarDealIds = ref<number[]>([])

const visiblePhotos = computed(() => (listing.value?.photos || []).slice(0, 5))
const extraPhotosCount = computed(() => Math.max(0, (listing.value?.photos.length || 0) - 5))
const layoutCount = computed(() => {
  const count = visiblePhotos.value.length
  return count > 5 ? 5 : count
})
const hasMorePhotos = computed(() => extraPhotosCount.value > 0)
const detailTabs = computed<Array<{ value: 'info' | 'stats' | 'calendar'; label: string }>>(() => {
  const label = listing.value?.kind === 'yacht' ? 'О яхте' : 'О квартире'
  return [
    { value: 'info', label },
    { value: 'stats', label: 'Статистика продаж' },
    { value: 'calendar', label: 'Календарь аренды' },
  ]
})
const editListingLink = computed(() => {
  if (!listing.value?.slug) return '/owner/listings/create'
  return `/owner/listings/create?mode=edit&slug=${encodeURIComponent(listing.value.slug)}`
})
const monthOptions = [
  { value: 0, label: 'Январь' },
  { value: 1, label: 'Февраль' },
  { value: 2, label: 'Март' },
  { value: 3, label: 'Апрель' },
  { value: 4, label: 'Май' },
  { value: 5, label: 'Июнь' },
  { value: 6, label: 'Июль' },
  { value: 7, label: 'Август' },
  { value: 8, label: 'Сентябрь' },
  { value: 9, label: 'Октябрь' },
  { value: 10, label: 'Ноябрь' },
  { value: 11, label: 'Декабрь' },
]
const plannerWeekdays = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
const quickActions = [
  { title: 'Добавить скидку', icon: 'discount', tone: 'mint' },
  { title: 'Добавить слот', icon: 'slot', tone: 'emerald' },
  { title: 'Исключить слот', icon: 'exclude', tone: 'sand' },
  { title: 'Добавить акцию', icon: 'promo', tone: 'leaf' },
] as const
const plannerMonth = computed({
  get: () => plannerCursor.value.getMonth(),
  set: (month: number) => {
    const next = new Date(plannerCursor.value)
    next.setMonth(month)
    plannerCursor.value = next
  },
})
const plannerYear = computed({
  get: () => plannerCursor.value.getFullYear(),
  set: (year: number) => {
    const next = new Date(plannerCursor.value)
    next.setFullYear(year)
    plannerCursor.value = next
  },
})
const plannerYearOptions = computed(() => {
  const center = plannerYear.value
  return Array.from({ length: 13 }, (_, index) => center - 6 + index)
})
const selectedCalendarDeals = computed(() => {
  if (!plannerCalendarData.value || !selectedCalendarDealIds.value.length) return []
  const selectedSet = new Set(selectedCalendarDealIds.value)
  return plannerCalendarData.value.deals.filter((deal) => selectedSet.has(deal.id))
})
const plannerCalendarCells = computed(() => {
  const current = plannerCursor.value
  const year = current.getFullYear()
  const month = current.getMonth()
  const firstDay = new Date(year, month, 1)
  const shift = (firstDay.getDay() + 6) % 7
  const daysInMonth = new Date(year, month + 1, 0).getDate()
  const prevDays = new Date(year, month, 0).getDate()
  const today = new Date()
  const dayToDeals = new Map<string, number[]>()
  for (const day of plannerCalendarData.value?.days || []) {
    if (Array.isArray(day.dealIds) && day.dealIds.length) {
      dayToDeals.set(day.date, day.dealIds)
    }
  }
  const cells: Array<{ key: string; day: number; iso: string; inCurrentMonth: boolean; isToday: boolean; dealIds: number[] }> = []

  for (let index = 0; index < 42; index += 1) {
    let day = 0
    let cellYear = year
    let cellMonth = month
    let inCurrentMonth = true

    if (index < shift) {
      day = prevDays - shift + index + 1
      cellMonth = month - 1
      inCurrentMonth = false
    } else if (index >= shift + daysInMonth) {
      day = index - (shift + daysInMonth) + 1
      cellMonth = month + 1
      inCurrentMonth = false
    } else {
      day = index - shift + 1
    }

    if (cellMonth < 0) {
      cellMonth = 11
      cellYear -= 1
    } else if (cellMonth > 11) {
      cellMonth = 0
      cellYear += 1
    }

    const iso = toIsoDate(new Date(cellYear, cellMonth, day))
    const isToday = (
      day === today.getDate()
      && cellMonth === today.getMonth()
      && cellYear === today.getFullYear()
    )

    cells.push({
      key: `${cellYear}-${cellMonth}-${day}-${index}`,
      day,
      iso,
      inCurrentMonth,
      isToday,
      dealIds: inCurrentMonth ? (dayToDeals.get(iso) || []) : [],
    })
  }

  return cells
})
const descriptionExpanded = ref(false)
const listingDetails = computed(() => listing.value?.details)
const listingBranch = computed(() => listing.value?.branchInfo)
const listingBranchLabel = computed(() => {
  if (listingBranch.value?.name) {
    const city = listingBranch.value.city ? `, ${listingBranch.value.city}` : ''
    return `${listingBranch.value.name}${city}`
  }
  return listing.value?.branchLabel || '—'
})
const descriptionText = computed(() => (listing.value?.description || '').trim())
const hasLongDescription = computed(() => descriptionText.value.length > 150)
const shownDescription = computed(() => {
  if (!descriptionText.value) return 'Описание пока не заполнено.'
  if (descriptionExpanded.value || !hasLongDescription.value) return descriptionText.value
  return `${descriptionText.value.slice(0, 150).trim()}...`
})
const listingAddress = computed(() => (
  listingDetails.value?.bookingAddress
  || listingDetails.value?.apartment?.address
  || listingBranch.value?.address
  || '—'
))
const parameterItems = computed(() => {
  const detail = listingDetails.value
  if (!listing.value || !detail) return []

  if (listing.value.kind === 'yacht') {
    return [
      { label: 'Марина / база', value: displayValue(detail.yacht?.marina) },
      { label: 'Название яхты', value: displayValue(detail.yacht?.yachtName) },
      { label: 'Рег. номер', value: displayValue(detail.yacht?.registrationNumber) },
      { label: 'Длина (ft)', value: displayValue(detail.yacht?.lengthFt) },
      { label: 'Вместимость', value: displayValue(detail.yacht?.capacity) },
      { label: 'Кают', value: displayValue(detail.yacht?.cabins) },
      { label: 'Капитан', value: detail.yacht?.requiresCaptain ? 'Требуется' : 'Не требуется' },
      { label: 'Экипаж', value: detail.yacht?.crewIncluded ? 'Включен' : 'Не включен' },
    ]
  }

  return [
    { label: 'Адрес', value: displayValue(detail.apartment?.address || detail.bookingAddress) },
    { label: 'Этаж', value: displayValue(detail.apartment?.floor) },
    { label: 'Комнат', value: displayValue(detail.apartment?.rooms) },
    { label: 'Площадь (м²)', value: displayValue(detail.apartment?.areaSqm) },
  ]
})
function normalizeAddressKey(address: string) {
  return address.trim().toLowerCase().replace(/\s+/g, ' ')
}

function toIsoDate(value: Date) {
  return `${value.getFullYear()}-${String(value.getMonth() + 1).padStart(2, '0')}-${String(value.getDate()).padStart(2, '0')}`
}

function toggleDescription() {
  descriptionExpanded.value = !descriptionExpanded.value
}

function resetInteractivePanels() {
  descriptionExpanded.value = false
}

function displayValue(value: unknown) {
  if (value === null || value === undefined) return '—'
  const stringValue = String(value).trim()
  return stringValue || '—'
}

function formatDuration(value: number | null | undefined, unit: string | undefined) {
  if (!value || !unit) return '—'
  const labels: Record<string, string> = {
    minutes: 'мин',
    hours: 'час',
    days: 'дн',
  }
  return `${value} ${labels[unit] || unit}`
}

function formatStep(value: number | null | undefined) {
  if (!value) return '—'
  if (value % 1440 === 0) return `${value / 1440} дн`
  if (value % 60 === 0) return `${value / 60} час`
  return `${value} мин`
}

function formatSeason(allYear: boolean | undefined, start: string | null | undefined, end: string | null | undefined) {
  if (allYear) return 'Круглый год'
  if (start && end) return `${start} — ${end}`
  return '—'
}

function formatMoney(value: string | undefined, allowEmpty = false) {
  if (!value) return allowEmpty ? 'Не указан' : '—'
  const normalized = String(value)
    .trim()
    .replace(/\u00A0/g, ' ')
    .replace(/₽/g, '')
    .replace(/\s+/g, '')
    .replace(',', '.')
    .replace(/[^\d.]/g, '')
  if (!normalized) return allowEmpty ? 'Не указан' : '—'
  const amount = Number(normalized)
  if (!Number.isFinite(amount)) return allowEmpty ? 'Не указан' : '—'
  return `${new Intl.NumberFormat('ru-RU').format(Math.round(amount))} ₽`
}

function formatDate(value: string) {
  if (!value) return '—'
  return new Date(`${value}T00:00:00`).toLocaleDateString('ru-RU')
}

function statusLabel(status: string) {
  if (status === 'pending') return 'Ожидает'
  if (status === 'confirmed') return 'Подтверждена'
  if (status === 'active') return 'Активна'
  if (status === 'completed') return 'Завершена'
  if (status === 'cancelled') return 'Отклонена'
  return 'Черновик'
}

function shiftPlannerMonth(step: number) {
  const next = new Date(plannerCursor.value)
  next.setMonth(next.getMonth() + step)
  plannerCursor.value = next
  selectedCalendarDealIds.value = []
}

function openCalendarDeal(cell: { dealIds: number[] }) {
  if (!cell.dealIds.length) return
  selectedCalendarDealIds.value = [...cell.dealIds]
}

function goToDealDetail(dealId: number) {
  void navigateTo(`/owner/booking-detail/${dealId}`)
}

async function ensureMapPreview() {
  if (!process.client || !mapPreviewRef.value) return
  if (!mapPreviewLeaflet) mapPreviewLeaflet = await import('leaflet')
  if (!mapPreviewLeaflet) return

  const lat = Number(mapPreview.lat)
  const lon = Number(mapPreview.lon)
  const hasPoint = Number.isFinite(lat) && Number.isFinite(lon)
  const point: [number, number] = hasPoint ? [lat, lon] : [DEFAULT_MAP_POINT.lat, DEFAULT_MAP_POINT.lon]

  if (!mapPreviewMap) {
    mapPreviewMap = mapPreviewLeaflet.map(mapPreviewRef.value, {
      zoomControl: true,
      attributionControl: false,
      preferCanvas: true,
    }).setView(point, hasPoint ? 15 : MOSCOW_MAP_ZOOM)
    createMapTileLayer(mapPreviewLeaflet).addTo(mapPreviewMap)
  } else {
    mapPreviewMap.setView(point, hasPoint ? 15 : MOSCOW_MAP_ZOOM)
  }

  if (hasPoint) {
    if (!mapPreviewMarker) {
      mapPreviewMarker = mapPreviewLeaflet.marker(point).addTo(mapPreviewMap)
    } else {
      mapPreviewMarker.setLatLng(point)
    }
  } else if (mapPreviewMarker) {
    mapPreviewMap.removeLayer(mapPreviewMarker)
    mapPreviewMarker = null
  }

  setTimeout(() => {
    mapPreviewMap?.invalidateSize()
  }, 50)
}

function destroyMapPreview() {
  if (mapPreviewMap) {
    mapPreviewMap.remove()
    mapPreviewMap = null
  }
  mapPreviewMarker = null
}

async function openMapPreview() {
  if (listingAddress.value === '—') return
  const address = listingAddress.value.trim()
  mapPreview.address = address
  mapPreview.lat = ''
  mapPreview.lon = ''

  const key = normalizeAddressKey(address)
  if (key.length >= 3) {
    if (!(key in mapPreviewGeoCache)) {
      try {
        const variants = await searchOwnerGeo(address)
        const first = variants[0]
        if (first?.lat && first?.lon) {
          mapPreviewGeoCache[key] = { lat: String(first.lat), lon: String(first.lon) }
        } else {
          mapPreviewGeoCache[key] = null
        }
      } catch {
        mapPreviewGeoCache[key] = null
      }
    }
    const point = mapPreviewGeoCache[key]
    if (point) {
      mapPreview.lat = point.lat
      mapPreview.lon = point.lon
    }
  }

  mapPreview.open = true
  await nextTick()
  await ensureMapPreview()
}

function closeMapPreview() {
  mapPreview.open = false
  mapPreview.lat = ''
  mapPreview.lon = ''
  destroyMapPreview()
}

async function loadListing() {
  loading.value = true
  try {
    const slug = String(route.params.id || '').trim()
    if (!slug) {
      listing.value = null
      return
    }
    listing.value = await getOwnerListingBySlug(slug)
    activeDetailTab.value = 'info'
    resetInteractivePanels()
    selectedCalendarDealIds.value = []
    await loadPlannerCalendar()
  } catch (error) {
    listing.value = null
    notify(error instanceof Error ? error.message : 'Не удалось загрузить карточку объекта', 'error')
  } finally {
    loading.value = false
  }
}

async function loadPlannerCalendar() {
  if (!listing.value?.slug) {
    plannerCalendarData.value = null
    return
  }
  plannerCalendarLoading.value = true
  try {
    const payload = await getOwnerListingCalendar(
      listing.value.slug,
      plannerYear.value,
      plannerMonth.value + 1,
    )
    plannerCalendarData.value = payload
  } catch (error) {
    plannerCalendarData.value = null
    notify(error instanceof Error ? error.message : 'Не удалось загрузить календарь бронирований', 'error')
  } finally {
    plannerCalendarLoading.value = false
  }
}

function openGallery(index: number) {
  if (!listing.value?.photos.length) return
  galleryModal.index = Math.max(0, Math.min(index, listing.value.photos.length - 1))
  galleryModal.open = true
}

function closeGallery() {
  galleryModal.open = false
}

function nextPhoto() {
  if (!listing.value?.photos.length) return
  galleryModal.index = (galleryModal.index + 1) % listing.value.photos.length
}

function prevPhoto() {
  if (!listing.value?.photos.length) return
  galleryModal.index = galleryModal.index === 0 ? listing.value.photos.length - 1 : galleryModal.index - 1
}

watch(() => route.params.id, () => {
  void loadListing()
})

watch(
  () => [plannerYear.value, plannerMonth.value, listing.value?.slug],
  () => {
    selectedCalendarDealIds.value = []
    if (!listing.value?.slug) return
    void loadPlannerCalendar()
  },
)

onMounted(loadListing)

onBeforeUnmount(() => {
  destroyMapPreview()
})
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.owner-listing-detail {
  display: flex;
  flex-direction: column;
  gap: 14px;

  &__header {
    display: flex;
    align-items: center;
  }

  &__back-link {
    width: fit-content;
    color: t.$color-primary;
    font-family: t.$font-heading;
    font-size: 14px;
    font-weight: 600;
  }

  &__loading,
  &__empty {
    min-height: 260px;
    border: 1px solid #ececec;
    border-radius: 16px;
    background: #fff;
    display: grid;
    place-items: center;
    text-align: center;
    padding: 20px;
    color: #5d5c5c;
  }

  &__content {
    border: 1px solid #ececec;
    border-radius: 16px;
    background: #fff;
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  &__intro {
    h1 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 32px;
      line-height: 36px;
      font-weight: 700;
      color: #373737;
    }
  }

  &__intro-meta {
    margin-top: 10px;
    display: flex;
    flex-wrap: wrap;
    gap: 8px;

    span {
      border-radius: 10px;
      background: #f3f6f4;
      color: #5d5c5c;
      font-size: 13px;
      line-height: 16px;
      padding: 6px 10px;
    }
  }

  &__gallery {
    border-radius: 16px;
    overflow: hidden;
    width: calc(100% + 36px);
    margin-left: -18px;
    margin-right: -18px;
    height: 340px;
    min-height: 340px;
  }

  &__mosaic {
    width: 100%;
    height: 100%;
    min-height: 340px;
    display: grid;
    gap: 8px;
    grid-template-areas: 'a';
    grid-template-columns: 1fr;
    grid-template-rows: 1fr;

    &--1 {
      grid-template-areas: 'a';
      grid-template-columns: 1fr;
      grid-template-rows: 1fr;
    }

    &--2 {
      grid-template-areas: 'a b';
      grid-template-columns: 1fr 1fr;
      grid-template-rows: 1fr;
    }

    &--3 {
      grid-template-areas:
        'a b'
        'a c';
      grid-template-columns: 1fr 1fr;
      grid-template-rows: 1fr 1fr;
    }

    &--4 {
      grid-template-areas:
        'a b b'
        'a c d';
      grid-template-columns: 1fr 1fr 1fr;
      grid-template-rows: 1fr 1fr;
    }

    &--5 {
      grid-template-areas:
        'a a b'
        'c d e';
      grid-template-columns: 1fr 1fr 1fr;
      grid-template-rows: 1fr 1fr;
    }
  }

  &__tile {
    border: none;
    width: 100%;
    height: 100%;
    min-height: 100%;
    border-radius: 14px;
    overflow: hidden;
    position: relative;
    background: #edf3ef;
    padding: 0;
    cursor: pointer;

    &:hover .owner-listing-detail__tile-image {
      transform: scale(1.03);
    }
  }

  &__tile--1 {
    grid-area: a;
  }

  &__tile--2 {
    grid-area: b;
  }

  &__tile--3 {
    grid-area: c;
  }

  &__tile--4 {
    grid-area: d;
  }

  &__tile--5 {
    grid-area: e;
  }

  &__tile-image {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    transition: transform 0.35s ease, filter 0.3s ease;
  }

  &__tile-image--blur {
    filter: blur(2px) brightness(0.72);
  }

  &__empty-photos {
    width: 100%;
    height: 100%;
    min-height: 340px;
    border-radius: 14px;
    border: 1px dashed #d5dfda;
    background: #f5f8f6;
    color: #6a6a6a;
    font-size: 14px;
    display: grid;
    place-items: center;
  }

  &__more-overlay {
    position: absolute;
    inset: 0;
    background: rgba(0, 0, 0, 0.5);
    color: #fff;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 10px;
    z-index: 1;

    svg {
      width: 44px;
      height: 44px;
      stroke: #fff;
      stroke-width: 1.8;
      stroke-linecap: round;
      stroke-linejoin: round;
    }

    strong {
      font-family: t.$font-heading;
      font-size: 24px;
      line-height: 28px;
      font-weight: 700;
    }
  }

  &__workspace {
    display: grid;
    grid-template-columns: minmax(0, 2fr) minmax(300px, 1fr);
    gap: 16px;
    align-items: start;
    margin-top: 24px;
  }

  &__primary-card {
    position: relative;
    border: 1px solid #e2ece6;
    border-radius: 22px;
    background: linear-gradient(180deg, #ffffff 0%, #f8fcfa 100%);
    min-height: 640px;
    padding: 20px 18px 18px;
    overflow: hidden;
  }

  &__tabs-dock {
    position: relative;
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 14px;
    z-index: 2;
  }

  &__tabs-rail {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px;
    border-radius: 18px;
    background: linear-gradient(145deg, rgba(255, 255, 255, 0.98) 0%, rgba(228, 243, 236, 0.95) 100%);
    border: 1px solid #d6e5dd;
    box-shadow: 0 12px 28px rgba(24, 79, 57, 0.12);
  }

  &__tab-btn {
    border: 1px solid #dbe8e0;
    background: linear-gradient(145deg, #ffffff 0%, #eef6f1 100%);
    color: #4e5d56;
    font-family: t.$font-heading;
    font-size: 13px;
    font-weight: 600;
    border-radius: 12px;
    min-height: 38px;
    padding: 0 14px;
    transition: all 0.26s ease;

    &:hover {
      color: #255946;
      border-color: #bfd6ca;
      transform: translateY(-1px);
    }
  }

  &__tab-btn--active {
    color: #fff;
    border-color: transparent;
    background: linear-gradient(132deg, #255946 0%, #3f8a67 58%, #ffffff 168%);
    box-shadow: 0 10px 18px rgba(37, 89, 70, 0.26);
  }

  &__edit-btn {
    margin-left: auto;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    border-radius: 12px;
    min-height: 40px;
    padding: 0 14px;
    border: 1px solid #d8e6de;
    background: #fff;
    color: #255946;
    font-family: t.$font-heading;
    font-size: 13px;
    font-weight: 700;
    transition: all 0.25s ease;

    svg {
      width: 16px;
      height: 16px;
      stroke: currentcolor;
      stroke-width: 1.8;
      stroke-linecap: round;
      stroke-linejoin: round;
      fill: none;
    }

    &:hover {
      border-color: #255946;
      transform: translateY(-1px);
      box-shadow: 0 8px 16px rgba(37, 89, 70, 0.16);
    }
  }

  &__panel {
    height: 100%;
  }

  &__panel--info {
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  &__info-block {
    border-radius: 18px;
    border: 1px solid #dce9e2;
    background: #fff;
    padding: 16px;

    h3 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 15px;
      line-height: 20px;
      font-weight: 700;
      color: #2d4337;
    }
  }

  &__info-block--base {
    background: linear-gradient(130deg, #ffffff 0%, #f3faf6 100%);
  }

  &__base-title {
    margin: 10px 0 0;
    font-family: t.$font-heading;
    font-size: 28px;
    line-height: 32px;
    font-weight: 800;
    color: #255946;
  }

  &__base-row {
    margin-top: 12px;
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;

    span {
      font-family: t.$font-heading;
      font-size: 14px;
      line-height: 18px;
      color: #43584d;
      font-weight: 600;
    }
  }

  &__base-row--address {
    justify-content: space-between;

    span {
      font-family: t.$font-body;
      font-weight: 500;
      color: #3f5148;
      max-width: calc(100% - 180px);
    }
  }

  &__map-btn-inline {
    border: 1px solid #cfe1d7;
    border-radius: 10px;
    min-height: 34px;
    padding: 0 12px;
    background: #fff;
    color: #255946;
    font-family: t.$font-heading;
    font-size: 12px;
    font-weight: 700;
    transition: all 0.22s ease;

    &:hover {
      border-color: #255946;
      box-shadow: 0 8px 16px rgba(37, 89, 70, 0.14);
    }
  }

  &__description-inline {
    margin-top: 12px;
    border-radius: 12px;
    border: 1px solid #d3e3da;
    background: #fff;
    padding: 10px;

    p {
      margin: 0;
      font-size: 13px;
      line-height: 19px;
      color: #40544a;
    }

    button {
      margin-top: 8px;
      border: none;
      padding: 0;
      background: transparent;
      color: #255946;
      font-family: t.$font-heading;
      font-size: 12px;
      font-weight: 700;
    }
  }

  &__info-block--booking {
    background: linear-gradient(130deg, #ffffff 0%, #f6fbff 100%);
  }

  &__booking-rhythm {
    margin-top: 12px;
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 10px;

    article {
      min-height: 56px;
      border-radius: 12px;
      border: 1px solid #d8e2ec;
      background: #fff;
      display: grid;
      place-items: center;

      span {
        font-family: t.$font-heading;
        font-size: 15px;
        font-weight: 700;
        color: #2f4559;
      }
    }
  }

  &__booking-extra {
    margin-top: 10px;
    display: flex;
    flex-wrap: wrap;
    gap: 8px;

    span {
      border-radius: 999px;
      border: 1px solid #d4e0eb;
      background: #fff;
      padding: 6px 10px;
      font-family: t.$font-heading;
      font-size: 12px;
      font-weight: 600;
      color: #4f667a;
    }
  }

  &__info-block--params {
    background: linear-gradient(130deg, #ffffff 0%, #f7fbf5 100%);
  }

  &__params-list {
    margin-top: 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;

    article {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 16px;
      border-bottom: 1px dashed #d5e3da;
      padding-bottom: 8px;

      &:last-child {
        border-bottom: none;
        padding-bottom: 0;
      }
    }

    span {
      font-size: 13px;
      line-height: 18px;
      color: #607568;
    }

    strong {
      font-family: t.$font-heading;
      font-size: 15px;
      line-height: 20px;
      color: #2e4739;
      font-weight: 700;
      text-align: right;
    }
  }

  &__info-block--price {
    border-color: #dfd1b2;
    background: linear-gradient(130deg, #fffcf4 0%, #fff4de 100%);
  }

  &__price-line {
    margin-top: 12px;
    display: flex;
    align-items: baseline;
    gap: 10px;

    strong {
      font-family: t.$font-heading;
      font-size: 32px;
      line-height: 34px;
      font-weight: 800;
      color: #2f4539;
    }

    span {
      font-family: t.$font-heading;
      font-size: 13px;
      line-height: 16px;
      font-weight: 700;
      color: #8b6a2f;
      text-transform: uppercase;
      letter-spacing: 0.02em;
    }
  }

  &__price-line--deposit strong {
    font-size: 24px;
    line-height: 28px;
  }

  &__price-rules {
    margin-top: 12px;
    border-radius: 12px;
    border: 1px solid #e2d3b3;
    background: #fff;
    padding: 10px;
    font-size: 13px;
    line-height: 18px;
    color: #5d564a;
  }

  &__panel--mock {
    position: relative;
    height: 100%;
    min-height: 560px;
    border: 1px solid #e1ebe5;
    border-radius: 16px;
    background: #fff;
    overflow: hidden;
  }

  &__mock {
    position: absolute;
    inset: 0;
    padding: 16px;
    filter: blur(4px) saturate(0.85);
    opacity: 0.9;
    pointer-events: none;
  }

  &__mock--stats {
    display: grid;
    grid-template-rows: 120px auto 1fr;
    gap: 12px;
  }

  &__mock-card {
    border-radius: 12px;
    border: 1px solid #dbe5df;
    background: linear-gradient(120deg, #f7faf8 0%, #e8efe9 100%);
    min-height: 86px;
  }

  &__mock-card--big {
    min-height: 120px;
  }

  &__mock-row {
    display: grid;
    gap: 10px;
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  &__mock-chart {
    display: grid;
    align-items: end;
    grid-template-columns: repeat(6, minmax(0, 1fr));
    gap: 8px;

    span {
      border-radius: 10px 10px 6px 6px;
      background: linear-gradient(180deg, #72b01d 0%, #255946 100%);
      opacity: 0.55;

      &:nth-child(1) { height: 36%; }
      &:nth-child(2) { height: 58%; }
      &:nth-child(3) { height: 43%; }
      &:nth-child(4) { height: 72%; }
      &:nth-child(5) { height: 49%; }
      &:nth-child(6) { height: 64%; }
    }
  }

  &__mock--calendar {
    display: grid;
    grid-template-rows: auto 1fr;
    gap: 12px;
  }

  &__mock-calendar-head {
    border-radius: 12px;
    border: 1px solid #dbe5df;
    background: linear-gradient(120deg, #f7faf8 0%, #e8efe9 100%);
    height: 48px;
  }

  &__mock-calendar-grid {
    display: grid;
    grid-template-columns: repeat(7, minmax(0, 1fr));
    gap: 8px;

    span {
      border-radius: 10px;
      min-height: 48px;
      border: 1px solid #dde6e1;
      background: #f4f8f6;
    }
  }

  &__mvp-overlay {
    position: absolute;
    inset: 0;
    display: grid;
    place-items: center;
    text-align: center;
    gap: 10px;
    padding: 22px;
    background: radial-gradient(circle at center, rgba(255, 255, 255, 0.78) 0%, rgba(255, 255, 255, 0.93) 78%);

    svg {
      width: 40px;
      height: 40px;
      stroke: #255946;
      stroke-width: 1.8;
      stroke-linecap: round;
      stroke-linejoin: round;
      fill: none;
    }

    strong {
      font-family: t.$font-heading;
      font-size: 18px;
      line-height: 24px;
      color: #2f3d36;
      max-width: 340px;
    }
  }

  &__side-column {
    display: flex;
    flex-direction: column;
    gap: 12px;
    position: sticky;
    top: 108px;
    align-self: start;
  }

  &__calendar-card {
    border: 1px solid #dfebe4;
    border-radius: 18px;
    background: #fff;
    padding: 14px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    box-shadow: 0 10px 24px rgba(31, 70, 53, 0.08);
  }

  &__calendar-toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }

  &__calendar-nav {
    width: 34px;
    height: 34px;
    border-radius: 10px;
    border: 1px solid #d5e6dd;
    background: #f4f9f6;
    color: #255946;
    font-size: 22px;
    line-height: 1;
    display: grid;
    place-items: center;
  }

  &__calendar-pickers {
    flex: 1;
    display: grid;
    grid-template-columns: 1fr 92px;
    gap: 8px;

    select {
      width: 100%;
      border-radius: 10px;
      border: 1px solid #d7e4dd;
      background: #fff;
      min-height: 34px;
      padding: 0 10px;
      font-family: t.$font-heading;
      font-size: 13px;
      color: #3b4d43;
      appearance: none;
    }
  }

  &__calendar-weekdays {
    display: grid;
    grid-template-columns: repeat(7, minmax(0, 1fr));
    gap: 6px;

    span {
      text-align: center;
      font-size: 12px;
      font-family: t.$font-heading;
      color: #7b8d83;
      font-weight: 700;
    }
  }

  &__calendar-grid {
    display: grid;
    grid-template-columns: repeat(7, minmax(0, 1fr));
    gap: 6px;
  }

  &__calendar-cell {
    border: 1px solid #e4ece8;
    border-radius: 10px;
    min-height: 36px;
    background: #fff;
    font-family: t.$font-heading;
    font-size: 13px;
    color: #3a4b42;
    transition: all 0.2s ease;

    &:disabled {
      cursor: default;
    }

    &:not(:disabled):hover {
      border-color: #93b7a6;
      background: #f2f8f5;
    }
  }

  &__calendar-cell--outside {
    color: #a5b2ac;
    background: #f8fbf9;
  }

  &__calendar-cell--today {
    border-color: #255946;
    background: #edf7f2;
    color: #255946;
    font-weight: 700;
  }

  &__calendar-cell--booked {
    border-color: #8fb1f7;
    background: linear-gradient(180deg, #eef4ff 0%, #e2ecff 100%);
    color: #224aa8;
    font-weight: 700;
    text-decoration: underline;
    text-decoration-color: #5f87df;
    text-underline-offset: 2px;
  }

  &__calendar-cell--booked:not(:disabled):hover {
    border-color: #6f96ec;
    background: #dfeaff;
  }

  &__calendar-deal-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
    max-height: 320px;
    overflow-y: auto;
    padding-right: 2px;
  }

  &__calendar-deal-card {
    border: 1px solid #d7e2f8;
    border-radius: 12px;
    background: linear-gradient(180deg, #ffffff 0%, #f5f8ff 100%);
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 10px;

    header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }

    h4 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 15px;
      line-height: 18px;
      color: #23314d;
    }
  }

  &__calendar-deal-status {
    border-radius: 999px;
    background: #eaf0ff;
    color: #3b5aa0;
    border: 1px solid #d1ddf7;
    padding: 4px 8px;
    font-family: t.$font-heading;
    font-size: 11px;
    line-height: 13px;
    font-weight: 700;
    white-space: nowrap;
  }

  &__calendar-deal-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px 10px;

    div {
      border: 1px solid #dfe7f8;
      border-radius: 10px;
      background: #fff;
      padding: 8px;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    span {
      color: #6a7791;
      font-size: 11px;
      line-height: 13px;
      font-family: t.$font-heading;
      font-weight: 700;
      text-transform: uppercase;
    }

    strong {
      color: #25355a;
      font-family: t.$font-heading;
      font-size: 13px;
      line-height: 16px;
      font-weight: 700;
    }
  }

  &__calendar-deal-card footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;

    small {
      color: #5f6f90;
      font-size: 12px;
      line-height: 14px;
      font-family: t.$font-body;
    }

    button {
      min-height: 34px;
      border-radius: 10px;
      border: 1px solid #d0dbf3;
      background: #fff;
      color: #2f57af;
      padding: 0 12px;
      font-family: t.$font-heading;
      font-size: 12px;
      font-weight: 700;

      &:hover {
        border-color: #86a4e8;
      }
    }
  }

  &__quick-actions {
    border: 1px solid #dfebe4;
    border-radius: 18px;
    background: #fff;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  &__quick-line-btn {
    border: 1px solid #d8e6de;
    border-radius: 12px;
    min-height: 44px;
    padding: 0 12px;
    background: #fff;
    color: #255946;
    display: flex;
    align-items: center;
    gap: 10px;
    text-align: left;
    transition: all 0.24s ease;

    &:hover {
      border-color: #255946;
      transform: translateY(-1px);
      box-shadow: 0 8px 16px rgba(37, 89, 70, 0.14);
    }
  }

  &__quick-line-btn--mint .owner-listing-detail__quick-line { background: #72b01d; }
  &__quick-line-btn--emerald .owner-listing-detail__quick-line { background: #028253; }
  &__quick-line-btn--sand .owner-listing-detail__quick-line { background: #f9b73e; }
  &__quick-line-btn--leaf .owner-listing-detail__quick-line { background: #3aae2c; }

  &__quick-line {
    width: 22px;
    height: 2px;
    border-radius: 2px;
    background: #255946;
    flex-shrink: 0;
  }

  &__quick-line-icon {
    width: 16px;
    height: 16px;
    flex-shrink: 0;
    display: grid;
    place-items: center;

    svg {
      width: 16px;
      height: 16px;
      stroke: currentcolor;
      stroke-width: 1.8;
      stroke-linecap: round;
      stroke-linejoin: round;
      fill: none;
    }
  }

  &__quick-line-label {
    font-family: t.$font-heading;
    font-size: 13px;
    line-height: 16px;
    font-weight: 700;
    color: #255946;
  }

  &__map-modal {
    width: min(960px, calc(100vw - 30px));
    height: min(80vh, 720px);
    border-radius: 16px;
    background: #fff;
    border: 1px solid #d7e5dd;
    overflow: hidden;
    display: grid;
    grid-template-rows: auto 1fr;

    header {
      padding: 12px 14px;
      border-bottom: 1px solid #e3ede8;
      display: flex;
      align-items: center;
      justify-content: space-between;

      h3 {
        margin: 0;
        font-family: t.$font-heading;
        font-size: 16px;
        line-height: 20px;
        color: #2f483b;
      }

      button {
        width: 34px;
        height: 34px;
        border-radius: 10px;
        border: 1px solid #d1e0d8;
        background: #fff;
        color: #426255;
        font-size: 22px;
        line-height: 1;
      }
    }

    .owner-listing-detail__map-canvas {
      width: 100%;
      height: 100%;
      border: 0;
      background: #eef4f0;
    }
  }

  &__modal-overlay {
    position: fixed;
    inset: 0;
    z-index: 170;
    background: rgba(0, 0, 0, 0.72);
    display: grid;
    place-items: center;
    padding: 18px;
  }

  &__modal {
    width: min(1220px, calc(100vw - 30px));
    height: min(88vh, 860px);
    border-radius: 16px;
    background: #101010;
    position: relative;
    overflow: hidden;
    display: grid;
    place-items: center;
  }

  &__modal-image {
    width: 100%;
    height: 100%;
    object-fit: contain;
  }

  &__modal-close {
    position: absolute;
    top: 12px;
    right: 12px;
    width: 36px;
    height: 36px;
    border-radius: 10px;
    border: 1px solid rgba(255, 255, 255, 0.28);
    background: rgba(255, 255, 255, 0.12);
    color: #fff;
    font-size: 28px;
    line-height: 1;
    z-index: 2;
  }

  &__modal-nav {
    position: absolute;
    top: 50%;
    transform: translateY(-50%);
    width: 44px;
    height: 44px;
    border-radius: 50%;
    border: 1px solid rgba(255, 255, 255, 0.32);
    background: rgba(255, 255, 255, 0.14);
    color: #fff;
    font-size: 30px;
    line-height: 1;
    display: grid;
    place-items: center;
    z-index: 2;

    &--prev {
      left: 14px;
    }

    &--next {
      right: 14px;
    }
  }

  &__modal-counter {
    position: absolute;
    bottom: 12px;
    left: 50%;
    transform: translateX(-50%);
    border-radius: 10px;
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.24);
    color: #fff;
    font-family: t.$font-heading;
    font-size: 13px;
    font-weight: 700;
    padding: 6px 10px;
    z-index: 2;
  }
}

.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.25s ease, transform 0.25s ease;
}

.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
  transform: translateY(8px);
}

.detail-panel-enter-active,
.detail-panel-leave-active {
  transition: opacity 0.28s ease, transform 0.28s ease;
}

.detail-panel-enter-from,
.detail-panel-leave-to {
  opacity: 0;
  transform: translateY(12px);
}

@media (max-width: 980px) {
  .owner-listing-detail {
    &__workspace {
      grid-template-columns: 1fr;
      margin-top: 18px;
    }

    &__primary-card {
      min-height: initial;
      padding: 14px;
    }

    &__tabs-dock {
      flex-wrap: wrap;
      margin-bottom: 10px;
    }

    &__tabs-rail {
      width: 100%;
      overflow-x: auto;
      scrollbar-width: none;
    }

    &__edit-btn {
      margin-left: 0;
    }

    &__booking-rhythm {
      grid-template-columns: 1fr;
    }

    &__params-list article,
    &__base-row--address {
      flex-direction: column;
      align-items: flex-start;
      justify-content: flex-start;
    }

    &__base-row--address span {
      max-width: 100%;
    }

    &__price-line {
      flex-direction: column;
      align-items: flex-start;
      gap: 4px;
    }

    &__map-modal {
      height: min(72vh, 620px);
    }

    &__panel--mock {
      min-height: 460px;
    }

    &__gallery {
      width: calc(100% + 28px);
      margin-left: -14px;
      margin-right: -14px;
      height: 240px;
      min-height: 240px;
    }

    &__mosaic {
      min-height: 240px;
    }

    &__tile {
      min-height: 100%;
    }

    &__empty-photos {
      min-height: 240px;
    }

    &__calendar-pickers {
      grid-template-columns: 1fr 84px;
    }

    &__calendar-deal-grid {
      grid-template-columns: 1fr;
    }

    &__calendar-deal-card footer {
      flex-direction: column;
      align-items: flex-start;
    }

    &__side-column {
      position: static;
      top: auto;
    }
  }
}
</style>
