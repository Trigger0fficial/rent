<template>
  <OwnerSectionStub
    title="Главная владельца"
    description="Это базовый шаблон основной страницы владельца. Здесь можно разместить быстрые метрики, статусы объектов и ключевые действия."
  />
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})
</script>
