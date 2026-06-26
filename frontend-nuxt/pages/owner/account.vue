<template>
  <section class="owner-account">
    <header class="owner-account__header">
      <div>
        <h1>Привет, {{ ownerFullName }}</h1>
        <p>Управляйте подпиской, балансом и движением средств в одном кабинете.</p>
      </div>
      <NuxtLink to="/owner/subscription" class="owner-account__primary-btn">
        Обновить тариф
      </NuxtLink>
    </header>

    <div v-if="loading" class="owner-account__loading">Загружаем кабинет...</div>

    <template v-else-if="overview">
      <section class="owner-account__top-grid">
        <article class="owner-account__subscription-card">
          <div class="owner-account__subscription-head">
            <div>
              <span class="owner-account__label">Подписка</span>
              <h2>{{ subscriptionPlanName }}</h2>
            </div>
            <span class="owner-account__status-badge" :class="`owner-account__status-badge--${subscriptionTone}`">
              {{ subscriptionStatusLabel }}
            </span>
          </div>

          <div class="owner-account__subscription-meta">
            <p>
              Период: {{ subscriptionPeriodLabel }}
              <template v-if="subscriptionEndDate"> · до {{ subscriptionEndDate }}</template>
            </p>
            <p v-if="overview.subscription">
              Осталось дней: <strong>{{ overview.subscription.daysLeft }}</strong>
            </p>
            <p v-else>
              Подписка не привязана. Выберите тариф для активации лимитов.
            </p>
          </div>

          <div class="owner-account__limits">
            <article v-for="limit in overview.limits" :key="limit.metric" class="owner-account__limit-item">
              <div class="owner-account__limit-row">
                <span>{{ limit.label }}</span>
                <strong>{{ limit.current }} / {{ limit.limit ?? '∞' }}</strong>
              </div>
              <div class="owner-account__limit-progress">
                <span :style="{ width: `${limit.progressPercent}%` }" />
              </div>
              <small>
                {{ limit.remaining === null ? 'Без ограничений' : `Осталось: ${limit.remaining}` }}
              </small>
            </article>
          </div>
        </article>

        <article class="owner-account__balance-card">
          <h3>Баланс</h3>
          <div class="owner-account__balance-values">
            <div>
              <span>Основной</span>
              <strong>{{ formatMoney(overview.balance.availableAmount, overview.balance.currency) }}</strong>
            </div>
            <div>
              <span>Замороженный</span>
              <strong>{{ formatMoney(overview.balance.frozenAmount, overview.balance.currency) }}</strong>
            </div>
          </div>
          <div class="owner-account__balance-summary">
            <article>
              <span>Поступления</span>
              <strong>{{ formatMoney(overview.transactionTotals.incomingAmount, overview.balance.currency) }}</strong>
            </article>
            <article>
              <span>Списания</span>
              <strong>{{ formatMoney(overview.transactionTotals.outgoingAmount, overview.balance.currency) }}</strong>
            </article>
            <article>
              <span>Резервы</span>
              <strong>{{ formatMoney(overview.transactionTotals.holdAmount, overview.balance.currency) }}</strong>
            </article>
          </div>
        </article>
      </section>

      <section class="owner-account__charts-grid">
        <article class="owner-account__chart-card">
          <div class="owner-account__chart-head">
            <div>
              <h3>Поступления по дням</h3>
            </div>
            <strong>{{ formatMoney(totalIncomeForChart, overview.balance.currency) }}</strong>
          </div>
          <ClientOnly>
            <Line class="owner-account__chart-canvas" :data="incomeChartData" :options="incomeChartOptions" />
            <template #fallback>
              <div class="owner-account__chart-fallback">Готовим график...</div>
            </template>
          </ClientOnly>
        </article>

        <article class="owner-account__chart-card owner-account__chart-card--mock">
          <div class="owner-account__chart-head">
            <div>
              <h3>Индекс финансовой активности</h3>
            </div>
            <strong>{{ mockTrendDelta }}</strong>
          </div>
          <ClientOnly>
            <Line class="owner-account__chart-canvas" :data="mockChartData" :options="mockChartOptions" />
            <template #fallback>
              <div class="owner-account__chart-fallback">Готовим график...</div>
            </template>
          </ClientOnly>
        </article>
      </section>

      <section class="owner-account__charts-grid owner-account__charts-grid--secondary">
        <article class="owner-account__chart-card">
          <div class="owner-account__chart-head">
            <div>
              <h3>Объекты и заказы</h3>
            </div>
            <div class="owner-account__chart-switches">
              <button
                type="button"
                :class="{ 'owner-account__chart-switch--active': listingMetricMode === 'orders' }"
                @click="listingMetricMode = 'orders'"
              >
                Кол-во заказов
              </button>
              <button
                type="button"
                :class="{ 'owner-account__chart-switch--active': listingMetricMode === 'money' }"
                @click="listingMetricMode = 'money'"
              >
                В деньгах
              </button>
            </div>
          </div>
          <ClientOnly>
            <Bar class="owner-account__chart-canvas" :data="listingChartData" :options="listingChartOptions" />
            <template #fallback>
              <div class="owner-account__chart-fallback">Готовим график...</div>
            </template>
          </ClientOnly>
        </article>

        <article class="owner-account__chart-card owner-account__chart-card--alt">
          <div class="owner-account__chart-head">
            <div>
              <h3>Структура каналов бронирования</h3>
            </div>
            <strong>100%</strong>
          </div>
          <ClientOnly>
            <Doughnut class="owner-account__chart-canvas owner-account__chart-canvas--donut" :data="channelChartData" :options="channelChartOptions" />
            <template #fallback>
              <div class="owner-account__chart-fallback">Готовим график...</div>
            </template>
          </ClientOnly>
        </article>
      </section>

      <section class="owner-account__transactions-card">
        <div class="owner-account__transactions-head">
          <div>
            <h3>Транзакции</h3>
            <p>Всего записей: {{ filteredTransactions.length }}</p>
          </div>
        </div>

        <div class="owner-account__filters">
          <UiField class="owner-account__field" label="Поиск">
            <UiInput v-model="filters.query" placeholder="Комментарий, сделка или тип операции" />
          </UiField>
          <UiField class="owner-account__field" label="Тип">
            <UiSelect v-model="filters.type" :options="typeOptions" />
          </UiField>
          <UiField class="owner-account__field" label="Направление">
            <UiSelect v-model="filters.direction" :options="directionOptions" />
          </UiField>
          <UiField class="owner-account__field" label="Период">
            <UiSelect v-model="filters.period" :options="periodOptions" />
          </UiField>
        </div>

        <div v-if="filteredTransactions.length" class="owner-account__transactions-list">
          <article v-for="item in filteredTransactions" :key="item.id" class="owner-account__tx-card">
            <span class="owner-account__tx-icon" :class="`owner-account__tx-icon--${item.direction}`" />

            <div class="owner-account__tx-main">
              <h4>{{ item.transactionTypeLabel }}</h4>
              <p>{{ transactionComment(item) }}</p>
              <small>{{ formatDateTime(item.createdAt) }}</small>
            </div>

            <div class="owner-account__tx-side">
              <strong :class="`owner-account__tx-amount--${item.direction}`">
                {{ signedMoney(item.signedAmount, item.currency) }}
              </strong>
              <span class="owner-account__tx-direction" :class="`owner-account__tx-direction--${item.direction}`">
                {{ directionLabel(item.direction) }}
              </span>
            </div>
          </article>
        </div>

        <div v-else class="owner-account__empty">
          По выбранным фильтрам транзакции не найдены.
        </div>
      </section>
    </template>
  </section>
