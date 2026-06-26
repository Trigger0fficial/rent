<template>
  <OwnerSectionStub
    title="Единицы инвентаря"
    description="Раздел из РТЗ: учет конкретных единиц инвентаря, их инвентарных номеров и текущих статусов доступности."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
