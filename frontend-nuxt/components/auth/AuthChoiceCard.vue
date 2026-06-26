<template>
  <button
    type="button"
    class="choice-card"
    :class="{ 'choice-card--active': active }"
    @click="emit('select')"
  >
    <div class="choice-card__icon-wrap">
      <slot name="icon" />
    </div>
    <h2 class="choice-card__title">{{ title }}</h2>
    <p class="choice-card__description">{{ description }}</p>
  </button>
</template>

<script setup lang="ts">
defineProps<{
  title: string
  description: string
  active?: boolean
}>()

const emit = defineEmits<{
  select: []
}>()
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.choice-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 16px;
  width: 100%;
  min-height: 280px;
  padding: 40px 32px;
  border: 2px solid transparent;
  border-radius: t.$radius-xl;
  background: t.$color-white;
  box-shadow: t.$shadow-card;
  transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;

  &:hover {
    transform: translateY(-4px);
    box-shadow: t.$shadow-card-hover;
    border-color: rgba(2, 130, 83, 0.35);
  }

  &--active {
    border-color: t.$color-primary;
    background: #f4faf7;
  }

  &__icon-wrap {
    width: 88px;
    height: 88px;
    border-radius: 20px;
    background: #edf6f1;
    display: grid;
    place-items: center;
    color: t.$color-primary;
    transition: background 0.25s ease, color 0.25s ease;

    :deep(svg) {
      width: 44px;
      height: 44px;
    }
  }

  &:hover &__icon-wrap {
    background: t.$color-primary;
    color: #fff;
  }

  &__title {
    margin: 0;
    font-family: t.$font-heading;
    font-weight: 600;
    font-size: 22px;
    line-height: 28px;
    color: t.$color-text;
  }

  &__description {
    margin: 0;
    font-family: t.$font-body;
    font-size: 15px;
    line-height: 22px;
    color: t.$color-text-secondary;
    max-width: 280px;
  }
}
</style>
