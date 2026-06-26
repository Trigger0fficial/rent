<template>
  <OwnerSectionStub
    title="Календарь сделок"
    description="Календарный обзор занятости и ключевых дат по сделкам агента."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
