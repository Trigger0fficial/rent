<template>
  <section class="agent-bookings">
    <header class="agent-bookings__header">
      <h1>Бронирование</h1>
    </header>

    <div class="agent-bookings__layout">
      <section class="agent-bookings__list-panel">
        <div v-if="loading" class="agent-bookings__state">
          Загружаем объявления...
        </div>

        <div v-else-if="!preparedListings.length" class="agent-bookings__state">
          Пока нет доступных объявлений для бронирования.
        </div>

        <div v-else class="agent-bookings__list">
          <article
            v-for="item in preparedListings"
            :key="item.id"
            class="agent-bookings__card"
            :class="{ 'agent-bookings__card--active': selectedListingId === item.id }"
            @click="focusListing(item)"
          >
            <div class="agent-bookings__card-media">
              <template v-if="galleryPhotos(item).length">
                <div
                  class="agent-bookings__card-media-track"
                  :style="{ transform: `translateX(-${activeCardSlide(item) * 100}%)` }"
                >
                  <img
                    v-for="(photo, index) in galleryPhotos(item)"
                    :key="`${item.id}-photo-${index}`"
                    :src="photo"
                    :alt="`${item.title} — фото ${index + 1}`"
                    loading="lazy"
                  >
                </div>

                <div v-if="galleryPhotos(item).length > 1" class="agent-bookings__card-media-controls">
                  <button type="button" aria-label="Предыдущее фото" @click.stop="cardSlidePrev(item)">‹</button>
                  <button type="button" aria-label="Следующее фото" @click.stop="cardSlideNext(item)">›</button>
                </div>
              </template>
              <div v-else class="agent-bookings__card-media-empty">Нет фото</div>
            </div>

            <div class="agent-bookings__card-body">
              <div class="agent-bookings__card-head">
                <h3>{{ item.title }}</h3>
                <div class="agent-bookings__rating" :style="ratingStyle(item)">
                  <strong>{{ ratingValue(item) }}</strong>
                </div>
              </div>
              <p>{{ item.branchLabel }}</p>
              <p class="agent-bookings__address">{{ item.bookingAddress || 'Адрес не указан' }}</p>
              <div class="agent-bookings__card-bottom">
                <strong>{{ formatRubles(item.priceFrom) }} / от {{ item.minStayNights }} сут.</strong>
                <NuxtLink
                  v-if="item.slug"
                  :to="detailRouteBySlug(item.slug)"
                  @click.stop
                >
                  Подробнее
                </NuxtLink>
                <button v-else type="button" @click.stop="openDetails(item)">
                  Подробнее
                </button>
              </div>
              <small v-if="item.latNum === null || item.lonNum === null">
                У точки пока нет координат на карте
              </small>
            </div>
          </article>
        </div>
      </section>

      <section class="agent-bookings__map-panel">
        <div class="agent-bookings__map-toolbar">
          <form class="agent-bookings__map-search-form" @submit.prevent="submitMapSearch">
            <UiInput
              v-model="mapSearchQuery"
              placeholder="Адрес или координаты: 55.751244, 37.618423"
            />
          </form>
          <div v-if="mapSuggestions.length" class="agent-bookings__map-suggestions">
            <button
              v-for="item in mapSuggestions"
              :key="`${item.lat}_${item.lon}`"
              type="button"
              @click="selectMapSuggestion(item)"
            >
              {{ item.display_name }}
            </button>
          </div>
          <p v-if="mapSearching" class="agent-bookings__search-state">Ищем адрес...</p>
          <p v-else-if="mapSearchHint" class="agent-bookings__search-state">{{ mapSearchHint }}</p>
        </div>

        <div ref="mapRef" class="agent-bookings__map" />
        <Transition name="agent-bookings-fade">
          <div v-if="loading" class="agent-bookings__map-loading">
            <div class="agent-bookings__map-loading-spinner" />
            <p>Загружаем объявления...</p>
          </div>
        </Transition>
      </section>
    </div>
  </section>
</template>

<script setup lang="ts">
import 'leaflet/dist/leaflet.css'

import { getAgentBookingListings, searchAgentGeo } from '~/services/listingsService'
import type { AgentBookingListing, GeoSuggestion } from '~/types/listings'
import {
  formatMapCoordinates,
  createMapTileLayer,
  MOSCOW_MAP_CENTER,
  MOSCOW_MAP_ZOOM,
  parseMapCoordinates,
} from '~/utils/mapCoordinates'

definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})

type PreparedListing = AgentBookingListing & {
  latNum: number | null
  lonNum: number | null
}

const DEFAULT_MAP_POINT = MOSCOW_MAP_CENTER

const { push: notify } = useNotifications()
const loading = ref(true)
const listings = ref<AgentBookingListing[]>([])
const selectedListingId = ref<number | null>(null)
const route = useRoute()
const router = useRouter()
const cardSlideIndex = reactive<Record<number, number>>({})

const mapRef = ref<HTMLElement | null>(null)
const mapSearchQuery = ref('')
const mapSuggestions = ref<GeoSuggestion[]>([])
const mapSearching = ref(false)
const mapSearchSuppressed = ref(false)
const mapSearchHint = ref('')

const preparedListings = computed<PreparedListing[]>(() => (
  listings.value.map((item) => {
    const latNum = Number(item.latitude)
    const lonNum = Number(item.longitude)
    return {
      ...item,
      latNum: Number.isFinite(latNum) ? latNum : null,
      lonNum: Number.isFinite(lonNum) ? lonNum : null,
    }
  })
))

const listingsWithPoints = computed(() => preparedListings.value.filter((item) => item.latNum !== null && item.lonNum !== null))

let leafletLib: typeof import('leaflet') | null = null
let leafletMap: import('leaflet').Map | null = null
let searchMarker: import('leaflet').Marker | null = null
const listingMarkers = new Map<number, import('leaflet').Marker>()
const geocodeCache = reactive<Record<string, { lat: string; lon: string } | null>>({})
const geocodeInFlight = new Map<string, Promise<{ lat: string; lon: string } | null>>()
let mapSearchTimer: ReturnType<typeof setTimeout> | null = null
let autoCentered = false

function formatRubles(value: number) {
  if (!value) return '0 ₽'
  return `${new Intl.NumberFormat('ru-RU').format(value)} ₽`
}

function formatPriceFromShort(value: number) {
  const number = new Intl.NumberFormat('ru-RU').format(Math.max(0, value))
  return `от ${number} р`
}

function galleryPhotos(item: AgentBookingListing | PreparedListing) {
  if (item.photos.length) return item.photos
  if (item.mainPhoto) return [item.mainPhoto]
  return []
}

function activeCardSlide(item: AgentBookingListing | PreparedListing) {
  const photos = galleryPhotos(item)
  if (!photos.length) return 0
  const current = cardSlideIndex[item.id] ?? 0
  if (current >= photos.length) {
    cardSlideIndex[item.id] = 0
    return 0
  }
  return current
}

function cardSlideNext(item: AgentBookingListing | PreparedListing) {
  const photos = galleryPhotos(item)
  if (photos.length < 2) return
  cardSlideIndex[item.id] = (activeCardSlide(item) + 1) % photos.length
}

function cardSlidePrev(item: AgentBookingListing | PreparedListing) {
  const photos = galleryPhotos(item)
  if (photos.length < 2) return
  const current = activeCardSlide(item)
  cardSlideIndex[item.id] = current === 0 ? photos.length - 1 : current - 1
}

function ratingValue(item: AgentBookingListing | PreparedListing) {
  const value = ((item.id * 37) % 51) / 10
  return value.toFixed(1)
}

function ratingStyle(item: AgentBookingListing | PreparedListing) {
  const value = Number(ratingValue(item))
  const hue = Math.round((value / 5) * 120)
  return { '--rating-color': `hsl(${hue} 64% 42%)` } as Record<string, string>
}

function escapeHtml(value: string) {
  return value
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;')
}

