<template>
  <div class="toast" :class="`toast--${type}`">
    <span>{{ message }}</span>
    <button type="button" class="toast__close" @click="emit('close')">×</button>
  </div>
</template>

<script setup lang="ts">
import type { NotificationType } from '~/composables/useNotifications'

defineProps<{ message: string; type: NotificationType }>()
const emit = defineEmits<{ close: [] }>()
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.toast {
  display: flex;
  gap: 12px;
  align-items: flex-start;
  justify-content: space-between;
  padding: 14px 16px;
  border-radius: t.$radius-md;
  font-family: t.$font-body;
  font-size: 14px;
  box-shadow: t.$shadow-card;

  &--success { background: t.$color-success-bg; color: t.$color-primary; }
  &--error { background: t.$color-error-bg; color: t.$color-error; }
  &--info { background: #e7f6fe; color: t.$color-text; }
  &--warning { background: #fff4db; color: t.$color-text; }

  &__close {
    border: none;
    background: none;
    font-size: 20px;
    line-height: 1;
    cursor: pointer;
    color: inherit;
    padding: 0;
  }
}
</style>
