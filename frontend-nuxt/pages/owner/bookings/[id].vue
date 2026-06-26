<template>
  <section class="deal-detail" v-if="deal">
    <header class="deal-detail__header">
      <NuxtLink to="/owner/bookings" class="deal-detail__back-link">← Назад к бронированиям</NuxtLink>
      <button type="button" class="deal-detail__history-btn" @click="historyModal = true">История заказа</button>
    </header>

    <section class="deal-detail__gallery">
      <div
        v-if="visiblePhotos.length"
        class="deal-detail__mosaic"
        :class="`deal-detail__mosaic--${layoutCount}`"
      >
        <div
          v-for="(photo, index) in visiblePhotos"
          :key="`deal-photo-${index}`"
          :class="['deal-detail__tile', `deal-detail__tile--${index + 1}`]"
        >
          <img :src="photo" :alt="`Фото объекта ${index + 1}`">
          <span v-if="hasMorePhotos && index === 4" class="deal-detail__more-overlay">
            +{{ extraPhotosCount }}
          </span>
        </div>
      </div>
      <div v-else class="deal-detail__empty-gallery">Фотографии не добавлены</div>
    </section>

    <div class="deal-detail__layout">
      <section class="deal-detail__left">
        <article class="deal-detail__block deal-detail__block--hero">
          <h1>{{ deal.listing.title }}</h1>
          <p>{{ deal.listing.description || 'Описание не заполнено' }}</p>
          <div class="deal-detail__hero-meta">
            <span>{{ deal.listing.kind === 'yacht' ? 'Яхта' : 'Квартира' }}</span>
            <span>{{ deal.listing.categoryLabel || 'Категория не указана' }}</span>
            <span>{{ deal.listing.branchLabel }}</span>
          </div>
        </article>

        <article class="deal-detail__block deal-detail__block--compact deal-detail__block--specs">
          <button type="button" class="deal-detail__collapse-btn" @click="paramsExpanded = !paramsExpanded">
            <span>{{ deal.listing.kind === 'yacht' ? 'Параметры яхты' : 'Параметры квартиры' }}</span>
            <span class="deal-detail__collapse-icon" :class="{ 'deal-detail__collapse-icon--open': paramsExpanded }">
              <span class="deal-detail__collapse-icon-line" />
              <span class="deal-detail__collapse-icon-line deal-detail__collapse-icon-line--cross" />
            </span>
          </button>
          <div class="deal-detail__collapse-body" :class="{ 'deal-detail__collapse-body--open': paramsExpanded }">
            <div v-if="deal.listing.kind === 'yacht' && deal.listing.params.yacht" class="deal-detail__params-grid">
              <div><span>Марина</span><strong>{{ deal.listing.params.yacht.marina || '—' }}</strong></div>
              <div><span>Название</span><strong>{{ deal.listing.params.yacht.yachtName || '—' }}</strong></div>
              <div><span>Длина</span><strong>{{ deal.listing.params.yacht.lengthFt || '—' }}</strong></div>
              <div><span>Вместимость</span><strong>{{ deal.listing.params.yacht.capacity ?? '—' }}</strong></div>
              <div><span>Каюты</span><strong>{{ deal.listing.params.yacht.cabins ?? '—' }}</strong></div>
              <div><span>Рег. номер</span><strong>{{ deal.listing.params.yacht.registrationNumber || '—' }}</strong></div>
            </div>
            <div v-else-if="deal.listing.params.apartment" class="deal-detail__params-grid deal-detail__params-grid--apartment">
              <div class="deal-detail__param-item deal-detail__param-item--wide"><span>Адрес</span><strong>{{ deal.listing.params.apartment.address || '—' }}</strong></div>
              <div><span>Этаж</span><strong>{{ deal.listing.params.apartment.floor ?? '—' }}</strong></div>
              <div><span>Комнат</span><strong>{{ deal.listing.params.apartment.rooms ?? '—' }}</strong></div>
              <div><span>Площадь</span><strong>{{ deal.listing.params.apartment.areaSqm || '—' }}</strong></div>
            </div>
          </div>
        </article>

        <article class="deal-detail__block deal-detail__block--schedule">
          <h3>Заезд и выезд</h3>
          <div class="deal-detail__period-grid">
            <article>
              <span>Заезд</span>
              <strong>{{ formatDateTime(deal.startAt) }}</strong>
            </article>
            <article>
              <span>Выезд</span>
              <strong>{{ formatDateTime(deal.endAt) }}</strong>
            </article>
          </div>
          <div class="deal-detail__period-state">
            <span class="deal-detail__period-dot" />
            <p>{{ remainingLabel }}</p>
          </div>
        </article>

        <article class="deal-detail__block deal-detail__block--guests">
          <h3>Гости</h3>
          <div class="deal-detail__guest-switches">
            <button
              v-for="(guest, index) in deal.guests"
              :key="`guest-mini-${index}`"
              type="button"
              class="deal-detail__guest-chip"
              :class="{ 'deal-detail__guest-chip--active': selectedGuestIndex === index }"
              @click="selectedGuestIndex = index"
            >
              <span class="deal-detail__guest-avatar">{{ index + 1 }}</span>
              <span class="deal-detail__guest-chip-content">
                <strong>{{ guest.fullName || `Гость ${index + 1}` }}</strong>
                <small>{{ guest.birthDate ? formatDate(guest.birthDate) : 'Дата рождения не указана' }}</small>
              </span>
            </button>
          </div>

          <div v-if="activeGuest" class="deal-detail__guest-full">
            <h4>{{ activeGuest.fullName }}</h4>
            <div class="deal-detail__guest-info-grid">
              <div>
                <span>Дата рождения</span>
                <strong>{{ activeGuest.birthDate ? formatDate(activeGuest.birthDate) : '—' }}</strong>
              </div>
              <div>
                <span>Серия и номер</span>
                <strong>{{ activeGuest.passport.series }} {{ activeGuest.passport.number }}</strong>
              </div>
              <div>
                <span>Кем выдан</span>
                <strong>{{ activeGuest.passport.issuedBy || '—' }}</strong>
              </div>
              <div>
                <span>Дата выдачи</span>
                <strong>{{ activeGuest.passport.issuedDate ? formatDate(activeGuest.passport.issuedDate) : '—' }}</strong>
              </div>
            </div>
          </div>
        </article>
      </section>

      <aside class="deal-detail__right">
        <article class="deal-detail__status-card deal-detail__status-card--showcase">
          <div class="deal-detail__status-head">
            <span class="deal-detail__status-badge" :class="`deal-detail__status-badge--${statusTone(deal.status)}`">
              {{ statusLabel(deal.status) }}
            </span>
            <span class="deal-detail__payment-badge">
              {{ deal.paymentMethod === 'secure_platform' ? 'Безопасная' : 'Внесистемная' }}
            </span>
          </div>
          <div class="deal-detail__status-price">
            <span>Стоимость брони</span>
            <strong>{{ formatRubles(deal.totalAmount) }}</strong>
          </div>
          <div class="deal-detail__status-rows">
            <div>
              <span>Заезд</span>
              <strong>{{ formatDateTime(deal.startAt) }}</strong>
            </div>
            <div>
              <span>Выезд</span>
              <strong>{{ formatDateTime(deal.endAt) }}</strong>
            </div>
            <div>
              <span>Тип оплаты</span>
              <strong>{{ deal.paymentMethod === 'secure_platform' ? 'Безопасная сделка' : 'Оплата вне системы' }}</strong>
            </div>
          </div>
          <button type="button" class="deal-detail__chat-btn" @click="chatModal = true">
            Перейти в чат
          </button>

          <div v-if="deal.status === 'pending'" class="deal-detail__actions">
            <button type="button" class="deal-detail__confirm-btn" @click="confirmModal = true">Подтвердить</button>
            <button type="button" class="deal-detail__reject-btn" @click="rejectModal = true">Отклонить</button>
          </div>
        </article>
      </aside>
    </div>

    <Transition name="modal-fade">
      <div v-if="historyModal" class="deal-detail__modal-overlay">
        <div class="deal-detail__history-modal">
          <header>
            <h3>История заказа</h3>
            <button type="button" @click="historyModal = false">×</button>
          </header>
          <div class="deal-detail__history-list">
            <div v-if="!deal.statusHistory.length" class="deal-detail__history-empty">История пока пуста</div>
            <div v-for="item in deal.statusHistory" :key="item.id" class="deal-detail__history-row">
              <span class="deal-detail__history-status" :class="`deal-detail__history-status--${statusTone(item.toStatus)}`">
                {{ statusLabel(item.toStatus) }}
              </span>
              <p>{{ item.comment || 'Без комментария' }}</p>
              <small>{{ item.changedByLabel }} · {{ formatDateTime(item.createdAt) }}</small>
            </div>
          </div>
        </div>
      </div>
    </Transition>

    <Transition name="modal-fade">
      <div v-if="chatModal" class="deal-detail__modal-overlay">
        <div class="deal-detail__chat-modal">
          <h3>Чат пока недоступен</h3>
          <p>Этот функционал будет доступен в MVP версии.</p>
          <button type="button" class="deal-detail__ghost-btn" @click="chatModal = false">Понятно</button>
        </div>
      </div>
    </Transition>

    <Transition name="modal-fade">
      <div v-if="confirmModal" class="deal-detail__modal-overlay">
        <div class="deal-detail__decision-modal">
          <h3>Подтвердить бронь?</h3>
          <p>Статус изменится, а история сделки обновится автоматически.</p>
          <footer>
            <button type="button" class="deal-detail__ghost-btn" @click="confirmModal = false">Отмена</button>
            <button type="button" class="deal-detail__confirm-btn" :disabled="decisionLoading" @click="confirmDeal">
              {{ decisionLoading ? 'Подтверждаем...' : 'Подтвердить' }}
            </button>
          </footer>
        </div>
      </div>
    </Transition>

    <Transition name="modal-fade">
      <div v-if="rejectModal" class="deal-detail__modal-overlay">
        <div class="deal-detail__decision-modal">
          <h3>Отклонить бронь?</h3>
          <textarea v-model="rejectComment" placeholder="Комментарий к отклонению (необязательно)" />
          <footer>
            <button type="button" class="deal-detail__ghost-btn" @click="rejectModal = false">Отмена</button>
            <button type="button" class="deal-detail__reject-btn" :disabled="decisionLoading" @click="rejectDeal">
              {{ decisionLoading ? 'Отклоняем...' : 'Отклонить бронь' }}
            </button>
          </footer>
        </div>
      </div>
    </Transition>
  </section>

  <section v-else class="deal-detail__state">
    {{ loading ? 'Загружаем бронь...' : 'Бронь не найдена' }}
  </section>
