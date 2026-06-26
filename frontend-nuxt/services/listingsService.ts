import { getAuthToken } from '~/services/authService'
import type {
  AgentBookingListing,
  BranchPayload,
  CategoryPayload,
  GeoSuggestion,
  ListingCreatePayload,
  ListingDetail,
  ListingItem,
  UploadProgressEvent,
} from '~/types/listings'

type RawBranch = {
  id: number
  name: string
  city: string
  address: string
  timezone: string
  latitude: string | null
  longitude: string | null
  work_schedule: Record<string, unknown>
  is_active: boolean
}

type RawCategory = {
  id: number
  code: string
  name: string
  description: string
  is_active: boolean
}

type RawListingItem = {
  id: number
  slug: string
  title: string
  kind: ListingItem['kind']
  status: ListingItem['status']
  branch_label: string
  category_label: string
  price_per_day: string
  photos?: string[]
  active_orders_count?: number
  pending_orders_count?: number
  created_at: string
}

type RawListingDetail = RawListingItem & {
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

type RawAgentBookingListing = RawListingItem & {
  booking_address: string
  min_stay_nights: number
  price_from: number
  latitude: string | null
  longitude: string | null
  main_photo: string
}

type RawUploadResponse = {
  url: string
  name: string
  upload_id: string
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

async function requestJson<T>(path: string, options: RequestInit = {}, withAuth = true): Promise<T> {
  const config = useRuntimeConfig()
  const headers = new Headers(options.headers || {})
  if (!headers.has('Content-Type')) headers.set('Content-Type', 'application/json')

  if (withAuth) {
    const token = getAuthToken()
    if (!token) throw new Error('Сессия истекла. Выполните вход снова.')
    headers.set('Authorization', `Bearer ${token}`)
  }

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

async function requestForm<T>(path: string, body: FormData): Promise<T> {
  const config = useRuntimeConfig()
  const token = getAuthToken()
  if (!token) throw new Error('Сессия истекла. Выполните вход снова.')

  const response = await fetch(`${config.public.apiBase}${normalizeApiPath(path)}`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}` },
    body,
  })
  if (!response.ok) {
    const errorBody = await response.json().catch(() => ({}))
    throw new Error(parseApiError(errorBody))
  }
  return response.json() as Promise<T>
}

function mapBranch(raw: RawBranch) {
  return {
    id: raw.id,
    name: raw.name,
    city: raw.city,
    address: raw.address,
    timezone: raw.timezone,
    latitude: raw.latitude ?? '',
    longitude: raw.longitude ?? '',
    workSchedule: raw.work_schedule || {},
    isActive: raw.is_active,
  }
}

function mapCategory(raw: RawCategory) {
  return {
    id: raw.id,
    code: raw.code,
    name: raw.name,
    description: raw.description,
    isActive: raw.is_active,
  }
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

function mapListingItem(raw: RawListingItem, apiBase: string): ListingItem {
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
          .filter((item): item is string => typeof item === 'string' && !!item.trim())
          .map((item) => normalizeMediaUrl(item, apiBase))
      : [],
    activeOrdersCount: Number(raw.active_orders_count || 0),
    pendingOrdersCount: Number(raw.pending_orders_count || 0),
    createdAt: raw.created_at,
  }
}

function mapAgentBookingListing(raw: RawAgentBookingListing, apiBase: string): AgentBookingListing {
  const base = mapListingItem(raw, apiBase)
  const fallbackPhoto = raw.main_photo || base.photos[0] || ''

  return {
    ...base,
    bookingAddress: raw.booking_address || '',
    minStayNights: Number(raw.min_stay_nights) > 0 ? Number(raw.min_stay_nights) : 1,
    priceFrom: Number(raw.price_from) > 0 ? Number(raw.price_from) : 0,
    latitude: raw.latitude ?? '',
    longitude: raw.longitude ?? '',
    mainPhoto: normalizeMediaUrl(fallbackPhoto, apiBase),
  }
}

export async function getOwnerBranches() {
  const items = await requestJson<RawBranch[]>('/api/organizations/owner/branches/')
  return items.map(mapBranch)
}

export async function createOwnerBranch(payload: BranchPayload) {
  const body = {
    name: payload.name,
    city: payload.city,
    address: payload.address,
    timezone: payload.timezone,
    latitude: payload.latitude || null,
    longitude: payload.longitude || null,
    work_schedule: payload.workSchedule || {},
    is_active: payload.isActive,
  }
  const item = await requestJson<RawBranch>('/api/organizations/owner/branches/', {
    method: 'POST',
    body: JSON.stringify(body),
  })
  return mapBranch(item)
}

export async function searchOwnerGeo(query: string) {
  return requestJson<GeoSuggestion[]>(
    `/api/organizations/owner/geo/search/?q=${encodeURIComponent(query)}`,
  )
}

export async function reverseOwnerGeo(lat: string, lon: string) {
  return requestJson<GeoSuggestion>(
    `/api/organizations/owner/geo/reverse/?lat=${encodeURIComponent(lat)}&lon=${encodeURIComponent(lon)}`,
  )
}

export async function searchAgentGeo(query: string) {
  return requestJson<GeoSuggestion[]>(
    `/api/organizations/agent/geo/search/?q=${encodeURIComponent(query)}`,
  )
}

export async function getOwnerCategories() {
  const items = await requestJson<RawCategory[]>('/api/listings/owner/categories/')
  return items.map(mapCategory)
}

export async function createOwnerCategory(payload: CategoryPayload) {
  const item = await requestJson<RawCategory>('/api/listings/owner/categories/', {
    method: 'POST',
    body: JSON.stringify({
      code: payload.code,
      name: payload.name,
      description: payload.description,
      is_active: payload.isActive,
    }),
  })
  return mapCategory(item)
}

export async function getOwnerListings() {
  const config = useRuntimeConfig()
  const items = await requestJson<RawListingItem[]>('/api/listings/owner/')
  return items.map((item) => mapListingItem(item, config.public.apiBase))
}

export async function getAgentBookingListings() {
  const config = useRuntimeConfig()
  const items = await requestJson<RawAgentBookingListing[]>('/api/listings/agent/bookings/')
  return items.map((item) => mapAgentBookingListing(item, config.public.apiBase))
}

export async function getOwnerListingBySlug(slug: string): Promise<ListingDetail> {
  const config = useRuntimeConfig()
  const item = await requestJson<RawListingDetail>(`/api/listings/owner/${encodeURIComponent(slug)}/`)
  return {
    ...mapListingItem(item, config.public.apiBase),
    description: item.description || '',
    branchId: item.branch_id,
    categoryId: item.category_id,
    branchInfo: item.branch_info
      ? {
          name: item.branch_info.name || '',
          city: item.branch_info.city || '',
          address: item.branch_info.address || '',
          timezone: item.branch_info.timezone || '',
        }
      : undefined,
    details: item.details
      ? {
          bookingAddress: item.details.booking_address || '',
          minDuration: {
            value: item.details.min_duration?.value ?? null,
            unit: item.details.min_duration?.unit || '',
            minutes: item.details.min_duration?.minutes ?? null,
          },
          maxDuration: {
            value: item.details.max_duration?.value ?? null,
            unit: item.details.max_duration?.unit || '',
            minutes: item.details.max_duration?.minutes ?? null,
          },
          bookingStepMinutes: item.details.booking_step_minutes ?? null,
          licenseRequired: Boolean(item.details.license_required),
          allYearSeason: item.details.all_year_season !== false,
          seasonStart: item.details.season_start || null,
          seasonEnd: item.details.season_end || null,
          pricePerDay: item.details.price_per_day || '',
          securityDeposit: item.details.security_deposit || '',
          usageRules: item.details.usage_rules || '',
          statusAction: item.details.status_action || '',
          previewPhotos: Array.isArray(item.details.preview_photos)
            ? item.details.preview_photos
                .filter((entry): entry is string => typeof entry === 'string' && !!entry.trim())
                .map((entry) => normalizeMediaUrl(entry, config.public.apiBase))
            : [],
          detailPhotos: Array.isArray(item.details.detail_photos)
            ? item.details.detail_photos
                .filter((entry): entry is string => typeof entry === 'string' && !!entry.trim())
                .map((entry) => normalizeMediaUrl(entry, config.public.apiBase))
            : [],
          usePreviewForDetails: item.details.use_preview_for_details !== false,
          yacht: item.details.yacht
            ? {
                marina: item.details.yacht.marina || '',
                yachtName: item.details.yacht.yacht_name || '',
                registrationNumber: item.details.yacht.registration_number || '',
                lengthFt: item.details.yacht.length_ft || '',
                capacity: item.details.yacht.capacity ?? null,
                cabins: item.details.yacht.cabins ?? null,
                requiresCaptain: Boolean(item.details.yacht.requires_captain),
                crewIncluded: Boolean(item.details.yacht.crew_included),
              }
            : null,
          apartment: item.details.apartment
            ? {
                address: item.details.apartment.address || '',
                floor: item.details.apartment.floor ?? null,
                rooms: item.details.apartment.rooms ?? null,
                areaSqm: item.details.apartment.area_sqm || '',
              }
            : null,
        }
      : undefined,
  }
}

export async function updateOwnerListingBySlug(slug: string, payload: ListingCreatePayload) {
  const yachtPayload = payload.yacht
    ? {
        marina: payload.yacht.marina,
        yacht_name: payload.yacht.yachtName,
        registration_number: payload.yacht.registrationNumber,
        length_ft: payload.yacht.lengthFt,
        capacity: payload.yacht.capacity,
        cabins: payload.yacht.cabins,
        requires_captain: payload.yacht.requiresCaptain,
        crew_included: payload.yacht.crewIncluded,
      }
    : undefined
  const apartmentPayload = payload.apartment
    ? {
        address: payload.apartment.address,
        floor: payload.apartment.floor,
        rooms: payload.apartment.rooms,
        area_sqm: payload.apartment.areaSqm,
      }
    : undefined

  return requestJson<{ id: number; slug: string; message: string }>(`/api/listings/owner/${encodeURIComponent(slug)}/`, {
    method: 'PUT',
    body: JSON.stringify({
      kind: payload.kind,
      title: payload.title,
      description: payload.description,
      branch_id: payload.branchId,
      category_id: payload.categoryId,
      preview_photos: payload.previewPhotos,
      detail_photos: payload.detailPhotos,
      use_preview_for_details: payload.usePreviewForDetails,
      min_duration_value: payload.minDurationValue,
      min_duration_unit: payload.minDurationUnit,
      max_duration_value: payload.maxDurationValue,
      max_duration_unit: payload.maxDurationUnit,
      booking_step_minutes: payload.bookingStepMinutes,
      booking_address: payload.bookingAddress,
      license_required: payload.licenseRequired,
      all_year_season: payload.allYearSeason,
      season_start: payload.seasonStart || null,
      season_end: payload.seasonEnd || null,
      yacht: yachtPayload,
      apartment: apartmentPayload,
      price_per_day: payload.pricePerDay.replace(/\s+/g, ''),
      security_deposit: payload.securityDeposit.replace(/\s+/g, ''),
      usage_rules: payload.usageRules,
      status_action: payload.statusAction,
    }),
  })
}

export async function deleteOwnerListingBySlug(slug: string) {
  await requestJson<void>(`/api/listings/owner/${encodeURIComponent(slug)}/`, {
    method: 'DELETE',
  })
}

export async function createOwnerListing(payload: ListingCreatePayload) {
  const yachtPayload = payload.yacht
    ? {
        marina: payload.yacht.marina,
        yacht_name: payload.yacht.yachtName,
        registration_number: payload.yacht.registrationNumber,
        length_ft: payload.yacht.lengthFt,
        capacity: payload.yacht.capacity,
        cabins: payload.yacht.cabins,
        requires_captain: payload.yacht.requiresCaptain,
        crew_included: payload.yacht.crewIncluded,
      }
    : undefined
  const apartmentPayload = payload.apartment
    ? {
        address: payload.apartment.address,
        floor: payload.apartment.floor,
        rooms: payload.apartment.rooms,
        area_sqm: payload.apartment.areaSqm,
      }
    : undefined

  return requestJson<{ id: number; message: string }>('/api/listings/owner/create/', {
    method: 'POST',
    body: JSON.stringify({
      kind: payload.kind,
      title: payload.title,
      description: payload.description,
      branch_id: payload.branchId,
      category_id: payload.categoryId,
      preview_photos: payload.previewPhotos,
      detail_photos: payload.detailPhotos,
      use_preview_for_details: payload.usePreviewForDetails,
      min_duration_value: payload.minDurationValue,
      min_duration_unit: payload.minDurationUnit,
      max_duration_value: payload.maxDurationValue,
      max_duration_unit: payload.maxDurationUnit,
      booking_step_minutes: payload.bookingStepMinutes,
      booking_address: payload.bookingAddress,
      license_required: payload.licenseRequired,
      all_year_season: payload.allYearSeason,
      season_start: payload.seasonStart || null,
      season_end: payload.seasonEnd || null,
      yacht: yachtPayload,
      apartment: apartmentPayload,
      price_per_day: payload.pricePerDay.replace(/\s+/g, ''),
      security_deposit: payload.securityDeposit.replace(/\s+/g, ''),
      usage_rules: payload.usageRules,
      status_action: payload.statusAction,
    }),
  })
}

export async function uploadListingImage(file: File, uploadId: string, bucket: 'preview' | 'detail') {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('upload_id', uploadId)
  formData.append('bucket', bucket)
  return requestForm<RawUploadResponse>('/api/listings/uploads/image/', formData)
}

export function subscribeUploadProgress(uploadId: string, onProgress: (event: UploadProgressEvent) => void) {
  const config = useRuntimeConfig()
  const token = getAuthToken()
  if (!token) throw new Error('Сессия истекла. Выполните вход снова.')

  const url = `${config.public.apiBase}${normalizeApiPath(`/api/listings/uploads/progress/${encodeURIComponent(uploadId)}/?token=${encodeURIComponent(token)}`)}`
  const source = new EventSource(url)

  source.onmessage = (message) => {
    try {
      const payload = JSON.parse(message.data) as UploadProgressEvent
      onProgress(payload)
      if (payload.state === 'done' || payload.state === 'error') {
        source.close()
      }
    } catch {
      onProgress({ percent: 0, state: 'error' })
      source.close()
    }
  }

  source.onerror = () => {
    onProgress({ percent: 0, state: 'error' })
    source.close()
  }

  return () => source.close()
}
