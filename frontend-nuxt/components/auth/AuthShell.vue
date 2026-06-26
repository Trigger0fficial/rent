<template>
  <div class="auth-shell">
    <div class="notifications-container">
      <NotificationToast
        v-for="item in notifications"
        :key="item.id"
        :message="item.message"
        :type="item.type"
        @close="remove(item.id)"
      />
    </div>

    <main class="auth-shell__main">
      <div class="auth-shell__center">
        <slot />
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
const { notifications, remove } = useNotifications()
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.auth-shell {
  min-height: 100vh;
  background: t.$color-bg;
  display: flex;
  flex-direction: column;

  &__main {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 40px 24px;
    overflow-y: auto;
  }

  &__center {
    width: 100%;
    max-width: 920px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    align-items: center;
  }
}

.notifications-container {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 4000;
  display: flex;
  flex-direction: column;
  gap: 10px;
  max-width: 360px;
}
</style>
