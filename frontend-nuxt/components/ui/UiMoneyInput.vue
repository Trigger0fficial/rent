<template>
  <input
    :id="id"
    class="input"
    :class="{ 'input--error': !!error }"
    type="text"
    inputmode="numeric"
    :value="displayValue"
    :placeholder="placeholder"
    :maxlength="maxLength"
    @input="onInput"
    @blur="emit('blur')"
  >
</template>

<script setup lang="ts">
const props = withDefaults(defineProps<{
  id?: string
  modelValue: string
  error?: string
  placeholder?: string
  maxLength?: number
}>(), {
  placeholder: '1 000',
  maxLength: 15,
})

const emit = defineEmits<{
  'update:modelValue': [value: string]
  blur: []
}>()

const displayValue = computed(() => formatMoney(props.modelValue))

function formatMoney(value: string): string {
  const digits = value.replace(/\D/g, '')
  if (!digits) return ''
  return digits.replace(/\B(?=(\d{3})+(?!\d))/g, ' ')
}

function onInput(event: Event) {
  const target = event.target as HTMLInputElement
  const digits = target.value.replace(/\D/g, '').slice(0, props.maxLength)
  emit('update:modelValue', digits)
  target.value = formatMoney(digits)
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
  color: t.$color-text;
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
}
</style>