</template>

<script setup lang="ts">
import { getOwnerDealById, ownerConfirmDeal, ownerRejectDeal } from '~/services/dealsService'
import type { DealDetail } from '~/types/deals'

definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})

const route = useRoute()
const { push: notify } = useNotifications()
const deal = ref<DealDetail | null>(null)
const loading = ref(true)
const historyModal = ref(false)
const chatModal = ref(false)
const selectedGuestIndex = ref(0)
const paramsExpanded = ref(false)
const confirmModal = ref(false)
const rejectModal = ref(false)
const decisionLoading = ref(false)
const rejectComment = ref('')

const visiblePhotos = computed(() => (deal.value?.listing.photos || []).slice(0, 5))
const extraPhotosCount = computed(() => Math.max(0, (deal.value?.listing.photos.length || 0) - 5))
const hasMorePhotos = computed(() => extraPhotosCount.value > 0)
const layoutCount = computed(() => {
  const count = visiblePhotos.value.length
  return count > 5 ? 5 : count
})

const activeGuest = computed(() => {
  if (!deal.value?.guests.length) return null
  return deal.value.guests[Math.max(0, Math.min(selectedGuestIndex.value, deal.value.guests.length - 1))]
})

const remainingLabel = computed(() => {
  if (!deal.value) return ''
  const now = new Date()
  const start = new Date(deal.value.startAt)
  const end = new Date(deal.value.endAt)
  const dayMs = 86400000
  if (now < start) {
    const days = Math.ceil((start.getTime() - now.getTime()) / dayMs)
    return `До начала брони: ${days} дн.`
  }
  if (now >= start && now < end) {
    const days = Math.ceil((end.getTime() - now.getTime()) / dayMs)
    return `До окончания брони: ${days} дн.`
  }
  return 'Бронирование завершено'
})

