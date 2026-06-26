<template>
  <Transition name="auth-step" mode="out-in">
    <div :key="stepKey" class="auth-step">
      <slot />
    </div>
  </Transition>
</template>

<script setup lang="ts">
defineProps<{
  stepKey: string | number
}>()
</script>

<style scoped lang="scss">
.auth-step {
  width: 100%;

  :slotted(*) {
    width: 100%;
  }
}

.auth-step-enter-active,
.auth-step-leave-active {
  transition: opacity 0.28s ease, transform 0.28s ease;
}

.auth-step-enter-from {
  opacity: 0;
  transform: translateX(20px);
}

.auth-step-leave-to {
  opacity: 0;
  transform: translateX(-20px);
}
</style>
