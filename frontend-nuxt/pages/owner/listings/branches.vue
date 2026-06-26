<template>
  <OwnerSectionStub
    title="Филиалы"
    description="Раздел из РТЗ: структура филиалов, ограничения по филиалам и привязка операционных процессов к точкам."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
