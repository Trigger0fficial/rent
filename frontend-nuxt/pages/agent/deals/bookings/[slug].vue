<template>
  <section class="agent-listing-detail">
    <header class="agent-listing-detail__header">
      <NuxtLink to="/agent/deals/bookings" class="agent-listing-detail__back-link">← Вернуться к бронированиям</NuxtLink>
    </header>

    <div v-if="loading" class="agent-listing-detail__state agent-listing-detail__state--loading">
      <div class="agent-listing-detail__loading-spinner" />
      <p>Загружаем детальную страницу...</p>
    </div>

    <div v-else-if="!listing" class="agent-listing-detail__state">
      Объявление не найдено.
    </div>

    <div v-else class="agent-listing-detail__content">
      <section class="agent-listing-detail__intro">
        <h1>{{ listing.title }}</h1>
        <p>{{ listingAddress }}</p>
      </section>

      <section class="agent-listing-detail__gallery">
        <div
          v-if="visiblePhotos.length"
          class="agent-listing-detail__mosaic"
          :class="`agent-listing-detail__mosaic--${layoutCount}`"
        >
          <button
            v-for="(photo, index) in visiblePhotos"
            :key="`photo-${index}`"
            type="button"
            :class="['agent-listing-detail__tile', `agent-listing-detail__tile--${index + 1}`]"
            @click="openGallery(index)"
          >
            <img
              class="agent-listing-detail__tile-image"
              :src="photo"
              :alt="`Фото объекта ${index + 1}`"
              :class="{ 'agent-listing-detail__tile-image--blur': hasMorePhotos && index === 4 }"
            >
            <span v-if="hasMorePhotos && index === 4" class="agent-listing-detail__more-overlay">
              <strong>+{{ extraPhotosCount }}</strong>
            </span>
          </button>
        </div>

        <div v-else class="agent-listing-detail__empty-photos">
          Фотографии пока не добавлены
        </div>
      </section>

      <section class="agent-listing-detail__workspace">
        <article class="agent-listing-detail__main">
          <section class="agent-listing-detail__block">
            <h3>{{ listing.kind === 'yacht' ? 'О яхте' : 'Об объекте' }}</h3>
            <p class="agent-listing-detail__description">
              {{ listing.description || 'Описание пока не заполнено.' }}
            </p>
            <div class="agent-listing-detail__params">
              <article v-for="item in parameterItems" :key="item.label">
                <span>{{ item.label }}</span>
                <strong>{{ item.value }}</strong>
              </article>
            </div>
          </section>

          <section class="agent-listing-detail__block agent-listing-detail__block--calendar">
            <header class="agent-listing-detail__calendar-head">
              <h3>Календарь бронирования</h3>
              <div class="agent-listing-detail__calendar-nav">
                <button type="button" :disabled="calendarLoading" @click="shiftCalendar(-1)">‹</button>
                <button type="button" :disabled="calendarLoading" @click="shiftCalendar(1)">›</button>
              </div>
            </header>

            <div class="agent-listing-detail__months">
              <article
                v-for="month in calendarMonths"
                :key="month.key"
                class="agent-listing-detail__month"
              >
                <h4>{{ month.title }}</h4>
                <div class="agent-listing-detail__weekdays">
                  <span v-for="day in weekdays" :key="`${month.key}-${day}`">{{ day }}</span>
                </div>
                <div class="agent-listing-detail__calendar-grid">
                  <button
                    v-for="cell in month.cells"
                    :key="cell.key"
                    type="button"
                    class="agent-listing-detail__cell"
                    :class="{
                      'agent-listing-detail__cell--outside': !cell.inCurrentMonth,
                      'agent-listing-detail__cell--today': cell.isToday,
                      'agent-listing-detail__cell--unavailable': cell.inCurrentMonth && !cell.available,
                      'agent-listing-detail__cell--start': selectedStart === cell.iso,
                      'agent-listing-detail__cell--end': selectedEnd === cell.iso,
                      'agent-listing-detail__cell--range': isInRange(cell.iso),
                    }"
                    :disabled="!canSelectCell(cell)"
                    @click="selectCalendarDay(cell)"
                  >
                    <span>{{ cell.day }}</span>
                    <small v-if="cell.inCurrentMonth && cell.available">
                      {{ formatCompactPrice(cell.pricePerDay) }}
                    </small>
                  </button>
                </div>
              </article>
            </div>

            <div class="agent-listing-detail__calendar-foot">
              <span>Минимальный срок: {{ minStayNights }} сут.</span>
              <span v-if="selectedStart && selectedEnd">Выбрано: {{ selectedNights }} сут.</span>
            </div>
          </section>
        </article>

        <aside class="agent-listing-detail__sidebar">
          <section class="agent-listing-detail__booking-card">
            <div class="agent-listing-detail__price-line">
              <strong>{{ formatRubles(pricePerDay) }}</strong>
              <span>за сутки</span>
            </div>

            <div class="agent-listing-detail__guests">
              <span>Гостей</span>
              <div>
                <button type="button" @click="changeResidents(-1)">−</button>
                <strong>{{ residentsCount }}</strong>
                <button type="button" @click="changeResidents(1)">+</button>
              </div>
            </div>

            <div class="agent-listing-detail__total">
              <span>Стоимость</span>
              <strong>{{ selectedNights ? formatRubles(totalAmount) : '—' }}</strong>
            </div>

            <div class="agent-listing-detail__secure-toggle">
              <div>
                <strong>Воспользоваться безопасной сделкой</strong>
                <p>{{ useSecureDeal ? 'Средства будут зарезервированы внутри системы' : 'Оплата пройдет вне системы, без резервирования' }}</p>
              </div>
              <button
                type="button"
                class="agent-listing-detail__switch"
                :class="{ 'agent-listing-detail__switch--active': useSecureDeal }"
                :aria-pressed="useSecureDeal ? 'true' : 'false'"
                @click="useSecureDeal = !useSecureDeal"
              >
                <span />
              </button>
            </div>

            <button
              type="button"
              class="agent-listing-detail__book-btn"
              :disabled="!isBookingReady || bookingSubmitting"
              @click="openBookingModal"
            >
              {{ bookingSubmitting ? 'Обрабатываем...' : 'Забронировать' }}
            </button>
          </section>
        </aside>
      </section>
    </div>

    <Transition name="modal-fade">
      <div v-if="galleryModal.open && listing" class="agent-listing-detail__modal-overlay">
        <div class="agent-listing-detail__gallery-modal">
          <button type="button" class="agent-listing-detail__modal-close" @click="closeGallery">×</button>
          <button type="button" class="agent-listing-detail__modal-nav agent-listing-detail__modal-nav--prev" @click="prevPhoto">‹</button>
          <img
            :src="listing.photos[galleryModal.index]"
            :alt="`Фото ${galleryModal.index + 1}`"
            class="agent-listing-detail__modal-image"
          >
          <button type="button" class="agent-listing-detail__modal-nav agent-listing-detail__modal-nav--next" @click="nextPhoto">›</button>
          <div class="agent-listing-detail__modal-counter">{{ galleryModal.index + 1 }} / {{ listing.photos.length }}</div>
        </div>
      </div>
    </Transition>

    <Transition name="modal-fade">
      <div v-if="bookingModal.open" class="agent-listing-detail__modal-overlay">
        <div class="agent-listing-detail__booking-modal">
          <header>
            <div class="agent-listing-detail__booking-header-main">
              <h3>{{ bookingModal.step === 1 ? 'Данные гостей' : 'Подтверждение брони' }}</h3>
              <div class="agent-listing-detail__booking-steps">
                <span :class="{ 'agent-listing-detail__booking-step-chip--active': bookingModal.step === 1 }">1. Гости</span>
                <span :class="{ 'agent-listing-detail__booking-step-chip--active': bookingModal.step === 2 }">2. Подтверждение</span>
              </div>
            </div>
            <button type="button" aria-label="Закрыть" @click="closeBookingModal">×</button>
          </header>

          <section v-if="bookingModal.step === 1" class="agent-listing-detail__booking-step">
            <UiField label="Контактный телефон" required :error="formErrors.contactPhone">
              <UiInput v-model="bookingForm.contactPhone" placeholder="+7 (___) ___-__-__" />
            </UiField>

            <UiField label="Email для связи" :error="formErrors.contactEmail">
              <UiInput v-model="bookingForm.contactEmail" type="email" placeholder="example@mail.ru" />
            </UiField>

            <UiField label="Примечание">
              <textarea
                v-model="bookingForm.bookingNote"
                class="agent-listing-detail__textarea"
                placeholder="Дополнительные пожелания или комментарии"
              />
            </UiField>

            <div class="agent-listing-detail__guest-list">
              <article
                v-for="(guest, index) in bookingForm.guests"
                :key="`guest-${index}`"
                class="agent-listing-detail__guest-card"
              >
                <h4>Гость {{ index + 1 }}</h4>

                <UiField :label="`ФИО гостя ${index + 1}`" required :error="guestError(index, 'fullName')">
                  <UiInput v-model="guest.fullName" placeholder="Иванов Иван Иванович" />
                </UiField>

                <UiField label="Дата рождения" required :error="guestError(index, 'birthDate')">
                  <UiDatePicker v-model="guest.birthDate" placeholder="Выберите дату рождения" />
                </UiField>

                <div class="agent-listing-detail__booking-grid">
                  <UiField label="Серия паспорта" required :error="guestError(index, 'passportSeries')">
                    <UiInput v-model="guest.passportSeries" placeholder="0000" />
                  </UiField>
                  <UiField label="Номер паспорта" required :error="guestError(index, 'passportNumber')">
                    <UiInput v-model="guest.passportNumber" placeholder="000000" />
                  </UiField>
                </div>

                <UiField label="Кем выдан" required :error="guestError(index, 'passportIssuedBy')">
                  <UiInput v-model="guest.passportIssuedBy" placeholder="УФМС..." />
                </UiField>

                <UiField label="Дата выдачи" required :error="guestError(index, 'passportIssuedDate')">
                  <UiDatePicker v-model="guest.passportIssuedDate" />
                </UiField>
              </article>
            </div>

            <footer class="agent-listing-detail__booking-actions">
              <button type="button" class="agent-listing-detail__ghost-btn" @click="closeBookingModal">Отмена</button>
              <button type="button" class="agent-listing-detail__primary-btn" @click="goToConfirmStep">Продолжить</button>
            </footer>
          </section>

          <section v-else class="agent-listing-detail__booking-step">
            <h4 class="agent-listing-detail__confirm-title">Проверьте параметры брони</h4>
            <div class="agent-listing-detail__confirm-rows">
              <div>
                <span>Объект</span>
                <strong>{{ listing?.title || '—' }}</strong>
              </div>
              <div>
                <span>Период проживания</span>
                <strong>{{ formatDate(selectedStart) }} — {{ formatDate(selectedEnd) }}</strong>
              </div>
              <div>
                <span>Ночей</span>
                <strong>{{ selectedNights }}</strong>
              </div>
              <div>
                <span>Количество гостей</span>
                <strong>{{ residentsCount }}</strong>
              </div>
              <div>
                <span>Контактный телефон</span>
                <strong>{{ bookingForm.contactPhone }}</strong>
              </div>
            </div>
            <div class="agent-listing-detail__confirm-total-line">
              <span>{{ useSecureDeal ? 'Итог к резервированию' : 'Итог к оплате вне системы' }}</span>
              <strong>{{ formatRubles(totalAmount) }}</strong>
            </div>
            <p class="agent-listing-detail__confirm-note">
              {{ useSecureDeal
                ? 'После подтверждения средства резервируются на замороженных счетах.'
                : 'Безопасная сделка отключена: резервирование и списание средств не выполняется.' }}
            </p>

            <footer class="agent-listing-detail__booking-actions">
              <button type="button" class="agent-listing-detail__ghost-btn" :disabled="bookingSubmitting" @click="bookingModal.step = 1">
                Назад
              </button>
              <button
                type="button"
                class="agent-listing-detail__primary-btn"
                :disabled="bookingSubmitting"
                @click="submitBooking"
              >
                {{ bookingSubmitting ? 'Создаем бронь...' : (useSecureDeal ? 'Подтвердить и оплатить' : 'Подтвердить бронирование') }}
              </button>
            </footer>
          </section>
        </div>
      </div>
    </Transition>

    <Transition name="modal-fade">
      <div v-if="bookingErrorModal.open" class="agent-listing-detail__modal-overlay">
        <div class="agent-listing-detail__error-modal">
          <h3>{{ bookingErrorModal.title }}</h3>
          <p>{{ bookingErrorModal.message }}</p>
          <footer>
            <button type="button" class="agent-listing-detail__ghost-btn" @click="closeBookingErrorModal">Закрыть</button>
            <button
              v-if="bookingErrorModal.insufficientFunds"
              type="button"
              class="agent-listing-detail__primary-btn"
              @click="goToAccountPage"
            >
              Перейти в личный кабинет
            </button>
          </footer>
        </div>
      </div>
    </Transition>
  </section>
