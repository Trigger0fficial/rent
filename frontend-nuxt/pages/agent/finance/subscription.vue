<template>
  <OwnerSectionStub
    title="Подписка агента"
    description="Текущий тариф, лимиты и управление продлением подписки агента."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
