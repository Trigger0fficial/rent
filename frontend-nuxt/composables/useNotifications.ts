export type NotificationType = 'success' | 'error' | 'info' | 'warning'

export interface AppNotification {
  id: number
  message: string
  type: NotificationType
  duration: number
}

const notifications = ref<AppNotification[]>([])
let counter = 0

export function useNotifications() {
  function push(message: string, type: NotificationType = 'info', duration = 4000) {
    const id = ++counter
    notifications.value.push({ id, message, type, duration })

    if (duration > 0) {
      window.setTimeout(() => remove(id), duration)
    }
  }

  function remove(id: number) {
    notifications.value = notifications.value.filter((item) => item.id !== id)
  }

  return {
    notifications,
    push,
    remove,
  }
}
