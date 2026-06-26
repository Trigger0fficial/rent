<template>
  <AgentBookingDetailPage />
</template>

<script setup lang="ts">
import AgentBookingDetailPage from '~/pages/agent/deals/bookings/[slug].vue'

definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
