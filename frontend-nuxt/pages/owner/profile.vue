<template>
  <section class="owner-profile">
    <header class="owner-profile__header">
      <div>
        <h1>Профиль владельца</h1>
      </div>
      <div class="owner-profile__header-actions">
        <button type="button" class="owner-profile__ghost-btn" @click="openPhoneModal">
          Изменить номер телефона
        </button>
        <button type="button" class="owner-profile__ghost-btn" @click="openPasswordModal">
          Изменить пароль
        </button>
        <button
          v-if="!isEditing"
          type="button"
          class="owner-profile__primary-btn"
          @click="startEdit"
        >
          Редактировать
        </button>
        <template v-else>
          <button type="button" class="owner-profile__ghost-btn" @click="cancelEdit">
            Отмена
          </button>
          <button type="button" class="owner-profile__primary-btn" :disabled="saveLoading" @click="save">
            {{ saveLoading ? 'Сохраняем...' : 'Сохранить изменения' }}
          </button>
        </template>
      </div>
    </header>

    <div v-if="pageLoading" class="owner-profile__loading">Загружаем данные профиля...</div>

    <template v-else>
      <div class="owner-profile__cards">
        <article class="owner-profile__card">
          <div class="owner-profile__card-head">
            <h2>Основная информация</h2>
          </div>
          <div class="owner-profile__grid">
            <UiField label="Фамилия" required :error="errors.lastName">
              <UiInput v-if="isEditing" v-model="editForm.lastName" placeholder="Иванов" />
              <div v-else class="owner-profile__value">{{ displayValue(editForm.lastName) }}</div>
            </UiField>
            <UiField label="Имя" required :error="errors.firstName">
              <UiInput v-if="isEditing" v-model="editForm.firstName" placeholder="Иван" />
              <div v-else class="owner-profile__value">{{ displayValue(editForm.firstName) }}</div>
            </UiField>
            <UiField label="Отчество">
              <UiInput v-if="isEditing" v-model="editForm.middleName" placeholder="Иванович" />
              <div v-else class="owner-profile__value">{{ displayValue(editForm.middleName) }}</div>
            </UiField>
            <UiField label="Дата рождения" required :error="errors.birthDate">
              <UiDatePicker
                v-if="isEditing"
                v-model="editForm.birthDate"
                :max-date="maxBirthDate"
                :error="errors.birthDate"
              />
              <div v-else class="owner-profile__value">{{ birthDateDisplay }}</div>
            </UiField>
          </div>
        </article>

        <article class="owner-profile__card">
          <div class="owner-profile__card-head">
            <h2>{{ entityTypeLabel }}</h2>
          </div>
          <div class="owner-profile__grid">
            <UiField label="Название компании" required :error="errors.companyName">
              <UiInput v-if="isEditing" v-model="editForm.companyName" placeholder='ООО "Аренда"' />
              <div v-else class="owner-profile__value">{{ displayValue(editForm.companyName) }}</div>
            </UiField>
            <UiField label="Тип организации">
              <div class="owner-profile__value">{{ organizationTypeDisplay }}</div>
            </UiField>
            <UiField label="ИНН" required :error="errors.inn" :hint="`Введите ${innLength} цифр`">
              <UiDigitsInput v-if="isEditing" v-model="editForm.inn" :max-length="innLength" :error="errors.inn" />
              <div v-else class="owner-profile__value">{{ displayValue(editForm.inn) }}</div>
            </UiField>
            <UiField :label="ogrnLabel" required :error="errors.ogrn" :hint="`Введите ${ogrnLength} цифр`">
              <UiDigitsInput v-if="isEditing" v-model="editForm.ogrn" :max-length="ogrnLength" :error="errors.ogrn" />
              <div v-else class="owner-profile__value">{{ displayValue(editForm.ogrn) }}</div>
            </UiField>
            <UiField class="owner-profile__full" label="Юридический адрес" required :error="errors.legalAddress">
              <UiInput
                v-if="isEditing"
                v-model="editForm.legalAddress"
                placeholder="660043, Красноярский край, г. Красноярск, ул. Караульная, д. 46, кв. 305"
              />
              <div v-else class="owner-profile__value">{{ displayValue(editForm.legalAddress) }}</div>
            </UiField>
            <UiField label="Расчётный счёт" required :error="errors.bankAccount" hint="20 цифр">
              <UiDigitsInput v-if="isEditing" v-model="editForm.bankAccount" :max-length="20" :error="errors.bankAccount" />
              <div v-else class="owner-profile__value">{{ displayValue(editForm.bankAccount) }}</div>
            </UiField>
            <UiField label="Банк" required :error="errors.bankName">
              <UiInput v-if="isEditing" v-model="editForm.bankName" placeholder='АО "ТБанк" г. Москва' />
              <div v-else class="owner-profile__value">{{ displayValue(editForm.bankName) }}</div>
            </UiField>
            <UiField label="Корреспондентский счёт" required :error="errors.correspondentAccount" hint="20 цифр">
              <UiDigitsInput
                v-if="isEditing"
                v-model="editForm.correspondentAccount"
                :max-length="20"
                :error="errors.correspondentAccount"
              />
              <div v-else class="owner-profile__value">{{ displayValue(editForm.correspondentAccount) }}</div>
            </UiField>
            <UiField label="БИК" required :error="errors.bik" hint="9 цифр">
              <UiDigitsInput v-if="isEditing" v-model="editForm.bik" :max-length="9" :error="errors.bik" />
              <div v-else class="owner-profile__value">{{ displayValue(editForm.bik) }}</div>
            </UiField>
          </div>
        </article>

        <article class="owner-profile__card">
          <div class="owner-profile__card-head">
            <h2>Контактная информация</h2>
          </div>
          <div class="owner-profile__grid">
            <UiField label="Телефон">
              <div class="owner-profile__value">{{ displayValue(editForm.phone) }}</div>
            </UiField>
            <UiField label="Email" required :error="errors.email">
              <UiInput v-if="isEditing" v-model="editForm.email" type="email" placeholder="mail@example.com" />
              <div v-else class="owner-profile__value">{{ displayValue(editForm.email) }}</div>
            </UiField>
          </div>
        </article>
      </div>
    </template>

    <Transition name="modal-fade">
      <div v-if="phoneModalOpen" class="profile-modal__overlay">
        <div class="profile-modal">
          <div class="profile-modal__head">
            <h3>Изменить номер телефона</h3>
            <button
              type="button"
              class="profile-modal__close"
              aria-label="Закрыть модальное окно"
              @click="closePhoneModal"
            >
              ×
            </button>
          </div>
          <p class="profile-modal__hint">Обратите внимание номер телефона является логином в сситеме</p>
          <UiField label="Новый номер" :error="phoneModalError">
            <UiPhoneInput v-model="phoneDraft" :error="phoneModalError" />
          </UiField>
          <p v-if="phoneModalError" class="profile-modal__error">{{ phoneModalError }}</p>
          <div class="profile-modal__actions">
            <button type="button" class="profile-modal__btn profile-modal__btn--ghost" @click="closePhoneModal">Отмена</button>
            <button type="button" class="profile-modal__btn profile-modal__btn--primary" :disabled="phoneModalLoading" @click="submitPhoneChange">
              {{ phoneModalLoading ? 'Сохраняем...' : 'Сохранить' }}
            </button>
          </div>
        </div>
      </div>
    </Transition>

    <Transition name="modal-fade">
      <div v-if="passwordModalOpen" class="profile-modal__overlay">
        <div class="profile-modal">
          <div class="profile-modal__head">
            <h3>Изменить пароль</h3>
            <button
              type="button"
              class="profile-modal__close"
              aria-label="Закрыть модальное окно"
              @click="closePasswordModal"
            >
              ×
            </button>
          </div>
          <UiField label="Текущий пароль">
            <UiPasswordInput v-model="passwordForm.oldPassword" autocomplete="current-password" />
          </UiField>
          <UiField label="Новый пароль">
            <UiPasswordInput v-model="passwordForm.newPassword" autocomplete="new-password" />
          </UiField>
          <UiField label="Повторите новый пароль">
            <UiPasswordInput v-model="passwordForm.confirmNewPassword" autocomplete="new-password" @enter="submitPasswordChange" />
          </UiField>
          <p v-if="passwordModalError" class="profile-modal__error">{{ passwordModalError }}</p>
          <div class="profile-modal__actions">
            <button type="button" class="profile-modal__btn profile-modal__btn--ghost" @click="closePasswordModal">Отмена</button>
            <button type="button" class="profile-modal__btn profile-modal__btn--primary" :disabled="passwordModalLoading" @click="submitPasswordChange">
              {{ passwordModalLoading ? 'Сохраняем...' : 'Сохранить' }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </section>
</template>

<script setup lang="ts">
import type { OwnerProfile } from '~/types/auth'
import {
  changeOwnerPassword,
  changeOwnerPhone,
  getOwnerProfile,
  updateOwnerProfile,
} from '~/services/authService'
import { getInnLength, getOgrnLabel, getOgrnLength } from '~/composables/useAuthStepValidation'

definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})

