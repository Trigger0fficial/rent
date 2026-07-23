export type MapCoordinates = {
  lat: number
  lon: number
}

const COORD_PAIR_RE =
  /^\s*(-?\d+(?:[.,]\d+)?)\s*[,;\s/|]+\s*(-?\d+(?:[.,]\d+)?)\s*$/
const LABELED_COORD_RE =
  /(?:lat|latitude|широта|ш)\s*[:=]?\s*(-?\d+(?:[.,]\d+)?).{0,24}?(?:lon|lng|long|longitude|долгота|д)\s*[:=]?\s*(-?\d+(?:[.,]\d+)?)/i
const MAPS_AT_RE = /@(-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?)/
const MAPS_QUERY_RE = /[?&](?:q|ll)=(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)/i

function toNumber(value: string): number {
  return Number(value.trim().replace(',', '.'))
}

function isValidCoordinates(lat: number, lon: number): boolean {
  return Number.isFinite(lat) && Number.isFinite(lon) && Math.abs(lat) <= 90 && Math.abs(lon) <= 180
}

export function parseMapCoordinates(input: string): MapCoordinates | null {
  const raw = input.trim()
  if (!raw) return null

  const mapsAt = raw.match(MAPS_AT_RE)
  if (mapsAt) {
    const lat = toNumber(mapsAt[1])
    const lon = toNumber(mapsAt[2])
    if (isValidCoordinates(lat, lon)) return { lat, lon }
  }

  const mapsQuery = raw.match(MAPS_QUERY_RE)
  if (mapsQuery) {
    const lat = toNumber(mapsQuery[1])
    const lon = toNumber(mapsQuery[2])
    if (isValidCoordinates(lat, lon)) return { lat, lon }
  }

  const labeled = raw.match(LABELED_COORD_RE)
  if (labeled) {
    const lat = toNumber(labeled[1])
    const lon = toNumber(labeled[2])
    if (isValidCoordinates(lat, lon)) return { lat, lon }
  }

  const pair = raw.match(COORD_PAIR_RE)
  if (pair) {
    const lat = toNumber(pair[1])
    const lon = toNumber(pair[2])
    if (isValidCoordinates(lat, lon)) return { lat, lon }
  }

  return null
}

export function formatMapCoordinates(lat: number, lon: number, digits = 6): string {
  return `${lat.toFixed(digits)}, ${lon.toFixed(digits)}`
}

/** Центр Москвы (Красная площадь) — стартовая точка всех карт */
export const MOSCOW_MAP_CENTER = {
  lat: 55.751244,
  lon: 37.618423,
  address: 'Москва, Россия',
} as const

export const MOSCOW_MAP_ZOOM = 11

/** Carto tiles on OSM data — without openstreetmap.org watermark/flag */
export const MAP_TILE_URL = 'https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png'
export const MAP_TILE_ATTRIBUTION = '&copy; OpenStreetMap, &copy; CARTO'
export const MAP_TILE_OPTIONS = {
  maxZoom: 20,
  subdomains: 'abcd',
  attribution: MAP_TILE_ATTRIBUTION,
} as const

export function createMapTileLayer(leaflet: typeof import('leaflet')) {
  return leaflet.tileLayer(MAP_TILE_URL, { ...MAP_TILE_OPTIONS })
}
