<template>
  <a-card title="行程地图" class="map-card" :bordered="false">
    <a-alert
      v-if="!amapKey"
      type="info"
      show-icon
      message="未配置高德地图 Key"
      description="配置 VITE_AMAP_WEB_JS_KEY 后即可显示行程地图。"
    />

    <a-empty v-else-if="dayMapGroups.length === 0" description="暂无可用于地图展示的景点坐标" />

    <template v-else>
      <a-alert
        v-if="mapError"
        class="map-alert"
        type="error"
        show-icon
        :message="mapError"
      />

      <a-tabs v-model:activeKey="activeDayKey" class="day-map-tabs">
        <a-tab-pane
          v-for="group in dayMapGroups"
          :key="group.key"
          :tab="`第 ${group.dayNumber} 天`"
        />
      </a-tabs>

      <div v-if="activeDayGroup" class="day-map-summary">
        <div>
          <strong>第 {{ activeDayGroup.dayNumber }} 天</strong>
          <span>{{ activeDayGroup.day.date }}</span>
        </div>
        <a-tag>{{ activeDayGroup.points.length }} 个景点</a-tag>
      </div>

      <a-spin :spinning="loading" tip="地图加载中...">
        <div ref="mapContainerRef" class="map-container" />
      </a-spin>
    </template>
  </a-card>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useAmap } from '@/composables/useAmap'
import type { Attraction, DayPlan, TripPlan } from '@/types'

type AMapSdk = any
type MapInstance = any

interface MapPoint {
  dayNumber: number
  order: number
  attraction: Attraction
  position: [number, number]
}

interface DayMapGroup {
  key: string
  day: DayPlan
  dayNumber: number
  points: MapPoint[]
}

const props = defineProps<{
  tripPlan: TripPlan
}>()

const amapKey = import.meta.env.VITE_AMAP_WEB_JS_KEY || ''
const mapContainerRef = ref<HTMLDivElement | null>(null)
const mapError = ref('')
const activeDayKey = ref('')
const { loading, loadAmap } = useAmap()

let AMap: AMapSdk | null = null
let mapInstance: MapInstance | null = null
let infoWindow: any = null

const dayMapGroups = computed<DayMapGroup[]>(() => {
  return props.tripPlan.days
    .map((day, index) => {
      const dayNumber = index + 1
      const points = getDayPoints(day, dayNumber)

      return {
        key: String(index),
        day,
        dayNumber,
        points
      }
    })
    .filter((group) => group.points.length > 0)
})

const activeDayGroup = computed(() => {
  return dayMapGroups.value.find((group) => group.key === activeDayKey.value) ?? dayMapGroups.value[0] ?? null
})

const getDayPoints = (day: DayPlan, dayNumber: number): MapPoint[] => {
  return day.attractions
    .map((attraction, index) => {
      const longitude = Number(attraction.location?.longitude)
      const latitude = Number(attraction.location?.latitude)

      if (!Number.isFinite(longitude) || !Number.isFinite(latitude)) {
        return null
      }

      return {
        dayNumber,
        order: index + 1,
        attraction,
        position: [longitude, latitude] as [number, number]
      }
    })
    .filter((point): point is MapPoint => point !== null)
}