const { push: notify } = useNotifications()
const { isValidPhone } = usePhoneMask()

const pageLoading = ref(true)
const saveLoading = ref(false)
const isEditing = ref(false)
const errors = reactive<Record<string, string>>({})

const sourceProfile = reactive<OwnerProfile>({
  firstName: '',
  lastName: '',
  middleName: '',
  birthDate: '',
  phone: '7',
  email: '',
  companyName: '',
  entityType: 'legal_entity',
  inn: '',
  ogrn: '',
  legalAddress: '',
  bankAccount: '',
  bankName: '',
  correspondentAccount: '',
  bik: '',
})

const editForm = reactive<OwnerProfile>({
  firstName: '',
  lastName: '',
  middleName: '',
  birthDate: '',
  phone: '7',
  email: '',
  companyName: '',
  entityType: 'legal_entity',
  inn: '',
  ogrn: '',
  legalAddress: '',
  bankAccount: '',
  bankName: '',
  correspondentAccount: '',
  bik: '',
})

const maxBirthDate = computed(() => {
  const d = new Date()
  d.setFullYear(d.getFullYear() - 18)
  return d.toISOString().slice(0, 10)
})

const innLength = computed(() => getInnLength(editForm.entityType))
const ogrnLength = computed(() => getOgrnLength(editForm.entityType))
const ogrnLabel = computed(() => getOgrnLabel(editForm.entityType))
const entityTypeLabel = computed(() => (editForm.entityType === 'individual_entrepreneur' ? 'Реквизиты ИП' : 'Реквизиты юридического лица'))
const organizationTypeDisplay = computed(() => (editForm.entityType === 'individual_entrepreneur' ? 'Индивидуальный предприниматель' : 'Юридическое лицо'))
const birthDateDisplay = computed(() => formatDate(editForm.birthDate))