function createPopupContent(item: PreparedListing) {
  const title = escapeHtml(item.title)
  const address = escapeHtml(item.bookingAddress || 'Адрес не указан')
  const target = item.slug ? detailRouteBySlug(item.slug) : ''
  const photos = galleryPhotos(item)
  const slides = photos.length
    ? photos.map((url, index) => (
      `<img
        data-role="popup-slide"
        src="${escapeHtml(url)}"
        alt="${title} — фото ${index + 1}"
      />`
    )).join('')
    : '<div class="agent-bookings-map-popup__placeholder">Нет фото</div>'
  const controls = photos.length > 1
    ? `
      <div class="agent-bookings-map-popup__controls">
        <button type="button" data-role="popup-prev" aria-label="Предыдущее фото">‹</button>
        <button type="button" data-role="popup-next" aria-label="Следующее фото">›</button>
      </div>
    `
    : ''

  return `
    <article class="agent-bookings-map-popup__card">
      <div class="agent-bookings-map-popup__media">
        <div class="agent-bookings-map-popup__track" data-role="popup-track">
          ${slides}
        </div>
        ${controls}
      </div>
      <div class="agent-bookings-map-popup__body">
        <h4>${title}</h4>
        <p>${address}</p>
        <p class="agent-bookings-map-popup__min-stay">Минимум: ${item.minStayNights} сут.</p>
        <strong>${formatPriceFromShort(item.priceFrom)}</strong>
        <a href="${escapeHtml(target)}" data-listing-id="${item.id}" data-listing-slug="${escapeHtml(item.slug || '')}">Подробнее</a>
      </div>
    </article>
  `
}

function detailRouteBySlug(slug: string) {
  return `/agent/deals/booking-detail/${encodeURIComponent(slug.trim())}`
}

async function openDetailsBySlug(slug: string) {
  const cleanSlug = slug.trim()
  if (!cleanSlug) {
    notify('Не удалось открыть карточку: отсутствует slug', 'error')
    return
  }

  const target = detailRouteBySlug(cleanSlug)
  try {
    await router.push(target)
  } catch {
    if (typeof window !== 'undefined') {
      window.location.assign(target)
    }
  }
}

async function preloadLeaflet() {
  if (typeof window === 'undefined' || leafletLib) return
  leafletLib = await import('leaflet')
}

function createPriceIcon(priceFrom: number) {
  if (!leafletLib) return undefined
  const label = formatPriceFromShort(priceFrom)
  const width = Math.max(96, Math.round(label.length * 7.1 + 24))
  return leafletLib.divIcon({
    className: 'agent-bookings-map-marker',
    html: `<span class="agent-bookings-map-marker__price">${label}</span>`,
    iconSize: [width, 34],
    iconAnchor: [Math.round(width / 2), 34],
  })
}

function createSearchIcon() {
  if (!leafletLib) return undefined
  return leafletLib.divIcon({
    className: 'agent-bookings-map-search-marker',
    html: '<span></span>',
    iconSize: [22, 22],
    iconAnchor: [11, 22],
  })
}

async function ensureMap() {
  if (typeof window === 'undefined' || !mapRef.value) return
  await preloadLeaflet()
  if (!leafletLib) return

  if (!leafletMap) {
    leafletMap = leafletLib.map(mapRef.value, {
      zoomControl: true,
      attributionControl: false,
      preferCanvas: true,
    }).setView([DEFAULT_MAP_POINT.lat, DEFAULT_MAP_POINT.lon], MOSCOW_MAP_ZOOM)

    createMapTileLayer(leafletLib).addTo(leafletMap)
  }

  setTimeout(() => {
    leafletMap?.invalidateSize()
  }, 0)
}

function centerMapToListings() {
  if (!leafletMap || !listingsWithPoints.value.length) {
    leafletMap?.setView([DEFAULT_MAP_POINT.lat, DEFAULT_MAP_POINT.lon], MOSCOW_MAP_ZOOM)
    return
  }

  if (listingsWithPoints.value.length === 1) {
    const point = listingsWithPoints.value[0]
    leafletMap.setView([point.latNum as number, point.lonNum as number], 13)
    return
  }

  const bounds = listingsWithPoints.value.map((item) => [item.latNum as number, item.lonNum as number] as [number, number])
  leafletMap.fitBounds(bounds, { padding: [40, 40] })
}

function computeMarkerPoints(items: PreparedListing[]) {
  const buckets = new Map<string, PreparedListing[]>()
  for (const item of items) {
    const key = `${(item.latNum as number).toFixed(4)}:${(item.lonNum as number).toFixed(4)}`
    const bucket = buckets.get(key) || []
    bucket.push(item)
    buckets.set(key, bucket)
  }

  const result = new Map<number, [number, number]>()
  for (const bucket of buckets.values()) {
    if (bucket.length === 1) {
      const [entry] = bucket
      result.set(entry.id, [entry.latNum as number, entry.lonNum as number])
      continue
    }

    bucket.forEach((entry, index) => {
      const angle = (2 * Math.PI * index) / bucket.length
      const radius = 0.00022 + Math.floor(index / 8) * 0.00008
      const lat = (entry.latNum as number) + Math.sin(angle) * radius
      const lon = (entry.lonNum as number) + Math.cos(angle) * radius
      result.set(entry.id, [lat, lon])
    })
  }
  return result
}