</template>

<script setup lang="ts">
import {
  ArcElement,
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Filler,
  Legend,
  LineElement,
  LinearScale,
  PointElement,
  Tooltip,
  type ChartOptions,
} from 'chart.js'
import { Bar, Doughnut, Line } from 'vue-chartjs'
import { getOwnerAccountOverview } from '~/services/authService'
import type { OwnerAccountOverview, OwnerAccountTransaction } from '~/types/auth'

definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})

const { push: notify } = useNotifications()

const loading = ref(true)
const overview = ref<OwnerAccountOverview | null>(null)
const filters = reactive({
  query: '',
  type: 'all',
  direction: 'all',
  period: 'all',
})
const listingMetricMode = ref<'orders' | 'money'>('orders')

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Tooltip,
  Legend,
  Filler,
)

const ownerFullName = computed(() => {
  if (!overview.value) return 'владелец'
  const { lastName, firstName, middleName } = overview.value.owner
  const fullName = [lastName, firstName, middleName].map((item) => item.trim()).filter(Boolean).join(' ')
  return fullName || 'владелец'
})

const subscriptionPlanName = computed(() => overview.value?.subscription?.planName || 'Тариф не активирован')
const subscriptionStatusLabel = computed(() => {
  const status = overview.value?.subscription?.status
  if (status === 'active') return 'Активна'
  if (status === 'trial') return 'Пробный период'
  if (status === 'past_due') return 'Просрочка'
  if (status === 'cancelled') return 'Отменена'
  return 'Нет подписки'
})
const subscriptionTone = computed(() => {
  const status = overview.value?.subscription?.status
  if (status === 'active') return 'active'
  if (status === 'trial') return 'trial'
  if (status === 'past_due') return 'past'
  return 'none'
})
const subscriptionPeriodLabel = computed(() => {
  if (!overview.value?.subscription) return 'Период не задан'
  return overview.value.subscription.billingPeriod === 'yearly' ? 'Годовая оплата' : 'Ежемесячная оплата'
})
const subscriptionEndDate = computed(() => {
  const value = overview.value?.subscription?.currentPeriodEnd
  if (!value) return ''
  return new Intl.DateTimeFormat('ru-RU').format(new Date(value))
})

