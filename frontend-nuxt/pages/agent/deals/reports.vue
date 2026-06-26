<template>
  <OwnerSectionStub
    title="Акты приемки"
    description="Фото- и текстовые акты заселения и выселения по сделкам."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'agent',
  middleware: ['agent-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
