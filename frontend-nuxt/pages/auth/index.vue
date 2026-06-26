<template>
  <AuthShell>
    <AuthStepTransition :step-key="screen">
      <div class="welcome">
        <div v-if="screen === 'welcome'" class="welcome__grid">
          <AuthChoiceCard
            title="У меня уже есть аккаунт"
            description="Войдите в личный кабинет и продолжайте работу на платформе"
            @select="goLogin"
          >
            <template #icon>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                <path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4M10 17l5-5-5-5M15 12H3" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </template>
          </AuthChoiceCard>

          <AuthChoiceCard
            title="Я хочу зарегистрироваться"
            description="Создайте аккаунт и начните работу на платформе"
            @select="screen = 'roles'"
          >
            <template #icon>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                <path d="M12 5v14M5 12h14" stroke-linecap="round"/>
              </svg>
            </template>
          </AuthChoiceCard>
        </div>

        <div v-else class="welcome__grid">
          <AuthChoiceCard
            title="Владелец"
            description="У вас есть квартиры или яхты, и вы хотите сдавать их в аренду"
            @select="goRegister('owner')"
          >
            <template #icon>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                <path d="M3 21h18M5 21V7l7-4 7 4v14M9 21v-6h6v6" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </template>
          </AuthChoiceCard>

          <AuthChoiceCard
            title="Агент"
            description="Вы ищете арендаторов и оформляете сделки на платформе"
            @select="goRegister('agent')"
          >
            <template #icon>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </template>
          </AuthChoiceCard>

          <button type="button" class="welcome__back" @click="screen = 'welcome'">← Назад</button>
        </div>
      </div>
    </AuthStepTransition>
  </AuthShell>
</template>

<script setup lang="ts">
import type { UserRole } from '~/types/auth'
import { getAuthRole, getAuthToken } from '~/services/authService'

definePageMeta({
  pageTransition: { name: 'auth-page', mode: 'out-in' },
})

const router = useRouter()
const screen = ref<'welcome' | 'roles'>('welcome')

onMounted(() => {
  if (!getAuthToken()) return
  const role = getAuthRole()
  if (role === 'owner') {
    router.replace('/owner/dashboard')
    return
  }
  if (role === 'agent') {
    router.replace('/agent/dashboard')
  }
})

function goLogin() {
  router.push('/auth/login')
}

function goRegister(role: UserRole) {
  router.push({ path: '/auth/register', query: { role } })
}
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.welcome {
  width: 100%;
  max-width: 920px;
  margin: 0 auto;

  &__grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 24px;
    position: relative;

    @media (max-width: 768px) {
      grid-template-columns: 1fr;
      max-width: 420px;
      margin: 0 auto;
    }
  }

  &__back {
    position: absolute;
    left: 0;
    bottom: -48px;
    border: none;
    background: none;
    font-family: t.$font-body;
    font-size: 15px;
    color: t.$color-primary;
    padding: 8px 0;
  }
}
</style>