function formatRubles(value: string | number) {
  const number = typeof value === 'number' ? value : Number(String(value).replace(/\D/g, ''))
  return `${new Intl.NumberFormat('ru-RU').format(Math.max(0, number || 0))} ₽`
}

function formatDate(value: string) {
  if (!value) return '—'
  return new Date(value).toLocaleDateString('ru-RU')
}

function formatDateTime(value: string) {
  if (!value) return '—'
  return new Date(value).toLocaleString('ru-RU')
}

function statusLabel(status: string) {
  if (status === 'pending') return 'Ожидает подтверждения'
  if (status === 'confirmed') return 'Подтверждена'
  if (status === 'cancelled') return 'Отклонена'
  if (status === 'active') return 'Активна'
  if (status === 'completed') return 'Завершена'
  return 'Черновик'
}

function statusTone(status: string) {
  if (status === 'confirmed' || status === 'active' || status === 'completed') return 'success'
  if (status === 'cancelled') return 'danger'
  return 'warning'
}

async function loadDeal() {
  loading.value = true
  try {
    const dealId = Number(route.params.id)
    if (!Number.isFinite(dealId) || dealId <= 0) {
      deal.value = null
      return
    }
    deal.value = await getOwnerDealById(dealId)
    selectedGuestIndex.value = 0
    paramsExpanded.value = false
  } catch (error) {
    deal.value = null
    notify(error instanceof Error ? error.message : 'Не удалось загрузить бронь', 'error')
  } finally {
    loading.value = false
  }
}

async function confirmDeal() {
  if (!deal.value) return
  decisionLoading.value = true
  try {
    const result = await ownerConfirmDeal(deal.value.id)
    notify(result.message, 'success')
    confirmModal.value = false
    await loadDeal()
  } catch (error) {
    notify(error instanceof Error ? error.message : 'Не удалось подтвердить бронь', 'error')
  } finally {
    decisionLoading.value = false
  }
}

async function rejectDeal() {
  if (!deal.value) return
  decisionLoading.value = true
  try {
    const result = await ownerRejectDeal(deal.value.id, rejectComment.value.trim())
    notify(result.message, 'success')
    rejectModal.value = false
    rejectComment.value = ''
    await loadDeal()
  } catch (error) {
    notify(error instanceof Error ? error.message : 'Не удалось отклонить бронь', 'error')
  } finally {
    decisionLoading.value = false
  }
}

