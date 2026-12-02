<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { Configuration, SystemApi } from './gen'

const healthMessage = ref('Проверяем доступность бэкенда...')
const systemApi = new SystemApi(new Configuration({ basePath: '/api' }))

onMounted(async () => {
  try {
    const response = await systemApi.healthcheckRaw()
    healthMessage.value = response.raw.status === 200 ? 'Сервис работает' : 'Бэкенд недоступен'
  } catch (error) {
    console.error('Не удалось проверить состояние бэкенда:', error)
    healthMessage.value = 'Бэкенд недоступен'
  }
})
</script>

<template>
  <main>
    <h1>Проверка бэкенда</h1>
    <p role="status">{{ healthMessage }}</p>
  </main>
</template>
