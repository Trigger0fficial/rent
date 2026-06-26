<template>
  <div class="address-picker">
    <div class="address-picker__row">
      <UiInput
        :model-value="modelValue"
        :placeholder="placeholder"
        @update:model-value="emit('update:modelValue', $event)"
      />
      <button
        type="button"
        class="address-picker__map-btn"
        :disabled="disabled"
        @click="emit('open-map')"
      >
        {{ mapButtonLabel }}
      </button>
    </div>

    <div v-if="suggestions.length" class="address-picker__suggestions">
      <button
        v-for="item in suggestions"
        :key="`${item.lat}_${item.lon}`"
        type="button"
        @click="emit('select-suggestion', item)"
      >
        {{ item.display_name }}
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
export interface UiAddressSuggestion {
  display_name: string
  lat: string
  lon: string
}

withDefaults(defineProps<{
  modelValue: string
  placeholder?: string
  mapButtonLabel?: string
  suggestions: UiAddressSuggestion[]
  disabled?: boolean
}>(), {
  placeholder: 'Введите адрес',
  mapButtonLabel: 'Выбрать на карте',
  disabled: false,
})

const emit = defineEmits<{
  'update:modelValue': [value: string]
  'select-suggestion': [value: UiAddressSuggestion]
  'open-map': []
}>()
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.address-picker {
  position: relative;

  &__row {
    display: grid;
    grid-template-columns: minmax(0, 1fr) auto;
    gap: 8px;
    align-items: start;
  }

  &__map-btn {
    min-height: 40px;
    padding: 0 12px;
    border-radius: 10px;
    border: 1px solid #d7e7df;
    background: #edf6f1;
    color: t.$color-primary;
    font-family: t.$font-heading;
    font-size: 13px;
    font-weight: 700;
    transition: all 0.2s ease;

    &:hover:not(:disabled) {
      border-color: t.$color-primary;
      background: #e2f3eb;
    }

    &:disabled {
      opacity: 0.6;
      cursor: not-allowed;
    }
  }

  &__suggestions {
    position: absolute;
    top: calc(100% + 6px);
    left: 0;
    right: 0;
    z-index: 30;
    border: 1px solid #e5e5e5;
    border-radius: 12px;
    background: #fff;
    box-shadow: 0 10px 24px rgba(52, 52, 53, 0.14);
    max-height: 220px;
    overflow-y: auto;
    padding: 6px;
    display: flex;
    flex-direction: column;
    gap: 2px;

    button {
      border: none;
      border-radius: 8px;
      background: transparent;
      text-align: left;
      padding: 8px 10px;
      color: #373737;
      font-size: 13px;
      line-height: 18px;
      transition: background 0.2s ease;

      &:hover {
        background: #edf6f1;
      }
    }
  }
}

@media (max-width: 820px) {
  .address-picker {
    &__row {
      grid-template-columns: 1fr;
    }
  }
}
</style>
