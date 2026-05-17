<template>
  <main class="home-page">
    <section class="hero">
      <p class="eyebrow">HelloAgents Trip Planner</p>
      <h1>定制你的旅行计划</h1>
      <p class="hero-copy">输入目的地、日期和旅行偏好，生成可查看、可继续编辑的行程方案。</p>
    </section>

    <a-card class="form-card" :bordered="false">
      <a-form
        layout="vertical"
        :model="formState"
        @finish="handleSubmit"
      >
        <section class="form-section">
          <div class="section-title">
            <h2>目的地与日期</h2>
            <p>结束日期会根据开始日期自动限制，旅行天数最多 30 天。</p>
          </div>

          <a-row :gutter="[16, 0]">
            <a-col :xs="24" :md="12">
              <a-form-item
                label="目的地城市"
                name="city"
                :rules="[{ required: true, message: '请输入目的地城市' }]"
              >
                <a-input
                  v-model:value="formState.city"
                  placeholder="例如：杭州"
                  allow-clear
                />
              </a-form-item>
            </a-col>

            <a-col :xs="24" :md="12">
              <a-form-item label="旅行天数">
                <a-input-number
                  class="full-width"
                  :value="formState.travel_days"
                  :min="0"
                  :max="30"
                  disabled
                />
              </a-form-item>
            </a-col>

            <a-col :xs="24" :md="12">
              <a-form-item
                label="开始日期"
                name="start_date"
                :rules="[{ required: true, message: '请选择开始日期' }]"
              >
                <a-date-picker
                  v-model:value="formState.start_date"
                  class="full-width"
                  format="YYYY-MM-DD"
                  placeholder="选择开始日期"
                  @change="handleStartDateChange"
                />
              </a-form-item>
            </a-col>

            <a-col :xs="24" :md="12">
              <a-form-item
                label="结束日期"
                name="end_date"
                :rules="[{ required: true, message: '请选择结束日期' }]"
              >
                <a-date-picker
                  v-model:value="formState.end_date"
                  class="full-width"
                  format="YYYY-MM-DD"
                  placeholder="选择结束日期"
                  :disabled-date="disableEndDate"
                />
              </a-form-item>
            </a-col>
          </a-row>
        </section>

        <section class="form-section">
          <div class="section-title">
            <h2>偏好设置</h2>
            <p>用于约束交通、住宿和每日游玩节奏。</p>
          </div>

          <a-row :gutter="[16, 0]">
            <a-col :xs="24" :md="12">
              <a-form-item label="交通方式" name="transportation">
                <a-select v-model:value="formState.transportation">
                  <a-select-option value="public_transport">公共交通优先</a-select-option>
                  <a-select-option value="taxi">打车优先</a-select-option>
                  <a-select-option value="self_drive">自驾</a-select-option>
                  <a-select-option value="walking">步行为主</a-select-option>
                </a-select>
              </a-form-item>
            </a-col>

            <a-col :xs="24" :md="12">
              <a-form-item label="住宿偏好" name="accommodation">
                <a-select v-model:value="formState.accommodation">
                  <a-select-option value="budget">经济型</a-select-option>
                  <a-select-option value="comfort">舒适型</a-select-option>
                  <a-select-option value="boutique">精品酒店</a-select-option>
                  <a-select-option value="luxury">高端酒店</a-select-option>
                </a-select>
              </a-form-item>
            </a-col>

            <a-col :span="24">
              <a-form-item label="旅行偏好" name="preferences">
                <a-checkbox-group v-model:value="formState.preferences" class="preference-grid">
                  <a-checkbox value="food">美食</a-checkbox>
                  <a-checkbox value="culture">人文历史</a-checkbox>
                  <a-checkbox value="nature">自然风光</a-checkbox>
                  <a-checkbox value="shopping">购物</a-checkbox>
                  <a-checkbox value="family">亲子友好</a-checkbox>
                  <a-checkbox value="relaxed">轻松慢游</a-checkbox>
                </a-checkbox-group>
              </a-form-item>
            </a-col>
          </a-row>
        </section>

        <section class="form-section">
          <div class="section-title">
            <h2>额外要求</h2>
            <p>可以补充同行人、预算、避雷点或必须安排的景点。</p>
          </div>

          <a-form-item name="free_text_input">
            <a-textarea
              v-model:value="formState.free_text_input"
              :rows="5"
              :maxlength="500"
              show-count
              placeholder="例如：带老人出行，希望每天步行少一点，安排两顿本地特色餐。"
            />
          </a-form-item>
        </section>

        <a-alert
          v-if="errorMessage"
          class="status-alert"
          type="error"
          show-icon
          :message="errorMessage"
        />

        <div class="actions">
          <a-button
            type="primary"
            html-type="submit"
            size="large"
            :loading="submitting"
            :disabled="!canSubmit"
          >
            生成旅行计划
          </a-button>
          <span v-if="submitting" class="submit-hint">正在生成，请稍候...</span>
        </div>
      </a-form>
    </a-card>
  </main>