</template>

<script setup lang="ts">
import { createAgentDeal, getAgentListingBySlug, getAgentListingCalendar } from '~/services/dealsService'
import type { AgentListingCalendarDay } from '~/types/deals'
import type { ListingDetail } from '~/types/listings'

definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})

type CalendarCell = {
  key: string
  iso: string
  day: number
  inCurrentMonth: boolean
  isToday: boolean
  available: boolean
  reason: string
  pricePerDay: string
}

type GuestForm = {
  fullName: string
  birthDate: string
  passportSeries: string
  passportNumber: string
  passportIssuedBy: string
  passportIssuedDate: string
}

type GuestErrorMap = Record<'fullName' | 'birthDate' | 'passportSeries' | 'passportNumber' | 'passportIssuedBy' | 'passportIssuedDate', string>

const route = useRoute()
const { push: notify } = useNotifications()

const loading = ref(true)
const listing = ref<ListingDetail | null>(null)

const galleryModal = reactive({
  open: false,
  index: 0,
})

const calendarCursor = ref(startOfMonth(new Date()))
const calendarLoading = ref(false)
const calendarDays = reactive<Record<string, AgentListingCalendarDay>>({})
const loadedCalendarMonths = reactive<Record<string, boolean>>({})
const minStayNights = ref(1)

