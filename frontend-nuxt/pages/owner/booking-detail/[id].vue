<template>
  <OwnerBookingDetailPage />
</template>

<script setup lang="ts">
import OwnerBookingDetailPage from '~/pages/owner/bookings/[id].vue'

definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
