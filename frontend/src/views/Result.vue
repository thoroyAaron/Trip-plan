<template>
  <main class="result-page">
    <a-empty
      v-if="!tripPlan"
      class="empty-state"
      description="暂无行程数据，请先在首页生成旅行计划"
    >
      <a-button type="primary" @click="goHome">返回首页</a-button>
    </a-empty>

    <template v-else>
      <div class="toolbar">
        <a-button @click="goHome">重新规划</a-button>
      </div>

      <TripOverview :trip-plan="tripPlan" />
      <TripMap :trip-plan="tripPlan" />
      <BudgetCard :budget="tripPlan.budget" />
      <a-alert
        v-if="photoLoading"
        type="info"
        show-icon
        message="正在加载景点图片"
      />
      <DayPlanList :days="tripPlan.days" :attraction-photos="attractionPhotos" />
      <WeatherList :weatherinfo="tripPlan.weather_info" />
    </template>
  </main>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import BudgetCard from '@/components/trip/BudgetCard.vue'
import DayPlanList from '@/components/trip/DayPlanList.vue'
import TripMap from '@/components/trip/TripMap.vue'
import TripOverview from '@/components/trip/TripOverview.vue'
import WeatherList from '@/components/trip/WeatherList.vue'
import { useAttractionPhotos } from '@/composables/useAttractionPhotos'
import { useTripStorage } from '@/composables/useTripStorage'
import type { TripPlan } from '@/types'

const router = useRouter()
const { loadTripPlan } = useTripStorage()
const {
  attractionPhotos,
  loading: photoLoading,
  loadAttractionPhotos
} = useAttractionPhotos()

const tripPlan = ref<TripPlan | null>(null)

onMounted(() => {
  tripPlan.value = loadTripPlan()

  if (tripPlan.value) {
    loadAttractionPhotos(tripPlan.value)
  }
})

const goHome = () => {
  router.push('/')
}
</script>

<style scoped>
.result-page {
  max-width: 1120px;
  margin: 0 auto;
}

.result-page > * + * {
  margin-top: 20px;
}

.toolbar {
  display: flex;
  justify-content: flex-end;
}

.empty-state {
  padding: 72px 24px;
  background: #ffffff;
  border-radius: 8px;
}
</style>
