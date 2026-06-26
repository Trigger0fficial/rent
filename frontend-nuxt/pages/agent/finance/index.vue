<template>
  <OwnerSectionStub
    title="Финансы агента"
    description="Сводка начислений, комиссий и выплат по сделкам."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
