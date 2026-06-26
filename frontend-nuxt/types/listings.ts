export type ListingKind = 'apartment' | 'yacht'
export type ListingStatus = 'draft' | 'moderation' | 'published' | 'archived'
export type DurationUnit = 'minutes' | 'hours' | 'days'

export interface SelectOption {
  value: string
  label: string
}

export interface BranchPayload {
  name: string
  city: string
  address: string
  timezone: string
  latitude: string
  longitude: string
  workSchedule: Record<string, unknown>
  isActive: boolean
}

export interface CategoryPayload {
  code?: string
  name: string
  description: string
  isActive: boolean
}

export interface UploadedImage {
  url: string
  name: string
}

export interface GeoSuggestion {
  display_name: string
  lat: string
  lon: string
}

export interface ListingCreatePayload {
  kind: ListingKind
  title: string
  description: string
  branchId: number
  categoryId: number
  previewPhotos: string[]
  detailPhotos: string[]
  usePreviewForDetails: boolean
  minDurationValue: number
  minDurationUnit: DurationUnit
  maxDurationValue: number
  maxDurationUnit: DurationUnit
  bookingStepMinutes: number
  bookingAddress: string
  licenseRequired: boolean
  allYearSeason: boolean
  seasonStart?: string
  seasonEnd?: string
  yacht?: {
    marina: string
    yachtName: string
    registrationNumber: string
    lengthFt: string
    capacity: string
    cabins: string
    requiresCaptain: boolean
    crewIncluded: boolean
  }
  apartment?: {
    address: string
    floor: string
    rooms: string
    areaSqm: string
  }
  pricePerDay: string
  securityDeposit: string
  usageRules: string
  statusAction: 'draft' | 'moderation'
}

export interface ListingItem {
  id: number
  slug: string
  title: string
  kind: ListingKind
  status: ListingStatus
  branchLabel: string
  categoryLabel: string
  pricePerDay: string
  photos: string[]
  activeOrdersCount: number
  pendingOrdersCount: number
  createdAt: string
}

export interface ListingDetail extends ListingItem {
  description: string
  branchId?: number
  categoryId?: number
  branchInfo?: {
    name: string
    city: string
    address: string
    timezone: string
  }
  details?: {
    bookingAddress: string
    minDuration: {
      value: number | null
      unit: DurationUnit | ''
      minutes: number | null
    }
    maxDuration: {
      value: number | null
      unit: DurationUnit | ''
      minutes: number | null
    }
    bookingStepMinutes: number | null
    licenseRequired: boolean
    allYearSeason: boolean
    seasonStart: string | null
    seasonEnd: string | null
    pricePerDay: string
    securityDeposit: string
    usageRules: string
    statusAction: string
    previewPhotos: string[]
    detailPhotos: string[]
    usePreviewForDetails: boolean
    yacht: {
      marina: string
      yachtName: string
      registrationNumber: string
      lengthFt: string
      capacity: number | null
      cabins: number | null
      requiresCaptain: boolean
      crewIncluded: boolean
    } | null
    apartment: {
      address: string
      floor: number | null
      rooms: number | null
      areaSqm: string
    } | null
  }
}

export interface AgentBookingListing extends ListingItem {
  bookingAddress: string
  minStayNights: number
  priceFrom: number
  latitude: string
  longitude: string
  mainPhoto: string
}

export interface UploadProgressEvent {
  percent: number
  state: 'waiting' | 'uploading' | 'done' | 'error'
  url?: string
  name?: string
}

export interface OwnerListingCalendarDay {
  date: string
  dealIds: number[]
}

export interface OwnerListingCalendarDeal {
  id: number
  title: string
  agentLabel: string
  totalAmount: string
  status: string
  paymentMethod: 'secure_platform' | 'external'
  residentsCount: number
  startDate: string
  endDate: string
  nights: number
}

export interface OwnerListingCalendar {
  listingSlug: string
  listingTitle: string
  year: number
  month: number
  days: OwnerListingCalendarDay[]
  deals: OwnerListingCalendarDeal[]
}
