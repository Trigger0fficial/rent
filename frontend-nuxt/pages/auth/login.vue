<template>
  <AuthShell>
    <AuthFormCard title="Вход" show-back @back="router.push('/auth')">
      <UiField label="Номер телефона" required :error="errors.phone">
        <UiPhoneInput id="login-phone" v-model="phone" :error="errors.phone" @blur="validatePhone" />
      </UiField>

      <UiField label="Пароль" required :error="errors.password">
        <UiPasswordInput
          id="login-password"
          v-model="password"
          placeholder="Пароль"
          autocomplete="current-password"
          :error="errors.password"
          @blur="validatePassword"
          @enter="submit"
        />
      </UiField>

      <button type="button" class="link-btn">Забыли пароль?</button>

      <AuthSubmitButton
        class="form-actions"
        label="Войти"
        :disabled="!canSubmit"
        :hint="disabledHint"
        :loading="loading"
        @click="submit"
      />
    </AuthFormCard>

  </AuthShell>
</template>

<script setup lang="ts">
import AuthSubmitButton from '~/components/auth/AuthSubmitButton.vue'
import { clearAuthSession, loginUser } from '~/services/authService'
import { formatMissingHint, getLoginMissing } from '~/composables/useAuthStepValidation'

definePageMeta({
  pageTransition: { name: 'auth-page', mode: 'out-in' },
})

const router = useRouter()
const { push: notify } = useNotifications()
const { isValidPhone } = usePhoneMask()

const phone = ref('7')
const password = ref('')
const loading = ref(false)
const errors = reactive({ phone: '', password: '' })

const missingFields = computed(() => getLoginMissing(phone.value, password.value, isValidPhone))
const canSubmit = computed(() => missingFields.value.length === 0)
const disabledHint = computed(() => formatMissingHint(missingFields.value))

function validatePhone() {
  errors.phone = isValidPhone(phone.value) ? '' : 'Введите корректный номер'
  return !errors.phone
}

function validatePassword() {
  errors.password = password.value ? '' : 'Введите пароль'
  return !errors.password
}

async function submit() {
  if (!validatePhone() || !validatePassword()) return
  loading.value = true
  try {
    const response = await loginUser({ phone: phone.value, password: password.value })
    if (response.role === 'owner') {
      await router.push('/owner/dashboard')
      return
    }
    if (response.role === 'agent') {
      await router.push('/agent/dashboard')
      return
    }
    if (!response.role) {
      clearAuthSession()
      notify('Не удалось определить роль пользователя', 'error')
      return
    }
  } catch (e) {
    notify(e instanceof Error ? e.message : 'Ошибка входа', 'error')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.link-btn {
  border: none;
  background: none;
  padding: 0;
  font-family: t.$font-heading;
  font-weight: 600;
  font-size: 15px;
  color: t.$color-primary;
  margin-bottom: 4px;
}

.form-actions {
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid #f0f0f0;
}
</style>
