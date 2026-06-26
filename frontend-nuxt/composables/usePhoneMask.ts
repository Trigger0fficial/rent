export function usePhoneMask() {
  function digitsOnly(value: string): string {
    return value.replace(/\D/g, '')
  }

  function normalizePhone(value: string): string {
    let digits = digitsOnly(value)

    if (!digits.startsWith('7') && digits.length > 0) {
      digits = `7${digits}`
    }

    return digits.slice(0, 11)
  }

  function formatPhone(value: string): string {
    const digits = normalizePhone(value)

    if (!digits) {
      return '+7'
    }

    const parts = [
      digits.slice(0, 1),
      digits.slice(1, 4),
      digits.slice(4, 7),
      digits.slice(7, 9),
      digits.slice(9, 11),
    ]

    let result = `+${parts[0]}`
    if (parts[1]) result += ` (${parts[1]}`
    if (parts[1]?.length === 3) result += ')'
    if (parts[2]) result += ` ${parts[2]}`
    if (parts[3]) result += `-${parts[3]}`
    if (parts[4]) result += `-${parts[4]}`

    return result
  }

  function isValidPhone(value: string): boolean {
    return normalizePhone(value).length === 11
  }

  return {
    formatPhone,
    normalizePhone,
    isValidPhone,
  }
}
