<template>
  <OwnerSectionStub
    title="Настройки"
    description="Раздел настроек аккаунта владельца: брендирование, уведомления и параметры работы личного кабинета."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
