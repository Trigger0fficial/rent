<template>
  <div
    class="auth-submit"
    :class="{ 'auth-submit--hint': showHint }"
  >
    <button
      type="button"
      class="auth-submit__btn"
      :disabled="disabled || loading"
      @click="$emit('click')"
    >
      <span v-if="loading" class="auth-submit__spinner" aria-hidden="true" />
      {{ loading ? 'Загрузка...' : label }}
    </button>
    <p v-if="showHint" class="auth-submit__hint" role="tooltip">
      {{ hint }}
    </p>
  </div>
</template>

<script setup lang="ts">
const props = defineProps<{
  label: string
  loading?: boolean
  disabled?: boolean
  hint?: string
}>()

defineEmits<{ click: [] }>()

const showHint = computed(() => !!(props.disabled && !props.loading && props.hint))
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.auth-submit {
  position: relative;
  width: 100%;

  &__btn {
    display: block;
    width: 100%;
    min-height: 52px;
    padding: 14px 24px;
    border: none;
    border-radius: t.$radius-md;
    background: t.$color-primary;
    color: #ffffff;
    font-family: t.$font-heading;
    font-size: 16px;
    font-weight: 600;
    line-height: 1.2;
    cursor: pointer;
    transition: background 0.2s ease;

    &:hover:not(:disabled) {
      background: t.$color-primary-hover;
    }

    &:disabled {
      background: #9bb8ad;
      color: #ffffff;
      cursor: not-allowed;
    }
  }

  &__spinner {
    display: inline-block;
    width: 16px;
    height: 16px;
    margin-right: 8px;
    vertical-align: middle;
    border: 2px solid rgba(255, 255, 255, 0.35);
    border-top-color: #fff;
    border-radius: 50%;
    animation: auth-submit-spin 0.7s linear infinite;
  }

  &__hint {
    position: absolute;
    left: 50%;
    bottom: calc(100% + 10px);
    transform: translateX(-50%);
    margin: 0;
    padding: 10px 14px;
    max-width: 320px;
    width: max-content;
    border-radius: t.$radius-md;
    background: t.$color-text;
    color: #fff;
    font-family: t.$font-body;
    font-size: 13px;
    line-height: 18px;
    text-align: center;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.18);
    opacity: 0;
    visibility: hidden;
    pointer-events: none;
    transition: opacity 0.2s, visibility 0.2s;
    z-index: 5;
  }

  &--hint:hover &__hint {
    opacity: 1;
    visibility: visible;
  }
}

@keyframes auth-submit-spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
