export function normalizeApiPath(path: string): string {
  const [pathname, query = ''] = path.split('?')
  const normalized = pathname.replace(/\/+$/, '') || '/'
  return query ? `${normalized}?${query}` : normalized
}