const typeOptions = computed(() => {
  const base = [{ value: 'all', label: 'Все операции' }]
  const mapped = (overview.value?.transactions || []).reduce<Array<{ value: string; label: string }>>((acc, item) => {
    if (acc.some((entry) => entry.value === item.transactionType)) return acc
    acc.push({ value: item.transactionType, label: item.transactionTypeLabel })
    return acc
  }, [])
  return [...base, ...mapped]
})

const directionOptions = [
  { value: 'all', label: 'Все' },
  { value: 'incoming', label: 'Поступления' },
  { value: 'outgoing', label: 'Списания' },
  { value: 'hold', label: 'Резервы' },
]

const periodOptions = [
  { value: 'all', label: 'За все время' },
  { value: '7d', label: '7 дней' },
  { value: '30d', label: '30 дней' },
  { value: '90d', label: '90 дней' },
]

const incomeDailySeries = computed(() => {
  const labels: string[] = []
  const amountsByDay = new Map<string, number>()
  const formatter = new Intl.DateTimeFormat('ru-RU', { day: '2-digit', month: '2-digit' })
  const now = new Date()
  now.setHours(0, 0, 0, 0)

  for (let offset = 13; offset >= 0; offset -= 1) {
    const day = new Date(now)
    day.setDate(now.getDate() - offset)
    const key = toLocalDateKey(day.toISOString())
    amountsByDay.set(key, 0)
    labels.push(formatter.format(day))
  }

  for (const item of overview.value?.transactions || []) {
    if (item.direction !== 'incoming') continue
    const key = toLocalDateKey(item.createdAt)
    if (!amountsByDay.has(key)) continue
    amountsByDay.set(key, (amountsByDay.get(key) || 0) + toNumber(item.amount))
  }

  return {
    labels,
    values: Array.from(amountsByDay.values()),
  }
})

const totalIncomeForChart = computed(() => incomeDailySeries.value.values.reduce((sum, value) => sum + value, 0).toFixed(2))

