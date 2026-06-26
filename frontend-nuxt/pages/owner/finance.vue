<template>
  <OwnerSectionStub
    title="Финансы"
    description="Раздел финансов владельца: баланс, движения средств, выплаты и документы. Каркас страницы готов для подключения реальных данных."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
