<template>
  <OwnerSectionStub
    title="Подписка и тарифы"
    description="Раздел из РТЗ: тарифные планы владельца, лимиты по функционалу и статус активной подписки."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
