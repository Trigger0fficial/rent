<template>
  <section class="agent-account">
    <header class="agent-account__header">
      <h1>Личный кабинет агента</h1>
      <p>Краткая сводка по профилю, региону работы и специализации.</p>
    </header>

    <div v-if="loading" class="agent-account__loading">Загружаем данные...</div>

    <template v-else>
      <div class="agent-account__stats">
        <article class="agent-account__stat-card">
          <h3>Профиль</h3>
          <p>{{ profile.lastName }} {{ profile.firstName }}</p>
          <span>{{ profile.phone }}</span>
        </article>
        <article class="agent-account__stat-card">
          <h3>Регион работы</h3>
          <p>{{ profile.region || '—' }}</p>
          <span>Основной регион</span>
        </article>
        <article class="agent-account__stat-card">
          <h3>Специализация</h3>
          <p>{{ profile.specialization || '—' }}</p>
          <span>Профиль агента</span>
        </article>
      </div>

      <div class="agent-account__actions">
        <NuxtLink to="/agent/profile" class="agent-account__action agent-account__action--primary">
          Перейти в профиль
        </NuxtLink>
        <NuxtLink to="/agent/finance/subscription" class="agent-account__action">
          Тариф и подписка
        </NuxtLink>
      </div>
    </template>
  </section>
</template>

<script setup lang="ts">
import { getAgentProfile } from '~/services/authService'

definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})

const { push: notify } = useNotifications()
const loading = ref(true)
const profile = reactive({
  firstName: '',
  lastName: '',
  phone: '',
  region: '',
  specialization: '',
})

onMounted(async () => {
  try {
    const data = await getAgentProfile()
    profile.firstName = data.firstName
    profile.lastName = data.lastName
    profile.phone = data.phone
    profile.region = data.region
    profile.specialization = data.specialization
  } catch (e) {
    notify(e instanceof Error ? e.message : 'Ошибка загрузки', 'error')
  } finally {
    loading.value = false
  }
})
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.agent-account {
  display: flex;
  flex-direction: column;
  gap: 24px;

  &__header {
    h1 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 36px;
      font-weight: 700;
      color: #373737;
    }

    p {
      margin: 8px 0 0;
      font-size: 16px;
      color: #6a6a6a;
    }
  }

  &__loading {
    min-height: 200px;
    display: grid;
    place-items: center;
    border-radius: 16px;
    border: 1px solid #ececec;
    color: #6a6a6a;
  }

  &__stats {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 18px;
  }

  &__stat-card {
    background: #fff;
    border: 1px solid #ececec;
    border-radius: 16px;
    padding: 20px;

    h3 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 14px;
      font-weight: 600;
      color: #6a6a6a;
    }

    p {
      margin: 10px 0 6px;
      font-family: t.$font-heading;
      font-size: 20px;
      font-weight: 700;
      color: #373737;
    }

    span {
      color: #5d5c5c;
      font-size: 14px;
    }
  }

  &__actions {
    display: flex;
    gap: 12px;
  }

  &__action {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    height: 42px;
    padding: 0 16px;
    border-radius: 12px;
    border: 1px solid #e6e6e6;
    color: #373737;
    font-family: t.$font-heading;
    font-size: 14px;
    font-weight: 600;
    transition: all 0.3s ease;

    &:hover {
      border-color: t.$color-primary;
      color: t.$color-primary;
    }

    &--primary {
      background: t.$color-primary;
      border-color: t.$color-primary;
      color: #fff;

      &:hover {
        background: t.$color-primary-hover;
        border-color: t.$color-primary-hover;
        color: #fff;
      }
    }
  }
}

@media (max-width: 980px) {
  .agent-account {
    &__stats {
      grid-template-columns: 1fr;
    }
  }
}
</style>
