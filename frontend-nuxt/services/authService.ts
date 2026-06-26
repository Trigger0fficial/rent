import type {
  AgentProfile,
  OwnerAccountOverview,
  AuthResponse,
  ChangeOwnerPasswordPayload,
  ChangeOwnerPhonePayload,
  LoginPayload,
  OwnerProfile,
  RegisterPayload,
  UserRole,
} from '~/types/auth'

const AUTH_TOKEN_KEY = 'rent_auth_token'
const REFRESH_TOKEN_KEY = 'rent_refresh_token'
const AUTH_ROLE_KEY = 'rent_auth_role'

type RawAuthResponse = {
  token?: string
  refresh_token?: string
  role?: UserRole
  message: string
}

type RawOwnerProfile = {
  first_name: string
  last_name: string
  middle_name: string
  birth_date: string
  phone: string
  email: string
  company_name: string
  entity_type: OwnerProfile['entityType']
  inn: string
  ogrn: string
  legal_address: string
  bank_account: string
  bank_name: string
  correspondent_account: string
  bik: string
}

type RawAgentProfile = {
  first_name: string
  last_name: string
  middle_name: string
  birth_date: string
  phone: string
  email: string
  region: string
  specialization: string
  bio: string
}

type OwnerProfileUpdateResponse = {
  message: string
  profile: RawOwnerProfile
}

type AgentProfileUpdateResponse = {
  message: string
  profile: RawAgentProfile
}

type RawOwnerAccountOverview = {
  owner: {
    first_name: string
    last_name: string
    middle_name: string
    company_name: string
    entity_type: OwnerProfile['entityType']
  }
  balance: {
    available_amount: string
    frozen_amount: string
    currency: string
  }
  subscription: null | {
    plan_name: string
    status: 'active' | 'past_due' | 'cancelled' | 'trial'
    billing_period: 'monthly' | 'yearly'
    current_period_start: string
    current_period_end: string
    days_left: number
    price_monthly: string
    price_yearly: string
  }
  limits: Array<{
    metric: 'branches' | 'listings' | 'agents' | 'employees' | 'api_calls' | 'partnerships'
    label: string
    current: number
    limit: number | null
    remaining: number | null
    progress_percent: number
  }>
  transactions: Array<{
    id: number
    transaction_type: 'deposit' | 'reserve_out' | 'reserve_in' | 'release_in' | 'release_out' | 'refund'
    transaction_type_label: string
    direction: 'incoming' | 'outgoing' | 'hold'
    scope: 'available' | 'frozen'
    amount: string
    signed_amount: string
    comment: string
    deal_id: number | null
    created_at: string
    currency: string
  }>
  listing_metrics: Array<{
    listing_id: number
    listing_slug: string
    listing_title: string
    orders_count: number
    revenue_amount: string
  }>
  transaction_totals: {
    incoming_amount: string
    outgoing_amount: string
    hold_amount: string
    total_count: number
  }
}

function tokenCookie() {
  return useCookie<string | null>(AUTH_TOKEN_KEY, { sameSite: 'lax' })
}

function refreshTokenCookie() {
  return useCookie<string | null>(REFRESH_TOKEN_KEY, { sameSite: 'lax' })
}

function roleCookie() {
  return useCookie<UserRole | null>(AUTH_ROLE_KEY, { sameSite: 'lax' })
}

export function getAuthToken(): string | null {
  if (import.meta.server) {
    return tokenCookie().value ?? null
  }
  return localStorage.getItem(AUTH_TOKEN_KEY) || tokenCookie().value || null
}

export function getAuthRole(): UserRole | null {
  if (import.meta.server) {
    return roleCookie().value ?? null
  }
  const fromStorage = localStorage.getItem(AUTH_ROLE_KEY)
  if (fromStorage === 'owner' || fromStorage === 'agent') return fromStorage
  return roleCookie().value ?? null
}

