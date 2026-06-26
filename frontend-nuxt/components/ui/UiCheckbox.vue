<template>
  <label class="checkbox" :class="{ 'checkbox--error': !!error }">
    <input type="checkbox" class="checkbox__input" :checked="modelValue" @change="onChange">
    <span class="checkbox__box" />
    <span class="checkbox__text"><slot /></span>
  </label>
</template>

<script setup lang="ts">
defineProps<{ modelValue: boolean; error?: string }>()
const emit = defineEmits<{ 'update:modelValue': [value: boolean] }>()

function onChange(e: Event) {
  emit('update:modelValue', (e.target as HTMLInputElement).checked)
}
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.checkbox {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  cursor: pointer;

  &__input {
    position: absolute;
    opacity: 0;
    pointer-events: none;
  }

  &__box {
    width: 20px;
    height: 20px;
    flex-shrink: 0;
    margin-top: 2px;
    border: 2px solid t.$color-border;
    border-radius: 6px;
    background: #fff;
    transition: all 0.2s;
    position: relative;

    &::after {
      content: '';
      position: absolute;
      left: 5px;
      top: 2px;
      width: 6px;
      height: 10px;
      border: solid #fff;
      border-width: 0 2px 2px 0;
      transform: rotate(45deg) scale(0);
      transition: transform 0.15s;
    }
  }

  &__input:checked + &__box {
    background: t.$color-primary-hover;
    border-color: t.$color-primary-hover;

    &::after {
      transform: rotate(45deg) scale(1);
    }
  }

  &__text {
    font-family: t.$font-body;
    font-size: 14px;
    line-height: 20px;
    color: t.$color-text;

    :deep(a) {
      color: t.$color-primary-hover;
      text-decoration: underline;
    }
  }

  &--error .checkbox__box {
    border-color: t.$color-error;
  }
}
</style>
