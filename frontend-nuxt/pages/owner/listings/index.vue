<template>
  <section class="owner-listings">
    <header class="owner-listings__header">
      <div>
        <h1>Каталог объектов</h1>
        <p>Управляйте карточками объектов и отправляйте новые объявления на модерацию.</p>
      </div>
      <div class="owner-listings__header-actions">
        <button type="button" class="owner-listings__ghost-btn" @click="notify('Редактор каталога добавим следующим этапом', 'info')">
          Изменить каталог
        </button>
        <NuxtLink class="owner-listings__primary-btn" to="/owner/listings/create">
          Создать объект
        </NuxtLink>
      </div>
    </header>

    <section class="owner-listings__filters">
      <UiField class="owner-listings__field" label="Поиск">
        <UiInput v-model="filters.query" placeholder="Название, филиал или категория" />
      </UiField>
      <UiField class="owner-listings__field" label="Тип объекта">
        <UiSelect v-model="filters.kind" :options="kindOptions" />
      </UiField>
      <UiField class="owner-listings__field" label="Статус">
        <UiSelect v-model="filters.status" :options="statusOptions" />
      </UiField>
      <button type="button" class="owner-listings__ghost-btn owner-listings__reset-btn" @click="resetFilters">
        Сбросить
      </button>
    </section>

    <section class="owner-listings__content">
      <div v-if="loading" class="owner-listings__loading">Загружаем каталог...</div>

      <div v-else-if="filteredDrafts.length" class="owner-listings__list">
        <article v-for="item in filteredDrafts" :key="item.id" class="owner-listings__item">
          <div class="owner-listings__media" @wheel.prevent="onGalleryWheel($event, item)">
            <div v-if="item.photos.length" class="owner-listings__media-track" :style="{ transform: `translateX(-${activeSlide(item) * 100}%)` }">
              <img
                v-for="(photo, index) in item.photos"
                :key="`${item.id}-${index}`"
                :src="photo"
                :alt="`${item.title} — фото ${index + 1}`"
                class="owner-listings__media-image"
                loading="lazy"
              >
            </div>
            <div v-else class="owner-listings__media-empty">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M4 7a2 2 0 0 1 2-2h5l2 2h7a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V7Z" />
                <path d="m8 15 2.2-2.2L13 15l1.8-1.8L18 16.5" />
              </svg>
              <span>Фотографии появятся после загрузки</span>
            </div>

            <span class="owner-listings__status" :class="`owner-listings__status--${item.status}`">
              {{ statusLabels[item.status] }}
            </span>
            <span class="owner-listings__rating-badge" :class="`owner-listings__rating-badge--${ratingTone(item)}`">
              {{ formatRating(ratingValue(item)) }}
            </span>
            <strong class="owner-listings__price">{{ formatRubles(item.pricePerDay) }}</strong>

            <div v-if="item.photos.length > 1" class="owner-listings__media-controls">
              <button type="button" aria-label="Предыдущее фото" @click="slidePrev(item)">‹</button>
              <button type="button" aria-label="Следующее фото" @click="slideNext(item)">›</button>
            </div>
            <div v-if="item.photos.length > 1" class="owner-listings__media-dots">
              <button
                v-for="(_, index) in item.photos"
                :key="`dot-${item.id}-${index}`"
                type="button"
                :class="{ 'owner-listings__media-dot--active': index === activeSlide(item) }"
                :aria-label="`Показать фото ${index + 1}`"
                @click="slideTo(item, index)"
              />
            </div>
          </div>

          <div class="owner-listings__item-body">
            <h3>{{ item.title }}</h3>
            <div class="owner-listings__stats">
              <article>
                <span>Заказов</span>
                <strong>{{ item.activeOrdersCount }}</strong>
              </article>
              <article>
                <span>На рассмотрении</span>
                <strong>{{ item.pendingOrdersCount }}</strong>
              </article>
            </div>
            <div class="owner-listings__actions">
              <NuxtLink :to="`/owner/listings/${item.slug}`" class="owner-listings__go-btn">
                Перейти
              </NuxtLink>
              <button type="button" class="owner-listings__delete-btn" aria-label="Удалить объект" @click="removeListing(item)">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M4 7h16M10 11v6M14 11v6M9 4h6l1 3H8l1-3Z" />
                  <path d="M7 7h10v12a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2V7Z" />
                </svg>
              </button>
            </div>
          </div>
        </article>
      </div>

      <div v-else class="owner-listings__empty">
        <h2>Объекты пока не добавлены</h2>
        <p>Создайте первое объявление квартиры или яхты в отдельном мастере.</p>
        <NuxtLink class="owner-listings__primary-btn" to="/owner/listings/create">
          Перейти к созданию
        </NuxtLink>
      </div>
    </section>
  </section>