export function setAuthSession(session: { token: string; refreshToken?: string; role: UserRole }) {
  if (!import.meta.server) {
    localStorage.setItem(AUTH_TOKEN_KEY, session.token)
    localStorage.setItem(AUTH_ROLE_KEY, session.role)
    if (session.refreshToken) localStorage.setItem(REFRESH_TOKEN_KEY, session.refreshToken)
  }

  tokenCookie().value = session.token
  roleCookie().value = session.role
  if (session.refreshToken) refreshTokenCookie().value = session.refreshToken
}

export function clearAuthSession() {
  if (!import.meta.server) {
    localStorage.removeItem(AUTH_TOKEN_KEY)
    localStorage.removeItem(REFRESH_TOKEN_KEY)
    localStorage.removeItem(AUTH_ROLE_KEY)
  }

  tokenCookie().value = null
  refreshTokenCookie().value = null
  roleCookie().value = null
}

function toRegisterBody(payload: RegisterPayload) {
  return {
    role: payload.role,
    first_name: payload.firstName,
    last_name: payload.lastName,
    middle_name: payload.middleName || '',
    birth_date: payload.birthDate,
    phone: payload.phone,
    email: payload.email,
    password: payload.password,
    agree_to_terms: payload.agreeToTerms,
    agree_to_personal_data: payload.agreeToPersonalData,
    company_name: payload.companyName || '',
    entity_type: payload.entityType || '',
    inn: payload.inn || '',
    ogrn: payload.ogrn || '',
    legal_address: payload.legalAddress || '',
    bank_account: payload.bankAccount || '',
    bank_name: payload.bankName || '',
    correspondent_account: payload.correspondentAccount || '',
    bik: payload.bik || '',
    region: payload.region || '',
    specialization: payload.specialization || '',
  }
}

function parseApiError(body: unknown): string {
  if (!body || typeof body !== 'object') return 'Ошибка запроса'

  const record = body as Record<string, unknown>
  if (typeof record.detail === 'string') return record.detail

  const messages: string[] = []
  for (const value of Object.values(record)) {
    if (typeof value === 'string') messages.push(value)
    else if (Array.isArray(value)) messages.push(...value.filter((v): v is string => typeof v === 'string'))
  }
  return messages.join('. ') || 'Ошибка запроса'
}

async function request<T>(path: string, options: RequestInit = {}, withAuth = false): Promise<T> {
  const config = useRuntimeConfig()
  const token = withAuth ? getAuthToken() : null
  const headers = new Headers(options.headers || {})
  if (!headers.has('Content-Type')) headers.set('Content-Type', 'application/json')
  if (token) headers.set('Authorization', `Bearer ${token}`)

  const response = await fetch(`${config.public.apiBase}${normalizeApiPath(path)}`, {
    headers,
    ...options,
  })

  if (!response.ok) {
    const errorBody = await response.json().catch(() => ({}))
    throw new Error(parseApiError(errorBody))
  }

  return response.json() as Promise<T>
}

export async function loginUser(payload: LoginPayload): Promise<AuthResponse> {
  const result = await request<RawAuthResponse>('/api/auth/login/', {
    method: 'POST',
    body: JSON.stringify(payload),
  })

  const response: AuthResponse = {
    message: result.message,
    token: result.token,
    refreshToken: result.refresh_token,
    role: result.role,
  }

  if (response.token && response.role) {
    setAuthSession({
      token: response.token,
      refreshToken: response.refreshToken,
      role: response.role,
    })
  }
  return response
}

export async function registerUser(payload: RegisterPayload): Promise<AuthResponse> {
  const result = await request<RawAuthResponse>('/api/auth/register/', {
    method: 'POST',
    body: JSON.stringify(toRegisterBody(payload)),
  })
  return {
    message: result.message,
    token: result.token,
    refreshToken: result.refresh_token,
    role: result.role,
  }
}

