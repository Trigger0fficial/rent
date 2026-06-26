import { getAuthToken } from '~/services/authService'
import type { ListingDetail, OwnerListingCalendar } from '~/types/listings'
import type {
  AgentBalance,
  AgentCreateDealPayload,
  AgentDealSummary,
  AgentListingCalendar,
  DealDetail,
  DealListItem,
} from '~/types/deals'

type RawDealSummary = {
  id: number
  listing_title: string
  tenant_name: string
  status: string
  start_at: string
  end_at: string
  residents_count: number
  total_amount: string
  payment_method: string
  booking_note: string
  created_at: string
}

type RawDealListingCard = {
  id: number
  slug: string
  title: string
  kind: 'apartment' | 'yacht'
  booking_address: string
  branch_label: string
  price_per_day: number
  photos: string[]
  main_photo: string
}

type RawDealListItem = {
  id: number
  status: string
  payment_method: string
  total_amount: string
  currency: string
  start_at: string
  end_at: string
  residents_count: number
  created_at: string
  listing: RawDealListingCard
}

type RawDealDetail = RawDealListItem & {
  booking_note: string
  notes: string
  confirmed_at: string | null
  tenant_contact: {
    full_name: string
    phone: string
    email: string
  }
  guests: Array<{
    full_name: string
    birth_date: string
    passport: {
      series: string
      number: string
      issued_by: string
      issued_date: string
    }
  }>
  status_history: Array<{
    id: number
    from_status: string
    to_status: string
    comment: string
    changed_by_label: string
    created_at: string
  }>
  listing: RawDealListingCard & {
    description: string
    category_label: string
    min_stay_nights: number
    params: {
      yacht: null | {
        marina: string
        yacht_name: string
        registration_number: string
        length_ft: string
        capacity: number | null
        cabins: number | null
      }
      apartment: null | {
        address: string
        floor: number | null
        rooms: number | null
        area_sqm: string
      }
      usage_rules: string
      security_deposit: string
    }
  }
}

type RawListingCalendar = {
  listing_slug: string
  listing_title: string
  year: number
  month: number
  min_stay_nights: number
  days: Array<{
    date: string
    available: boolean
    reason: '' | 'past' | 'booked' | 'blocked'
    price_per_day: string
  }>
}

type RawOwnerListingCalendar = {
  listing_slug: string
  listing_title: string
  year: number
  month: number
  days: Array<{
    date: string
    deal_ids: number[]
  }>
  deals: Array<{
    id: number
    title: string
    agent_label: string
    total_amount: string
    status: string
    payment_method: 'secure_platform' | 'external'
    residents_count: number
    start_date: string
    end_date: string
    nights: number
  }>
}

type RawAgentBalance = {
  available_amount: string
  frozen_amount: string
  currency: string
}

type RawListingDetail = {
  id: number
  slug: string
  title: string
  kind: ListingDetail['kind']
  status: ListingDetail['status']
  branch_label: string
  category_label: string
  price_per_day: string
  photos?: string[]
  created_at: string
  description: string
  branch_id?: number
  category_id?: number
  branch_info?: {
    name?: string
    city?: string
    address?: string
    timezone?: string
  }
  details?: {
    booking_address?: string
    min_duration?: { value?: number | null; unit?: 'minutes' | 'hours' | 'days' | ''; minutes?: number | null }
    max_duration?: { value?: number | null; unit?: 'minutes' | 'hours' | 'days' | ''; minutes?: number | null }
    booking_step_minutes?: number | null
    license_required?: boolean
    all_year_season?: boolean
    season_start?: string | null
    season_end?: string | null
    price_per_day?: string
    security_deposit?: string
    usage_rules?: string
    status_action?: string
    preview_photos?: string[]
    detail_photos?: string[]
    use_preview_for_details?: boolean
    yacht?: {
      marina?: string
      yacht_name?: string
      registration_number?: string
      length_ft?: string
      capacity?: number | null
      cabins?: number | null
      requires_captain?: boolean
      crew_included?: boolean
    } | null
    apartment?: {
      address?: string
      floor?: number | null
      rooms?: number | null
      area_sqm?: string
    } | null
  }
}

function parseApiError(body: unknown): string {
  if (!body || typeof body !== 'object') return 'Ошибка запроса'
  const record = body as Record<string, unknown>
  if (typeof record.detail === 'string') return record.detail

  const messages: string[] = []
  for (const value of Object.values(record)) {
    if (typeof value === 'string') messages.push(value)
    else if (Array.isArray(value)) messages.push(...value.filter((item): item is string => typeof item === 'string'))
    else if (value && typeof value === 'object') {
      for (const nested of Object.values(value as Record<string, unknown>)) {
        if (typeof nested === 'string') messages.push(nested)
      }
    }
  }
  return messages.join('. ') || 'Ошибка запроса'
}

