<template>
  <AuthShell>
    <AuthFormCard
      :title="`Регистрация — ${roleLabel}`"
      subtitle="Заполните данные для создания аккаунта"
      :steps="totalSteps"
      :current-step="step"
      show-back
      @back="onBack"
    >
      <div class="register-steps">
        <Transition name="auth-step" mode="out-in">
          <div :key="step" class="register-steps__pane">
            <!-- Шаг 1: личные данные + согласия -->
            <template v-if="step === 1">
              <UiField label="Фамилия" required :error="errors.lastName">
                <UiInput id="lastName" v-model="form.lastName" placeholder="Иванов" />
              </UiField>
              <UiField label="Имя" required :error="errors.firstName">
                <UiInput id="firstName" v-model="form.firstName" placeholder="Иван" />
              </UiField>
              <UiField label="Отчество">
                <UiInput id="middleName" v-model="form.middleName" placeholder="Иванович" />
              </UiField>
              <UiField label="Дата рождения" required :error="errors.birthDate" hint="Не моложе 18 лет">
                <UiDatePicker v-model="form.birthDate" :max-date="maxBirthDate" :error="errors.birthDate" />
              </UiField>
              <UiField :error="errors.agreeToTerms">
                <UiCheckbox v-model="form.agreeToTerms">
                  Принимаю <a href="#" @click.prevent>условия использования</a>
                </UiCheckbox>
              </UiField>
              <UiField :error="errors.agreeToPersonalData">
                <UiCheckbox v-model="form.agreeToPersonalData">
                  Даю согласие на <a href="#" @click.prevent>обработку персональных данных</a>
                </UiCheckbox>
              </UiField>
            </template>

            <!-- Шаг 2: контакты + роль + пароль -->
            <template v-else-if="step === 2">
              <UiField label="Телефон" required :error="errors.phone">
                <UiPhoneInput id="phone" v-model="form.phone" :error="errors.phone" />
              </UiField>
              <UiField label="Email" required :error="errors.email">
                <UiInput id="email" v-model="form.email" type="email" placeholder="mail@example.com" autocomplete="email" />
              </UiField>

              <template v-if="role === 'owner'">
                <UiField label="Название компании" required :error="errors.companyName">
                  <UiInput id="company" v-model="form.companyName" placeholder='ООО "Аренда"' />
                </UiField>
                <UiField label="Тип организации" required :error="errors.entityType">
                  <UiCheckboxChoice
                    v-model="form.entityType"
                    :options="entityTypes"
                    :error="errors.entityType"
                  />
                </UiField>
              </template>

              <template v-else>
                <UiField label="Регион работы" required :error="errors.region">
                  <UiSelect v-model="form.region" :options="regions" placeholder="Выберите регион" :error="errors.region" />
                </UiField>
                <UiField label="Специализация" required :error="errors.specialization">
                  <UiSelect
                    v-model="form.specialization"
                    :options="specializations"
                    placeholder="Выберите специализацию"
                    :error="errors.specialization"
                  />
                </UiField>
              </template>

              <UiField label="Пароль" required :error="errors.password" hint="Минимум 8 символов">
                <UiPasswordInput id="password" v-model="form.password" autocomplete="new-password" />
              </UiField>
              <UiField label="Повторите пароль" required :error="errors.confirmPassword">
                <UiPasswordInput
                  id="confirmPassword"
                  v-model="form.confirmPassword"
                  autocomplete="new-password"
                  @enter="onPrimaryAction"
                />
              </UiField>
            </template>

            <!-- Шаг 3 (владелец): юр. информация -->
            <template v-else>
              <UiField label="ИНН" required :error="errors.inn" :hint="`Введите ${innLength} цифр`">
                <UiDigitsInput id="inn" v-model="form.inn" :max-length="innLength" :error="errors.inn" />
              </UiField>
              <UiField :label="ogrnLabel" required :error="errors.ogrn" :hint="`Введите ${ogrnLength} цифр`">
                <UiDigitsInput id="ogrn" v-model="form.ogrn" :max-length="ogrnLength" :error="errors.ogrn" />
              </UiField>
              <UiField label="Юридический адрес" required :error="errors.legalAddress">
                <UiInput
                  id="legalAddress"
                  v-model="form.legalAddress"
                  placeholder="660043, Красноярский край, г. Красноярск, ул. Караульная, д. 46, кв. 305"
                />
              </UiField>
              <UiField label="Расчётный счёт" required :error="errors.bankAccount" hint="20 цифр">
                <UiDigitsInput id="bankAccount" v-model="form.bankAccount" :max-length="20" :error="errors.bankAccount" />
              </UiField>
              <UiField label="Банк" required :error="errors.bankName">
                <UiInput id="bankName" v-model="form.bankName" placeholder='АО "ТБанк" г. Москва' />
              </UiField>
              <UiField label="Корреспондентский счёт" required :error="errors.correspondentAccount" hint="20 цифр">
                <UiDigitsInput
                  id="correspondentAccount"
                  v-model="form.correspondentAccount"
                  :max-length="20"
                  :error="errors.correspondentAccount"
                />
              </UiField>
              <UiField label="БИК" required :error="errors.bik" hint="9 цифр">
                <UiDigitsInput id="bik" v-model="form.bik" :max-length="9" :error="errors.bik" />
              </UiField>
            </template>
          </div>
        </Transition>
      </div>

      <AuthSubmitButton
        class="form-actions"
        :label="isLastStep ? 'Зарегистрироваться' : 'Далее'"
        :disabled="!canProceed"
        :hint="disabledHint"
        :loading="loading"
        @click="onPrimaryAction"
      />
    </AuthFormCard>

    <AuthSuccessModal
      v-model="successOpen"
      title="Регистрация успешна"
      text="Аккаунт создан. Теперь можно войти в систему."
      @close="goToLogin"
    />
  </AuthShell>
