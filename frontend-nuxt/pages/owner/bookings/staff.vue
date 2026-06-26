<template>
  <OwnerSectionStub
    title="Сотрудники точки"
    description="Раздел из РТЗ: управление сотрудниками, привязка к филиалам и операционные действия по выдаче и возврату."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