const selectedStart = ref('')
const selectedEnd = ref('')
const residentsCount = ref(1)
const useSecureDeal = ref(true)

const bookingSubmitting = ref(false)
const bookingModal = reactive({
  open: false,
  step: 1 as 1 | 2,
})
const bookingForm = reactive({
  contactPhone: '',
  contactEmail: '',
  guests: [] as GuestForm[],
  bookingNote: '',
})
const formErrors = reactive<Record<string, string>>({
  contactPhone: '',
  contactEmail: '',
})
const guestErrors = ref<GuestErrorMap[]>([])
const bookingErrorModal = reactive({
  open: false,
  title: '',
  message: '',
  insufficientFunds: false,
})

const weekdays = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
const monthNames = [
  'Январь',
  'Февраль',
  'Март',
  'Апрель',
  'Май',
  'Июнь',
  'Июль',
  'Август',
  'Сентябрь',
  'Октябрь',
  'Ноябрь',
  'Декабрь',
]

const visiblePhotos = computed(() => (listing.value?.photos || []).slice(0, 5))
const extraPhotosCount = computed(() => Math.max(0, (listing.value?.photos.length || 0) - 5))
const hasMorePhotos = computed(() => extraPhotosCount.value > 0)
const layoutCount = computed(() => {
  const count = visiblePhotos.value.length
  return count > 5 ? 5 : count
})

const listingAddress = computed(() => (
  listing.value?.details?.bookingAddress
  || listing.value?.details?.apartment?.address
  || listing.value?.branchInfo?.address
  || '—'
))

const parameterItems = computed(() => {
  const detail = listing.value?.details
  if (!listing.value || !detail) return []
  if (listing.value.kind === 'yacht') {
    return [
      { label: 'Марина', value: displayValue(detail.yacht?.marina) },
      { label: 'Название', value: displayValue(detail.yacht?.yachtName) },
      { label: 'Длина (ft)', value: displayValue(detail.yacht?.lengthFt) },
      { label: 'Вместимость', value: displayValue(detail.yacht?.capacity) },
      { label: 'Кают', value: displayValue(detail.yacht?.cabins) },
    ]
  }
  return [
    { label: 'Адрес', value: displayValue(detail.apartment?.address || detail.bookingAddress) },
    { label: 'Комнат', value: displayValue(detail.apartment?.rooms) },
    { label: 'Этаж', value: displayValue(detail.apartment?.floor) },
    { label: 'Площадь', value: displayValue(detail.apartment?.areaSqm ? `${detail.apartment.areaSqm} м²` : '') },
  ]
})

const pricePerDay = computed(() => {
  const fromDetail = listing.value?.details?.pricePerDay || listing.value?.pricePerDay || '0'
  const digits = String(fromDetail).replace(/\D/g, '')
  return Number(digits || '0')
})
const selectedNights = computed(() => {
  if (!selectedStart.value || !selectedEnd.value) return 0
  return diffDays(selectedStart.value, selectedEnd.value)
})
const totalAmount = computed(() => selectedNights.value * pricePerDay.value)
const isBookingReady = computed(() => Boolean(selectedStart.value && selectedEnd.value && selectedNights.value >= minStayNights.value))

