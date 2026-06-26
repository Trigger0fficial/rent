<template>
  <section class="agent-deals-list">
    <header class="agent-deals-list__header">
      <h1>Сделки</h1>
      <p>Список всех броней агента</p>
    </header>

    <div v-if="loading" class="agent-deals-list__state">Загружаем сделки...</div>
    <div v-else-if="!deals.length" class="agent-deals-list__state">Сделок пока нет</div>

    <div v-else class="agent-deals-list__items">
      <article
        v-for="deal in deals"
        :key="deal.id"
        class="agent-deals-list__card"
        @click="openDeal(deal.id)"
      >
        <img v-if="deal.listing.mainPhoto" :src="deal.listing.mainPhoto" :alt="deal.listing.title">
        <div v-else class="agent-deals-list__empty-photo">Нет фото</div>

        <div class="agent-deals-list__content">
          <h3>{{ deal.listing.title }}</h3>
          <p>{{ deal.listing.bookingAddress || deal.listing.branchLabel }}</p>
          <div class="agent-deals-list__meta">
            <span>{{ statusLabel(deal.status) }}</span>
            <strong>{{ formatRubles(deal.totalAmount) }}</strong>
          </div>
        </div>
      </article>
    </div>
  </section>
</template>

<script setup lang="ts">
import { getAgentDeals } from '~/services/dealsService'
import type { DealListItem } from '~/types/deals'

definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})

const { push: notify } = useNotifications()
const deals = ref<DealListItem[]>([])
const loading = ref(true)

function formatRubles(value: string | number) {
  const number = typeof value === 'number' ? value : Number(String(value).replace(/\D/g, ''))
  return `${new Intl.NumberFormat('ru-RU').format(Math.max(0, number || 0))} ₽`
}

function statusLabel(status: string) {
  if (status === 'pending') return 'Ожидает подтверждения'
  if (status === 'confirmed') return 'Подтверждена'
  if (status === 'cancelled') return 'Отклонена'
  if (status === 'active') return 'Активна'
  if (status === 'completed') return 'Завершена'
  return 'Черновик'
}

function openDeal(id: number) {
  void navigateTo(`/agent/deals/${id}`)
}

async function loadDeals() {
  loading.value = true
  try {
    deals.value = await getAgentDeals()
  } catch (error) {
    notify(error instanceof Error ? error.message : 'Не удалось загрузить сделки', 'error')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  void loadDeals()
})
</script>

<style scoped lang="scss">
.agent-deals-list {
  display: flex;
  flex-direction: column;
  gap: 14px;

  &__header h1 {
    margin: 0;
    font-size: 30px;
  }

  &__header p {
    margin: 4px 0 0;
    color: #6a6a6a;
  }

  &__state {
    min-height: 180px;
    border: 1px solid #e5ece8;
    border-radius: 14px;
    background: #fff;
    display: grid;
    place-items: center;
  }

  &__items {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  &__card {
    border: 1px solid #e0ebe4;
    border-radius: 14px;
    background: #fff;
    overflow: hidden;
    display: grid;
    grid-template-columns: 220px 1fr;
    cursor: pointer;
  }

  &__card img,
  &__empty-photo {
    width: 100%;
    height: 160px;
    object-fit: cover;
    background: #edf3ef;
    display: grid;
    place-items: center;
    color: #6a6a6a;
  }

  &__content {
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;

    h3 {
      margin: 0;
      font-size: 20px;
    }

    p {
      margin: 0;
      color: #5d5c5c;
    }
  }

  &__meta {
    margin-top: auto;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
}
</style>