function resolvePopupDirection(marker: import('leaflet').Marker) {
  if (!leafletMap) return 'top'
  const lat = marker.getLatLng().lat
  const bounds = leafletMap.getBounds()
  const midLat = (bounds.getNorth() + bounds.getSouth()) / 2
  return lat >= midLat ? 'bottom' : 'top'
}

function updatePopupState(marker: import('leaflet').Marker, item: PreparedListing) {
  const popup = marker.getPopup()
  if (!popup) return
  popup.options.direction = resolvePopupDirection(marker)
  popup.setContent(createPopupContent(item))
}

function clearListingMarkers() {
  if (!leafletMap) return
  for (const marker of listingMarkers.values()) {
    leafletMap.removeLayer(marker)
  }
  listingMarkers.clear()
}

async function syncListingMarkers() {
  if (!leafletMap || !leafletLib) return
  clearListingMarkers()
  const markerPoints = computeMarkerPoints(listingsWithPoints.value)

  for (const item of listingsWithPoints.value) {
    const point = markerPoints.get(item.id) || [item.latNum as number, item.lonNum as number]
    const marker = leafletLib.marker(point, {
      icon: createPriceIcon(item.priceFrom),
    }).addTo(leafletMap)

    marker.bindPopup(createPopupContent(item), {
      closeButton: false,
      offset: [0, -14],
      className: 'agent-bookings-map-popup',
      direction: 'top',
    })

    marker.on('preclick', () => {
      updatePopupState(marker, item)
    })

    marker.on('click', () => {
      selectedListingId.value = item.id
    })

    marker.on('popupopen', (event: { popup: import('leaflet').Popup }) => {
      const popupElement = event.popup.getElement()
      if (!popupElement) return

      const track = popupElement.querySelector<HTMLElement>('[data-role="popup-track"]')
      const slides = popupElement.querySelectorAll<HTMLElement>('[data-role="popup-slide"]')
      const prevButton = popupElement.querySelector<HTMLButtonElement>('[data-role="popup-prev"]')
      const nextButton = popupElement.querySelector<HTMLButtonElement>('[data-role="popup-next"]')

      if (track && slides.length > 1) {
        let index = 0
        const redraw = () => {
          track.style.transform = `translateX(-${index * 100}%)`
        }

        prevButton?.addEventListener('click', () => {
          index = index === 0 ? slides.length - 1 : index - 1
          redraw()
        })
        nextButton?.addEventListener('click', () => {
          index = (index + 1) % slides.length
          redraw()
        })
      }

      const link = popupElement.querySelector<HTMLAnchorElement>('a[data-listing-slug]')
      if (!link) return
      link.addEventListener('click', (event) => {
        event.preventDefault()
        const slug = String(link.dataset.listingSlug || '').trim()
        if (slug) {
          void openDetailsBySlug(slug)
          return
        }
        const listingId = Number(link.dataset.listingId)
        const listing = listings.value.find((entry) => entry.id === listingId)
        if (listing?.slug) void openDetailsBySlug(listing.slug)
      }, { once: true })
    })

    listingMarkers.set(item.id, marker)
  }

  if (!autoCentered) {
    centerMapToListings()
    autoCentered = true
  }
}

async function loadListings() {
  loading.value = true
  try {
    const fetched = await getAgentBookingListings()
    listings.value = await resolveListingCoordinatesByAddress(fetched)
    if (!selectedListingId.value && listings.value.length) {
      selectedListingId.value = listings.value[0].id
    }
  } catch (error) {
    notify(error instanceof Error ? error.message : 'Не удалось загрузить объявления', 'error')
  } finally {
    loading.value = false
  }
}

function normalizeAddressKey(address: string) {
  return address.trim().toLowerCase().replace(/\s+/g, ' ')
}

