<template>
  <OwnerSectionStub
    title="Настройки"
    description="Настройки кабинета агента, уведомлений и рабочих параметров профиля."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
