<script setup lang="ts">
import { getAuthRole, getAuthToken } from '~/services/authService'

if (getAuthToken() && getAuthRole() === 'owner') {
  await navigateTo('/owner/dashboard')
} else {
  await navigateTo('/auth')
}
</script>
