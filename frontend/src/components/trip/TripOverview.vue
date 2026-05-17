<template>
  <a-card class="overview-card" :bordered="false">
    <div class="overview-header">
      <div>
        <p class="eyebrow">行程概览</p>
        <h1>{{ tripPlan.city }}旅行计划</h1>
        <p class="date-range">{{ tripPlan.start_date }} 至 {{ tripPlan.end_date }}</p>
      </div>

      <a-tag color="blue" class="day-tag">{{ tripPlan.days.length }} 天</a-tag>
    </div>

    <a-row :gutter="[16, 16]" class="stats">
      <a-col :xs="12" :md="6">
        <a-statistic title="行程天数" :value="tripPlan.days.length" suffix="天" />
      </a-col>
      <a-col :xs="12" :md="6">
        <a-statistic title="景点数量" :value="attractionCount" suffix="个" />
      </a-col>
      <a-col :xs="12" :md="6">
        <a-statistic title="餐饮安排" :value="mealCount" suffix="项" />
      </a-col>
      <a-col :xs="12" :md="6">
        <a-statistic title="酒店安排" :value="hotelCount" suffix="晚" />
      </a-col>
    </a-row>

    <a-divider />

    <section>
      <h2>整体建议</h2>
      <p class="suggestions">{{ tripPlan.overall_suggestions || '暂无整体建议。' }}</p>
    </section>
  </a-card>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { TripPlan } from '@/types'

const props = defineProps<{
  tripPlan: TripPlan
}>()

const attractionCount = computed(() => {
  return props.tripPlan.days.reduce((total, day) => total + day.attractions.length, 0)
})

const mealCount = computed(() => {
  return props.tripPlan.days.reduce((total, day) => total + day.meals.length, 0)
})

const hotelCount = computed(() => {
  return props.tripPlan.days.filter((day) => Boolean(day.hotel)).length
})
</script>

<style scoped>
.overview-card {
  border-radius: 8px;
}

.overview-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

.eyebrow {
  margin: 0 0 8px;
  color: #1677ff;
  font-size: 14px;
  font-weight: 600;
}

h1 {
  margin: 0;
  color: #1f2937;
  font-size: 30px;
  line-height: 1.2;
}

.date-range {
  margin: 10px 0 0;
  color: #6b7280;
}

.day-tag {
  margin-top: 4px;
  font-size: 14px;
}

.stats {
  margin-top: 24px;
}

h2 {
  margin: 0 0 10px;
  color: #253044;
  font-size: 18px;
}

.suggestions {
  margin: 0;
  color: #4b5563;
  line-height: 1.8;
  white-space: pre-line;
}

@media (max-width: 640px) {
  .overview-header {
    flex-direction: column;
  }

  h1 {
    font-size: 26px;
  }
}
</style>
