<template>
  <OwnerSectionStub
    title="Выплаты от владельцев"
    description="Выплаты владельцев агенту по комиссиям за подтвержденные сделки."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
