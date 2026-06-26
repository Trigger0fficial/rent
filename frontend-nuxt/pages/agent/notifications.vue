<template>
  <OwnerSectionStub
    title="Уведомления"
    description="Центр уведомлений агента по сделкам, партнёрствам и выплатам."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
