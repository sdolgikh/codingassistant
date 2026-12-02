<script setup lang="ts">
import { onMounted, ref } from 'vue'

const healthMessage = ref('Проверяем доступность бэкенда...')

onMounted(async () => {
  try {
    const response = await fetch('/api/health')
    healthMessage.value = response.status === 200 ? 'Сервис работает' : 'Бэкенд недоступен'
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