onMounted(() => {
  void loadDeal()
})
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.deal-detail {
  display: flex;
  flex-direction: column;
  gap: 16px;
  font-family: t.$font-body;
  color: #373737;

  &__header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  &__back-link {
    color: #255946;
    font-family: t.$font-heading;
    font-weight: 700;
  }

  &__history-btn {
    border: 1px solid #7ea996;
    border-radius: 12px;
    background: #edf6f1;
    color: #255946;
    min-height: 38px;
    padding: 0 14px;
    font-family: t.$font-heading;
    font-size: 13px;
    font-weight: 700;
    transition: all 0.3s ease;

    &:hover {
      background: #dff0e8;
    }
  }

  &__gallery {
    border-radius: 16px;
    overflow: hidden;
    min-height: 340px;
  }

  &__mosaic {
    width: 100%;
    min-height: 340px;
    height: 340px;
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

  &__tile {
    position: relative;
    overflow: hidden;
    border-radius: 14px;
    background: #edf3ef;

    img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      transition: transform 0.3s ease;
    }

    &:hover img {
      transform: scale(1.02);
    }
  }

  &__tile--1 { grid-area: a; }
  &__tile--2 { grid-area: b; }
  &__tile--3 { grid-area: c; }
  &__tile--4 { grid-area: d; }
  &__tile--5 { grid-area: e; }

  &__more-overlay {
    position: absolute;
    inset: 0;
    background: rgba(0, 0, 0, 0.48);
    color: #fff;
    display: grid;
    place-items: center;
    font-family: t.$font-heading;
    font-size: 28px;
    font-weight: 800;
  }

  &__empty-gallery {
    min-height: 340px;
    border-radius: 14px;
    border: 1px dashed #c6d9cf;
    background: #f7fbf9;
    display: grid;
    place-items: center;
    color: #6a6a6a;
    font-family: t.$font-heading;
  }

  &__layout {
    display: grid;
    grid-template-columns: minmax(0, 2fr) minmax(300px, 1fr);
    gap: 16px;
    align-items: start;
  }

  &__left {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  &__block {
    border: 1px solid #deebe4;
    border-radius: 16px;
    background: #fff;
    padding: 16px;

    h1, h3, h4 {
      margin: 0;
      font-family: t.$font-heading;
    }

    h1 {
      font-size: 30px;
      line-height: 34px;
      font-weight: 600;
    }

    h3 {
      font-size: 21px;
      line-height: 25px;
      font-weight: 600;
    }

    p {
      margin: 8px 0 0;
      color: #5d5c5c;
      font-size: 14px;
      line-height: 20px;
      font-family: t.$font-body;
    }
  }

  &__block--hero {
    background:
      radial-gradient(120% 130% at 8% 0%, rgba(2, 130, 83, 0.13) 0%, rgba(2, 130, 83, 0) 58%),
      linear-gradient(180deg, #ffffff 0%, #f8fcfa 100%);
    border-color: #cfe3d8;
  }

  &__hero-meta {
    margin-top: 12px;
    display: flex;
    flex-wrap: wrap;
    gap: 8px;

    span {
      border: 1px solid #cfe2d7;
      border-radius: 999px;
      background: #eef7f2;
      color: #2c5a48;
      padding: 6px 10px;
      font-family: t.$font-heading;
      font-size: 12px;
      line-height: 14px;
      font-weight: 700;
    }
  }

  &__block--compact {
    padding: 0;
    overflow: hidden;
  }

  &__block--specs {
    border-color: #d8e7df;
    box-shadow: inset 0 0 0 1px rgba(37, 89, 70, 0.02);
  }

  &__collapse-btn {
    width: 100%;
    border: none;
    background: #fff;
    padding: 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    color: #2d4337;
    font-family: t.$font-heading;
    font-size: 18px;
    font-weight: 600;
    cursor: pointer;
  }

  &__collapse-icon {
    width: 28px;
    height: 28px;
    border-radius: 999px;
    border: 1px solid #d6e3dc;
    background: #fff;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    position: relative;
    color: #255946;
    transition: transform 0.28s ease, border-color 0.2s ease, background 0.2s ease;
  }

  &__collapse-icon-line {
    position: absolute;
    width: 12px;
    height: 2px;
    border-radius: 999px;
    background: currentColor;
    transition: transform 0.28s ease, opacity 0.22s ease;
  }

  &__collapse-icon-line--cross {
    transform: rotate(90deg);
  }

  &__collapse-icon--open {
    border-color: #cfd8e4;
    background: #f8f9fb;
  }

  &__collapse-icon--open .deal-detail__collapse-icon-line--cross {
    opacity: 0;
    transform: rotate(0deg);
  }

  &__collapse-body {
    max-height: 0;
    opacity: 0;
    overflow: hidden;
    transition: max-height 0.35s ease, opacity 0.25s ease, padding 0.3s ease;
    padding: 0 16px;
  }

  &__collapse-body--open {
    max-height: 520px;
    opacity: 1;
    padding: 0 16px 16px;
  }

  &__params-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px 12px;

    div {
      border: 1px solid #d9e7df;
      border-radius: 12px;
      background: #f8fcfa;
      padding: 10px 12px;
      display: flex;
      flex-direction: column;
      gap: 12px;

      span {
        font-size: 12px;
        line-height: 14px;
        color: #72877c;
        font-family: t.$font-heading;
      }

      strong {
        font-size: 14px;
        line-height: 18px;
        color: #2d4337;
        font-family: t.$font-heading;
        font-weight: 700;
      }
    }
  }

  &__params-grid--apartment {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  &__params-grid--apartment .deal-detail__param-item--wide {
    grid-column: 1 / -1;
  }

  &__block--schedule {
    border-color: #d7e7df;
    background:
      radial-gradient(115% 120% at 92% 100%, rgba(249, 183, 62, 0.12) 0%, rgba(249, 183, 62, 0) 52%),
      linear-gradient(180deg, #ffffff 0%, #f9fcfa 100%);
  }

  &__period-grid {
    margin-top: 12px;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
  }

  &__period-grid article {
    border: 1px solid #d8e6de;
    border-radius: 14px;
    background: linear-gradient(180deg, #fff 0%, #f6fbf8 100%);
    padding: 14px;
    min-height: 108px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 8px;
  }

  &__period-grid span {
    color: #72877c;
    font-family: t.$font-heading;
    font-size: 12px;
    line-height: 14px;
    font-weight: 700;
    text-transform: uppercase;
  }

  &__period-grid strong {
    color: #2d4337;
    font-family: t.$font-heading;
    font-size: 18px;
    line-height: 24px;
    font-weight: 700;
  }

  &__period-state {
    margin-top: 12px;
    border-radius: 12px;
    border: 1px solid #d6e5dd;
    background: #eef7f2;
    padding: 10px 12px;
    display: flex;
    align-items: center;
    gap: 8px;

    p {
      margin: 0;
      color: #2d4337;
      font-family: t.$font-heading;
      font-size: 14px;
      line-height: 18px;
      font-weight: 600;
    }
  }

  &__period-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #028253;
    flex-shrink: 0;
  }

  &__block--guests {
    border-color: #d4e4dc;
    background:
      radial-gradient(120% 145% at 0% 100%, rgba(103, 161, 202, 0.1) 0%, rgba(103, 161, 202, 0) 45%),
      linear-gradient(180deg, #ffffff 0%, #f8fcfa 100%);
  }

  &__guest-switches {
    margin-top: 12px;
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
  }

  &__guest-chip {
    border: 1px solid #d7e5de;
    border-radius: 14px;
    background: #fff;
    min-height: 72px;
    padding: 10px;
    display: inline-flex;
    align-items: center;
    gap: 10px;
    min-width: 260px;
    transition: all 0.25s ease;
    text-align: left;
  }

  &__guest-avatar {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: #e7f4ed;
    border: 1px solid #cde0d5;
    color: #255946;
    font-family: t.$font-heading;
    font-size: 14px;
    font-weight: 800;
    display: grid;
    place-items: center;
    flex-shrink: 0;
  }

  &__guest-chip-content {
    display: flex;
    flex-direction: column;
    gap: 4px;

    strong {
      color: #2d4337;
      font-family: t.$font-heading;
      font-size: 14px;
      line-height: 18px;
      font-weight: 700;
    }

    small {
      color: #72877c;
      font-family: t.$font-body;
      font-size: 12px;
      line-height: 15px;
    }
  }

  &__guest-chip--active {
    border-color: #255946;
    background: #eef7f2;
    box-shadow: 0 8px 16px rgba(37, 89, 70, 0.14);
  }

  &__guest-full {
    margin-top: 14px;
    border: 1px solid #d8e7de;
    border-radius: 14px;
    background: #f8fcfa;
    padding: 12px;

    h4 {
      font-family: t.$font-heading;
      font-size: 18px;
      line-height: 22px;
      font-weight: 700;
      color: #2d4337;
    }
  }

  &__guest-info-grid {
    margin-top: 10px;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px 12px;

    div {
      border-bottom: 1px dashed #cfddd5;
      padding-bottom: 8px;
    }

    span {
      display: block;
      color: #72877c;
      font-family: t.$font-heading;
      font-size: 12px;
      line-height: 14px;
    }

    strong {
      display: block;
      margin-top: 4px;
      color: #2d4337;
      font-family: t.$font-heading;
      font-size: 14px;
      line-height: 18px;
      font-weight: 700;
    }
  }

  &__right {
    position: sticky;
    top: 108px;
  }

  &__status-card {
    border: 1px solid #cfe1d7;
    border-radius: 16px;
    background: #fff;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    box-shadow: 0 16px 28px rgba(37, 89, 70, 0.14);
  }

  &__status-card--showcase {
    background:
      radial-gradient(130% 145% at 100% 0%, rgba(2, 130, 83, 0.14) 0%, rgba(2, 130, 83, 0) 54%),
      #fff;
  }

  &__status-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }

  &__status-badge,
  &__payment-badge {
    border-radius: 999px;
    padding: 6px 10px;
    font-family: t.$font-heading;
    font-size: 12px;
    line-height: 14px;
    font-weight: 700;
    white-space: nowrap;
  }

  &__status-badge {
    background: #fff4db;
    color: #f99955;
  }

  &__status-badge--success {
    background: #e9faec;
    color: #3aae2c;
  }

  &__status-badge--warning {
    background: #fff4db;
    color: #f99955;
  }

  &__status-badge--danger {
    background: #fbe7e3;
    color: #ff6144;
  }

  &__payment-badge {
    background: #e7f6fe;
    color: #2f7ca8;
  }

  &__status-price {
    border: 1px solid #d7e7de;
    border-radius: 14px;
    background: #f4faf7;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 6px;

    span {
      color: #6f8478;
      font-family: t.$font-heading;
      font-size: 12px;
      line-height: 14px;
      text-transform: uppercase;
      font-weight: 700;
    }

    strong {
      color: #255946;
      font-family: t.$font-heading;
      font-size: 31px;
      line-height: 34px;
      font-weight: 800;
    }
  }

  &__status-rows {
    display: flex;
    flex-direction: column;
    gap: 10px;

    div {
      display: flex;
      justify-content: space-between;
      gap: 12px;
      border-bottom: 1px dashed #d3e2da;
      padding-bottom: 8px;
    }

    span {
      color: #72877c;
      font-family: t.$font-heading;
      font-size: 12px;
      line-height: 14px;
      text-transform: uppercase;
      font-weight: 700;
    }

    strong {
      color: #2d4337;
      text-align: right;
      font-family: t.$font-heading;
      font-size: 14px;
      line-height: 18px;
      font-weight: 700;
    }
  }

  &__actions {
    margin-top: 8px;
    display: flex;
    gap: 8px;
    flex-wrap: nowrap;
  }

  &__actions .deal-detail__confirm-btn,
  &__actions .deal-detail__reject-btn {
    flex: 1 1 0;
    white-space: nowrap;
  }

  &__chat-btn {
    margin-top: 6px;
    min-height: 40px;
    border: 1px solid #d7e7de;
    border-radius: 12px;
    background: #fff;
    color: #255946;
    font-family: t.$font-heading;
    font-size: 13px;
    font-weight: 700;
    transition: all 0.22s ease;

    &:hover {
      border-color: #255946;
      box-shadow: 0 8px 16px rgba(37, 89, 70, 0.14);
    }
  }

  &__confirm-btn,
  &__reject-btn,
  &__ghost-btn {
    min-height: 38px;
    border-radius: 12px;
    padding: 0 12px;
    font-family: t.$font-heading;
    font-size: 13px;
    font-weight: 700;
    transition: all 0.3s ease;
  }

  &__confirm-btn {
    border: none;
    background: #255946;
    color: #fff;
  }

  &__reject-btn {
    border: 1px solid #dd6a52;
    background: #fff5f3;
    color: #c45038;
  }

  &__ghost-btn {
    border: 1px solid #d3e2d9;
    background: #fff;
    color: #255946;
  }

  &__state {
    min-height: 220px;
    border: 1px solid #e6ece8;
    border-radius: 14px;
    display: grid;
    place-items: center;
    background: #fff;
  }

  &__modal-overlay {
    position: fixed;
    inset: 0;
    z-index: 170;
    background: rgba(0, 0, 0, 0.64);
    display: grid;
    place-items: center;
    padding: 14px;
  }

  &__history-modal,
  &__decision-modal {
    width: min(920px, calc(100vw - 24px));
    border-radius: 16px;
    border: 1px solid #d8e6de;
    background: #fff;
    padding: 16px;
  }

  &__chat-modal {
    width: min(460px, calc(100vw - 24px));
    border-radius: 16px;
    border: 1px solid #d8e6de;
    background: #fff;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 10px;

    h3 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 20px;
      line-height: 24px;
      color: #2d4337;
    }

    p {
      margin: 0;
      color: #5d5c5c;
      font-size: 14px;
      line-height: 20px;
    }
  }

  &__history-modal {
    header {
      display: flex;
      justify-content: space-between;
      align-items: center;

      h3 {
        margin: 0;
        font-family: t.$font-heading;
        color: #2d4337;
      }

      button {
        width: 34px;
        height: 34px;
        border-radius: 10px;
        border: 1px solid #d3e2da;
        background: #fff;
        color: #47685a;
        font-size: 21px;
      }
    }
  }

  &__history-list {
    margin-top: 12px;
    display: flex;
    flex-direction: column;
    gap: 0;
    max-height: min(66vh, 560px);
    overflow-y: auto;
  }

  &__history-empty {
    border: 1px dashed #cfe1d7;
    border-radius: 12px;
    padding: 14px;
    text-align: center;
    color: #6a6a6a;
  }

  &__history-row {
    display: grid;
    grid-template-columns: 220px minmax(0, 1fr) 230px;
    gap: 12px;
    align-items: start;
    padding: 12px 0;
    border-bottom: 1px solid #e6efe9;

    p {
      margin: 0;
      color: #3d5a4d;
      font-family: t.$font-body;
      font-size: 14px;
      line-height: 19px;
    }

    small {
      color: #72877c;
      text-align: right;
      font-family: t.$font-body;
      font-size: 12px;
      line-height: 16px;
    }
  }

  &__history-status {
    color: #255946;
    font-family: t.$font-heading;
    font-weight: 700;
    line-height: 18px;
    font-size: 14px;
  }

  &__history-status--success {
    color: #3aae2c;
  }

  &__history-status--warning {
    color: #f99955;
  }

  &__history-status--danger {
    color: #ff6144;
  }

  &__decision-modal {
    max-width: 520px;

    h3 {
      margin: 0;
    }

    p {
      margin: 8px 0 0;
      color: #5d5c5c;
    }

    textarea {
      margin-top: 10px;
      width: 100%;
      min-height: 92px;
      border: 1px solid #cbd9d2;
      border-radius: 12px;
      padding: 10px;
      font-family: t.$font-body;
      resize: vertical;
    }

    footer {
      margin-top: 12px;
      display: flex;
      justify-content: flex-end;
      gap: 8px;
    }
  }

  /* Neutral premium palette override (no green/orange) */
  --dd-text: #1f2430;
  --dd-muted: #667085;
  --dd-line: #dde3ef;
  --dd-line-strong: #cfd7e6;
  --dd-soft: #f6f8ff;
  --dd-soft-alt: #f7f8fc;
  --dd-accent: #4f46e5;
  --dd-accent-strong: #3730a3;
  --dd-accent-soft: #eef2ff;
  --dd-info: #2563eb;
  --dd-success: #0ea5e9;
  --dd-warning: #7c3aed;
  --dd-danger: #e11d48;

  color: var(--dd-text);

  &__back-link {
    color: var(--dd-accent);
  }

  &__history-btn {
    border-color: #c7d2fe;
    background: var(--dd-accent-soft);
    color: var(--dd-accent-strong);
  }

  &__empty-gallery {
    border-color: var(--dd-line-strong);
    background: var(--dd-soft-alt);
    color: var(--dd-muted);
  }

  &__block {
    border-color: var(--dd-line);
  }

  &__block--hero {
    background:
      radial-gradient(120% 130% at 8% 0%, rgba(79, 70, 229, 0.14) 0%, rgba(79, 70, 229, 0) 58%),
      linear-gradient(180deg, #ffffff 0%, #f8f9ff 100%);
    border-color: #d5daf0;
  }

  &__hero-meta span {
    border-color: #d6dcf5;
    background: var(--dd-accent-soft);
    color: #35308e;
  }

  &__block--specs {
    border-color: #d9deef;
  }

  &__collapse-btn {
    color: var(--dd-text);
  }

  &__collapse-icon {
    color: var(--dd-accent);
  }

  &__params-grid div {
    border-color: #d8deef;
    background: var(--dd-soft-alt);
  }

  &__params-grid div span {
    color: var(--dd-muted);
  }

  &__params-grid div strong {
    color: var(--dd-text);
  }

  &__block--schedule {
    border-color: #d7ddf0;
    background:
      radial-gradient(115% 120% at 92% 100%, rgba(124, 58, 237, 0.14) 0%, rgba(124, 58, 237, 0) 52%),
      linear-gradient(180deg, #ffffff 0%, #f8f8ff 100%);
  }

  &__period-grid article {
    border-color: #d7ddf0;
    background: linear-gradient(180deg, #fff 0%, #f8f9ff 100%);
  }

  &__period-grid span {
    color: var(--dd-muted);
  }

  &__period-grid strong {
    color: var(--dd-text);
  }

  &__period-state {
    border-color: #d2daf3;
    background: #eef3ff;
  }

  &__period-state p {
    color: var(--dd-text);
  }

  &__period-dot {
    background: var(--dd-accent);
  }

  &__block--guests {
    border-color: #d8def1;
    background:
      radial-gradient(120% 145% at 0% 100%, rgba(37, 99, 235, 0.12) 0%, rgba(37, 99, 235, 0) 45%),
      linear-gradient(180deg, #ffffff 0%, #f8f9ff 100%);
  }

  &__guest-chip {
    border-color: #d7ddef;
    background: #fff;
  }

  &__guest-avatar {
    background: #eef2ff;
    border-color: #cfd7ff;
    color: #312e81;
  }

  &__guest-chip-content strong {
    color: var(--dd-text);
  }

  &__guest-chip-content small {
    color: var(--dd-muted);
  }

  &__guest-chip--active {
    border-color: #6366f1;
    background: #eef2ff;
    box-shadow: 0 8px 18px rgba(79, 70, 229, 0.18);
  }

  &__guest-full {
    border-color: #d8deef;
    background: #f8f9ff;
  }

  &__guest-full h4,
  &__guest-info-grid strong {
    color: var(--dd-text);
  }

  &__guest-info-grid span {
    color: var(--dd-muted);
  }

  &__guest-info-grid div {
    border-bottom-color: #d6dced;
  }

  &__status-card {
    border-color: #cfd7eb;
    box-shadow: 0 18px 30px rgba(67, 56, 202, 0.14);
  }

  &__status-card--showcase {
    background:
      radial-gradient(130% 145% at 100% 0%, rgba(79, 70, 229, 0.16) 0%, rgba(79, 70, 229, 0) 54%),
      #fff;
  }

  &__status-badge {
    background: #f3f4f6;
    color: #4b5563;
  }

  &__status-badge--success {
    background: #e7f6fe;
    color: #0b79b5;
  }

  &__status-badge--warning {
    background: #f5f3ff;
    color: #6d28d9;
  }

  &__status-badge--danger {
    background: #ffe6ee;
    color: #be123c;
  }

  &__payment-badge {
    background: #eef2ff;
    color: #3730a3;
  }

  &__status-price {
    border-color: #d4dbee;
    background: #f7f8ff;
  }

  &__status-price span {
    color: var(--dd-muted);
  }

  &__status-price strong {
    color: var(--dd-accent-strong);
  }

  &__status-rows div {
    border-bottom-color: #d8deee;
  }

  &__status-rows span {
    color: var(--dd-muted);
  }

  &__status-rows strong {
    color: var(--dd-text);
  }

  &__confirm-btn {
    background: var(--dd-accent);
    color: #fff;
  }

  &__confirm-btn:hover {
    background: #4338ca;
  }

  &__ghost-btn {
    border-color: #d6dced;
    color: var(--dd-accent-strong);
  }

  &__history-modal header h3 {
    color: var(--dd-text);
  }

  &__history-modal header button {
    border-color: #d6dced;
    color: #4b5563;
  }

  &__history-empty {
    border-color: #d4dbef;
    color: var(--dd-muted);
  }

  &__history-row {
    border-bottom-color: #e3e8f2;
  }

  &__history-row p {
    color: #374151;
  }

  &__history-row small {
    color: var(--dd-muted);
  }

  &__history-status {
    color: #4b5563;
  }

  &__history-status--success {
    color: #0b79b5;
  }

  &__history-status--warning {
    color: #6d28d9;
  }

  &__history-status--danger {
    color: #be123c;
  }
}

.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.2s ease;
}

.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

@media (max-width: 1200px) {
  .deal-detail {
    &__history-row {
      grid-template-columns: 1fr;
      gap: 4px;

      small {
        text-align: left;
      }
    }
  }
}

@media (max-width: 1100px) {
  .deal-detail {
    &__layout {
      grid-template-columns: 1fr;
    }

    &__right {
      position: static;
      top: auto;
    }
  }
}

@media (max-width: 860px) {
  .deal-detail {
    &__mosaic {
      min-height: 300px;
      height: 300px;
      grid-template-areas: 'a' !important;
      grid-template-columns: 1fr !important;
      grid-template-rows: 1fr !important;
    }

    &__tile {
      grid-area: a !important;
    }

    &__params-grid,
    &__period-grid,
    &__guest-info-grid {
      grid-template-columns: 1fr;
    }

    &__guest-chip {
      width: 100%;
      min-width: 0;
    }
  }
}

/* User-requested palette: minimal left, green right */
.deal-detail {
  &__back-link {
    color: #2d2d2d;
  }

  &__history-btn {
    border-color: #e3e5e8;
    background: #fff;
    color: #373737;
  }

  &__block,
  &__block--hero,
  &__block--specs,
  &__block--schedule,
  &__block--guests {
    background: #fff;
    border-color: #e7e9ec;
    box-shadow: none;
  }

  &__hero-meta span {
    background: #f8f9fb;
    border-color: #e6e8ee;
    color: #575d66;
  }

  &__collapse-icon {
    color: #6b7280;
  }

  &__params-grid div {
    background: #fff;
    border-color: #e8ebef;
  }

  &__params-grid div span,
  &__guest-chip-content small,
  &__guest-info-grid span,
  &__period-grid span {
    color: #6b7280;
  }

  &__params-grid div strong,
  &__guest-chip-content strong,
  &__guest-full h4,
  &__guest-info-grid strong,
  &__period-grid strong {
    color: #2d2d2d;
  }

  &__period-grid article {
    border-color: #e5e8ed;
    background: #f8f9fb;
  }

  &__period-state {
    border-color: #e4e8ef;
    background: #f7f9fc;
  }

  &__period-state p {
    color: #464d57;
  }

  &__period-dot {
    background: #717b8a;
  }

  &__guest-chip {
    border-color: #e2e6ec;
    background: #fff;
  }

  &__guest-avatar {
    background: #f1f4f8;
    border-color: #e1e5ec;
    color: #596273;
  }

  &__guest-chip--active {
    border-color: #cfd6e1;
    background: #f8f9fb;
    box-shadow: 0 6px 14px rgba(71, 85, 105, 0.12);
  }

  &__guest-full {
    border-color: #e6e9ee;
    background: #fff;
  }

  &__status-card {
    border-color: #cfe3d8;
    box-shadow: 0 14px 28px rgba(37, 89, 70, 0.14);
  }

  &__status-card--showcase {
    background:
      radial-gradient(120% 130% at 100% 0%, rgba(2, 130, 83, 0.15) 0%, rgba(2, 130, 83, 0) 58%),
      #fff;
  }

  &__status-badge {
    background: #edf6f1;
    color: #2f7a5f;
  }

  &__status-badge--success {
    background: #e9faec;
    color: #2f8f4c;
  }

  &__status-badge--warning {
    background: #edf6f1;
    color: #2f7a5f;
  }

  &__payment-badge {
    background: #dff1e8;
    color: #255946;
  }

  &__status-price {
    border-color: #d2e5db;
    background: #f3faf6;
  }

  &__status-price span,
  &__status-rows span {
    color: #5f756b;
  }

  &__status-price strong {
    color: #255946;
  }

  &__status-rows strong {
    color: #2d4337;
  }

  &__status-rows div {
    border-bottom-color: #d7e7de;
  }

  &__confirm-btn {
    background: #255946;
    color: #fff;
  }

  &__ghost-btn {
    border-color: #d8e2dd;
    color: #255946;
  }

  &__history-row {
    border-bottom-color: #e6eaef;
  }

  &__history-status--warning {
    color: #2f7a5f;
  }
}
</style>
