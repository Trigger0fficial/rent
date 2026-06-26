<template>
  <OwnerSectionStub
    title="Комиссии платформы"
    description="Удержания платформы с безопасных сделок по тарифу агента."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
