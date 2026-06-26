<template>
  <div class="checkbox-choice" :class="{ 'checkbox-choice--error': !!error }">
    <label
      v-for="opt in options"
      :key="opt.value"
      class="checkbox-choice__item"
      :class="{ 'checkbox-choice__item--active': modelValue === opt.value }"
      @click.prevent="select(opt.value)"
    >
      <input
        type="checkbox"
        class="checkbox-choice__input"
        :checked="modelValue === opt.value"
        tabindex="-1"
        readonly
      >
      <span class="checkbox-choice__box" />
      <span class="checkbox-choice__label">{{ opt.label }}</span>
    </label>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  modelValue: string
  options: { label: string; value: string }[]
  error?: string
}>()

const emit = defineEmits<{ 'update:modelValue': [value: string] }>()

function select(value: string) {
  emit('update:modelValue', value)
}
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.checkbox-choice {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;

  &--error .checkbox-choice__box {
    border-color: t.$color-error;
  }

  &__item {
    flex: 1;
    min-width: 140px;
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 12px 14px;
    border: 1px solid t.$color-border;
    border-radius: t.$radius-md;
    background: #fff;
    cursor: pointer;
    transition: border-color 0.2s, background 0.2s;

    &:hover {
      border-color: rgba(2, 130, 83, 0.4);
    }

    &--active {
      border-color: t.$color-primary-hover;
      background: #f4faf7;
    }
  }

  &__input {
    position: absolute;
    opacity: 0;
    pointer-events: none;
  }

  &__box {
    width: 20px;
    height: 20px;
    flex-shrink: 0;
    border: 2px solid t.$color-border;
    border-radius: 6px;
    background: #fff;
    position: relative;
    transition: all 0.2s;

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

  &__label {
    font-family: t.$font-body;
    font-size: 14px;
    line-height: 20px;
    color: t.$color-text;
  }
}
</style>