</template>

<script setup lang="ts">
import { deleteOwnerListingBySlug, getOwnerListings } from '~/services/listingsService'
import type { ListingItem, ListingStatus } from '~/types/listings'

definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})

const { push: notify } = useNotifications()
const drafts = ref<ListingItem[]>([])
const loading = ref(true)
const sliderIndex = reactive<Record<number, number>>({})

const filters = reactive({
  query: '',
  kind: 'all',
  status: 'all',
})

const statusLabels: Record<ListingStatus, string> = {
  draft: 'Черновик',
  moderation: 'На модерации',
  published: 'Опубликовано',
  archived: 'В архиве',
}

const kindOptions = [
  { value: 'all', label: 'Все типы' },
  { value: 'apartment', label: 'Квартиры' },
  { value: 'yacht', label: 'Яхты' },
]

const statusOptions = [
  { value: 'all', label: 'Все статусы' },
  { value: 'draft', label: 'Черновик' },
  { value: 'moderation', label: 'На модерации' },
]

const filteredDrafts = computed(() => {
  const query = filters.query.trim().toLowerCase()
  return drafts.value.filter((item) => {
    const byKind = filters.kind === 'all' || item.kind === filters.kind
    const byStatus = filters.status === 'all' || item.status === filters.status
    const byQuery = !query
      || item.title.toLowerCase().includes(query)
      || item.branchLabel.toLowerCase().includes(query)
      || item.categoryLabel.toLowerCase().includes(query)
    return byKind && byStatus && byQuery
  })
})

async function loadListings() {
  loading.value = true
  try {
    drafts.value = await getOwnerListings()
  } catch (error) {
    notify(error instanceof Error ? error.message : 'Не удалось загрузить список объектов', 'error')
  } finally {
    loading.value = false
  }
}

function resetFilters() {
  filters.query = ''
  filters.kind = 'all'
  filters.status = 'all'
}

async function removeListing(item: ListingItem) {
  const approved = window.confirm(`Удалить объявление "${item.title}"?`)
  if (!approved) return

  try {
    await deleteOwnerListingBySlug(item.slug)
    drafts.value = drafts.value.filter((entry) => entry.id !== item.id)
    delete sliderIndex[item.id]
    notify('Объявление удалено', 'success')
  } catch (error) {
    notify(error instanceof Error ? error.message : 'Не удалось удалить объявление', 'error')
  }
}

function activeSlide(item: ListingItem) {
  if (!item.photos.length) return 0
  const current = sliderIndex[item.id] ?? 0
  if (current >= item.photos.length) {
    sliderIndex[item.id] = 0
    return 0
  }
  return current
}

function slideTo(item: ListingItem, index: number) {
  if (!item.photos.length) return
  const max = item.photos.length - 1
  sliderIndex[item.id] = Math.max(0, Math.min(index, max))
}

function slideNext(item: ListingItem) {
  if (item.photos.length < 2) return
  const next = (activeSlide(item) + 1) % item.photos.length
  sliderIndex[item.id] = next
}

function slidePrev(item: ListingItem) {
  if (item.photos.length < 2) return
  const current = activeSlide(item)
  sliderIndex[item.id] = current === 0 ? item.photos.length - 1 : current - 1
}

function onGalleryWheel(event: WheelEvent, item: ListingItem) {
  if (item.photos.length < 2) return
  const delta = Math.abs(event.deltaX) > Math.abs(event.deltaY) ? event.deltaX : event.deltaY
  if (Math.abs(delta) < 8) return
  if (delta > 0) {
    slideNext(item)
  } else {
    slidePrev(item)
  }
}

function formatRubles(value: string) {
  if (!value) return '—'
  return `${value.replace(/\B(?=(\d{3})+(?!\d))/g, ' ')} ₽`
}

function ratingValue(item: ListingItem) {
  const seed = (item.id * 17 + 13) % 51
  return seed / 10
}

function formatRating(value: number) {
  if (Number.isInteger(value)) return String(value)
  return value.toFixed(1)
}

function ratingTone(item: ListingItem) {
  const value = ratingValue(item)
  if (value >= 4) return 'high'
  if (value >= 2.5) return 'mid'
  return 'low'
}

