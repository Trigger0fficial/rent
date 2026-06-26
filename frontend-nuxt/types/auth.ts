export type UserRole = 'owner' | 'agent'

export type OwnerEntityType = 'legal_entity' | 'individual_entrepreneur'

export type AuthMode = 'login' | 'register'

export interface LoginPayload {
  phone: string
  password: string
}

export interface RegisterPayload {
  role: UserRole
  firstName: string
  lastName: string
  middleName?: string
  birthDate: string
  phone: string
  email: string
  password: string
  companyName?: string
  entityType?: OwnerEntityType
  inn?: string
  ogrn?: string
  legalAddress?: string
  bankAccount?: string
  bankName?: string
  correspondentAccount?: string
  bik?: string
  region?: string
  specialization?: string
  agreeToTerms: boolean
  agreeToPersonalData: boolean
}

export interface AuthResponse {
  token?: string
  refreshToken?: string
  role?: UserRole
  message: string
}

export interface OwnerProfile {
  firstName: string
  lastName: string
  middleName: string
  birthDate: string
  phone: string
  email: string
  companyName: string
  entityType: OwnerEntityType
  inn: string
  ogrn: string
  legalAddress: string
  bankAccount: string
  bankName: string
  correspondentAccount: string
  bik: string
}

export interface AgentProfile {
  firstName: string
  lastName: string
  middleName: string
  birthDate: string
  phone: string
  email: string
  region: string
  specialization: string
  bio: string
}

export interface OwnerAccountLimit {
  metric: 'branches' | 'listings' | 'agents' | 'employees' | 'api_calls' | 'partnerships'
  label: string
  current: number
  limit: number | null
  remaining: number | null
  progressPercent: number
}

export interface OwnerAccountTransaction {
  id: number
  transactionType: 'deposit' | 'reserve_out' | 'reserve_in' | 'release_in' | 'release_out' | 'refund'
  transactionTypeLabel: string
  direction: 'incoming' | 'outgoing' | 'hold'
  scope: 'available' | 'frozen'
  amount: string
  signedAmount: string
  comment: string
  dealId: number | null
  createdAt: string
  currency: string
}

export interface OwnerAccountOverview {
  owner: {
    firstName: string
    lastName: string
    middleName: string
    companyName: string
    entityType: OwnerEntityType
  }
  balance: {
    availableAmount: string
    frozenAmount: string
    currency: string
  }
  subscription: null | {
    planName: string
    status: 'active' | 'past_due' | 'cancelled' | 'trial'
    billingPeriod: 'monthly' | 'yearly'
    currentPeriodStart: string
    currentPeriodEnd: string
    daysLeft: number
    priceMonthly: string
    priceYearly: string
  }
  limits: OwnerAccountLimit[]
  transactions: OwnerAccountTransaction[]
  listingMetrics: Array<{
    listingId: number
    listingSlug: string
    listingTitle: string
    ordersCount: number
    revenueAmount: string
  }>
  transactionTotals: {
    incomingAmount: string
    outgoingAmount: string
    holdAmount: string
    totalCount: number
  }
}

export interface ChangeOwnerPhonePayload {
  phone: string
}

export interface ChangeOwnerPasswordPayload {
  oldPassword: string
  newPassword: string
  confirmNewPassword: string
}
