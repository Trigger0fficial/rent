<template>
  <input
    :id="id"
    class="input"
    :class="{ 'input--error': !!error }"
    type="text"
    inputmode="numeric"
    :value="modelValue"
    :placeholder="placeholder"
    :maxlength="maxLength"
    @input="onInput"
  >
</template>

<script setup lang="ts">
const props = defineProps<{
  id?: string
  modelValue: string
  maxLength: number
  placeholder?: string
  error?: string
}>()

const emit = defineEmits<{ 'update:modelValue': [value: string] }>()

function onInput(e: Event) {
  const raw = (e.target as HTMLInputElement).value.replace(/\D/g, '').slice(0, props.maxLength)
  emit('update:modelValue', raw)
  ;(e.target as HTMLInputElement).value = raw
}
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
  outline: none;

  &:focus {
    border-color: t.$color-primary-hover;
    box-shadow: 0 0 0 3px rgba(2, 130, 83, 0.12);
  }

  &--error {
    border-color: t.$color-error;
  }
}
</style>