const incomeChartData = computed(() => ({
  labels: incomeDailySeries.value.labels,
  datasets: [
    {
      data: incomeDailySeries.value.values,
      borderColor: '#3aae2c',
      backgroundColor: 'rgba(58, 174, 44, 0.16)',
      tension: 0.35,
      fill: true,
      pointRadius: 2.5,
      pointHoverRadius: 4,
      pointBackgroundColor: '#3aae2c',
    },
  ],
}))

const mockSeries = computed(() => {
  const labels: string[] = []
  const values: number[] = []
  const formatter = new Intl.DateTimeFormat('ru-RU', { day: '2-digit', month: '2-digit' })
  const now = new Date()
  now.setHours(0, 0, 0, 0)
  const seed = Math.round(toNumber(overview.value?.balance.availableAmount || '0')) % 17

  for (let index = 0; index < 14; index += 1) {
    const day = new Date(now)
    day.setDate(now.getDate() + index)
    labels.push(formatter.format(day))
    const rawValue = 58 + (Math.sin((index + seed) / 2.3) * 12) + (Math.cos((index + seed) / 3.5) * 6)
    values.push(Math.max(12, Math.min(98, Math.round(rawValue))))
  }

  return { labels, values }
})

const mockTrendDelta = computed(() => {
  const values = mockSeries.value.values
  if (values.length < 2) return '0%'
  const delta = values[values.length - 1] - values[0]
  const sign = delta > 0 ? '+' : ''
  return `${sign}${delta}%`
})

const mockChartData = computed(() => ({
  labels: mockSeries.value.labels,
  datasets: [
    {
      data: mockSeries.value.values,
      borderColor: '#00bde8',
      backgroundColor: 'rgba(0, 189, 232, 0.14)',
      tension: 0.4,
      fill: true,
      pointRadius: 0,
      pointHoverRadius: 3,
    },
  ],
}))

const incomeChartOptions: ChartOptions<'line'> = {
  responsive: true,
  maintainAspectRatio: false,
  interaction: {
    mode: 'index',
    intersect: false,
  },
  plugins: {
    legend: { display: false },
    tooltip: {
      callbacks: {
        label: (ctx) => {
          const currency = overview.value?.balance.currency || 'RUB'
          return formatMoney(String(ctx.parsed.y || 0), currency)
        },
      },
    },
  },
  scales: {
    x: {
      grid: { display: false },
      ticks: { color: '#6a6a6a', maxRotation: 0, autoSkipPadding: 12 },
    },
    y: {
      beginAtZero: true,
      grid: { color: '#eef2ef' },
      ticks: {
        color: '#6a6a6a',
        callback: (value) => new Intl.NumberFormat('ru-RU').format(Number(value)),
      },
    },
  },
}

const mockChartOptions: ChartOptions<'line'> = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { display: false },
    tooltip: {
      callbacks: {
        label: (ctx) => `Индекс: ${ctx.parsed.y}%`,
      },
    },
  },
  scales: {
    x: {
      grid: { display: false },
      ticks: { color: '#6a6a6a', maxRotation: 0, autoSkipPadding: 12 },
    },
    y: {
      min: 0,
      max: 100,
      grid: { color: '#edf2f4' },
      ticks: {
        color: '#6a6a6a',
        callback: (value) => `${value}%`,
      },
    },
  },
}

const listingMetricSeries = computed(() => {
  const source = overview.value?.listingMetrics || []
  const sorted = [...source].sort((a, b) => {
    if (listingMetricMode.value === 'money') {
      return toNumber(b.revenueAmount) - toNumber(a.revenueAmount)
    }
    return b.ordersCount - a.ordersCount
  }).slice(0, 10)

  return {
    labels: sorted.map((item) => item.listingTitle),
    values: sorted.map((item) => (
      listingMetricMode.value === 'money'
        ? toNumber(item.revenueAmount)
        : item.ordersCount
    )),
    raw: sorted,
  }
})

