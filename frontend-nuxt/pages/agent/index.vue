<script setup lang="ts">
definePageMeta({
  middleware: ['agent-auth'],
})

await navigateTo('/agent/dashboard', { replace: true })
</script>