const calendarMonths = computed(() => {
  const first = startOfMonth(calendarCursor.value)
  const second = addMonths(first, 1)
  return [first, second].map((monthDate) => ({
    key: `${monthDate.getFullYear()}-${monthDate.getMonth() + 1}`,
    title: `${monthNames[monthDate.getMonth()]} ${monthDate.getFullYear()}`,
    cells: buildCalendarCells(monthDate),
  }))
})

function displayValue(value: unknown) {
  if (value === null || value === undefined) return '—'
  const text = String(value).trim()
  return text || '—'
}

function toIsoDate(value: Date) {
  return `${value.getFullYear()}-${String(value.getMonth() + 1).padStart(2, '0')}-${String(value.getDate()).padStart(2, '0')}`
}

function parseIsoDate(value: string) {
  const [year, month, day] = value.split('-').map(Number)
  return new Date(year, month - 1, day)
}

function startOfMonth(value: Date) {
  return new Date(value.getFullYear(), value.getMonth(), 1)
}

function addMonths(value: Date, step: number) {
  return new Date(value.getFullYear(), value.getMonth() + step, 1)
}

function addDays(value: string, step: number) {
  const date = parseIsoDate(value)
  date.setDate(date.getDate() + step)
  return toIsoDate(date)
}

function diffDays(fromIso: string, toIso: string) {
  const from = parseIsoDate(fromIso).getTime()
  const to = parseIsoDate(toIso).getTime()
  return Math.max(0, Math.round((to - from) / 86400000))
}

function monthKey(year: number, month1: number) {
  return `${year}-${month1}`
}

function formatRubles(value: string | number) {
  const number = typeof value === 'number' ? value : Number(String(value).replace(/\D/g, ''))
  return `${new Intl.NumberFormat('ru-RU').format(Math.max(0, number || 0))} ₽`
}

function formatCompactPrice(value: string | number) {
  const raw = String(value ?? '')
    .trim()
    .replace(/\u00A0/g, ' ')
    .replace(/₽/g, '')
    .replace(/\s+/g, '')
    .replace(',', '.')
    .replace(/[^\d.]/g, '')
  if (!raw) return ''

  const number = Number(raw)
  if (!Number.isFinite(number) || number <= 0) return ''

  const compact = Math.round((number / 1000) * 10) / 10
  return `${compact.toFixed(1).replace(/\.0$/, '')}к`
}

function formatDate(value: string) {
  if (!value) return '—'
  return parseIsoDate(value).toLocaleDateString('ru-RU')
}

function createGuestForm(): GuestForm {
  return {
    fullName: '',
    birthDate: '',
    passportSeries: '',
    passportNumber: '',
    passportIssuedBy: '',
    passportIssuedDate: '',
  }
}

function createGuestErrors(): GuestErrorMap {
  return {
    fullName: '',
    birthDate: '',
    passportSeries: '',
    passportNumber: '',
    passportIssuedBy: '',
    passportIssuedDate: '',
  }
}

function syncGuestsToResidents() {
  const target = residentsCount.value
  while (bookingForm.guests.length < target) {
    bookingForm.guests.push(createGuestForm())
    guestErrors.value.push(createGuestErrors())
  }
  while (bookingForm.guests.length > target) {
    bookingForm.guests.pop()
    guestErrors.value.pop()
  }
}

function guestError(index: number, key: keyof GuestErrorMap) {
  return guestErrors.value[index]?.[key] || ''
}

function openBookingErrorModal(message: string) {
  const normalized = message.toLowerCase()
  const insufficient = normalized.includes('недостаточно средств')
    || normalized.includes('недостаточно')
    || normalized.includes('insufficient')
  bookingErrorModal.open = true
  bookingErrorModal.insufficientFunds = insufficient
  bookingErrorModal.title = insufficient ? 'Недостаточно средств' : 'Ошибка бронирования'
  bookingErrorModal.message = message
}

function closeBookingErrorModal() {
  bookingErrorModal.open = false
  bookingErrorModal.title = ''
  bookingErrorModal.message = ''
  bookingErrorModal.insufficientFunds = false
}

function goToAccountPage() {
  closeBookingErrorModal()
  void navigateTo('/agent/profile')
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

function shiftCalendar(step: number) {
  calendarCursor.value = addMonths(calendarCursor.value, step)
}

function canSelectCell(cell: CalendarCell) {
  return cell.inCurrentMonth && cell.available
}

function isInRange(iso: string) {
  if (!selectedStart.value || !selectedEnd.value) return false
  return iso > selectedStart.value && iso < selectedEnd.value
}

function buildCalendarCells(monthDate: Date): CalendarCell[] {
  const year = monthDate.getFullYear()
  const month = monthDate.getMonth()
  const firstDay = new Date(year, month, 1)
  const shift = (firstDay.getDay() + 6) % 7
  const daysInMonth = new Date(year, month + 1, 0).getDate()
  const prevDays = new Date(year, month, 0).getDate()
  const todayIso = toIsoDate(new Date())
  const cells: CalendarCell[] = []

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
    const source = calendarDays[iso]
    const available = inCurrentMonth ? Boolean(source?.available) : false
    cells.push({
      key: `${cellYear}-${cellMonth}-${day}-${index}`,
      iso,
      day,
      inCurrentMonth,
      isToday: iso === todayIso,
      available,
      reason: source?.reason || '',
      pricePerDay: source?.pricePerDay || String(pricePerDay.value || 0),
    })
  }
  return cells
}

function isRangeAvailable(startIso: string, endIso: string) {
  let cursor = startIso
  while (cursor < endIso) {
    const point = calendarDays[cursor]
    if (!point || !point.available) return false
    cursor = addDays(cursor, 1)
  }
  return true
}