</template>

<script setup lang="ts">
import type { OwnerEntityType, UserRole } from '~/types/auth'
import AuthSubmitButton from '~/components/auth/AuthSubmitButton.vue'
import { registerUser } from '~/services/authService'
import {
  formatMissingHint,
  getInnLength,
  getOgrnLabel,
  getOgrnLength,
  getRegisterOwnerLegalMissing,
  getRegisterStep1Missing,
  getRegisterStep2Missing,
} from '~/composables/useAuthStepValidation'

definePageMeta({
  pageTransition: { name: 'auth-page', mode: 'out-in' },
})

const route = useRoute()
const router = useRouter()
const { push: notify } = useNotifications()
const { isValidPhone } = usePhoneMask()

const role = computed<UserRole>(() => (route.query.role === 'agent' ? 'agent' : 'owner'))
const roleLabel = computed(() => (role.value === 'owner' ? 'Владелец' : 'Агент'))
const totalSteps = computed(() => (role.value === 'owner' ? 3 : 2))
const isLastStep = computed(() => step.value >= totalSteps.value)

const step = ref(1)
const loading = ref(false)
const successOpen = ref(false)

const form = reactive({
  lastName: '',
  firstName: '',
  middleName: '',
  birthDate: '',
  phone: '7',
  email: '',
  companyName: '',
  entityType: '' as OwnerEntityType | '',
  inn: '',
  ogrn: '',
  legalAddress: '',
  bankAccount: '',
  bankName: '',
  correspondentAccount: '',
  bik: '',
  region: '',
  specialization: '',
  password: '',
  confirmPassword: '',
  agreeToTerms: false,
  agreeToPersonalData: false,
})

const errors = reactive<Record<string, string>>({})

const innLength = computed(() => getInnLength(form.entityType))
const ogrnLength = computed(() => getOgrnLength(form.entityType))
const ogrnLabel = computed(() => getOgrnLabel(form.entityType))

const maxBirthDate = computed(() => {
  const d = new Date()
  d.setFullYear(d.getFullYear() - 18)
  return d.toISOString().slice(0, 10)
})

const missingFields = computed(() => {
  if (step.value === 1) return getRegisterStep1Missing(form, maxBirthDate.value)
  if (step.value === 2) return getRegisterStep2Missing(form, role.value, isValidPhone)
  if (role.value === 'owner' && step.value === 3) return getRegisterOwnerLegalMissing(form)
  return []
})

const canProceed = computed(() => missingFields.value.length === 0)
const disabledHint = computed(() => formatMissingHint(missingFields.value))

const entityTypes = [
  { label: 'Юридическое лицо', value: 'legal_entity' },
  { label: 'ИП', value: 'individual_entrepreneur' },
]

const regions = [
  { label: 'Москва', value: 'moscow' },
  { label: 'Санкт-Петербург', value: 'spb' },
  { label: 'Сочи', value: 'sochi' },
  { label: 'Краснодарский край', value: 'krasnodar' },
  { label: 'Другой регион', value: 'other' },
]

const specializations = [
  { label: 'Квартиры', value: 'apartments' },
  { label: 'Яхты', value: 'yachts' },
  { label: 'Квартиры и яхты', value: 'both' },
]

watch(() => form.entityType, () => {
  form.inn = ''
  form.ogrn = ''
})

function clearErrors() {
  Object.keys(errors).forEach((k) => { errors[k] = '' })
}

function validateStep1() {
  clearErrors()
  let ok = true
  if (!form.lastName.trim()) { errors.lastName = 'Укажите фамилию'; ok = false }
  if (!form.firstName.trim()) { errors.firstName = 'Укажите имя'; ok = false }
  if (!form.birthDate) { errors.birthDate = 'Укажите дату'; ok = false }
  else if (form.birthDate > maxBirthDate.value) { errors.birthDate = 'Вам должно быть 18+'; ok = false }
  if (!form.agreeToTerms) { errors.agreeToTerms = 'Обязательное поле'; ok = false }
  if (!form.agreeToPersonalData) { errors.agreeToPersonalData = 'Обязательное поле'; ok = false }
  return ok
}

