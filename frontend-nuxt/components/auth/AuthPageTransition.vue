<template>
  <Transition name="auth-slide" mode="out-in">
    <div :key="transitionKey" class="auth-page-transition">
      <slot />
    </div>
  </Transition>
</template>

<script setup lang="ts">
defineProps<{
  transitionKey: string | number
}>()
</script>

<style scoped lang="scss">
.auth-page-transition {
  width: 100%;
  display: flex;
  justify-content: center;
}

.auth-slide-enter-active,
.auth-slide-leave-active {
  transition: opacity 0.28s ease, transform 0.28s ease;
}

.auth-slide-enter-from {
  opacity: 0;
  transform: translateX(20px);
}

.auth-slide-leave-to {
  opacity: 0;
  transform: translateX(-20px);
}
</style>
