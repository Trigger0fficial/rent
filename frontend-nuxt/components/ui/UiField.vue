<template>
  <div class="field">
    <label v-if="label" class="field__label" :for="id">
      {{ label }}
      <span v-if="required" class="field__req">*</span>
    </label>
    <slot />
    <p v-if="error" class="field__error">{{ error }}</p>
    <p v-else-if="hint" class="field__hint">{{ hint }}</p>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  id?: string
  label?: string
  required?: boolean
  error?: string
  hint?: string
}>()
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.field {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 18px;

  &__label {
    font-family: t.$font-heading;
    font-weight: 500;
    font-size: 15px;
    color: t.$color-text;
  }

  &__req {
    color: t.$color-error;
  }

  &__error {
    margin: 0;
    font-size: 13px;
    color: t.$color-error;
  }

  &__hint {
    margin: 0;
    font-size: 13px;
    color: t.$color-text-muted;
  }
}
</style>