function validateStep2() {
  clearErrors()
  let ok = true
  if (!isValidPhone(form.phone)) { errors.phone = 'Некорректный телефон'; ok = false }
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email)) { errors.email = 'Некорректный email'; ok = false }

  if (role.value === 'owner') {
    if (!form.companyName.trim()) { errors.companyName = 'Укажите компанию'; ok = false }
    if (!form.entityType) { errors.entityType = 'Выберите тип организации'; ok = false }
  } else {
    if (!form.region) { errors.region = 'Выберите регион'; ok = false }
    if (!form.specialization) { errors.specialization = 'Выберите специализацию'; ok = false }
  }

  if (form.password.length < 8) { errors.password = 'Минимум 8 символов'; ok = false }
  if (form.password !== form.confirmPassword) { errors.confirmPassword = 'Пароли не совпадают'; ok = false }
  return ok
}

function validateOwnerLegal() {
  clearErrors()
  let ok = true
  const innLen = getInnLength(form.entityType)
  const ogrnLen = getOgrnLength(form.entityType)

  if (!new RegExp(`^\\d{${innLen}}$`).test(form.inn)) { errors.inn = `ИНН: ${innLen} цифр`; ok = false }
  if (!new RegExp(`^\\d{${ogrnLen}}$`).test(form.ogrn)) {
    errors.ogrn = `${getOgrnLabel(form.entityType)}: ${ogrnLen} цифр`
    ok = false
  }
  if (!form.legalAddress.trim()) { errors.legalAddress = 'Укажите адрес'; ok = false }
  if (!/^\d{20}$/.test(form.bankAccount)) { errors.bankAccount = '20 цифр'; ok = false }
  if (!form.bankName.trim()) { errors.bankName = 'Укажите банк'; ok = false }
  if (!/^\d{20}$/.test(form.correspondentAccount)) { errors.correspondentAccount = '20 цифр'; ok = false }
  if (!/^\d{9}$/.test(form.bik)) { errors.bik = 'БИК: 9 цифр'; ok = false }
  return ok
}

function nextStep() {
  if (step.value === 1 && validateStep1()) step.value = 2
  else if (step.value === 2 && validateStep2()) {
    if (role.value === 'owner') step.value = 3
    else submit()
  }
}

function onPrimaryAction() {
  if (isLastStep.value) submit()
  else nextStep()
}

function onBack() {
  if (step.value > 1) step.value -= 1
  else router.push('/auth')
}

async function submit() {
  if (role.value === 'owner') {
    if (!validateStep1() || !validateStep2() || !validateOwnerLegal()) return
  } else {
    if (!validateStep1() || !validateStep2()) return
  }

  loading.value = true
  try {
    await registerUser({
      role: role.value,
      firstName: form.firstName.trim(),
      lastName: form.lastName.trim(),
      middleName: form.middleName.trim() || undefined,
      birthDate: form.birthDate,
      phone: form.phone,
      email: form.email.trim(),
      password: form.password,
      companyName: role.value === 'owner' ? form.companyName.trim() : undefined,
      entityType: role.value === 'owner' ? form.entityType || undefined : undefined,
      inn: role.value === 'owner' ? form.inn : undefined,
      ogrn: role.value === 'owner' ? form.ogrn : undefined,
      legalAddress: role.value === 'owner' ? form.legalAddress.trim() : undefined,
      bankAccount: role.value === 'owner' ? form.bankAccount : undefined,
      bankName: role.value === 'owner' ? form.bankName.trim() : undefined,
      correspondentAccount: role.value === 'owner' ? form.correspondentAccount : undefined,
      bik: role.value === 'owner' ? form.bik : undefined,
      region: role.value === 'agent' ? form.region : undefined,
      specialization: role.value === 'agent' ? form.specialization : undefined,
      agreeToTerms: form.agreeToTerms,
      agreeToPersonalData: form.agreeToPersonalData,
    })
    successOpen.value = true
  } catch (e) {
    notify(e instanceof Error ? e.message : 'Ошибка регистрации', 'error')
  } finally {
    loading.value = false
  }
}

function goToLogin() {
  void router.push('/auth/login')
}

onMounted(() => {
  if (!route.query.role) router.replace('/auth')
})
</script>

<style scoped lang="scss">
.register-steps {
  width: 100%;

  &__pane {
    width: 100%;
  }
}

.form-actions {
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid #f0f0f0;
}

.auth-step-enter-active,
.auth-step-leave-active {
  transition: opacity 0.28s ease, transform 0.28s ease;
}

.auth-step-enter-from {
  opacity: 0;
  transform: translateX(20px);
}

.auth-step-leave-to {
  opacity: 0;
  transform: translateX(-20px);
}
</style>
