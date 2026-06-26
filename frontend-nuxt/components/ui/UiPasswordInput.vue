<template>
  <div class="password-wrap">
    <input
      :id="id"
      class="input"
      :class="{ 'input--error': !!error }"
      :type="visible ? 'text' : 'password'"
      :value="modelValue"
      :placeholder="placeholder"
      :autocomplete="autocomplete"
      @input="emit('update:modelValue', ($event.target as HTMLInputElement).value)"
      @blur="emit('blur')"
      @keydown.enter="emit('enter')"
    >
    <button
      type="button"
      class="password-wrap__toggle"
      :aria-label="visible ? 'Скрыть пароль' : 'Показать пароль'"
      tabindex="-1"
      @click="visible = !visible"
    >
      <svg
        class="password-wrap__icon"
        :class="{ 'password-wrap__icon--hidden': !visible }"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="1.5"
        aria-hidden="true"
      >
        <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z" stroke-linecap="round" stroke-linejoin="round"/>
        <circle cx="12" cy="12" r="3"/>
      </svg>
      <svg
        class="password-wrap__icon"
        :class="{ 'password-wrap__icon--hidden': visible }"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="1.5"
        aria-hidden="true"
      >
        <path d="M3 3l18 18M10.58 10.58A3 3 0 0 0 12 15a3 3 0 0 0 2.42-4.42M9.88 4.24A10.94 10.94 0 0 1 12 4c6.5 0 10 7 10 7a18.45 18.45 0 0 1-4.06 5.94M6.1 6.1A18.5 18.5 0 0 0 2 12s3.5 7 10 7a10.8 10.8 0 0 0 5.06-1.24" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    </button>
  </div>
</template>

<script setup lang="ts">
const visible = ref(false)

defineProps<{
  id?: string
  modelValue: string
  placeholder?: string
  error?: string
  autocomplete?: string
}>()

const emit = defineEmits<{
  'update:modelValue': [value: string]
  blur: []
  enter: []
}>()
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.password-wrap {
  position: relative;

  .input {
    width: 100%;
    border: 1px solid t.$color-border;
    border-radius: t.$radius-md;
    padding: 13px 48px 13px 14px;
    font-family: t.$font-body;
    font-size: 16px;
    outline: none;
    transition: border-color 0.2s, box-shadow 0.2s;

    &::-ms-reveal,
    &::-ms-clear {
      display: none;
    }

    &:focus {
      border-color: t.$color-primary-hover;
      box-shadow: 0 0 0 3px rgba(2, 130, 83, 0.12);
    }

    &--error {
      border-color: t.$color-error;
    }
  }

  &__toggle {
    position: absolute;
    right: 10px;
    top: 50%;
    transform: translateY(-50%);
    display: flex;
    align-items: center;
    justify-content: center;
    width: 32px;
    height: 32px;
    border: none;
    border-radius: t.$radius-sm;
    background: none;
    color: t.$color-text-muted;
    padding: 0;
    transition: color 0.2s, background 0.2s;

    &:hover {
      color: t.$color-primary;
      background: #edf6f1;
    }
  }

  &__icon {
    position: absolute;
    width: 20px;
    height: 20px;
    transition: opacity 0.15s;

    &--hidden {
      opacity: 0;
      pointer-events: none;
    }
  }
}
</style>
