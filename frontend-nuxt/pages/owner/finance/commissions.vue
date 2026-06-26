<template>
  <OwnerSectionStub
    title="Комиссии платформы"
    description="Раздел из РТЗ: расчет и детализация комиссий платформы по сделкам и по тарифным условиям."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
