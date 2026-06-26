<template>
  <OwnerSectionStub
    title="Доступы по филиалам"
    description="Матрица доступа агента к филиалам в рамках партнерств."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
