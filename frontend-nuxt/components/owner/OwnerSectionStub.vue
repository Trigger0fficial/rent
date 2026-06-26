<template>
  <section class="section-stub">
    <h1>{{ title }}</h1>
    <p>{{ description }}</p>
  </section>
</template>

<script setup lang="ts">
defineProps<{
  title: string
  description: string
}>()
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.section-stub {
  min-height: 360px;
  border-radius: 16px;
  background: #fff;
  border: 1px solid #ededed;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: flex-start;
  gap: 12px;
  padding: 28px;
  animation: fadeIn 0.35s ease;

  h1 {
    margin: 0;
    font-family: t.$font-heading;
    font-size: 30px;
    font-weight: 600;
    color: #373737;
  }

  p {
    margin: 0;
    max-width: 680px;
    color: #5d5c5c;
    font-size: 16px;
  }
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