function selectCalendarDay(cell: CalendarCell) {
  if (!canSelectCell(cell)) return

  if (!selectedStart.value || (selectedStart.value && selectedEnd.value)) {
    selectedStart.value = cell.iso
    selectedEnd.value = ''
    return
  }

  if (cell.iso <= selectedStart.value) {
    selectedStart.value = cell.iso
    selectedEnd.value = ''
    return
  }

  const nights = diffDays(selectedStart.value, cell.iso)
  if (nights < minStayNights.value) {
    notify(`Минимальный срок брони: ${minStayNights.value} сут.`, 'error')
    return
  }
  if (!isRangeAvailable(selectedStart.value, cell.iso)) {
    notify('В выбранном диапазоне есть недоступные даты', 'error')
    return
  }
  selectedEnd.value = cell.iso
}

function changeResidents(step: number) {
  residentsCount.value = Math.max(1, Math.min(20, residentsCount.value + step))
  syncGuestsToResidents()
}

function resetBookingForm() {
  bookingForm.contactPhone = ''
  bookingForm.contactEmail = ''
  bookingForm.guests = []
  bookingForm.bookingNote = ''
  useSecureDeal.value = true
  guestErrors.value = []
  for (const key of Object.keys(formErrors)) formErrors[key] = ''
  syncGuestsToResidents()
}

function closeBookingModal() {
  bookingModal.open = false
  bookingModal.step = 1
}

function openBookingModal() {
  if (!isBookingReady.value) return
  bookingModal.open = true
  bookingModal.step = 1
}

function validateBookingStep() {
  for (const key of Object.keys(formErrors)) formErrors[key] = ''
  guestErrors.value = bookingForm.guests.map(() => createGuestErrors())
  let valid = true

  if (!bookingForm.contactPhone.trim()) {
    formErrors.contactPhone = 'Введите телефон'
    valid = false
  }
  if (bookingForm.contactEmail.trim() && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(bookingForm.contactEmail.trim())) {
    formErrors.contactEmail = 'Некорректный email'
    valid = false
  }

  bookingForm.guests.forEach((guest, index) => {
    const errors = guestErrors.value[index] || createGuestErrors()
    if (!guestErrors.value[index]) {
      guestErrors.value[index] = errors
    }
    if (!guest.fullName.trim()) {
      errors.fullName = 'Введите ФИО'
      valid = false
    }
    if (!guest.birthDate) {
      errors.birthDate = 'Укажите дату рождения'
      valid = false
    }
    if (!guest.passportSeries.trim()) {
      errors.passportSeries = 'Введите серию'
      valid = false
    }
    if (!guest.passportNumber.trim()) {
      errors.passportNumber = 'Введите номер'
      valid = false
    }
    if (!guest.passportIssuedBy.trim()) {
      errors.passportIssuedBy = 'Укажите кем выдан'
      valid = false
    }
    if (!guest.passportIssuedDate) {
      errors.passportIssuedDate = 'Укажите дату выдачи'
      valid = false
    }
  })

  if (bookingForm.guests.length !== residentsCount.value) {
    notify('Количество заполненных гостей не совпадает с выбранным количеством', 'error')
    valid = false
  }
  return valid
}

function goToConfirmStep() {
  if (!validateBookingStep()) return
  bookingModal.step = 2
}

function clearCalendarCache() {
  for (const key of Object.keys(calendarDays)) delete calendarDays[key]
  for (const key of Object.keys(loadedCalendarMonths)) delete loadedCalendarMonths[key]
}

async function loadCalendarForMonth(targetMonth: Date) {
  const slug = String(route.params.slug || '')
  if (!slug) return
  const year = targetMonth.getFullYear()
  const month = targetMonth.getMonth() + 1
  const key = monthKey(year, month)
  if (loadedCalendarMonths[key]) return

  const payload = await getAgentListingCalendar(slug, year, month)
  minStayNights.value = Math.max(1, payload.minStayNights)
  for (const day of payload.days) {
    calendarDays[day.date] = day
  }
  loadedCalendarMonths[key] = true
}

async function ensureCalendarMonths() {
  if (!listing.value) return
  calendarLoading.value = true
  try {
    const first = startOfMonth(calendarCursor.value)
    const second = addMonths(first, 1)
    await loadCalendarForMonth(first)
    await loadCalendarForMonth(second)
  } catch (error) {
    notify(error instanceof Error ? error.message : 'Не удалось загрузить календарь', 'error')
  } finally {
    calendarLoading.value = false
  }
}

async function loadPage() {
  loading.value = true
  try {
    const slug = String(route.params.slug || '').trim()
    if (!slug) {
      listing.value = null
      return
    }
    listing.value = await getAgentListingBySlug(slug)
    clearCalendarCache()
    selectedStart.value = ''
    selectedEnd.value = ''
    calendarCursor.value = startOfMonth(new Date())
    syncGuestsToResidents()
    await ensureCalendarMonths()
  } catch (error) {
    listing.value = null
    notify(error instanceof Error ? error.message : 'Не удалось загрузить детальную страницу', 'error')
  } finally {
    loading.value = false
  }
}

