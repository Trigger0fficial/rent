<template>
  <OwnerSectionStub
    title="Запросы владельцам"
    description="Новые и обработанные запросы на подключение к владельцам."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
