<template>
  <OwnerSectionStub
    title="Аналитика"
    description="Раздел аналитики владельца: динамика бронирований, загрузка объектов и финансовые показатели по периодам."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
