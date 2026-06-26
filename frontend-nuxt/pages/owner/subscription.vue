<template>
  <OwnerSectionStub
    title="Подписка"
    description="Управление тарифом, лимитами и оплатой подписки владельца. Раздел подготовлен для следующего этапа интеграции."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
