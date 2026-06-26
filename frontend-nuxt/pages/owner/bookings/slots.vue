<template>
  <OwnerSectionStub
    title="Управление слотами"
    description="Раздел из РТЗ: настройка шага бронирования, длительности сеансов и ручные блокировки слотов."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