function mapOwnerProfile(data: RawOwnerProfile): OwnerProfile {
  const entityType = data.entity_type === 'individual_entrepreneur' ? 'individual_entrepreneur' : 'legal_entity'
  return {
    firstName: data.first_name,
    lastName: data.last_name,
    middleName: data.middle_name || '',
    birthDate: data.birth_date,
    phone: data.phone,
    email: data.email,
    companyName: data.company_name,
    entityType,
    inn: data.inn,
    ogrn: data.ogrn,
    legalAddress: data.legal_address,
    bankAccount: data.bank_account,
    bankName: data.bank_name,
    correspondentAccount: data.correspondent_account,
    bik: data.bik,
  }
}

function mapAgentProfile(data: RawAgentProfile): AgentProfile {
  return {
    firstName: data.first_name,
    lastName: data.last_name,
    middleName: data.middle_name || '',
    birthDate: data.birth_date,
    phone: data.phone,
    email: data.email,
    region: data.region || '',
    specialization: data.specialization || '',
    bio: data.bio || '',
  }
}

function toOwnerProfileBody(payload: OwnerProfile) {
  return {
    first_name: payload.firstName,
    last_name: payload.lastName,
    middle_name: payload.middleName,
    birth_date: payload.birthDate,
    phone: payload.phone,
    email: payload.email,
    company_name: payload.companyName,
    entity_type: payload.entityType,
    inn: payload.inn,
    ogrn: payload.ogrn,
    legal_address: payload.legalAddress,
    bank_account: payload.bankAccount,
    bank_name: payload.bankName,
    correspondent_account: payload.correspondentAccount,
    bik: payload.bik,
  }
}

function toAgentProfileBody(payload: AgentProfile) {
  return {
    first_name: payload.firstName,
    last_name: payload.lastName,
    middle_name: payload.middleName,
    birth_date: payload.birthDate,
    phone: payload.phone,
    email: payload.email,
    region: payload.region,
    specialization: payload.specialization,
    bio: payload.bio,
  }
}

function mapOwnerAccountOverview(raw: RawOwnerAccountOverview): OwnerAccountOverview {
  return {
    owner: {
      firstName: raw.owner.first_name,
      lastName: raw.owner.last_name,
      middleName: raw.owner.middle_name || '',
      companyName: raw.owner.company_name || '',
      entityType: raw.owner.entity_type === 'individual_entrepreneur' ? 'individual_entrepreneur' : 'legal_entity',
    },
    balance: {
      availableAmount: String(raw.balance.available_amount ?? '0'),
      frozenAmount: String(raw.balance.frozen_amount ?? '0'),
      currency: raw.balance.currency || 'RUB',
    },
    subscription: raw.subscription
      ? {
          planName: raw.subscription.plan_name || 'Без тарифа',
          status: raw.subscription.status,
          billingPeriod: raw.subscription.billing_period,
          currentPeriodStart: raw.subscription.current_period_start,
          currentPeriodEnd: raw.subscription.current_period_end,
          daysLeft: Number(raw.subscription.days_left || 0),
          priceMonthly: String(raw.subscription.price_monthly ?? '0'),
          priceYearly: String(raw.subscription.price_yearly ?? '0'),
        }
      : null,
    limits: Array.isArray(raw.limits)
      ? raw.limits.map((item) => ({
          metric: item.metric,
          label: item.label || item.metric,
          current: Number(item.current || 0),
          limit: item.limit === null ? null : Number(item.limit || 0),
          remaining: item.remaining === null ? null : Number(item.remaining || 0),
          progressPercent: Number(item.progress_percent || 0),
        }))
      : [],
    transactions: Array.isArray(raw.transactions)
      ? raw.transactions.map((item) => ({
          id: item.id,
          transactionType: item.transaction_type,
          transactionTypeLabel: item.transaction_type_label || item.transaction_type,
          direction: item.direction,
          scope: item.scope,
          amount: String(item.amount ?? '0'),
          signedAmount: String(item.signed_amount ?? '0'),
          comment: item.comment || '',
          dealId: typeof item.deal_id === 'number' ? item.deal_id : null,
          createdAt: item.created_at,
          currency: item.currency || raw.balance.currency || 'RUB',
        }))
      : [],
    listingMetrics: Array.isArray(raw.listing_metrics)
      ? raw.listing_metrics.map((item) => ({
          listingId: item.listing_id,
          listingSlug: item.listing_slug || '',
          listingTitle: item.listing_title || 'Объект',
          ordersCount: Number(item.orders_count || 0),
          revenueAmount: String(item.revenue_amount ?? '0'),
        }))
      : [],
    transactionTotals: {
      incomingAmount: String(raw.transaction_totals?.incoming_amount ?? '0'),
      outgoingAmount: String(raw.transaction_totals?.outgoing_amount ?? '0'),
      holdAmount: String(raw.transaction_totals?.hold_amount ?? '0'),
      totalCount: Number(raw.transaction_totals?.total_count || 0),
    },
  }
}