onMounted(loadListings)
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.owner-listings {
  display: flex;
  flex-direction: column;
  gap: 16px;

  &__header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 16px;

    h1 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 36px;
      line-height: 40px;
      font-weight: 700;
      color: #373737;
    }

    p {
      margin: 8px 0 0;
      color: #6a6a6a;
      font-size: 15px;
    }
  }

  &__header-actions {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
    justify-content: flex-end;
  }

  &__filters {
    display: grid;
    grid-template-columns: 1.2fr 0.8fr 0.8fr auto;
    gap: 12px;
    align-items: end;
    padding: 14px;
    border-radius: 16px;
    border: 1px solid #ececec;
    background: #fff;
  }

  &__field {
    margin-bottom: 0;
  }

  &__content {
    border: 1px solid #ececec;
    border-radius: 16px;
    background: #fff;
    padding: 18px;
    min-height: 420px;
  }

  &__loading {
    min-height: 320px;
    display: grid;
    place-items: center;
    color: #5d5c5c;
    font-size: 15px;
  }

  &__list {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 14px;
  }

  &__item {
    border: 1px solid #dfeae4;
    border-radius: 20px 42px 20px 42px;
    background: linear-gradient(155deg, #ffffff 0%, #f7fcfa 100%);
    min-height: 430px;
    height: 430px;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    position: relative;
    transition: all 0.3s ease;

    &:hover {
      border-color: #c4ddcf;
      box-shadow: 0 14px 28px rgba(37, 89, 70, 0.12);
      transform: translateY(-2px);
    }
  }

  &__media {
    height: 60%;
    min-height: 248px;
    position: relative;
    border-bottom: 1px solid #e8efeb;
    background: #edf4f0;
    overflow: hidden;
  }

  &__media-track {
    height: 100%;
    display: flex;
    transition: transform 0.35s ease;
  }

  &__media-image {
    width: 100%;
    height: 100%;
    flex: 0 0 100%;
    object-fit: cover;
  }

  &__media-empty {
    width: 100%;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    gap: 10px;
    color: #5d5c5c;
    background: linear-gradient(140deg, #f3f7f5 0%, #ebf2ee 100%);

    svg {
      width: 32px;
      height: 32px;
      stroke: #4b6d5f;
      stroke-width: 1.6;
      stroke-linecap: round;
      stroke-linejoin: round;
    }

    span {
      font-size: 13px;
      line-height: 18px;
    }
  }

  &__media-controls {
    position: absolute;
    top: 50%;
    left: 10px;
    right: 10px;
    transform: translateY(-50%);
    display: flex;
    justify-content: space-between;
    pointer-events: none;

    button {
      width: 30px;
      height: 30px;
      border-radius: 50%;
      border: 1px solid rgba(255, 255, 255, 0.72);
      background: rgba(25, 25, 25, 0.35);
      color: #fff;
      font-size: 20px;
      line-height: 1;
      display: grid;
      place-items: center;
      pointer-events: auto;
      transition: all 0.25s ease;

      &:hover {
        background: rgba(25, 25, 25, 0.55);
      }
    }
  }

  &__media-dots {
    position: absolute;
    left: 12px;
    bottom: 12px;
    display: inline-flex;
    align-items: center;
    gap: 5px;
  }

  &__media-dots button {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    border: none;
    background: rgba(255, 255, 255, 0.68);
    transition: transform 0.25s ease, background 0.25s ease;
  }

  &__media-dot--active {
    background: #fff !important;
    transform: scale(1.28);
  }

  &__item-body {
    height: 40%;
    min-height: 172px;
    padding: 14px 14px 12px;
    display: flex;
    flex-direction: column;

    h3 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 20px;
      line-height: 24px;
      color: #373737;
      font-weight: 700;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }
  }

  &__stats {
    margin-top: auto;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;

    article {
      border-radius: 12px;
      border: 1px solid #dfe9e4;
      background: #f9fcfa;
      padding: 8px;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    span {
      color: #6a6a6a;
      font-size: 11px;
      line-height: 13px;
      font-family: t.$font-heading;
      text-transform: uppercase;
      letter-spacing: 0.02em;
      font-weight: 700;
    }

    strong {
      color: #2f3f37;
      font-family: t.$font-heading;
      font-size: 22px;
      line-height: 24px;
      font-weight: 800;
    }
  }

  &__actions {
    margin-top: 10px;
    display: grid;
    grid-template-columns: minmax(0, 1fr) 56px;
    gap: 8px;
    align-items: center;
  }

  &__go-btn {
    min-height: 38px;
    border-radius: 10px;
    border: 1px solid t.$color-primary;
    background: t.$color-primary;
    color: #fff;
    font-family: t.$font-heading;
    font-size: 14px;
    font-weight: 700;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    transition: all 0.25s ease;

    &:hover {
      background: t.$color-primary-hover;
      border-color: t.$color-primary-hover;
    }
  }

  &__delete-btn {
    width: 56px;
    min-height: 38px;
    border-radius: 10px;
    border: 1px solid #f0cfc8;
    background: #fff3f0;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    transition: all 0.25s ease;

    svg {
      width: 18px;
      height: 18px;
      stroke: #ff6144;
      stroke-width: 1.8;
      stroke-linecap: round;
      stroke-linejoin: round;
    }

    &:hover {
      background: #ffe9e4;
      border-color: #f3b6ab;
    }
  }

  &__status {
    position: absolute;
    top: 10px;
    left: 10px;
    border-radius: 10px;
    padding: 6px 9px;
    display: inline-flex;
    align-items: center;
    font-family: t.$font-heading;
    font-size: 12px;
    line-height: 14px;
    font-weight: 700;
    backdrop-filter: blur(3px);
    border: 1px solid rgba(255, 255, 255, 0.42);
    color: #fff;

    &--draft {
      background: rgba(93, 92, 92, 0.72);
    }

    &--moderation {
      background: rgba(240, 108, 83, 0.82);
    }

    &--published {
      background: rgba(58, 174, 44, 0.8);
    }

    &--archived {
      background: rgba(106, 106, 106, 0.78);
    }
  }

  &__price {
    position: absolute;
    right: 10px;
    bottom: 10px;
    border-radius: 12px;
    padding: 8px 10px;
    background: rgba(37, 89, 70, 0.9);
    color: #fff;
    font-family: t.$font-heading;
    font-size: 19px;
    line-height: 20px;
    font-weight: 800;
    box-shadow: 0 8px 18px rgba(0, 0, 0, 0.22);
  }

  &__rating-badge {
    position: absolute;
    top: 10px;
    right: 10px;
    border-radius: 10px;
    min-width: 46px;
    min-height: 30px;
    padding: 0 10px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-family: t.$font-heading;
    font-size: 15px;
    line-height: 16px;
    font-weight: 800;
    border: 1px solid rgba(255, 255, 255, 0.55);
    backdrop-filter: blur(3px);
    color: #fff;
  }

  &__rating-badge--high {
    background: rgba(58, 174, 44, 0.84);
  }

  &__rating-badge--mid {
    background: rgba(234, 174, 9, 0.88);
  }

  &__rating-badge--low {
    background: rgba(255, 97, 68, 0.84);
  }

  &__empty {
    min-height: 360px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 10px;
    text-align: center;

    h2 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 28px;
      color: #373737;
    }

    p {
      margin: 0;
      color: #6a6a6a;
      font-size: 15px;
      max-width: 460px;
    }
  }

  &__primary-btn,
  &__ghost-btn {
    min-height: 40px;
    border-radius: 12px;
    font-family: t.$font-heading;
    font-size: 14px;
    font-weight: 600;
    padding: 0 14px;
    transition: all 0.3s ease;
    display: inline-flex;
    align-items: center;
    justify-content: center;
  }

  &__primary-btn {
    border: 1px solid t.$color-primary;
    background: t.$color-primary;
    color: #fff;

    &:hover {
      border-color: t.$color-primary-hover;
      background: t.$color-primary-hover;
    }
  }

  &__ghost-btn {
    border: 1px solid #dfdfdf;
    background: #fff;
    color: #373737;

    &:hover {
      border-color: t.$color-primary;
      color: t.$color-primary;
    }
  }
}

@media (max-width: 1100px) {
  .owner-listings {
    &__filters {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }

    &__reset-btn {
      grid-column: span 2;
    }

    &__list {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }
}

@media (max-width: 820px) {
  .owner-listings {
    &__header {
      flex-direction: column;
      align-items: stretch;
    }

    &__header-actions {
      justify-content: flex-start;
    }

    &__list {
      grid-template-columns: 1fr;
    }

    &__item {
      height: auto;
      min-height: 390px;
    }

    &__media {
      min-height: 220px;
    }
  }
}
</style>