async function geocodeAddress(address: string) {
  const key = normalizeAddressKey(address)
  if (!key || key.length < 3) return null

  if (key in geocodeCache) return geocodeCache[key]

  const existingTask = geocodeInFlight.get(key)
  if (existingTask) return existingTask

  const task = (async () => {
    try {
      const variants = await searchAgentGeo(address)
      const first = variants[0]
      if (!first) return null
      const lat = Number(first.lat)
      const lon = Number(first.lon)
      if (!Number.isFinite(lat) || !Number.isFinite(lon)) return null
      return { lat: first.lat, lon: first.lon }
    } catch {
      return null
    }
  })()

  geocodeInFlight.set(key, task)
  const result = await task
  geocodeInFlight.delete(key)
  geocodeCache[key] = result
  return result
}

async function resolveListingCoordinatesByAddress(items: AgentBookingListing[]) {
  const resolved: AgentBookingListing[] = []

  // Геокодим последовательно, чтобы не перегружать провайдер адресов.
  for (const item of items) {
    const point = await geocodeAddress(item.bookingAddress || '')
    if (point) {
      resolved.push({
        ...item,
        latitude: point.lat,
        longitude: point.lon,
      })
      continue
    }
    resolved.push(item)
  }

  return resolved
}

async function refreshBookingsPage() {
  await loadListings()
  await nextTick()
  await ensureMap()
  autoCentered = false
  await syncListingMarkers()
}

function openDetails(item: AgentBookingListing) {
  void openDetailsBySlug(item.slug || '')
}

function focusListing(item: PreparedListing) {
  selectedListingId.value = item.id

  if (item.latNum === null || item.lonNum === null) {
    notify('Для этого объявления еще не выбрана точка на карте', 'info')
    return
  }

  const marker = listingMarkers.get(item.id)
  if (marker) updatePopupState(marker, item)
  marker?.openPopup()
  const point = marker?.getLatLng()
  if (point) {
    leafletMap?.flyTo([point.lat, point.lng], 14, { duration: 0.35 })
    return
  }
  leafletMap?.flyTo([item.latNum, item.lonNum], 14, { duration: 0.35 })
}

function placeSearchMarker(lat: number, lon: number) {
  if (!leafletMap || !leafletLib) return
  if (!searchMarker) {
    searchMarker = leafletLib.marker([lat, lon], { icon: createSearchIcon() }).addTo(leafletMap)
  } else {
    searchMarker.setLatLng([lat, lon])
  }
  leafletMap.flyTo([lat, lon], 15, { duration: 0.4 })
}

function applyCoordinatesSearch(lat: number, lon: number, label?: string) {
  mapSuggestions.value = []
  mapSearchHint.value = ''
  mapSearchSuppressed.value = true
  mapSearchQuery.value = label || formatMapCoordinates(lat, lon)
  setTimeout(() => {
    mapSearchSuppressed.value = false
  }, 0)
  placeSearchMarker(lat, lon)
}

async function selectMapSuggestion(item: GeoSuggestion) {
  const lat = Number(item.lat)
  const lon = Number(item.lon)
  if (!Number.isFinite(lat) || !Number.isFinite(lon)) return
  applyCoordinatesSearch(lat, lon, item.display_name)
}

function buildCoordinateSuggestion(lat: number, lon: number): GeoSuggestion {
  const formatted = formatMapCoordinates(lat, lon)
  return {
    lat: String(lat),
    lon: String(lon),
    display_name: `Координаты: ${formatted}`,
  }
}

async function fetchMapSuggestions(query: string) {
  const coordinates = parseMapCoordinates(query)
  if (coordinates) {
    mapSearching.value = false
    mapSearchHint.value = 'Нажмите Enter или выберите подсказку, чтобы перейти к точке'
    mapSuggestions.value = [buildCoordinateSuggestion(coordinates.lat, coordinates.lon)]
    return
  }

  try {
    mapSearching.value = true
    mapSearchHint.value = ''
    mapSuggestions.value = await searchAgentGeo(query)
  } catch {
    mapSuggestions.value = []
  } finally {
    mapSearching.value = false
  }
}

function submitMapSearch() {
  const query = mapSearchQuery.value.trim()
  const coordinates = parseMapCoordinates(query)
  if (coordinates) {
    applyCoordinatesSearch(coordinates.lat, coordinates.lon)
    return
  }
  if (mapSuggestions.value.length === 1) {
    void selectMapSuggestion(mapSuggestions.value[0])
  }
}

