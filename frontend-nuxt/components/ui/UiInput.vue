<template>
  <input
    :id="id"
    class="input"
    :class="{ 'input--error': !!error }"
    :type="type"
    :value="modelValue"
    :placeholder="placeholder"
    :disabled="disabled"
    :autocomplete="autocomplete"
    :inputmode="inputmode"
    @input="emit('update:modelValue', ($event.target as HTMLInputElement).value)"
    @blur="emit('blur')"
  >
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    id?: string
    modelValue: string
    type?: string
    placeholder?: string
    disabled?: boolean
    error?: string
    autocomplete?: string
    inputmode?: string
  }>(),
  { type: 'text' },
)

const emit = defineEmits<{
  'update:modelValue': [value: string]
  blur: []
}>()
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.input {
  width: 100%;
  border: 1px solid t.$color-border;
  border-radius: t.$radius-md;
  padding: 13px 14px;
  font-family: t.$font-body;
  font-size: 16px;
  color: t.$color-text;
  background: #fff;
  outline: none;
  transition: border-color 0.2s, box-shadow 0.2s;

  &::placeholder {
    color: t.$color-text-muted;
  }

  &:focus {
    border-color: t.$color-primary-hover;
    box-shadow: 0 0 0 3px rgba(2, 130, 83, 0.12);
  }

  &--error {
    border-color: t.$color-error;
  }

  &:disabled {
    background: #f5f5f5;
  }
}
</style>