async function submitBooking() {
  if (!listing.value || !selectedStart.value || !selectedEnd.value) return
  bookingSubmitting.value = true
  try {
    const result = await createAgentDeal({
      listingSlug: listing.value.slug,
      checkInDate: selectedStart.value,
      checkOutDate: selectedEnd.value,
      residentsCount: residentsCount.value,
      useSecureDeal: useSecureDeal.value,
      contactPhone: bookingForm.contactPhone.trim(),
      contactEmail: bookingForm.contactEmail.trim(),
      guests: bookingForm.guests.map((guest) => ({
        fullName: guest.fullName.trim(),
        birthDate: guest.birthDate,
        passportSeries: guest.passportSeries.trim(),
        passportNumber: guest.passportNumber.trim(),
        passportIssuedBy: guest.passportIssuedBy.trim(),
        passportIssuedDate: guest.passportIssuedDate,
      })),
      bookingNote: bookingForm.bookingNote.trim(),
    })
    notify(`${result.message}. Сделка #${result.deal.id}`, 'success')
    closeBookingModal()
    resetBookingForm()
    selectedStart.value = ''
    selectedEnd.value = ''
    clearCalendarCache()
    await ensureCalendarMonths()
  } catch (error) {
    openBookingErrorModal(error instanceof Error ? error.message : 'Не удалось создать бронирование')
  } finally {
    bookingSubmitting.value = false
  }
}

watch(
  () => [calendarCursor.value.getFullYear(), calendarCursor.value.getMonth()],
  () => {
    void ensureCalendarMonths()
  },
)

watch(residentsCount, () => {
  syncGuestsToResidents()
})

watch(
  () => route.params.slug,
  () => {
    resetBookingForm()
    closeBookingModal()
    closeBookingErrorModal()
    void loadPage()
  },
)

