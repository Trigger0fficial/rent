<template>
  <OwnerSectionStub
    title="Финансовые документы"
    description="Раздел из РТЗ: счета, акты, чеки и выгрузки для бухгалтерии."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
