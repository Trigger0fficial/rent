<template>
  <OwnerSectionStub
    title="Параметры категорий"
    description="Раздел из РТЗ: расширенные параметры товарных позиций, сезонность, характеристики и правила использования."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
