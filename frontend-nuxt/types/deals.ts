export interface AgentBalance {
  availableAmount: string
  frozenAmount: string
  currency: string
}

export type CalendarDayReason = '' | 'past' | 'booked' | 'blocked'

export interface AgentListingCalendarDay {
  date: string
  available: boolean
  reason: CalendarDayReason
  pricePerDay: string
}

export interface AgentListingCalendar {
  listingSlug: string
  listingTitle: string
  year: number
  month: number
  minStayNights: number
  days: AgentListingCalendarDay[]
}

export interface AgentCreateDealPayload {
  listingSlug: string
  checkInDate: string
  checkOutDate: string
  residentsCount: number
  useSecureDeal: boolean
  contactPhone: string
  contactEmail: string
  guests: Array<{
    fullName: string
    birthDate: string
    passportSeries: string
    passportNumber: string
    passportIssuedBy: string
    passportIssuedDate: string
  }>
  bookingNote: string
}

export interface AgentDealSummary {
  id: number
  listingTitle: string
  tenantName: string
  status: string
  startAt: string
  endAt: string
  residentsCount: number
  totalAmount: string
  paymentMethod: string
  bookingNote: string
  createdAt: string
}

export interface DealListingCard {
  id: number
  slug: string
  title: string
  kind: 'apartment' | 'yacht'
  bookingAddress: string
  branchLabel: string
  pricePerDay: number
  photos: string[]
  mainPhoto: string
}

export interface DealListItem {
  id: number
  status: string
  paymentMethod: string
  totalAmount: string
  currency: string
  startAt: string
  endAt: string
  residentsCount: number
  createdAt: string
  listing: DealListingCard
}

export interface DealGuest {
  fullName: string
  birthDate: string
  passport: {
    series: string
    number: string
    issuedBy: string
    issuedDate: string
  }
}

export interface DealStatusHistoryItem {
  id: number
  fromStatus: string
  toStatus: string
  comment: string
  changedByLabel: string
  createdAt: string
}

export interface DealDetail extends DealListItem {
  bookingNote: string
  notes: string
  confirmedAt: string | null
  tenantContact: {
    fullName: string
    phone: string
    email: string
  }
  guests: DealGuest[]
  statusHistory: DealStatusHistoryItem[]
  listing: DealListingCard & {
    description: string
    categoryLabel: string
    minStayNights: number
    params: {
      yacht: null | {
        marina: string
        yachtName: string
        registrationNumber: string
        lengthFt: string
        capacity: number | null
        cabins: number | null
      }
      apartment: null | {
        address: string
        floor: number | null
        rooms: number | null
        areaSqm: string
      }
      usageRules: string
      securityDeposit: string
    }
  }
}
