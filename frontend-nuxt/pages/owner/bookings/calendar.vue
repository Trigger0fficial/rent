<template>
  <OwnerSectionStub
    title="Календарь бронирований"
    description="Раздел из РТЗ: дневной, недельный и месячный режим календаря с визуализацией статусов."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
