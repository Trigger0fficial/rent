<template>
  <div ref="root" class="select">
    <button
      type="button"
      class="select__trigger"
      :class="{ 'select__trigger--open': isOpen, 'select__trigger--error': !!error, 'select__trigger--placeholder': !selected }"
      @click.stop="isOpen = !isOpen"
    >
      {{ selected?.label || placeholder }}
    </button>

    <div v-if="isOpen" class="select__menu">
      <button
        v-for="opt in options"
        :key="opt.value"
        type="button"
        class="select__option"
        :class="{ 'select__option--active': opt.value === modelValue }"
        @click="pick(opt.value)"
      >
        {{ opt.label }}
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
export interface SelectOption {
  label: string
  value: string
}

const props = defineProps<{
  modelValue: string
  options: SelectOption[]
  placeholder?: string
  error?: string
}>()

const emit = defineEmits<{ 'update:modelValue': [value: string] }>()

const isOpen = ref(false)
const root = ref<HTMLElement | null>(null)

const selected = computed(() => props.options.find((o) => o.value === props.modelValue))

function pick(value: string) {
  emit('update:modelValue', value)
  isOpen.value = false
}

function onDocClick(e: MouseEvent) {
  if (root.value && !root.value.contains(e.target as Node)) isOpen.value = false
}

onMounted(() => document.addEventListener('click', onDocClick))
onUnmounted(() => document.removeEventListener('click', onDocClick))
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.select {
  position: relative;

  &__trigger {
    width: 100%;
    text-align: left;
    border: 1px solid t.$color-border;
    border-radius: t.$radius-md;
    padding: 13px 40px 13px 14px;
    background: #fff;
    font-family: t.$font-body;
    font-size: 16px;
    color: t.$color-text;
    position: relative;
    transition: border-color 0.2s, box-shadow 0.2s;

    &::after {
      content: '';
      position: absolute;
      right: 16px;
      top: 50%;
      width: 8px;
      height: 8px;
      border-right: 2px solid #888;
      border-bottom: 2px solid #888;
      transform: translateY(-65%) rotate(45deg);
      transition: transform 0.2s;
    }

    &--open::after {
      transform: translateY(-35%) rotate(-135deg);
    }

    &--placeholder {
      color: t.$color-text-muted;
    }

    &--error {
      border-color: t.$color-error;
    }

    &:focus {
      outline: none;
      border-color: t.$color-primary-hover;
      box-shadow: 0 0 0 3px rgba(2, 130, 83, 0.12);
    }
  }

  &__menu {
    position: absolute;
    top: calc(100% + 6px);
    left: 0;
    right: 0;
    z-index: 100;
    background: #fff;
    border: 1px solid #eee;
    border-radius: t.$radius-md;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
    max-height: 220px;
    overflow-y: auto;
    padding: 6px;
  }

  &__option {
    width: 100%;
    border: none;
    background: transparent;
    text-align: left;
    padding: 10px 12px;
    border-radius: t.$radius-sm;
    font-family: t.$font-body;
    font-size: 15px;
    color: t.$color-text;
    transition: background 0.15s;

    &:hover,
    &--active {
      background: #edf6f1;
      color: t.$color-primary;
    }
  }
}
</style>
