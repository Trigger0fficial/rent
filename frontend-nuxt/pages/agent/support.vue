<template>
  <OwnerSectionStub
    title="Поддержка"
    description="Тикеты поддержки агента и переписка с командой платформы."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