const phoneModalOpen = ref(false)
const phoneModalLoading = ref(false)
const phoneModalError = ref('')
const phoneDraft = ref('7')

const passwordModalOpen = ref(false)
const passwordModalLoading = ref(false)
const passwordModalError = ref('')
const passwordForm = reactive({
  oldPassword: '',
  newPassword: '',
  confirmNewPassword: '',
})

function displayValue(value: string | null | undefined): string {
  const prepared = (value ?? '').toString().trim()
  return prepared || '—'
}

function formatDate(value: string): string {
  if (!value) return '—'
  const parsed = new Date(value)
  if (Number.isNaN(parsed.getTime())) return value
  return new Intl.DateTimeFormat('ru-RU').format(parsed)
}

function clearErrors() {
  Object.keys(errors).forEach((k) => { errors[k] = '' })
}

function copyToEdit() {
  Object.assign(editForm, sourceProfile)
}

function startEdit() {
  copyToEdit()
  isEditing.value = true
}

function cancelEdit() {
  isEditing.value = false
  clearErrors()
  copyToEdit()
}

function validateProfile(): boolean {
  clearErrors()
  let ok = true

  if (!editForm.lastName.trim()) { errors.lastName = 'Укажите фамилию'; ok = false }
  if (!editForm.firstName.trim()) { errors.firstName = 'Укажите имя'; ok = false }
  if (!editForm.birthDate) { errors.birthDate = 'Укажите дату'; ok = false }
  else if (editForm.birthDate > maxBirthDate.value) { errors.birthDate = 'Вам должно быть 18+'; ok = false }

  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(editForm.email.trim())) { errors.email = 'Некорректный email'; ok = false }
  if (!editForm.companyName.trim()) { errors.companyName = 'Укажите компанию'; ok = false }

  if (!new RegExp(`^\\d{${innLength.value}}$`).test(editForm.inn)) {
    errors.inn = `ИНН: ${innLength.value} цифр`
    ok = false
  }
  if (!new RegExp(`^\\d{${ogrnLength.value}}$`).test(editForm.ogrn)) {
    errors.ogrn = `${ogrnLabel.value}: ${ogrnLength.value} цифр`
    ok = false
  }
  if (!editForm.legalAddress.trim()) { errors.legalAddress = 'Укажите адрес'; ok = false }
  if (!/^\d{20}$/.test(editForm.bankAccount)) { errors.bankAccount = '20 цифр'; ok = false }
  if (!editForm.bankName.trim()) { errors.bankName = 'Укажите банк'; ok = false }
  if (!/^\d{20}$/.test(editForm.correspondentAccount)) { errors.correspondentAccount = '20 цифр'; ok = false }
  if (!/^\d{9}$/.test(editForm.bik)) { errors.bik = 'БИК: 9 цифр'; ok = false }

  return ok
}

