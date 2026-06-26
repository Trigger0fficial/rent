<template>
  <OwnerSectionStub
    title="Клиенты"
    description="Раздел из РТЗ: клиентские карточки, история бронирований и данные, доступные сотрудникам точки."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
