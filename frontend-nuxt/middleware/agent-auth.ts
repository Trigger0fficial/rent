import { clearAuthSession, getAuthRole, getAuthToken } from '~/services/authService'

export default defineNuxtRouteMiddleware(() => {
  const token = getAuthToken()
  const role = getAuthRole()

  if (!token || role !== 'agent') {
    clearAuthSession()
    return navigateTo('/auth/login')
  }
})
