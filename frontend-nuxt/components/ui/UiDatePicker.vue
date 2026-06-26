<template>
  <div ref="root" class="datepicker">
    <button
      type="button"
      class="datepicker__trigger"
      :class="{ 'datepicker__trigger--error': !!error, 'datepicker__trigger--placeholder': !modelValue }"
      @click.stop="toggle"
    >
      {{ labelText }}
    </button>

    <div v-if="isOpen" class="datepicker__panel" @click.stop @mousedown.stop>
      <!-- Дни -->
      <template v-if="viewMode === 'days'">
        <div class="datepicker__head">
          <button type="button" class="datepicker__nav" aria-label="Предыдущий месяц" @click="shiftMonth(-1)">‹</button>
          <div class="datepicker__title-group">
            <button type="button" class="datepicker__pick-btn" @click="openMonthView">
              {{ monthName }}
            </button>
            <button type="button" class="datepicker__pick-btn" @click="openYearView">
              {{ viewYear }}
            </button>
          </div>
          <button type="button" class="datepicker__nav" aria-label="Следующий месяц" @click="shiftMonth(1)">›</button>
        </div>

        <div class="datepicker__weekdays">
          <span v-for="d in weekdays" :key="d">{{ d }}</span>
        </div>

        <div class="datepicker__grid">
          <button
            v-for="cell in cells"
            :key="cell.key"
            type="button"
            class="datepicker__day"
            :class="{
              'datepicker__day--muted': !cell.inMonth,
              'datepicker__day--selected': cell.iso === modelValue,
              'datepicker__day--today': cell.iso === today,
            }"
            :disabled="cell.disabled || !cell.inMonth"
            @click="select(cell.iso)"
          >
            {{ cell.day || '' }}
          </button>
        </div>
      </template>

      <!-- Месяцы -->
      <template v-else-if="viewMode === 'months'">
        <div class="datepicker__head">
          <button type="button" class="datepicker__nav" aria-label="Предыдущий год" @click="shiftYear(-1)">‹</button>
          <button type="button" class="datepicker__pick-btn datepicker__pick-btn--title" @click="openYearView">
            {{ viewYear }}
          </button>
          <button type="button" class="datepicker__nav" aria-label="Следующий год" @click="shiftYear(1)">›</button>
        </div>

        <div class="datepicker__months">
          <button
            v-for="(name, index) in monthNames"
            :key="name"
            type="button"
            class="datepicker__month-item"
            :class="{
              'datepicker__month-item--selected': index === viewMonth,
              'datepicker__month-item--current': index === currentMonth && viewYear === currentYear,
            }"
            @click="selectMonth(index)"
          >
            {{ name }}
          </button>
        </div>

        <button type="button" class="datepicker__back" @click="viewMode = 'days'">← К календарю</button>
      </template>

      <!-- Годы -->
      <template v-else>
        <div class="datepicker__head">
          <button type="button" class="datepicker__nav" aria-label="Предыдущее десятилетие" @click="shiftDecade(-1)">‹</button>
          <span class="datepicker__decade">{{ decadeLabel }}</span>
          <button type="button" class="datepicker__nav" aria-label="Следующее десятилетие" @click="shiftDecade(1)">›</button>
        </div>

        <div class="datepicker__years">
          <button
            v-for="year in yearOptions"
            :key="year"
            type="button"
            class="datepicker__year"
            :class="{
              'datepicker__year--selected': year === viewYear,
              'datepicker__year--current': year === currentYear,
            }"
            @click="selectYear(year)"
          >
            {{ year }}
          </button>
        </div>

        <button type="button" class="datepicker__back" @click="viewMode = 'days'">← К календарю</button>
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
const props = withDefaults(
  defineProps<{
    modelValue: string
    placeholder?: string
    error?: string
    minDate?: string
    maxDate?: string
  }>(),
  { placeholder: 'Выберите дату' },
)

const emit = defineEmits<{ 'update:modelValue': [value: string] }>()