onMounted(() => {
  resetBookingForm()
  syncGuestsToResidents()
  void loadPage()
})
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.agent-listing-detail {
  display: flex;
  flex-direction: column;
  gap: 14px;

  &__back-link {
    color: t.$color-primary;
    font-family: t.$font-heading;
    font-size: 14px;
    font-weight: 600;
  }

  &__state {
    min-height: 260px;
    border: 1px solid #e7ece8;
    border-radius: 16px;
    background: #fff;
    display: grid;
    place-items: center;
    color: #5d5c5c;
    font-size: 14px;
  }

  &__state--loading {
    min-height: calc(100vh - 210px);
    padding: 20px;
    display: grid;
    place-items: center;
    gap: 14px;

    p {
      margin: 0;
      color: #5d5c5c;
      font-size: 14px;
      line-height: 18px;
      font-family: t.$font-heading;
    }
  }

  &__loading-spinner {
    width: 78px;
    height: 78px;
    border-radius: 50%;
    border: 6px solid #dcebe3;
    border-top-color: #255946;
    border-right-color: #3ea57b;
    animation: loading-spin 0.9s linear infinite;
    box-shadow: 0 12px 24px rgba(31, 70, 53, 0.18);
  }

  &__content {
    border: 1px solid #e7ece8;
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
      font-size: 30px;
      line-height: 34px;
      color: #373737;
    }

    p {
      margin: 8px 0 0;
      color: #5d5c5c;
      font-size: 14px;
      line-height: 18px;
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
    display: grid;
    gap: 8px;
    grid-template-areas: 'a';
    grid-template-columns: 1fr;
    grid-template-rows: 1fr;

    &--1 { grid-template-areas: 'a'; }
    &--2 { grid-template-areas: 'a b'; grid-template-columns: 1fr 1fr; }
    &--3 {
      grid-template-areas: 'a b' 'a c';
      grid-template-columns: 1fr 1fr;
      grid-template-rows: 1fr 1fr;
    }
    &--4 {
      grid-template-areas: 'a b b' 'a c d';
      grid-template-columns: 1fr 1fr 1fr;
      grid-template-rows: 1fr 1fr;
    }
    &--5 {
      grid-template-areas: 'a a b' 'c d e';
      grid-template-columns: 1fr 1fr 1fr;
      grid-template-rows: 1fr 1fr;
    }
  }

  &__tile { border: none; padding: 0; border-radius: 14px; overflow: hidden; position: relative; background: #edf3ef; cursor: pointer; }
  &__tile--1 { grid-area: a; }
  &__tile--2 { grid-area: b; }
  &__tile--3 { grid-area: c; }
  &__tile--4 { grid-area: d; }
  &__tile--5 { grid-area: e; }

  &__tile-image {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.3s ease, filter 0.3s ease;
  }

  &__tile:hover &__tile-image {
    transform: scale(1.02);
  }

  &__tile-image--blur {
    filter: blur(2px) brightness(0.72);
  }

  &__empty-photos {
    width: 100%;
    height: 100%;
    border-radius: 14px;
    border: 1px dashed #d5dfda;
    background: #f5f8f6;
    display: grid;
    place-items: center;
    color: #6a6a6a;
  }

  &__more-overlay {
    position: absolute;
    inset: 0;
    background: rgba(0, 0, 0, 0.5);
    display: grid;
    place-items: center;

    strong {
      color: #fff;
      font-size: 26px;
      font-family: t.$font-heading;
      font-weight: 800;
    }
  }

  &__workspace {
    display: grid;
    grid-template-columns: minmax(0, 2fr) minmax(320px, 1fr);
    gap: 16px;
    align-items: start;
  }

  &__main {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  &__block {
    border: 1px solid #deebe4;
    border-radius: 18px;
    background: #fff;
    padding: 16px;

    h3 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 18px;
      color: #2d4337;
    }
  }

  &__description {
    margin: 10px 0 0;
    color: #4f5d56;
    font-size: 14px;
    line-height: 20px;
  }

  &__params {
    margin-top: 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;

    article {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      border-bottom: 1px dashed #d9e6de;
      padding-bottom: 8px;
      gap: 10px;
    }

    span {
      font-size: 13px;
      color: #5d7568;
    }

    strong {
      font-family: t.$font-heading;
      font-size: 14px;
      color: #2e4739;
    }
  }

  &__block--calendar {
    background: linear-gradient(180deg, #fff 0%, #f8fcfa 100%);
  }

  &__calendar-head {
    display: flex;
    align-items: center;
    justify-content: space-between;

    h3 {
      margin: 0;
    }
  }

  &__calendar-nav {
    display: flex;
    gap: 8px;

    button {
      width: 32px;
      height: 32px;
      border-radius: 10px;
      border: 1px solid #d6e5dd;
      background: #fff;
      color: #255946;
      font-size: 20px;
      line-height: 1;
    }
  }

  &__months {
    margin-top: 12px;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
  }

  &__month {
    border: 1px solid #dce9e2;
    border-radius: 14px;
    background: #fff;
    padding: 10px;

    h4 {
      margin: 0 0 8px;
      font-family: t.$font-heading;
      font-size: 14px;
      color: #2e4739;
    }
  }

  &__weekdays,
  &__calendar-grid {
    display: grid;
    grid-template-columns: repeat(7, minmax(0, 1fr));
    gap: 4px;
  }

  &__weekdays span {
    text-align: center;
    font-size: 11px;
    color: #8a9c93;
    font-family: t.$font-heading;
  }

  &__cell {
    min-height: 46px;
    border: 1px solid #e2ece7;
    border-radius: 10px;
    background: #fff;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 2px;
    font-family: t.$font-heading;
    font-size: 12px;
    color: #335143;
    transition: all 0.2s ease;

    small {
      font-family: t.$font-body;
      font-size: 10px;
      color: #86a193;
      line-height: 11px;
    }

    &:hover:not(:disabled) {
      border-color: #9fc2b0;
      background: #f5fbf8;
    }
  }

  &__cell:disabled {
    cursor: not-allowed;
  }

  &__cell--outside {
    opacity: 0.35;
    background: #f8fbf9;
  }

  &__cell--today {
    border-color: #255946;
  }

  &__cell--unavailable {
    background: #f6f1f1;
    border-color: #ecdada;
    color: #b78585;
  }

  &__cell--range {
    background: #e9f5ef;
    border-color: #b8d8c9;
  }

  &__cell--start,
  &__cell--end {
    background: #255946;
    border-color: #255946;
    color: #fff;
  }

  &__calendar-foot {
    margin-top: 10px;
    display: flex;
    flex-wrap: wrap;
    gap: 8px;

    span {
      border: 1px solid #d5e6de;
      border-radius: 999px;
      padding: 6px 10px;
      font-size: 12px;
      color: #4f6a5c;
    }
  }

  &__sidebar {
    position: sticky;
    top: 108px;
  }

  &__booking-card {
    border: 1px solid #dfebe4;
    border-radius: 18px;
    background: #fff;
    padding: 14px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    box-shadow: 0 10px 24px rgba(31, 70, 53, 0.08);
  }

  &__price-line {
    display: flex;
    align-items: baseline;
    gap: 8px;

    strong {
      font-family: t.$font-heading;
      font-size: 30px;
      line-height: 32px;
      color: #255946;
    }

    span {
      font-size: 12px;
      text-transform: uppercase;
      color: #7a8d84;
      font-weight: 700;
    }
  }

  &__guests {
    display: flex;
    align-items: center;
    justify-content: space-between;

    span {
      color: #5d5c5c;
      font-size: 13px;
    }

    div {
      display: inline-flex;
      align-items: center;
      border: 1px solid #d7e5dd;
      border-radius: 10px;
      overflow: hidden;
    }

    button {
      width: 34px;
      height: 34px;
      border: none;
      background: #f2f7f4;
      color: #255946;
      font-size: 20px;
    }

    strong {
      width: 40px;
      text-align: center;
      font-family: t.$font-heading;
      font-size: 15px;
      color: #2d4337;
    }
  }

  &__total {
    border: 1px solid #dde9e2;
    border-radius: 12px;
    padding: 10px;
    background: #f9fcfa;
    display: flex;
    align-items: baseline;
    justify-content: space-between;

    span {
      color: #5d5c5c;
      font-size: 13px;
    }

    strong {
      color: #255946;
      font-family: t.$font-heading;
      font-size: 18px;
    }
  }

  &__secure-toggle {
    border: 1px solid #d9e7df;
    border-radius: 12px;
    padding: 10px;
    background: #f9fcfa;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;

    strong {
      display: block;
      color: #2d4337;
      font-family: t.$font-heading;
      font-size: 13px;
      line-height: 16px;
    }

    p {
      margin: 4px 0 0;
      color: #6b7f74;
      font-size: 11px;
      line-height: 14px;
    }
  }

  &__switch {
    width: 48px;
    height: 28px;
    border-radius: 999px;
    border: 1px solid #bfd6c9;
    background: #e8f2ed;
    padding: 2px;
    position: relative;
    transition: background 0.2s ease, border-color 0.2s ease;
    flex-shrink: 0;

    span {
      display: block;
      width: 22px;
      height: 22px;
      border-radius: 50%;
      background: #fff;
      box-shadow: 0 2px 6px rgba(0, 0, 0, 0.16);
      transform: translateX(0);
      transition: transform 0.2s ease;
    }
  }

  &__switch--active {
    border-color: #2c7a5f;
    background: #2c7a5f;

    span {
      transform: translateX(20px);
    }
  }

  &__book-btn {
    border: none;
    min-height: 46px;
    border-radius: 12px;
    background: #255946;
    color: #fff;
    font-family: t.$font-heading;
    font-size: 14px;
    font-weight: 700;
    transition: background 0.2s ease;

    &:hover:not(:disabled) {
      background: #028253;
    }

    &:disabled {
      opacity: 0.55;
      cursor: not-allowed;
    }
  }

  &__modal-overlay {
    position: fixed;
    inset: 0;
    z-index: 170;
    background: rgba(0, 0, 0, 0.68);
    display: grid;
    place-items: center;
    padding: 16px;
  }

  &__gallery-modal {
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

    &--prev { left: 14px; }
    &--next { right: 14px; }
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
  }

  &__booking-modal {
    width: min(680px, calc(100vw - 24px));
    max-height: min(90vh, 880px);
    border-radius: 16px;
    border: 1px solid #d8e6de;
    background: #fff;
    display: grid;
    grid-template-rows: auto 1fr;
    overflow: hidden;

    header {
      border-bottom: 1px solid #e4ece7;
      padding: 12px 14px;
      display: flex;
      align-items: center;
      justify-content: space-between;

      h3 {
        margin: 0;
        font-family: t.$font-heading;
        font-size: 18px;
        color: #2d4337;
      }

      button {
        width: 34px;
        height: 34px;
        border-radius: 10px;
        border: 1px solid #d1e0d8;
        background: #fff;
        color: #426255;
        font-size: 22px;
      }
    }
  }

  &__booking-header-main {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  &__booking-steps {
    display: inline-flex;
    align-items: center;
    gap: 8px;
  }

  &__booking-steps span {
    border-radius: 999px;
    border: 1px solid #d6e4dc;
    background: #f6fbf8;
    color: #6d8377;
    padding: 4px 10px;
    font-size: 12px;
    line-height: 14px;
    font-family: t.$font-heading;
    font-weight: 700;
  }

  &__booking-step-chip--active {
    border-color: #255946 !important;
    background: #255946 !important;
    color: #fff !important;
  }

  &__booking-step {
    padding: 14px;
    overflow-y: auto;
  }

  &__booking-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
  }

  &__guest-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  &__guest-card {
    border: 1px solid #dce9e2;
    border-radius: 14px;
    background: #f9fcfa;
    padding: 12px;

    h4 {
      margin: 0 0 8px;
      font-family: t.$font-heading;
      font-size: 14px;
      color: #2d4337;
    }
  }

  &__guest-card :deep(.datepicker__trigger) {
    min-height: 44px;
    border-color: #cdded5;
    border-radius: 12px;
    background: #fff;
  }

  &__guest-card :deep(.datepicker__panel) {
    width: 320px;
    border-color: #d4e4db;
    box-shadow: 0 14px 32px rgba(31, 70, 53, 0.16);
  }

  &__guest-card :deep(.datepicker__pick-btn) {
    border: 1px solid #d7e7de;
    background: #f4faf7;
    color: #255946;
  }

  &__guest-card :deep(.datepicker__pick-btn:hover) {
    background: #255946;
    color: #fff;
  }

  &__guest-card :deep(.datepicker__year),
  &__guest-card :deep(.datepicker__month-item) {
    border: 1px solid #e0ebe5;
    background: #fff;
  }

  &__guest-card :deep(.datepicker__year--selected),
  &__guest-card :deep(.datepicker__month-item--selected) {
    border-color: #255946;
  }

  &__textarea {
    width: 100%;
    min-height: 92px;
    border: 1px solid #c6c7c8;
    border-radius: 12px;
    padding: 12px;
    font-family: t.$font-body;
    font-size: 14px;
    color: #373737;
    resize: vertical;
  }

  &__booking-actions {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
  }

  &__ghost-btn,
  &__primary-btn {
    min-height: 40px;
    border-radius: 10px;
    padding: 0 14px;
    font-family: t.$font-heading;
    font-size: 13px;
    font-weight: 700;
  }

  &__ghost-btn {
    border: 1px solid #d4e4db;
    background: #fff;
    color: #255946;
  }

  &__primary-btn {
    border: none;
    background: #255946;
    color: #fff;
  }

  &__confirm-grid {
    display: none;
  }

  &__confirm-title {
    margin: 0;
    color: #2d4337;
    font-family: t.$font-heading;
    font-size: 18px;
    line-height: 22px;
  }

  &__confirm-rows {
    margin-top: 10px;
    display: flex;
    flex-direction: column;
    gap: 10px;

    div {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      border-bottom: 1px dashed #d8e5de;
      padding-bottom: 8px;
    }

    span {
      color: #6d8377;
      font-size: 13px;
      line-height: 18px;
    }

    strong {
      color: #2d4337;
      font-family: t.$font-heading;
      font-size: 14px;
      line-height: 18px;
      text-align: right;
    }
  }

  &__confirm-total-line {
    margin-top: 12px;
    border-radius: 12px;
    border: 1px solid #cfe2d7;
    background: #f2faf6;
    padding: 12px;
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 12px;

    span {
      color: #3e5e50;
      font-size: 13px;
    }

    strong {
      color: #255946;
      font-family: t.$font-heading;
      font-size: 22px;
      line-height: 24px;
      font-weight: 800;
    }
  }

  &__confirm-note {
    margin: 12px 0;
    border-radius: 12px;
    border: 1px solid #d7e7de;
    background: #f3faf6;
    padding: 10px 12px;
    color: #426255;
    font-size: 13px;
    line-height: 18px;
  }

  &__error-modal {
    width: min(520px, calc(100vw - 24px));
    border-radius: 16px;
    border: 1px solid #d8e6de;
    background: #fff;
    box-shadow: 0 22px 42px rgba(31, 70, 53, 0.2);
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 12px;

    h3 {
      margin: 0;
      color: #2d4337;
      font-family: t.$font-heading;
      font-size: 20px;
      line-height: 24px;
    }

    p {
      margin: 0;
      color: #5d5c5c;
      font-size: 14px;
      line-height: 20px;
    }

    footer {
      display: flex;
      justify-content: flex-end;
      gap: 10px;
      margin-top: 2px;
      flex-wrap: wrap;
    }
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

@keyframes loading-spin {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

@media (max-width: 1180px) {
  .agent-listing-detail {
    &__workspace {
      grid-template-columns: 1fr;
    }

    &__sidebar {
      position: static;
      top: auto;
    }
  }
}

@media (max-width: 860px) {
  .agent-listing-detail {
    &__months {
      grid-template-columns: 1fr;
    }

    &__booking-grid,
    &__confirm-grid {
      grid-template-columns: 1fr;
    }
  }
}
</style>
