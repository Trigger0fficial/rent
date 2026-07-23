<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="open" class="modal-overlay" @click.self="close">
        <div class="modal-box" role="dialog" aria-modal="true">
          <div class="modal-box__icon">✓</div>
          <h3 class="modal-box__title">{{ title }}</h3>
          <p class="modal-box__text">{{ text }}</p>
          <button type="button" class="modal-box__btn" @click="close">Отлично</button>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
const open = defineModel<boolean>({ default: false })
const emit = defineEmits<{ close: [] }>()

withDefaults(
  defineProps<{
    title?: string
    text?: string
  }>(),
  {
    title: 'Авторизация успешна',
    text: 'Скоро вы попадёте в личный кабинет. Пока это заглушка.',
  },
)

function close() {
  open.value = false
  emit('close')
}
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 5000;
  background: rgba(0, 0, 0, 0.45);
  display: grid;
  place-items: center;
  padding: 24px;
}

.modal-box {
  width: 100%;
  max-width: 400px;
  background: #fff;
  border-radius: t.$radius-xl;
  padding: 36px 28px;
  text-align: center;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.18);

  &__icon {
    width: 72px;
    height: 72px;
    margin: 0 auto 20px;
    border-radius: 50%;
    background: t.$color-success-bg;
    color: t.$color-primary;
    font-size: 36px;
    font-weight: 700;
    display: grid;
    place-items: center;
    font-family: t.$font-heading;
  }

  &__title {
    margin: 0 0 10px;
    font-family: t.$font-heading;
    font-size: 24px;
    font-weight: 600;
    color: t.$color-text;
  }

  &__text {
    margin: 0 0 28px;
    font-family: t.$font-body;
    font-size: 15px;
    line-height: 22px;
    color: t.$color-text-secondary;
  }

  &__btn {
    width: 100%;
    border: none;
    border-radius: t.$radius-md;
    padding: 14px 24px;
    background: t.$color-primary;
    color: #fff;
    font-family: t.$font-heading;
    font-weight: 600;
    font-size: 16px;
    transition: background 0.2s;

    &:hover {
      background: t.$color-primary-hover;
    }
  }
}

.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.2s ease;
}

.modal-enter-active .modal-box,
.modal-leave-active .modal-box {
  transition: transform 0.2s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-from .modal-box,
.modal-leave-to .modal-box {
  transform: scale(0.95) translateY(8px);
}
</style>