async function loadProfile() {
  pageLoading.value = true
  try {
    const data = await getOwnerProfile()
    Object.assign(sourceProfile, data)
    copyToEdit()
  } catch (e) {
    notify(e instanceof Error ? e.message : 'Ошибка загрузки профиля', 'error')
  } finally {
    pageLoading.value = false
  }
}

async function save() {
  if (!validateProfile()) return
  saveLoading.value = true
  try {
    const result = await updateOwnerProfile(editForm)
    Object.assign(sourceProfile, result.profile)
    copyToEdit()
    isEditing.value = false
    notify('Данные профиля сохранены', 'success')
  } catch (e) {
    notify(e instanceof Error ? e.message : 'Ошибка сохранения', 'error')
  } finally {
    saveLoading.value = false
  }
}

function openPhoneModal() {
  phoneModalError.value = ''
  phoneDraft.value = sourceProfile.phone || '7'
  phoneModalOpen.value = true
}

function closePhoneModal() {
  phoneModalOpen.value = false
  phoneModalError.value = ''
}

async function submitPhoneChange() {
  phoneModalError.value = ''
  if (!isValidPhone(phoneDraft.value)) {
    phoneModalError.value = 'Укажите корректный номер телефона'
    return
  }

  phoneModalLoading.value = true
  try {
    await changeOwnerPhone({ phone: phoneDraft.value })
    sourceProfile.phone = phoneDraft.value
    editForm.phone = phoneDraft.value
    closePhoneModal()
    notify('Номер телефона обновлён', 'success')
  } catch (e) {
    phoneModalError.value = e instanceof Error ? e.message : 'Ошибка изменения номера'
  } finally {
    phoneModalLoading.value = false
  }
}

function openPasswordModal() {
  passwordModalError.value = ''
  passwordForm.oldPassword = ''
  passwordForm.newPassword = ''
  passwordForm.confirmNewPassword = ''
  passwordModalOpen.value = true
}

function closePasswordModal() {
  passwordModalOpen.value = false
  passwordModalError.value = ''
}

async function submitPasswordChange() {
  passwordModalError.value = ''
  if (!passwordForm.oldPassword || !passwordForm.newPassword || !passwordForm.confirmNewPassword) {
    passwordModalError.value = 'Заполните все поля'
    return
  }

  passwordModalLoading.value = true
  try {
    await changeOwnerPassword({
      oldPassword: passwordForm.oldPassword,
      newPassword: passwordForm.newPassword,
      confirmNewPassword: passwordForm.confirmNewPassword,
    })
    closePasswordModal()
    notify('Пароль изменён', 'success')
  } catch (e) {
    passwordModalError.value = e instanceof Error ? e.message : 'Ошибка изменения пароля'
  } finally {
    passwordModalLoading.value = false
  }
}

