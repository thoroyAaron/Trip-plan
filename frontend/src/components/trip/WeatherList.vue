<template>
  <a-card title="天气信息" class="weather-card" :bordered="false">
    <a-empty v-if="weatherinfo.length === 0" description="暂无天气信息" />

    <a-list v-else :data-source="weatherinfo" item-layout="horizontal">
      <template #renderItem="{ item }">
        <a-list-item>
          <a-list-item-meta>
            <template #title>
              <span class="weather-title">{{ item.date }}</span>
            </template>
            <template #description>
              <span>白天 {{ item.dayweather }} / 夜间 {{ item.nightweather }}</span>
            </template>
          </a-list-item-meta>

          <div class="weather-detail">
            <strong>{{ item.nighttemp }}°C - {{ item.daytemp }}°C</strong>
            <span>白天 {{ item.daywind }}风 {{ item.daypower }}</span>
            <span>夜间 {{ item.nightwind }}风 {{ item.nightpower }}</span>
          </div>
        </a-list-item>
      </template>
    </a-list>
  </a-card>
</template>

<script setup lang="ts">
import type { WeatherInfo } from '@/types'

defineProps<{
  weatherinfo: WeatherInfo[]
}>()
</script>

<style scoped>
.weather-card {
  border-radius: 8px;
}

.weather-title {
  color: #253044;
  font-weight: 600;
}

.weather-detail {
  display: flex;
  align-items: flex-end;
  flex-direction: column;
  gap: 6px;
  min-width: 140px;
  color: #6b7280;
}

.weather-detail strong {
  color: #1677ff;
  font-size: 18px;
}

@media (max-width: 640px) {
  .weather-detail {
    align-items: flex-start;
    margin-top: 8px;
  }
}
</style>
