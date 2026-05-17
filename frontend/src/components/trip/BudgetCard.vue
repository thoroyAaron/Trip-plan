<template>
  <a-card title="预算明细" class="budget-card" :bordered="false">
    <a-empty v-if="!budget" description="暂无预算数据" />

    <template v-else>
      <div class="total">
        <span>预估总预算</span>
        <strong>{{ formatCurrency(budget.total) }}</strong>
      </div>

      <a-divider />

      <a-row :gutter="[16, 16]">
        <a-col :xs="12" :md="6">
          <div class="budget-item">
            <span>景点门票</span>
            <strong>{{ formatCurrency(budget.total_attractions) }}</strong>
          </div>
        </a-col>
        <a-col :xs="12" :md="6">
          <div class="budget-item">
            <span>酒店住宿</span>
            <strong>{{ formatCurrency(budget.total_hotels) }}</strong>
          </div>
        </a-col>
        <a-col :xs="12" :md="6">
          <div class="budget-item">
            <span>餐饮</span>
            <strong>{{ formatCurrency(budget.total_meals) }}</strong>
          </div>
        </a-col>
        <a-col :xs="12" :md="6">
          <div class="budget-item">
            <span>交通</span>
            <strong>{{ formatCurrency(budget.total_transportation) }}</strong>
          </div>
        </a-col>
      </a-row>
    </template>
  </a-card>
</template>

<script setup lang="ts">
import type { Budget } from '@/types'

defineProps<{
  budget?: Budget
}>()

const formatCurrency = (value?: number) => {
  return `¥${Math.round(value ?? 0).toLocaleString('zh-CN')}`
}
</script>

<style scoped>
.budget-card {
  border-radius: 8px;
}

.total {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 16px;
  padding: 4px 0;
}

.total span,
.budget-item span {
  color: #6b7280;
}

.total strong {
  color: #1677ff;
  font-size: 28px;
}

.budget-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 14px;
  background: #f7f9fc;
  border-radius: 8px;
}

.budget-item strong {
  color: #253044;
  font-size: 18px;
}
</style>
