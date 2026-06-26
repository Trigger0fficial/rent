<template>
  <OwnerSectionStub
    title="Рабочий стол агента"
    description="Здесь будет сводка по активным сделкам, партнёрствам и задачам. На этом этапе оставляем структурный MVP раздела."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
