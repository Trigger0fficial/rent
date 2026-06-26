<template>
  <div class="form-card">
    <button v-if="showBack" type="button" class="form-card__back" @click="emit('back')">← Назад</button>
    <h1 v-if="title" class="form-card__title">{{ title }}</h1>
    <p v-if="subtitle" class="form-card__subtitle">{{ subtitle }}</p>
    <div v-if="steps && steps > 1" class="form-card__steps">
      <span
        v-for="n in steps"
        :key="n"
        class="form-card__step"
        :class="{ 'form-card__step--active': n === currentStep, 'form-card__step--done': n < (currentStep || 0) }"
      />
    </div>
    <div class="form-card__body">
      <slot />
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  title?: string
  subtitle?: string
  showBack?: boolean
  steps?: number
  currentStep?: number
}>()

const emit = defineEmits<{ back: [] }>()
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.form-card {
  width: 100%;
  max-width: 480px;
  margin: 0 auto;
  background: #fff;
  border-radius: t.$radius-xl;
  box-shadow: t.$shadow-card;
  padding: 36px 32px;
  overflow: visible;

  @media (max-width: 520px) {
    padding: 28px 20px;
  }

  &__back {
    border: none;
    background: none;
    padding: 0;
    margin-bottom: 20px;
    font-family: t.$font-body;
    font-size: 14px;
    color: t.$color-primary;
  }

  &__title {
    margin: 0 0 8px;
    font-family: t.$font-heading;
    font-weight: 600;
    font-size: 28px;
    line-height: 34px;
    color: t.$color-text;
  }

  &__subtitle {
    margin: 0 0 28px;
    font-family: t.$font-body;
    font-size: 15px;
    line-height: 22px;
    color: t.$color-text-secondary;
  }

  &__steps {
    display: flex;
    gap: 8px;
    margin-bottom: 28px;
  }

  &__step {
    flex: 1;
    height: 4px;
    border-radius: 4px;
    background: #ececec;
    transition: background 0.3s;

    &--active,
    &--done {
      background: t.$color-primary;
    }
  }

  &__body {
    width: 100%;
    overflow: visible;
  }
}
</style>