const isOpen = ref(false)
const root = ref<HTMLElement | null>(null)
const view = ref(new Date())
const viewMode = ref<'days' | 'months' | 'years'>('days')
const decadeStart = ref(Math.floor(new Date().getFullYear() / 10) * 10)
const weekdays = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
const today = toIso(new Date())
const currentYear = new Date().getFullYear()
const currentMonth = new Date().getMonth()

const monthNames = ['Янв', 'Фев', 'Мар', 'Апр', 'Май', 'Июн', 'Июл', 'Авг', 'Сен', 'Окт', 'Ноя', 'Дек']

const viewYear = computed(() => view.value.getFullYear())
const viewMonth = computed(() => view.value.getMonth())

const monthName = computed(() =>
  view.value.toLocaleDateString('ru-RU', { month: 'long' }),
)

const labelText = computed(() => {
  if (!props.modelValue) return props.placeholder
  return new Date(`${props.modelValue}T00:00:00`).toLocaleDateString('ru-RU')
})

const decadeLabel = computed(() => `${decadeStart.value} — ${decadeStart.value + 11}`)

const yearOptions = computed(() =>
  Array.from({ length: 12 }, (_, i) => decadeStart.value + i),
)

const cells = computed(() => {
  const y = view.value.getFullYear()
  const m = view.value.getMonth()
  const first = new Date(y, m, 1)
  const offset = (first.getDay() + 6) % 7
  const total = new Date(y, m + 1, 0).getDate()
  const list = []

  for (let i = 0; i < 42; i++) {
    const day = i - offset + 1
    const inMonth = day >= 1 && day <= total
    const date = inMonth ? new Date(y, m, day) : null
    const iso = date ? toIso(date) : ''
    const disabled =
      !!iso && ((props.minDate && iso < props.minDate) || (props.maxDate && iso > props.maxDate))

    list.push({ key: `${y}-${m}-${i}`, day: inMonth ? day : '', inMonth, iso, disabled })
  }

  return list
})