watch(mapSearchQuery, (value) => {
  if (mapSearchSuppressed.value) return
  if (mapSearchTimer) clearTimeout(mapSearchTimer)
  const query = value.trim()
  if (!query) {
    mapSuggestions.value = []
    mapSearchHint.value = ''
    return
  }

  const coordinates = parseMapCoordinates(query)
  if (coordinates) {
    mapSearchTimer = setTimeout(() => {
      void fetchMapSuggestions(query)
    }, 120)
    return
  }

  if (query.length < 3) {
    mapSuggestions.value = []
    mapSearchHint.value = ''
    return
  }
  mapSearchTimer = setTimeout(() => {
    void fetchMapSuggestions(query)
  }, 320)
})

function handleWindowFocus() {
  void refreshBookingsPage()
}

watch(() => route.fullPath, (path) => {
  if (path === '/agent/deals/bookings') {
    void refreshBookingsPage()
  }
})

onMounted(async () => {
  window.addEventListener('focus', handleWindowFocus)
  await refreshBookingsPage()
})

onBeforeUnmount(() => {
  window.removeEventListener('focus', handleWindowFocus)
  if (mapSearchTimer) clearTimeout(mapSearchTimer)
  clearListingMarkers()
  if (leafletMap) {
    leafletMap.remove()
    leafletMap = null
  }
  searchMarker = null
})
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.agent-bookings {
  display: flex;
  flex-direction: column;
  gap: 16px;

  &__header {
    h1 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 34px;
      line-height: 38px;
      color: #373737;
    }
  }

  &__layout {
    min-height: 640px;
    display: grid;
    grid-template-columns: minmax(320px, 1fr) minmax(360px, 1fr);
    gap: 14px;
    align-items: start;
  }

  &__list-panel,
  &__map-panel {
    border: 1px solid #e6ece8;
    border-radius: 16px;
    background: #fff;
    box-shadow: t.$shadow-card;
  }

  &__list-panel {
    padding: 12px;
    display: flex;
    flex-direction: column;
    min-height: calc(100vh - 260px);
    max-height: calc(100vh - 260px);
  }

  &__state {
    min-height: 180px;
    display: grid;
    place-items: center;
    color: #6a6a6a;
    text-align: center;
    font-size: 14px;
  }

  &__list {
    display: flex;
    flex-direction: column;
    gap: 14px;
    overflow-y: auto;
    padding-right: 2px;
    scrollbar-width: thin;
    scrollbar-color: #9ab9aa #edf4ef;
  }

  &__card {
    display: grid;
    grid-template-columns: 180px minmax(0, 1fr);
    gap: 12px;
    border: 1px solid #deebe4;
    border-radius: 14px;
    padding: 10px;
    background: linear-gradient(150deg, #fff 0%, #f7fcf9 100%);
    cursor: pointer;
    transition: all 0.25s ease;

    &:hover {
      border-color: #c7dfd2;
      transform: translateY(-1px);
    }

    &--active {
      border-color: #9fc2b0;
      box-shadow: 0 10px 20px rgba(37, 89, 70, 0.14);
    }
  }

  &__card-media {
    position: relative;
    height: 144px;
    border-radius: 12px;
    overflow: hidden;
    background: #eef5f1;

    img {
      width: 100%;
      height: 100%;
      flex: 0 0 100%;
      object-fit: cover;
    }
  }

  &__card-media-track {
    height: 100%;
    display: flex;
    transition: transform 0.28s ease;
  }

  &__card-media-controls {
    position: absolute;
    left: 8px;
    right: 8px;
    top: 50%;
    transform: translateY(-50%);
    display: flex;
    justify-content: space-between;
    pointer-events: none;
    opacity: 0;
    transition: opacity 0.2s ease;

    button {
      width: 28px;
      height: 28px;
      border: 1px solid rgba(255, 255, 255, 0.85);
      border-radius: 50%;
      background: rgba(37, 89, 70, 0.64);
      color: #fff;
      font-size: 18px;
      line-height: 1;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      pointer-events: auto;
      transition: all 0.2s ease;

      &:hover {
        background: rgba(37, 89, 70, 0.85);
      }
    }
  }

  &__card-media:hover .agent-bookings__card-media-controls {
    opacity: 1;
  }

  &__card-media-empty {
    width: 100%;
    height: 100%;
    display: grid;
    place-items: center;
    color: #6a6a6a;
    font-size: 12px;
  }

  &__card-head {
    display: flex;
    gap: 10px;
    justify-content: space-between;
    align-items: flex-start;
  }

  &__rating {
    min-width: 48px;
    border: 1px solid color-mix(in srgb, var(--rating-color), white 58%);
    background: color-mix(in srgb, var(--rating-color), white 88%);
    border-radius: 10px;
    padding: 7px 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;

    strong {
      font-family: t.$font-heading;
      color: var(--rating-color);
      font-size: 14px;
      line-height: 15px;
      font-weight: 800;
    }
  }

  &__card-body {
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 6px;

    h3 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 20px;
      line-height: 24px;
      color: #373737;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }

    p {
      margin: 0;
      color: #5d5c5c;
      font-size: 13px;
      line-height: 17px;
    }

    small {
      color: #f06c53;
      font-size: 11px;
      line-height: 14px;
    }
  }

  &__address {
    color: #6a6a6a;
    font-size: 12px !important;
  }

  &__card-bottom {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-top: auto;

    strong {
      color: t.$color-primary;
      font-family: t.$font-heading;
      font-size: 16px;
      line-height: 19px;
      font-weight: 800;
      white-space: nowrap;
    }

    a,
    button {
      border: 1px solid t.$color-primary;
      background: #fff;
      color: t.$color-primary;
      border-radius: 9px;
      min-height: 30px;
      padding: 0 10px;
      font-family: t.$font-heading;
      font-size: 12px;
      font-weight: 700;
      transition: all 0.2s ease;
      text-decoration: none;
      display: inline-flex;
      align-items: center;

      &:hover {
        background: #edf6f1;
      }
    }
  }

  &__map-panel {
    position: sticky;
    min-height: calc(100vh - 260px);
    overflow: hidden;
    top: 146px;
    z-index: 0;
    isolation: isolate;
  }

  &__map {
    width: 100%;
    height: 100%;
    min-height: calc(100vh - 260px);
  }

  &__map-loading {
    position: absolute;
    inset: 0;
    z-index: 25;
    background: rgba(247, 251, 248, 0.82);
    backdrop-filter: blur(1px);
    display: grid;
    place-items: center;
    gap: 10px;

    p {
      margin: 0;
      color: #4e665a;
      font-family: t.$font-heading;
      font-size: 14px;
      line-height: 18px;
      font-weight: 700;
    }
  }

  &__map-loading-spinner {
    width: 56px;
    height: 56px;
    border-radius: 50%;
    border: 5px solid #cfe2d7;
    border-top-color: #255946;
    border-right-color: #3ea57b;
    animation: agent-bookings-spin 0.85s linear infinite;
    box-shadow: 0 10px 20px rgba(37, 89, 70, 0.16);
  }

  &__map-toolbar {
    position: absolute;
    top: 12px;
    left: 12px;
    right: 12px;
    z-index: 30;
    max-width: 520px;
  }

  &__map-search-form {
    width: 100%;
  }

  &__map-suggestions {
    margin-top: 6px;
    border: 1px solid #e2e7e4;
    border-radius: 12px;
    background: #fff;
    box-shadow: 0 12px 24px rgba(52, 52, 53, 0.14);
    max-height: 240px;
    overflow-y: auto;
    padding: 6px;
    display: flex;
    flex-direction: column;
    gap: 2px;

    button {
      border: none;
      border-radius: 8px;
      padding: 8px 10px;
      text-align: left;
      background: transparent;
      color: #373737;
      font-size: 13px;
      line-height: 18px;
      transition: background 0.2s ease;

      &:hover {
        background: #edf6f1;
      }
    }
  }

  &__search-state {
    margin: 6px 0 0;
    color: #5d5c5c;
    font-size: 12px;
    line-height: 16px;
    font-family: t.$font-body;
  }
}

