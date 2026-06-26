<template>
  <OwnerSectionStub
    title="Клиенты"
    description="База клиентов агента с быстрым доступом к контактам и истории взаимодействий."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