export async function getOwnerProfile(): Promise<OwnerProfile> {
  const result = await request<RawOwnerProfile>('/api/auth/owner/me/', {}, true)
  return mapOwnerProfile(result)
}

export async function getOwnerAccountOverview(): Promise<OwnerAccountOverview> {
  const result = await request<RawOwnerAccountOverview>('/api/auth/owner/account-overview/', {}, true)
  return mapOwnerAccountOverview(result)
}

export async function updateOwnerProfile(payload: OwnerProfile): Promise<{ message: string; profile: OwnerProfile }> {
  const result = await request<OwnerProfileUpdateResponse>(
    '/api/auth/owner/me/',
    {
      method: 'PUT',
      body: JSON.stringify(toOwnerProfileBody(payload)),
    },
    true,
  )
  return {
    message: result.message,
    profile: mapOwnerProfile(result.profile),
  }
}

export async function changeOwnerPhone(payload: ChangeOwnerPhonePayload): Promise<{ message: string }> {
  return request<{ message: string }>(
    '/api/auth/owner/change-phone/',
    {
      method: 'POST',
      body: JSON.stringify({ phone: payload.phone }),
    },
    true,
  )
}

export async function changeOwnerPassword(payload: ChangeOwnerPasswordPayload): Promise<{ message: string }> {
  return request<{ message: string }>(
    '/api/auth/owner/change-password/',
    {
      method: 'POST',
      body: JSON.stringify({
        old_password: payload.oldPassword,
        new_password: payload.newPassword,
        new_password_confirm: payload.confirmNewPassword,
      }),
    },
    true,
  )
}

export async function getAgentProfile(): Promise<AgentProfile> {
  const result = await request<RawAgentProfile>('/api/auth/agent/me/', {}, true)
  return mapAgentProfile(result)
}

export async function updateAgentProfile(payload: AgentProfile): Promise<{ message: string; profile: AgentProfile }> {
  const result = await request<AgentProfileUpdateResponse>(
    '/api/auth/agent/me/',
    {
      method: 'PUT',
      body: JSON.stringify(toAgentProfileBody(payload)),
    },
    true,
  )
  return {
    message: result.message,
    profile: mapAgentProfile(result.profile),
  }
}

export async function changeAgentPhone(payload: ChangeOwnerPhonePayload): Promise<{ message: string }> {
  return request<{ message: string }>(
    '/api/auth/agent/change-phone/',
    {
      method: 'POST',
      body: JSON.stringify({ phone: payload.phone }),
    },
    true,
  )
}

export async function changeAgentPassword(payload: ChangeOwnerPasswordPayload): Promise<{ message: string }> {
  return request<{ message: string }>(
    '/api/auth/agent/change-password/',
    {
      method: 'POST',
      body: JSON.stringify({
        old_password: payload.oldPassword,
        new_password: payload.newPassword,
        new_password_confirm: payload.confirmNewPassword,
      }),
    },
    true,
  )
}
