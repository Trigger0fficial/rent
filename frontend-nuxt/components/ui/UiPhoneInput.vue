<template>
  <input
    :id="id"
    ref="inputEl"
    class="input"
    :class="{ 'input--error': !!error }"
    type="tel"
    inputmode="tel"
    autocomplete="tel"
    maxlength="18"
    :value="display"
    placeholder="+7 (___) ___-__-__"
    @input="onInput"
    @focus="onFocus"
    @blur="emit('blur')"
    @keydown="onKeydown"
    @paste="onPaste"
  >
</template>

<script setup lang="ts">
const { formatPhone, normalizePhone } = usePhoneMask()

const props = defineProps<{
  id?: string
  modelValue: string
  error?: string
}>()

const emit = defineEmits<{
  'update:modelValue': [value: string]
  blur: []
}>()

const inputEl = ref<HTMLInputElement | null>(null)

const display = computed(() => formatPhone(props.modelValue || '7'))

const onFocus = () => {
  if (!props.modelValue) emit('update:modelValue', '7')
}

const onInput = (e: Event) => {
  const input = e.target as HTMLInputElement
  const normalized = normalizePhone(input.value)
  emit('update:modelValue', normalized)
  const formatted = formatPhone(normalized)
  if (input.value !== formatted) {
    input.value = formatted
  }
}

const onKeydown = (e: KeyboardEvent) => {
  const key = e.key
  if (!key || key.length !== 1 || !/\d/.test(key)) return
  const digits = normalizePhone(props.modelValue || '7')
  if (digits.length >= 11) {
    e.preventDefault()
  }
}

const onPaste = (e: ClipboardEvent) => {
  e.preventDefault()
  const pasted = e.clipboardData?.getData('text') ?? ''
  const normalized = normalizePhone(pasted)
  emit('update:modelValue', normalized)
  if (inputEl.value) {
    inputEl.value.value = formatPhone(normalized)
  }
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