const listingChartData = computed(() => ({
  labels: listingMetricSeries.value.labels.map((label) => truncateLabel(label)),
  datasets: [
    {
      data: listingMetricSeries.value.values,
      borderRadius: 8,
      borderSkipped: false,
      backgroundColor: listingMetricMode.value === 'money'
        ? 'rgba(37, 89, 70, 0.78)'
        : 'rgba(0, 189, 232, 0.78)',
      hoverBackgroundColor: listingMetricMode.value === 'money'
        ? 'rgba(37, 89, 70, 0.92)'
        : 'rgba(0, 189, 232, 0.92)',
    },
  ],
}))

const listingChartOptions = computed<ChartOptions<'bar'>>(() => ({
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { display: false },
    tooltip: {
      callbacks: {
        title: (items) => {
          const index = items[0]?.dataIndex ?? 0
          return listingMetricSeries.value.raw[index]?.listingTitle || 'Объект'
        },
        label: (ctx) => {
          const value = Number(ctx.parsed.y || 0)
          if (listingMetricMode.value === 'money') {
            const currency = overview.value?.balance.currency || 'RUB'
            return `Сумма: ${formatMoney(String(value), currency)}`
          }
          return `Заказов: ${new Intl.NumberFormat('ru-RU').format(value)}`
        },
      },
    },
  },
  scales: {
    x: {
      grid: { display: false },
      ticks: { color: '#6a6a6a', maxRotation: 0, autoSkipPadding: 14 },
    },
    y: {
      beginAtZero: true,
      grid: { color: '#edf2f0' },
      ticks: {
        color: '#6a6a6a',
        callback: (value) => {
          const numeric = Number(value)
          if (listingMetricMode.value === 'money') {
            return `${Math.round(numeric / 1000)}к`
          }
          return new Intl.NumberFormat('ru-RU').format(numeric)
        },
      },
    },
  },
}))

const channelChartData = computed(() => ({
  labels: ['Агентские', 'Повторные', 'Прямые', 'Партнёрские'],
  datasets: [
    {
      data: [42, 28, 19, 11],
      backgroundColor: ['#255946', '#00BDE8', '#F9B73E', '#72B01D'],
      borderWidth: 0,
      hoverOffset: 4,
    },
  ],
}))

const channelChartOptions: ChartOptions<'doughnut'> = {
  responsive: true,
  maintainAspectRatio: false,
  cutout: '62%',
  plugins: {
    legend: {
      position: 'bottom',
      labels: {
        color: '#4f5f57',
        usePointStyle: true,
        pointStyle: 'circle',
        boxWidth: 8,
        boxHeight: 8,
        padding: 12,
      },
    },
    tooltip: {
      callbacks: {
        label: (ctx) => `${ctx.label}: ${ctx.parsed}%`,
      },
    },
  },
}

const filteredTransactions = computed(() => {
  const source = overview.value?.transactions || []
  const query = filters.query.trim().toLowerCase()
  const now = Date.now()
  const periodMap: Record<string, number> = {
    '7d': 7,
    '30d': 30,
    '90d': 90,
  }

  return source.filter((item) => {
    if (filters.type !== 'all' && item.transactionType !== filters.type) return false
    if (filters.direction !== 'all' && item.direction !== filters.direction) return false

    if (filters.period !== 'all') {
      const days = periodMap[filters.period] || 0
      const parsed = new Date(item.createdAt).getTime()
      if (!Number.isFinite(parsed) || parsed < now - (days * 24 * 60 * 60 * 1000)) return false
    }

    if (!query) return true
    const haystack = [
      item.transactionTypeLabel,
      item.comment,
      item.dealId ? `сделка ${item.dealId}` : '',
      directionLabel(item.direction),
    ].join(' ').toLowerCase()
    return haystack.includes(query)
  })
})

function toNumber(value: string) {
  const parsed = Number(String(value).replace(',', '.'))
  return Number.isFinite(parsed) ? parsed : 0
}