</template>

<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import type { Dayjs } from 'dayjs'
import { generateTripPlan } from '@/services/api'
import type { TripFormData, TripFormState } from '@/types'
import { useTripStorage } from '@/composables/useTripStorage'

const router = useRouter()
const { saveTripPlan } = useTripStorage()

const formState = reactive<TripFormState>({
  city: '',
  start_date: null,
  end_date: null,
  travel_days: 0,
  transportation: 'public_transport',
  accommodation: 'comfort',
  preferences: [],
  free_text_input: ''
})

const submitting = ref(false)
const errorMessage = ref('')

const canSubmit = computed(() => {
  return Boolean(formState.city.trim() && formState.start_date && formState.end_date && formState.travel_days > 0)
})

const calculateTravelDays = () => {
  if (!formState.start_date || !formState.end_date) {
    formState.travel_days = 0
    return
  }

  const days = formState.end_date.diff(formState.start_date, 'day') + 1
  formState.travel_days = days > 0 ? Math.min(days, 30) : 0

  if (days > 30) {
    formState.end_date = formState.start_date.add(29, 'day')
    formState.travel_days = 30
  }
}

const disableEndDate = (current: Dayjs) => {
  if (!formState.start_date) {
    return false
  }

  return current.isBefore(formState.start_date, 'day') || current.diff(formState.start_date, 'day') > 29
}

const handleStartDateChange = () => {
  if (formState.start_date && formState.end_date && formState.end_date.isBefore(formState.start_date, 'day')) {
    formState.end_date = null
  }
}

watch(
  () => [formState.start_date, formState.end_date],
  calculateTravelDays
)

const buildPayload = (): TripFormData => {
  if (!formState.start_date || !formState.end_date) {
    throw new Error('请选择完整的旅行日期')
  }

  return {
    city: formState.city.trim(),
    start_date: formState.start_date.format('YYYY-MM-DD'),
    end_date: formState.end_date.format('YYYY-MM-DD'),
    travel_days: formState.travel_days,
    transportation: formState.transportation,
    accommodation: formState.accommodation,
    preferences: formState.preferences,
    free_text_input: formState.free_text_input.trim()
  }
}

const handleSubmit = async () => {
  errorMessage.value = ''

  if (!canSubmit.value) {
    errorMessage.value = '请填写目的地并选择完整的旅行日期'
    return
  }

  submitting.value = true

  try {
    const response = await generateTripPlan(buildPayload())

    if (!response.success || !response.data) {
      throw new Error(response.message || '生成旅行计划失败')
    }

    saveTripPlan(response.data)
    router.push('/result')
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '生成旅行计划失败'
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.home-page {
  max-width: 1040px;
  margin: 0 auto;
}

.hero {
  margin-bottom: 24px;
}

.eyebrow {
  margin: 0 0 8px;
  color: #1677ff;
  font-size: 14px;
  font-weight: 600;
}

.hero h1 {
  margin: 0;
  color: #1f2937;
  font-size: 34px;
  line-height: 1.2;
}

.hero-copy {
  max-width: 640px;
  margin: 12px 0 0;
  color: #5f6b7a;
  font-size: 16px;
}

.form-card {
  border-radius: 8px;
}

.form-section + .form-section {
  margin-top: 28px;
  padding-top: 24px;
  border-top: 1px solid #edf0f5;
}

.section-title {
  margin-bottom: 16px;
}

.section-title h2 {
  margin: 0;
  color: #253044;
  font-size: 18px;
}

.section-title p {
  margin: 6px 0 0;
  color: #7a8699;
}

.full-width {
  width: 100%;
}

.preference-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(128px, 1fr));
  gap: 10px 16px;
  width: 100%;
}

.status-alert {
  margin-top: 24px;
}

.actions {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-top: 28px;
}

.submit-hint {
  color: #7a8699;
}

@media (max-width: 640px) {
  .hero h1 {
    font-size: 28px;
  }

  .actions {
    align-items: stretch;
    flex-direction: column;
  }
}
</style>
