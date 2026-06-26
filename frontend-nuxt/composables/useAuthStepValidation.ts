import type { OwnerEntityType, UserRole } from '~/types/auth'

export function formatMissingHint(fields: string[]): string {
  if (!fields.length) return ''
  return `Заполните: ${fields.join(', ')}`
}

export function getInnLength(entityType: OwnerEntityType | ''): number {
  return entityType === 'individual_entrepreneur' ? 12 : 10
}

export function getOgrnLength(entityType: OwnerEntityType | ''): number {
  return entityType === 'individual_entrepreneur' ? 15 : 13
}

export function getOgrnLabel(entityType: OwnerEntityType | ''): string {
  return entityType === 'individual_entrepreneur' ? 'ОГРНИП' : 'ОГРН'
}

/** Шаг 1: личные данные + чекбоксы */
export function getRegisterStep1Missing(
  form: {
    lastName: string
    firstName: string
    birthDate: string
    agreeToTerms: boolean
    agreeToPersonalData: boolean
  },
  maxBirthDate: string,
): string[] {
  const missing: string[] = []
  if (!form.lastName.trim()) missing.push('фамилию')
  if (!form.firstName.trim()) missing.push('имя')
  if (!form.birthDate) missing.push('дату рождения')
  else if (form.birthDate > maxBirthDate) missing.push('корректную дату рождения (18+)')
  if (!form.agreeToTerms) missing.push('согласие с условиями')
  if (!form.agreeToPersonalData) missing.push('согласие на обработку данных')
  return missing
}

/** Шаг 2: контакты, роль, пароль */
export function getRegisterStep2Missing(
  form: {
    phone: string
    email: string
    companyName: string
    entityType: OwnerEntityType | ''
    region: string
    specialization: string
    password: string
    confirmPassword: string
  },
  role: UserRole,
  isValidPhone: (value: string) => boolean,
): string[] {
  const missing: string[] = []
  if (!isValidPhone(form.phone)) missing.push('телефон')
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email.trim())) missing.push('email')

  if (role === 'owner') {
    if (!form.companyName.trim()) missing.push('название компании')
    if (!form.entityType) missing.push('тип организации')
  } else {
    if (!form.region) missing.push('регион работы')
    if (!form.specialization) missing.push('специализацию')
  }

  if (form.password.length < 8) missing.push('пароль (мин. 8 символов)')
  if (form.password !== form.confirmPassword) missing.push('совпадение паролей')
  return missing
}

/** Шаг 3 (только владелец): юр. информация */
export function getRegisterOwnerLegalMissing(
  form: {
    entityType: OwnerEntityType | ''
    inn: string
    ogrn: string
    legalAddress: string
    bankAccount: string
    bankName: string
    correspondentAccount: string
    bik: string
  },
): string[] {
  const missing: string[] = []
  const innLen = getInnLength(form.entityType)
  const ogrnLen = getOgrnLength(form.entityType)

  if (!new RegExp(`^\\d{${innLen}}$`).test(form.inn)) {
    missing.push(`ИНН (${innLen} цифр)`)
  }
  if (!form.legalAddress.trim()) missing.push('адрес')
  if (!new RegExp(`^\\d{${ogrnLen}}$`).test(form.ogrn)) {
    missing.push(`${getOgrnLabel(form.entityType)} (${ogrnLen} цифр)`)
  }
  if (!/^\d{20}$/.test(form.bankAccount)) missing.push('расчётный счёт (20 цифр)')
  if (!form.bankName.trim()) missing.push('банк')
  if (!/^\d{20}$/.test(form.correspondentAccount)) missing.push('корреспондентский счёт (20 цифр)')
  if (!/^\d{9}$/.test(form.bik)) missing.push('БИК (9 цифр)')

  return missing
}

export function getLoginMissing(
  phone: string,
  password: string,
  isValidPhone: (value: string) => boolean,
): string[] {
  const missing: string[] = []
  if (!isValidPhone(phone)) missing.push('телефон')
  if (!password) missing.push('пароль')
  return missing
}