.agent-bookings-fade-enter-active,
.agent-bookings-fade-leave-active {
  transition: opacity 0.2s ease;
}

.agent-bookings-fade-enter-from,
.agent-bookings-fade-leave-to {
  opacity: 0;
}

@keyframes agent-bookings-spin {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

.agent-bookings__list::-webkit-scrollbar {
  width: 9px;
}

.agent-bookings__list::-webkit-scrollbar-track {
  background: #edf4ef;
  border-radius: 999px;
}

.agent-bookings__list::-webkit-scrollbar-thumb {
  background: linear-gradient(180deg, #9ec1af 0%, #6e9f89 100%);
  border-radius: 999px;
  border: 2px solid #edf4ef;
}

.agent-bookings__list::-webkit-scrollbar-thumb:hover {
  background: linear-gradient(180deg, #86b49e 0%, #5d9079 100%);
}

:global(.agent-bookings-map-marker) {
  background: transparent;
  border: none;
}

:global(.agent-bookings-map-marker__price) {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 30px;
  white-space: nowrap;
  border-radius: 12px;
  border: 1px solid #9ec1af;
  background: rgba(255, 255, 255, 0.96);
  color: #255946;
  font-family: Manrope, sans-serif;
  font-size: 11px;
  line-height: 13px;
  font-weight: 800;
  padding: 0 10px;
  box-shadow: 0 6px 14px rgba(37, 89, 70, 0.2);
}

:global(.agent-bookings-map-search-marker) {
  background: transparent;
  border: none;
}

:global(.agent-bookings-map-search-marker > span) {
  display: block;
  width: 22px;
  height: 22px;
  border-radius: 50% 50% 50% 0;
  transform: rotate(-45deg);
  background: #5fa68a;
  border: 2px solid #fff;
  box-shadow: 0 6px 14px rgba(95, 166, 138, 0.35);
}

:global(.agent-bookings-map-popup .leaflet-popup-content-wrapper) {
  border-radius: 14px;
  padding: 0;
  box-shadow: 0 12px 26px rgba(52, 52, 53, 0.16);
  overflow: hidden;
}

:global(.agent-bookings-map-popup .leaflet-popup-content) {
  margin: 0;
}

:global(.agent-bookings-map-popup__card) {
  width: 260px;
  overflow: hidden;
  border-radius: 14px;
  background: #fff;
}

:global(.agent-bookings-map-popup__media) {
  height: 126px;
  background: #eef4f0;
  position: relative;
  overflow: hidden;
}

:global(.agent-bookings-map-popup__track) {
  height: 100%;
  display: flex;
  transition: transform 0.28s ease;
}

:global(.agent-bookings-map-popup__track img) {
  width: 100%;
  height: 100%;
  flex: 0 0 100%;
  object-fit: cover;
}

:global(.agent-bookings-map-popup__controls) {
  position: absolute;
  left: 8px;
  right: 8px;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  justify-content: space-between;
  pointer-events: none;
}

:global(.agent-bookings-map-popup__controls button) {
  width: 26px;
  height: 26px;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.85);
  background: rgba(37, 89, 70, 0.7);
  color: #fff;
  font-size: 17px;
  line-height: 1;
  pointer-events: auto;
}

:global(.agent-bookings-map-popup__placeholder) {
  width: 100%;
  height: 100%;
  display: grid;
  place-items: center;
  color: #6a6a6a;
  font-size: 12px;
}

:global(.agent-bookings-map-popup__body) {
  padding: 10px 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 7px;
}

:global(.agent-bookings-map-popup__body h4) {
  margin: 0;
  color: #373737;
  font-family: Manrope, sans-serif;
  font-size: 15px;
  line-height: 18px;
}

:global(.agent-bookings-map-popup__body p) {
  margin: 0;
  color: #6a6a6a;
  font-size: 12px;
  line-height: 16px;
}

:global(.agent-bookings-map-popup__min-stay) {
  color: #5d5c5c;
}

:global(.agent-bookings-map-popup__body strong) {
  color: #255946;
  font-family: Manrope, sans-serif;
  font-size: 14px;
  line-height: 16px;
}

:global(.agent-bookings-map-popup__body a) {
  border: 1px solid #7eae9a;
  border-radius: 9px;
  background: #edf6f1;
  color: #255946;
  min-height: 32px;
  padding: 0 12px;
  font-family: Manrope, sans-serif;
  font-size: 12px;
  line-height: 14px;
  font-weight: 700;
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

@media (max-width: 1180px) {
  .agent-bookings {
    &__layout {
      grid-template-columns: 1fr;
      min-height: 0;
    }

    &__map-panel,
    &__map {
      min-height: 520px;
    }

    &__map-panel {
      position: static;
      top: auto;
    }

    &__list-panel {
      min-height: 0;
      max-height: none;
    }
  }
}

@media (max-width: 720px) {
  .agent-bookings {
    &__card {
      grid-template-columns: 1fr;
    }

    &__card-media {
      height: 180px;
    }

    &__card-bottom {
      flex-direction: column;
      align-items: flex-start;
    }
  }
}
</style>