const escapeHtml = (value?: string | number) => {
  return String(value ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

const createInfoContent = (point: MapPoint) => {
  const { attraction } = point

  return `
    <div class="amap-info-window">
      <strong>第 ${escapeHtml(point.dayNumber)} 天 · ${escapeHtml(point.order)}. ${escapeHtml(attraction.name)}</strong>
      <p>${escapeHtml(attraction.address)}</p>
      <p>${escapeHtml(attraction.description || '暂无景点介绍。')}</p>
      <span>建议游玩 ${escapeHtml(attraction.visit_duration)} 小时</span>
    </div>
  `
}

const destroyMap = () => {
  if (mapInstance) {
    mapInstance.destroy()
    mapInstance = null
  }

  infoWindow = null
}

const renderMap = async () => {
  if (!amapKey || !activeDayGroup.value) {
    return
  }

  await nextTick()

  if (!mapContainerRef.value) {
    return
  }

  mapError.value = ''
  destroyMap()

  try {
    AMap = await loadAmap(amapKey)

    mapInstance = new AMap.Map(mapContainerRef.value, {
      zoom: 12,
      resizeEnable: true,
      viewMode: '2D'
    })

    mapInstance.addControl(new AMap.Scale())
    mapInstance.addControl(new AMap.ToolBar({ position: 'RT' }))

    infoWindow = new AMap.InfoWindow({
      offset: new AMap.Pixel(0, -32)
    })

    const overlays: any[] = []
    const activePoints = activeDayGroup.value.points

    activePoints.forEach((point) => {
      const marker = new AMap.Marker({
        position: point.position,
        title: point.attraction.name,
        label: {
          direction: 'top',
          content: `<span class="map-marker-label">${escapeHtml(point.order)}</span>`
        }
      })

      marker.setIcon(
        new AMap.Icon({
          size: new AMap.Size(24, 34),
          imageSize: new AMap.Size(24, 34),
          image: `https://webapi.amap.com/theme/v1.3/markers/n/mark_b.png`
        })
      )

      marker.on('click', () => {
        infoWindow.setContent(createInfoContent(point))
        infoWindow.open(mapInstance, point.position)
      })

      marker.setMap(mapInstance)
      overlays.push(marker)
    })

    const dayPositions = activePoints.map((point) => point.position)
    if (dayPositions.length >= 2) {
      const polyline = new AMap.Polyline({
        path: dayPositions,
        strokeColor: '#1677ff',
        strokeWeight: 5,
        strokeOpacity: 0.8,
        showDir: true
      })

      polyline.setMap(mapInstance)
      overlays.push(polyline)
    }

    mapInstance.setFitView(overlays, false, [48, 48, 48, 48])
  } catch (error) {
    mapError.value = error instanceof Error ? error.message : '地图初始化失败'
  }
}

onMounted(renderMap)

watch(
  dayMapGroups,
  (groups) => {
    if (groups.length === 0) {
      activeDayKey.value = ''
      return
    }

    if (!groups.some((group) => group.key === activeDayKey.value)) {
      activeDayKey.value = groups[0].key
    }
  },
  { immediate: true }
)

watch(
  () => props.tripPlan,
  () => {
    renderMap()
  },
  { deep: true }
)

watch(activeDayKey, () => {
  renderMap()
})

onBeforeUnmount(() => {
  destroyMap()
})
</script>

<style scoped>
.map-card {
  border-radius: 8px;
}

.map-alert {
  margin-bottom: 16px;
}

.day-map-tabs {
  margin-bottom: 8px;
}

.day-map-summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
  color: #253044;
}

.day-map-summary > div {
  display: flex;
  align-items: baseline;
  gap: 10px;
  min-width: 0;
}

.day-map-summary strong {
  flex: 0 0 auto;
}

.day-map-summary span {
  min-width: 0;
  color: #7a8699;
  overflow-wrap: anywhere;
}

.map-container {
  width: 100%;
  height: 420px;
  overflow: hidden;
  border-radius: 8px;
  background: #eef2f7;
}

:deep(.amap-info-window) {
  max-width: 280px;
  color: #253044;
  line-height: 1.6;
}

:deep(.amap-info-window strong) {
  display: block;
  margin-bottom: 8px;
  font-size: 15px;
}

:deep(.amap-info-window p) {
  margin: 0 0 6px;
}

:deep(.map-marker-label) {
  display: inline-block;
  padding: 2px 6px;
  color: #ffffff;
  font-size: 12px;
  line-height: 1.4;
  background: #1677ff;
  border-radius: 4px;
}

@media (max-width: 640px) {
  .day-map-summary {
    align-items: flex-start;
  }

  .day-map-summary > div {
    flex-direction: column;
    gap: 2px;
  }

  .map-container {
    height: 340px;
  }
}
</style>