async function requestJson<T>(path: string, options: RequestInit = {}): Promise<T> {
  const config = useRuntimeConfig()
  const headers = new Headers(options.headers || {})
  if (!headers.has('Content-Type')) headers.set('Content-Type', 'application/json')

  const token = getAuthToken()
  if (!token) throw new Error('Сессия истекла. Выполните вход снова.')
  headers.set('Authorization', `Bearer ${token}`)

  const response = await fetch(`${config.public.apiBase}${normalizeApiPath(path)}`, { ...options, headers })
  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    throw new Error(parseApiError(body))
  }
  if (response.status === 204) return undefined as T
  const text = await response.text()
  if (!text) return undefined as T
  return JSON.parse(text) as T
}

function normalizeMediaUrl(url: string, apiBase: string): string {
  const value = url.trim()
  if (!value) return ''
  if (/^https?:\/\//i.test(value)) return value
  if (value.startsWith('//')) return `https:${value}`
  if (!value.startsWith('/')) return value
  try {
    const origin = new URL(apiBase).origin
    return `${origin}${value}`
  } catch {
    return value
  }
}

function mapListingDetail(raw: RawListingDetail, apiBase: string): ListingDetail {
  return {
    id: raw.id,
    slug: raw.slug,
    title: raw.title,
    kind: raw.kind,
    status: raw.status,
    branchLabel: raw.branch_label,
    categoryLabel: raw.category_label,
    pricePerDay: raw.price_per_day,
    photos: Array.isArray(raw.photos)
      ? raw.photos
          .filter((entry): entry is string => typeof entry === 'string' && !!entry.trim())
          .map((entry) => normalizeMediaUrl(entry, apiBase))
      : [],
    createdAt: raw.created_at,
    description: raw.description || '',
    branchId: raw.branch_id,
    categoryId: raw.category_id,
    branchInfo: raw.branch_info
      ? {
          name: raw.branch_info.name || '',
          city: raw.branch_info.city || '',
          address: raw.branch_info.address || '',
          timezone: raw.branch_info.timezone || '',
        }
      : undefined,
    details: raw.details
      ? {
          bookingAddress: raw.details.booking_address || '',
          minDuration: {
            value: raw.details.min_duration?.value ?? null,
            unit: raw.details.min_duration?.unit || '',
            minutes: raw.details.min_duration?.minutes ?? null,
          },
          maxDuration: {
            value: raw.details.max_duration?.value ?? null,
            unit: raw.details.max_duration?.unit || '',
            minutes: raw.details.max_duration?.minutes ?? null,
          },
          bookingStepMinutes: raw.details.booking_step_minutes ?? null,
          licenseRequired: Boolean(raw.details.license_required),
          allYearSeason: raw.details.all_year_season !== false,
          seasonStart: raw.details.season_start || null,
          seasonEnd: raw.details.season_end || null,
          pricePerDay: raw.details.price_per_day || '',
          securityDeposit: raw.details.security_deposit || '',
          usageRules: raw.details.usage_rules || '',
          statusAction: raw.details.status_action || '',
          previewPhotos: Array.isArray(raw.details.preview_photos)
            ? raw.details.preview_photos
                .filter((entry): entry is string => typeof entry === 'string' && !!entry.trim())
                .map((entry) => normalizeMediaUrl(entry, apiBase))
            : [],
          detailPhotos: Array.isArray(raw.details.detail_photos)
            ? raw.details.detail_photos
                .filter((entry): entry is string => typeof entry === 'string' && !!entry.trim())
                .map((entry) => normalizeMediaUrl(entry, apiBase))
            : [],
          usePreviewForDetails: raw.details.use_preview_for_details !== false,
          yacht: raw.details.yacht
            ? {
                marina: raw.details.yacht.marina || '',
                yachtName: raw.details.yacht.yacht_name || '',
                registrationNumber: raw.details.yacht.registration_number || '',
                lengthFt: raw.details.yacht.length_ft || '',
                capacity: raw.details.yacht.capacity ?? null,
                cabins: raw.details.yacht.cabins ?? null,
                requiresCaptain: Boolean(raw.details.yacht.requires_captain),
                crewIncluded: Boolean(raw.details.yacht.crew_included),
              }
            : null,
          apartment: raw.details.apartment
            ? {
                address: raw.details.apartment.address || '',
                floor: raw.details.apartment.floor ?? null,
                rooms: raw.details.apartment.rooms ?? null,
                areaSqm: raw.details.apartment.area_sqm || '',
              }
            : null,
        }
      : undefined,
  }
}

function mapCalendar(raw: RawListingCalendar): AgentListingCalendar {
  return {
    listingSlug: raw.listing_slug,
    listingTitle: raw.listing_title,
    year: raw.year,
    month: raw.month,
    minStayNights: Number(raw.min_stay_nights) > 0 ? Number(raw.min_stay_nights) : 1,
    days: raw.days.map((day) => ({
      date: day.date,
      available: Boolean(day.available),
      reason: day.reason || '',
      pricePerDay: String(day.price_per_day ?? ''),
    })),
  }
}

function mapOwnerListingCalendar(raw: RawOwnerListingCalendar): OwnerListingCalendar {
  return {
    listingSlug: raw.listing_slug,
    listingTitle: raw.listing_title,
    year: raw.year,
    month: raw.month,
    days: Array.isArray(raw.days)
      ? raw.days.map((day) => ({
          date: day.date,
          dealIds: Array.isArray(day.deal_ids)
            ? day.deal_ids.filter((value): value is number => Number.isFinite(Number(value))).map(Number)
            : [],
        }))
      : [],
    deals: Array.isArray(raw.deals)
      ? raw.deals.map((deal) => ({
          id: deal.id,
          title: deal.title || '',
          agentLabel: deal.agent_label || 'Без агента',
          totalAmount: String(deal.total_amount ?? '0'),
          status: deal.status || 'pending',
          paymentMethod: deal.payment_method === 'secure_platform' ? 'secure_platform' : 'external',
          residentsCount: Number(deal.residents_count || 1),
          startDate: deal.start_date,
          endDate: deal.end_date,
          nights: Number(deal.nights || 0),
        }))
      : [],
  }
}

function mapDeal(raw: RawDealSummary): AgentDealSummary {
  return {
    id: raw.id,
    listingTitle: raw.listing_title,
    tenantName: raw.tenant_name,
    status: raw.status,
    startAt: raw.start_at,
    endAt: raw.end_at,
    residentsCount: raw.residents_count,
    totalAmount: raw.total_amount,
    paymentMethod: raw.payment_method,
    bookingNote: raw.booking_note || '',
    createdAt: raw.created_at,
  }
}

function mapDealListing(raw: RawDealListingCard): DealListItem['listing'] {
  return {
    id: raw.id,
    slug: raw.slug,
    title: raw.title,
    kind: raw.kind,
    bookingAddress: raw.booking_address,
    branchLabel: raw.branch_label,
    pricePerDay: Number(raw.price_per_day || 0),
    photos: Array.isArray(raw.photos) ? raw.photos : [],
    mainPhoto: raw.main_photo || '',
  }
}

function mapDealListItem(raw: RawDealListItem): DealListItem {
  return {
    id: raw.id,
    status: raw.status,
    paymentMethod: raw.payment_method,
    totalAmount: raw.total_amount,
    currency: raw.currency,
    startAt: raw.start_at,
    endAt: raw.end_at,
    residentsCount: raw.residents_count,
    createdAt: raw.created_at,
    listing: mapDealListing(raw.listing),
  }
}

function mapDealDetail(raw: RawDealDetail): DealDetail {
  return {
    ...mapDealListItem(raw),
    bookingNote: raw.booking_note || '',
    notes: raw.notes || '',
    confirmedAt: raw.confirmed_at || null,
    tenantContact: {
      fullName: raw.tenant_contact?.full_name || '',
      phone: raw.tenant_contact?.phone || '',
      email: raw.tenant_contact?.email || '',
    },
    guests: Array.isArray(raw.guests)
      ? raw.guests.map((guest) => ({
          fullName: guest.full_name || '',
          birthDate: guest.birth_date || '',
          passport: {
            series: guest.passport?.series || '',
            number: guest.passport?.number || '',
            issuedBy: guest.passport?.issued_by || '',
            issuedDate: guest.passport?.issued_date || '',
          },
        }))
      : [],
    statusHistory: Array.isArray(raw.status_history)
      ? raw.status_history.map((item) => ({
          id: item.id,
          fromStatus: item.from_status || '',
          toStatus: item.to_status || '',
          comment: item.comment || '',
          changedByLabel: item.changed_by_label || '',
          createdAt: item.created_at,
        }))
      : [],
    listing: {
      ...mapDealListing(raw.listing),
      description: raw.listing?.description || '',
      categoryLabel: raw.listing?.category_label || '',
      minStayNights: Number(raw.listing?.min_stay_nights || 1),
      params: {
        yacht: raw.listing?.params?.yacht
          ? {
              marina: raw.listing.params.yacht.marina || '',
              yachtName: raw.listing.params.yacht.yacht_name || '',
              registrationNumber: raw.listing.params.yacht.registration_number || '',
              lengthFt: raw.listing.params.yacht.length_ft || '',
              capacity: raw.listing.params.yacht.capacity ?? null,
              cabins: raw.listing.params.yacht.cabins ?? null,
            }
          : null,
        apartment: raw.listing?.params?.apartment
          ? {
              address: raw.listing.params.apartment.address || '',
              floor: raw.listing.params.apartment.floor ?? null,
              rooms: raw.listing.params.apartment.rooms ?? null,
              areaSqm: raw.listing.params.apartment.area_sqm || '',
            }
          : null,
        usageRules: raw.listing?.params?.usage_rules || '',
        securityDeposit: raw.listing?.params?.security_deposit || '',
      },
    },
  }
}

export async function getAgentListingBySlug(slug: string): Promise<ListingDetail> {
  const config = useRuntimeConfig()
  const item = await requestJson<RawListingDetail>(`/api/deals/agent/listings/${encodeURIComponent(slug)}/`)
  return mapListingDetail(item, config.public.apiBase)
}

export async function getAgentListingCalendar(slug: string, year: number, month: number): Promise<AgentListingCalendar> {
  const item = await requestJson<RawListingCalendar>(
    `/api/deals/agent/listings/${encodeURIComponent(slug)}/calendar/?year=${year}&month=${month}`,
  )
  return mapCalendar(item)
}

export async function getOwnerListingCalendar(slug: string, year: number, month: number): Promise<OwnerListingCalendar> {
  const item = await requestJson<RawOwnerListingCalendar>(
    `/api/deals/owner/listings/${encodeURIComponent(slug)}/calendar/?year=${year}&month=${month}`,
  )
  return mapOwnerListingCalendar(item)
}

export async function createAgentDeal(payload: AgentCreateDealPayload): Promise<{ message: string; deal: AgentDealSummary }> {
  const result = await requestJson<{ message: string; deal: RawDealSummary }>('/api/deals/agent/bookings/create/', {
    method: 'POST',
    body: JSON.stringify({
      listing_slug: payload.listingSlug,
      check_in_date: payload.checkInDate,
      check_out_date: payload.checkOutDate,
      residents_count: payload.residentsCount,
      use_secure_deal: payload.useSecureDeal,
      contact_phone: payload.contactPhone,
      contact_email: payload.contactEmail,
      guests: payload.guests.map((guest) => ({
        full_name: guest.fullName,
        birth_date: guest.birthDate,
        passport_series: guest.passportSeries,
        passport_number: guest.passportNumber,
        passport_issued_by: guest.passportIssuedBy,
        passport_issued_date: guest.passportIssuedDate,
      })),
      booking_note: payload.bookingNote,
    }),
  })
  return {
    message: result.message,
    deal: mapDeal(result.deal),
  }
}

export async function getAgentBalance(): Promise<AgentBalance> {
  const result = await requestJson<RawAgentBalance>('/api/deals/agent/balance/')
  return {
    availableAmount: result.available_amount,
    frozenAmount: result.frozen_amount,
    currency: result.currency,
  }
}

export async function getAgentDeals(): Promise<DealListItem[]> {
  const result = await requestJson<RawDealListItem[]>('/api/deals/agent/bookings/')
  return Array.isArray(result) ? result.map(mapDealListItem) : []
}

export async function getAgentDealById(dealId: number): Promise<DealDetail> {
  const result = await requestJson<RawDealDetail>(`/api/deals/agent/bookings/${dealId}/`)
  return mapDealDetail(result)
}

export async function getOwnerDeals(): Promise<DealListItem[]> {
  const result = await requestJson<RawDealListItem[]>('/api/deals/owner/deals/')
  return Array.isArray(result) ? result.map(mapDealListItem) : []
}

export async function getOwnerDealById(dealId: number): Promise<DealDetail> {
  const result = await requestJson<RawDealDetail>(`/api/deals/owner/deals/${dealId}/`)
  return mapDealDetail(result)
}

export async function ownerConfirmDeal(dealId: number): Promise<{ message: string }> {
  return requestJson<{ message: string }>(`/api/deals/owner/deals/${dealId}/confirm/`, { method: 'POST' })
}

export async function ownerRejectDeal(dealId: number, comment = ''): Promise<{ message: string }> {
  return requestJson<{ message: string }>(`/api/deals/owner/deals/${dealId}/reject/`, {
    method: 'POST',
    body: JSON.stringify({ comment }),
  })
}