onMounted(loadProfile)
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.owner-profile {
  display: flex;
  flex-direction: column;
  gap: 20px;

  &__header {
    display: flex;
    justify-content: space-between;
    gap: 16px;
    align-items: center;

    h1 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 36px;
      line-height: 40px;
      font-weight: 700;
      color: #373737;
    }

  }

  &__header-actions {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    justify-content: flex-end;
  }

  &__loading {
    min-height: 260px;
    display: grid;
    place-items: center;
    border-radius: 16px;
    border: 1px solid #ededed;
    background: #fff;
    color: #5d5c5c;
  }

  &__cards {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  &__card {
    background: #fff;
    border-radius: 16px;
    border: 1px solid #ebebeb;
    padding: 22px 24px;
    box-shadow: 0 10px 24px rgba(37, 89, 70, 0.04);
  }

  &__card-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 12px;

    h2 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 20px;
      font-weight: 700;
      color: #255946;
      line-height: 24px;
    }
  }

  &__grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 14px 16px;
  }

  &__full {
    grid-column: 1 / -1;
  }

  &__value {
    min-height: 44px;
    display: flex;
    align-items: center;
    border-radius: 12px;
    border: 1px solid #ebebeb;
    background: #fafaf9;
    padding: 0 14px;
    font-family: t.$font-body;
    font-size: 14px;
    line-height: 20px;
    color: #373737;
  }

  &__primary-btn,
  &__ghost-btn {
    height: 40px;
    border-radius: 12px;
    font-family: t.$font-heading;
    font-size: 14px;
    font-weight: 600;
    padding: 0 14px;
    transition: all 0.3s ease;
  }

  &__primary-btn {
    border: 1px solid t.$color-primary;
    background: t.$color-primary;
    color: #fff;

    &:hover:not(:disabled) {
      background: t.$color-primary-hover;
      border-color: t.$color-primary-hover;
    }

    &:disabled {
      opacity: 0.6;
      cursor: not-allowed;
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

.profile-modal {
  width: min(480px, calc(100vw - 24px));
  border-radius: 16px;
  background: #fff;
  box-shadow: 0 16px 40px rgba(52, 52, 53, 0.2);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;

  h3 {
    margin: 0;
    font-family: t.$font-heading;
    font-size: 22px;
    line-height: 28px;
    font-weight: 700;
    color: #373737;
  }

  &__head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }

  &__close {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    border: 1px solid #e1e1e1;
    background: #fff;
    color: #666;
    font-size: 22px;
    line-height: 1;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.2s ease;

    &:hover {
      border-color: t.$color-primary;
      color: t.$color-primary;
      background: #f5fbf8;
    }
  }

  &__hint {
    margin: 0;
    color: #6a6a6a;
    font-size: 13px;
    line-height: 18px;
    font-family: t.$font-body;
  }

  &__overlay {
    position: fixed;
    inset: 0;
    z-index: 120;
    background: rgba(0, 0, 0, 0.42);
    display: grid;
    place-items: center;
    padding: 12px;
  }

  &__error {
    margin: 2px 0 0;
    color: #ff6144;
    font-size: 13px;
    line-height: 18px;
    font-family: t.$font-body;
  }

  &__actions {
    margin-top: 6px;
    display: flex;
    justify-content: flex-end;
    gap: 8px;
  }

  &__btn {
    min-width: 110px;
    height: 38px;
    border-radius: 10px;
    border: 1px solid transparent;
    font-family: t.$font-heading;
    font-size: 14px;
    font-weight: 600;
    transition: all 0.3s ease;

    &:disabled {
      opacity: 0.6;
      cursor: not-allowed;
    }

    &--primary {
      background: t.$color-primary;
      color: #fff;
      border-color: t.$color-primary;

      &:hover:not(:disabled) {
        background: t.$color-primary-hover;
        border-color: t.$color-primary-hover;
      }
    }

    &--ghost {
      background: #fff;
      color: #373737;
      border-color: #e2e2e2;

      &:hover {
        border-color: t.$color-primary;
        color: t.$color-primary;
      }
    }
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

@media (max-width: 980px) {
  .owner-profile {
    &__header {
      flex-direction: column;
      align-items: stretch;
    }

    &__header-actions {
      justify-content: flex-start;
    }

    &__grid {
      grid-template-columns: 1fr;
    }
  }
}
</style>