function toIso(d: Date) {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

function resetViewMode() {
  viewMode.value = 'days'
}

function toggle() {
  isOpen.value = !isOpen.value
  if (isOpen.value) {
    resetViewMode()
    if (props.modelValue) {
      view.value = new Date(`${props.modelValue}T00:00:00`)
    }
    decadeStart.value = Math.floor(view.value.getFullYear() / 10) * 10
  }
}

function openMonthView() {
  viewMode.value = 'months'
}

function openYearView() {
  viewMode.value = 'years'
  decadeStart.value = Math.floor(view.value.getFullYear() / 10) * 10
}

function shiftMonth(delta: number) {
  view.value = new Date(view.value.getFullYear(), view.value.getMonth() + delta, 1)
}

function shiftYear(delta: number) {
  view.value = new Date(view.value.getFullYear() + delta, view.value.getMonth(), 1)
}

function shiftDecade(delta: number) {
  decadeStart.value += delta * 12
}

function selectMonth(monthIndex: number) {
  view.value = new Date(view.value.getFullYear(), monthIndex, 1)
  viewMode.value = 'days'
}

function selectYear(year: number) {
  view.value = new Date(year, view.value.getMonth(), 1)
  viewMode.value = 'days'
}

function select(iso: string) {
  if (!iso) return
  emit('update:modelValue', iso)
  isOpen.value = false
  resetViewMode()
}

function onDocClick(e: MouseEvent) {
  if (root.value && !root.value.contains(e.target as Node)) {
    isOpen.value = false
    resetViewMode()
  }
}

onMounted(() => document.addEventListener('click', onDocClick))
onUnmounted(() => document.removeEventListener('click', onDocClick))
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.datepicker {
  position: relative;
  width: 100%;

  &__trigger {
    width: 100%;
    text-align: left;
    border: 1px solid t.$color-border;
    border-radius: t.$radius-md;
    padding: 13px 14px;
    background: #fff;
    font-family: t.$font-body;
    font-size: 16px;
    color: t.$color-text;
    transition: border-color 0.2s, box-shadow 0.2s;

    &--placeholder {
      color: t.$color-text-muted;
    }

    &--error {
      border-color: t.$color-error;
    }

    &:focus {
      outline: none;
      border-color: t.$color-primary-hover;
      box-shadow: 0 0 0 3px rgba(2, 130, 83, 0.12);
    }
  }

  &__panel {
    position: absolute;
    top: calc(100% + 6px);
    left: 0;
    z-index: 200;
    width: 300px;
    background: #fff;
    border: 1px solid #eee;
    border-radius: t.$radius-lg;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.12);
    padding: 16px;
  }

  &__head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 12px;
    gap: 8px;
  }

  &__title-group {
    flex: 1;
    display: flex;
    flex-direction: row;
    align-items: center;
    justify-content: center;
    gap: 6px;
  }

  &__pick-btn {
    border: none;
    background: #edf6f1;
    font-family: t.$font-heading;
    font-weight: 600;
    font-size: 14px;
    color: t.$color-primary;
    padding: 5px 10px;
    border-radius: t.$radius-sm;
    text-transform: capitalize;
    transition: background 0.15s, color 0.15s;

    &--title {
      font-size: 15px;
      padding: 6px 14px;
    }

    &:hover {
      background: t.$color-primary;
      color: #fff;
    }
  }

  &__decade {
    flex: 1;
    text-align: center;
    font-family: t.$font-heading;
    font-weight: 600;
    font-size: 15px;
    color: t.$color-text;
  }

  &__nav {
    width: 32px;
    height: 32px;
    flex-shrink: 0;
    border: none;
    border-radius: t.$radius-sm;
    background: #f3f3f3;
    font-size: 18px;
    line-height: 1;
    color: t.$color-text;

    &:hover {
      background: #e8e8e8;
    }
  }

  &__weekdays,
  &__grid {
    display: grid;
    grid-template-columns: repeat(7, 1fr);
    gap: 4px;
  }

  &__weekdays span {
    text-align: center;
    font-size: 12px;
    color: t.$color-text-muted;
    padding: 4px 0;
  }

  &__day {
    aspect-ratio: 1;
    border: none;
    border-radius: t.$radius-sm;
    background: transparent;
    font-family: t.$font-body;
    font-size: 14px;
    color: t.$color-text;
    transition: background 0.15s;

    &:hover:not(:disabled) {
      background: #edf6f1;
    }

    &--selected {
      background: t.$color-primary !important;
      color: #fff;
    }

    &--today:not(.datepicker__day--selected) {
      border: 1px solid t.$color-primary-hover;
    }

    &--muted {
      visibility: hidden;
    }

    &:disabled {
      opacity: 0.35;
      cursor: not-allowed;
    }
  }

  &__months {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin-bottom: 12px;
  }

  &__month-item {
    border: none;
    border-radius: t.$radius-sm;
    background: #f7f7f7;
    padding: 10px 6px;
    font-family: t.$font-body;
    font-size: 14px;
    color: t.$color-text;
    transition: background 0.15s, color 0.15s;

    &:hover {
      background: #edf6f1;
      color: t.$color-primary;
    }

    &--selected {
      background: t.$color-primary;
      color: #fff;
    }

    &--current:not(.datepicker__month-item--selected) {
      border: 1px solid t.$color-primary-hover;
      background: #fff;
    }
  }

  &__years {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin-bottom: 12px;
  }

  &__year {
    border: none;
    border-radius: t.$radius-sm;
    background: #f7f7f7;
    padding: 10px 6px;
    font-family: t.$font-body;
    font-size: 14px;
    color: t.$color-text;
    transition: background 0.15s, color 0.15s;

    &:hover {
      background: #edf6f1;
      color: t.$color-primary;
    }

    &--selected {
      background: t.$color-primary;
      color: #fff;
    }

    &--current:not(.datepicker__year--selected) {
      border: 1px solid t.$color-primary-hover;
      background: #fff;
    }
  }

  &__back {
    width: 100%;
    border: none;
    background: none;
    font-family: t.$font-body;
    font-size: 13px;
    color: t.$color-primary;
    padding: 6px 0 0;
    text-align: center;
  }
}
</style>