function toLocalDateKey(value: string) {
  const parsed = new Date(value)
  if (Number.isNaN(parsed.getTime())) return ''
  const year = parsed.getFullYear()
  const month = String(parsed.getMonth() + 1).padStart(2, '0')
  const day = String(parsed.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

function truncateLabel(value: string, maxLength = 16) {
  const text = value.trim()
  if (text.length <= maxLength) return text
  return `${text.slice(0, maxLength - 1)}…`
}

function formatMoney(value: string, currency = 'RUB') {
  const amount = toNumber(value)
  const money = new Intl.NumberFormat('ru-RU').format(Math.round(amount))
  return `${money} ${currency === 'RUB' ? '₽' : currency}`
}

function signedMoney(value: string, currency = 'RUB') {
  const amount = toNumber(value)
  const sign = amount > 0 ? '+' : ''
  return `${sign}${formatMoney(String(amount), currency)}`
}

function formatDateTime(value: string) {
  const parsed = new Date(value)
  if (Number.isNaN(parsed.getTime())) return value
  return new Intl.DateTimeFormat('ru-RU', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  }).format(parsed)
}

function directionLabel(direction: OwnerAccountTransaction['direction']) {
  if (direction === 'incoming') return 'Поступление'
  if (direction === 'outgoing') return 'Списание'
  return 'Резерв'
}

function transactionComment(item: OwnerAccountTransaction) {
  if (item.comment.trim()) return item.comment
  if (item.dealId) return `Операция по сделке #${item.dealId}`
  return 'Операция по балансу'
}

onMounted(async () => {
  loading.value = true
  try {
    overview.value = await getOwnerAccountOverview()
  } catch (error) {
    notify(error instanceof Error ? error.message : 'Не удалось загрузить кабинет владельца', 'error')
  } finally {
    loading.value = false
  }
})
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.owner-account {
  display: flex;
  flex-direction: column;
  gap: 16px;

  &__header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 14px;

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
      line-height: 20px;
      max-width: 560px;
    }
  }

  &__loading {
    min-height: 220px;
    border: 1px solid #ececec;
    border-radius: 16px;
    background: #fff;
    display: grid;
    place-items: center;
    color: #5d5c5c;
    font-size: 15px;
  }

  &__primary-btn {
    min-height: 42px;
    border-radius: 12px;
    border: 1px solid t.$color-primary;
    background: t.$color-primary;
    color: #fff;
    padding: 0 16px;
    font-family: t.$font-heading;
    font-size: 14px;
    font-weight: 700;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    transition: all 0.3s ease;

    &:hover {
      border-color: t.$color-primary-hover;
      background: t.$color-primary-hover;
    }
  }

  &__top-grid {
    display: grid;
    grid-template-columns: minmax(0, 2fr) minmax(320px, 1fr);
    gap: 14px;
  }

  &__subscription-card {
    border-radius: 22px;
    border: 1px solid #d4e3dc;
    background: linear-gradient(132deg, #255946 0%, #2f7a5b 54%, #4f9b7c 100%);
    color: #fff;
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  &__subscription-head {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 10px;

    h2 {
      margin: 6px 0 0;
      font-family: t.$font-heading;
      font-size: 28px;
      line-height: 32px;
      font-weight: 700;
    }
  }

  &__label {
    font-size: 12px;
    line-height: 14px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    opacity: 0.82;
  }

  &__status-badge {
    border-radius: 999px;
    border: 1px solid rgba(255, 255, 255, 0.48);
    padding: 6px 10px;
    font-family: t.$font-heading;
    font-size: 12px;
    line-height: 14px;
    font-weight: 700;
    white-space: nowrap;
    background: rgba(255, 255, 255, 0.16);
  }

  &__status-badge--active {
    background: rgba(58, 174, 44, 0.26);
  }

  &__status-badge--trial {
    background: rgba(234, 174, 9, 0.26);
  }

  &__status-badge--past {
    background: rgba(255, 97, 68, 0.26);
  }

  &__status-badge--none {
    background: rgba(255, 255, 255, 0.12);
  }

  &__subscription-meta {
    display: flex;
    flex-direction: column;
    gap: 6px;

    p {
      margin: 0;
      color: rgba(255, 255, 255, 0.92);
      font-size: 14px;
      line-height: 18px;
    }

    strong {
      color: #fff;
    }
  }

  &__limits {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
  }

  &__limit-item {
    border-radius: 14px;
    border: 1px solid rgba(255, 255, 255, 0.28);
    background: rgba(255, 255, 255, 0.1);
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 8px;

    small {
      font-size: 12px;
      line-height: 14px;
      color: rgba(255, 255, 255, 0.88);
    }
  }

  &__limit-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;

    span {
      font-size: 12px;
      line-height: 14px;
      opacity: 0.9;
    }

    strong {
      font-family: t.$font-heading;
      font-size: 14px;
      line-height: 16px;
      font-weight: 700;
    }
  }

  &__limit-progress {
    height: 6px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.26);
    overflow: hidden;

    span {
      display: block;
      height: 100%;
      min-width: 4px;
      border-radius: inherit;
      background: #fff;
    }
  }

  &__balance-card {
    border-radius: 22px;
    border: 1px solid #e7ece9;
    background: #fff;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 14px;

    h3 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 22px;
      line-height: 26px;
      font-weight: 700;
      color: #2f3f37;
    }
  }

  &__balance-values {
    display: grid;
    gap: 10px;

    div {
      border-radius: 14px;
      border: 1px solid #e2ebe6;
      background: #f9fcfa;
      padding: 10px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    span {
      color: #6a6a6a;
      font-size: 12px;
      line-height: 14px;
      text-transform: uppercase;
      letter-spacing: 0.03em;
      font-family: t.$font-heading;
      font-weight: 700;
    }

    strong {
      color: #263932;
      font-family: t.$font-heading;
      font-size: 24px;
      line-height: 28px;
      font-weight: 800;
    }
  }

  &__balance-summary {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 8px;

    article {
      border-radius: 12px;
      border: 1px solid #e5ece8;
      background: #fff;
      padding: 8px;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    span {
      color: #75827b;
      font-size: 11px;
      line-height: 13px;
      font-family: t.$font-heading;
      text-transform: uppercase;
      font-weight: 700;
    }

    strong {
      color: #2f3f37;
      font-family: t.$font-heading;
      font-size: 14px;
      line-height: 16px;
      font-weight: 700;
    }
  }

  &__charts-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 14px;
  }

  &__chart-card {
    border-radius: 18px;
    border: 1px solid #e5ece8;
    background: #fff;
    padding: 14px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    min-height: 290px;
  }

  &__chart-card--mock {
    border-color: #d8e8ee;
    background: linear-gradient(180deg, #ffffff 0%, #f7fcff 100%);
  }

  &__chart-card--alt {
    border-color: #dfe5f2;
    background: linear-gradient(180deg, #ffffff 0%, #f7f9ff 100%);
  }

  &__chart-head {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 10px;

    h3 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 20px;
      line-height: 24px;
      font-weight: 700;
      color: #2f3f37;
    }

    strong {
      font-family: t.$font-heading;
      font-size: 20px;
      line-height: 24px;
      font-weight: 800;
      color: #255946;
      white-space: nowrap;
    }
  }

  &__chart-canvas {
    height: 210px !important;
    width: 100%;
  }

  &__chart-canvas--donut {
    height: 235px !important;
  }

  &__chart-switches {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px;
    border-radius: 12px;
    border: 1px solid #d9e7df;
    background: #f5faf7;

    button {
      min-height: 30px;
      border-radius: 8px;
      border: 1px solid transparent;
      background: transparent;
      color: #5f6e66;
      padding: 0 10px;
      font-family: t.$font-heading;
      font-size: 12px;
      line-height: 14px;
      font-weight: 700;
      transition: all 0.2s ease;
    }
  }

  &__chart-switch--active {
    border-color: #255946 !important;
    background: #255946 !important;
    color: #fff !important;
  }

  &__chart-fallback {
    height: 210px;
    border-radius: 12px;
    border: 1px dashed #d7e4dc;
    background: #fafcfb;
    display: grid;
    place-items: center;
    color: #7b8781;
    font-size: 14px;
  }

  &__transactions-card {
    border-radius: 20px;
    border: 1px solid #e8ecea;
    background: #fff;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  &__transactions-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;

    h3 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 24px;
      line-height: 28px;
      font-weight: 700;
      color: #2f3f37;
    }

    p {
      margin: 4px 0 0;
      color: #6a6a6a;
      font-size: 13px;
      line-height: 16px;
    }
  }

  &__filters {
    display: grid;
    grid-template-columns: 1.4fr 1fr 1fr 1fr;
    gap: 10px;
    align-items: end;
    padding: 12px;
    border-radius: 14px;
    border: 1px solid #eef1ef;
    background: #fafbfb;
  }

  &__field {
    margin-bottom: 0;
  }

  &__transactions-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
    max-height: 560px;
    overflow-y: auto;
    padding-right: 4px;
  }

  &__tx-card {
    border-radius: 14px;
    border: 1px solid #e4ebe7;
    background: #fff;
    padding: 12px;
    display: grid;
    grid-template-columns: 26px minmax(0, 1fr) auto;
    gap: 12px;
    align-items: center;
  }

  &__tx-icon {
    width: 12px;
    height: 12px;
    border-radius: 50%;
    display: inline-block;
    box-shadow: 0 0 0 5px #f3f6f4;
  }

  &__tx-icon--incoming {
    background: #3aae2c;
  }

  &__tx-icon--outgoing {
    background: #ff6144;
  }

  &__tx-icon--hold {
    background: #f9b73e;
  }

  &__tx-main {
    min-width: 0;

    h4 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 16px;
      line-height: 20px;
      font-weight: 700;
      color: #2f3f37;
    }

    p {
      margin: 4px 0 0;
      color: #5f6d66;
      font-size: 13px;
      line-height: 16px;
      white-space: nowrap;
      text-overflow: ellipsis;
      overflow: hidden;
    }

    small {
      margin-top: 4px;
      display: inline-block;
      color: #8b9791;
      font-size: 12px;
      line-height: 14px;
    }
  }

  &__tx-side {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 6px;
  }

  &__tx-amount--incoming {
    color: #2f7f2c;
  }

  &__tx-amount--outgoing {
    color: #cf3b20;
  }

  &__tx-amount--hold {
    color: #a5720d;
  }

  &__tx-direction {
    border-radius: 999px;
    padding: 4px 8px;
    font-family: t.$font-heading;
    font-size: 11px;
    line-height: 13px;
    font-weight: 700;
  }

  &__tx-direction--incoming {
    color: #2f7f2c;
    background: #e9faec;
  }

  &__tx-direction--outgoing {
    color: #cf3b20;
    background: #ffe6e1;
  }

  &__tx-direction--hold {
    color: #a5720d;
    background: #fff4db;
  }

  &__empty {
    min-height: 120px;
    border-radius: 12px;
    border: 1px dashed #dce5e0;
    background: #fafcfb;
    display: grid;
    place-items: center;
    color: #6f7a74;
    font-size: 14px;
  }
}

@media (max-width: 1120px) {
  .owner-account {
    &__top-grid {
      grid-template-columns: 1fr;
    }

    &__charts-grid {
      grid-template-columns: 1fr;
    }

    &__filters {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }
}

@media (max-width: 780px) {
  .owner-account {
    &__header {
      flex-direction: column;
      align-items: stretch;
    }

    &__limits {
      grid-template-columns: 1fr;
    }

    &__balance-summary {
      grid-template-columns: 1fr;
    }

    &__filters {
      grid-template-columns: 1fr;
    }

    &__tx-card {
      grid-template-columns: 1fr;
      gap: 8px;
    }

    &__tx-side {
      align-items: flex-start;
    }
  }
}
</style>
