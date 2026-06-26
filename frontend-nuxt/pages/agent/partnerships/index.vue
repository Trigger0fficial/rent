<template>
  <OwnerSectionStub
    title="Партнерства"
    description="Текущие связи агента с владельцами и статус доступа к объектам."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
