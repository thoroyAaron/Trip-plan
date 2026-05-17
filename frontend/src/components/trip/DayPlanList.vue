<template>
  <a-card title="每日行程" class="day-plan-card" :bordered="false">
    <a-empty v-if="days.length === 0" description="暂无每日行程" />

    <a-timeline v-else>
      <a-timeline-item v-for="day in days" :key="day.day_index">
        <section class="day-block">
          <div class="day-header">
            <div>
              <h3>第 {{ day.day_index + 1}} 天</h3>
              <p>{{ day.date }}</p>
            </div>
            <a-tag>{{ day.transportation }}</a-tag>
          </div>

          <p v-if="day.description" class="description">{{ day.description }}</p>

          <div v-if="day.hotel" class="subsection">
            <h4>住宿</h4>
            <a-descriptions :column="{ xs: 1, sm: 2 }" size="small" bordered>
              <a-descriptions-item label="酒店">{{ day.hotel.name }}</a-descriptions-item>
              <a-descriptions-item label="类型">{{ day.hotel.type }}</a-descriptions-item>
              <a-descriptions-item label="地址">{{ day.hotel.address }}</a-descriptions-item>
              <a-descriptions-item label="价格">{{ day.hotel.price_range }}</a-descriptions-item>
              <a-descriptions-item label="评分">{{ day.hotel.rating }}</a-descriptions-item>
              <a-descriptions-item label="距离">{{ day.hotel.distance }}</a-descriptions-item>
            </a-descriptions>
          </div>

          <div class="subsection">
            <h4>景点</h4>
            <a-list
              v-if="day.attractions.length > 0"
              :data-source="day.attractions"
              item-layout="vertical"
            >
              <template #renderItem="{ item, index }">
                <a-list-item>
                  <template #extra>
                    <img
                      class="attraction-image"
                      :src="getAttractionImage(item, index)"
                      :alt="item.name"
                      loading="lazy"
                      referrerpolicy="no-referrer"
                      @error="handleAttractionImageError($event, item.name, index)"
                    />
                  </template>

                  <a-list-item-meta>
                    <template #title>
                      <span class="item-title">{{ index + 1 }}. {{ item.name }}</span>
                    </template>
                    <template #description>
                      <span>{{ item.address }}</span>
                    </template>
                  </a-list-item-meta>

                  <p class="item-description">{{ item.description || '暂无景点介绍。' }}</p>

                  <div class="meta-row">
                    <a-tag v-if="item.category">{{ item.category }}</a-tag>
                    <span>建议游玩 {{ item.visit_duration }} min</span>
                    <span v-if="item.rating">评分 {{ item.rating }}</span>
                    <span v-if="item.ticket_price !== undefined">门票 {{ formatCurrency(item.ticket_price) }}</span>
                  </div>
                </a-list-item>
              </template>
            </a-list>
            <a-empty v-else description="暂无景点安排" />
          </div>

          <div class="subsection">
            <h4>餐饮</h4>
            <a-list v-if="day.meals.length > 0" :data-source="day.meals" size="small" class="meal-list">
              <template #renderItem="{ item }">
                <a-list-item class="meal-list-item">
                  <div class="meal-card">
                    <span class="meal-type">{{ getMealTypeText(item.type) }}</span>

                    <div class="meal-main">
                      <div class="meal-heading">
                        <span class="item-title meal-name">{{ item.name }}</span>
                        <span v-if="item.estimated_cost !== undefined" class="meal-cost">
                          {{ formatCurrency(item.estimated_cost) }}
                        </span>
                      </div>
                      <p class="meal-address">{{ item.address || '暂无地址' }}</p>
                      <p v-if="item.description" class="item-description meal-description">
                        {{ item.description }}
                      </p>
                    </div>
                  </div>
                </a-list-item>
              </template>
            </a-list>
            <a-empty v-else description="暂无餐饮安排" />
          </div>
        </section>
      </a-timeline-item>
    </a-timeline>
  </a-card>
</template>

<script setup lang="ts">
import { getAttractionPlaceholder } from '@/composables/useAttractionPhotos'
import type { Attraction, DayPlan, Meal } from '@/types'

const props = defineProps<{
  days: DayPlan[]
  attractionPhotos?: Record<string, string>
}>()

const mealTypeText: Record<Meal['type'], string> = {
  breakfast: '早餐',
  lunch: '午餐',
  dinner: '晚餐',
  snack: '小吃'
}

const getMealTypeText = (type: Meal['type']) => {
  return mealTypeText[type] ?? type
}

const getAttractionImage = (attraction: Attraction, index: number) => {
  return props.attractionPhotos?.[attraction.name] || attraction.image_url || getAttractionPlaceholder(attraction.name, index)
}

const handleAttractionImageError = (event: Event, name: string, index: number) => {
  const image = event.target as HTMLImageElement
  image.src = getAttractionPlaceholder(name, index)
}

const formatCurrency = (value?: number) => {
  return `¥${Math.round(value ?? 0).toLocaleString('zh-CN')}`
}
</script>

<style scoped>
.day-plan-card {
  border-radius: 8px;
}

.day-block {
  padding-bottom: 8px;
}

.day-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

h3,
h4 {
  margin: 0;
  color: #253044;
}

h3 {
  font-size: 20px;
}

h4 {
  margin-bottom: 12px;
  font-size: 16px;
}

.day-header p {
  margin: 6px 0 0;
  color: #7a8699;
}

.description {
  margin: 14px 0 0;
  color: #4b5563;
  line-height: 1.7;
}

.subsection {
  margin-top: 20px;
}

.item-title {
  color: #253044;
  font-weight: 600;
}

.attraction-image {
  width: 180px;
  height: 124px;
  object-fit: cover;
  border-radius: 8px;
  background: #eef2f7;
}

.item-description {
  margin: 8px 0 0;
  color: #4b5563;
  line-height: 1.7;
}

.meta-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 14px;
  margin-top: 12px;
  color: #6b7280;
}

.meal-list :deep(.ant-list-item) {
  padding: 8px 0;
}

.meal-list-item {
  display: block;
}

.meal-card {
  display: grid;
  grid-template-columns: 52px minmax(0, 1fr);
  gap: 12px;
  width: 100%;
  padding: 12px;
  border: 1px solid #e5eaf2;
  border-radius: 8px;
  background: #fbfcfe;
}

.meal-type {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 52px;
  height: 28px;
  border-radius: 999px;
  background: #e8f3ff;
  color: #1769aa;
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
}

.meal-main {
  min-width: 0;
}

.meal-heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  min-width: 0;
}

.meal-name {
  min-width: 0;
  overflow-wrap: anywhere;
  line-height: 1.5;
}

.meal-cost {
  flex: 0 0 auto;
  color: #1f7a4d;
  font-weight: 600;
  line-height: 1.5;
  white-space: nowrap;
}

.meal-address {
  margin: 4px 0 0;
  color: #7a8699;
  line-height: 1.6;
  overflow-wrap: anywhere;
}

.meal-description {
  margin-top: 6px;
}

@media (max-width: 640px) {
  .attraction-image {
    width: 100%;
    height: 180px;
    margin-bottom: 12px;
  }

  .meal-card {
    grid-template-columns: 1fr;
    gap: 8px;
  }

  .meal-heading {
    flex-direction: column;
    gap: 4px;
  }

  .meal-type {
    width: fit-content;
    padding: 0 10px;
  }
}
</style>
