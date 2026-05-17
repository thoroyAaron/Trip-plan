import { computed, ref } from 'vue'
import { getPoiPhoto } from '@/services/api'
import type { Attraction, TripPlan } from '@/types'

const placeholderColors = [
  { start: '#667eea', end: '#764ba2' },
  { start: '#f093fb', end: '#f5576c' },
  { start: '#4facfe', end: '#00f2fe' },
  { start: '#43e97b', end: '#38f9d7' },
  { start: '#fa709a', end: '#fee140' }
]

const escapeSvgText = (value: string) => {
  return value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

export const getAttractionPlaceholder = (name: string, index: number) => {
  const { start, end } = placeholderColors[index % placeholderColors.length]
  const safeName = escapeSvgText(name || '景点图片')
  const gradientId = `grad-${index}`
  const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" width="400" height="300" viewBox="0 0 400 300">
      <defs>
        <linearGradient id="${gradientId}" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="${start}" />
          <stop offset="100%" stop-color="${end}" />
        </linearGradient>
      </defs>
      <rect width="400" height="300" fill="url(#${gradientId})" />
      <text x="50%" y="50%" dominant-baseline="middle" text-anchor="middle" font-family="sans-serif" font-size="24" font-weight="700" fill="#ffffff">${safeName}</text>
    </svg>
  `

  return `data:image/svg+xml;charset=UTF-8,${encodeURIComponent(svg)}`
}

const getUniqueAttractions = (tripPlan: TripPlan) => {
  const attractionMap = new Map<string, Attraction>()

  tripPlan.days.forEach((day) => {
    day.attractions.forEach((attraction) => {
      if (!attractionMap.has(attraction.name)) {
        attractionMap.set(attraction.name, attraction)
      }
    })
  })

  return Array.from(attractionMap.values())
}

export function useAttractionPhotos() {
  const attractionPhotos = ref<Record<string, string>>({})
  const loading = ref(false)
  const failedNames = ref<Set<string>>(new Set())

  const failedCount = computed(() => failedNames.value.size)

  const seedExistingPhotos = (tripPlan: TripPlan) => {
    getUniqueAttractions(tripPlan).forEach((attraction) => {
      if (attraction.image_url) {
        attractionPhotos.value[attraction.name] = attraction.image_url
      }
    })
  }

  const loadAttractionPhotos = async (tripPlan: TripPlan) => {
    seedExistingPhotos(tripPlan)

    const targets = getUniqueAttractions(tripPlan).filter((attraction) => {
      return !attractionPhotos.value[attraction.name] && !failedNames.value.has(attraction.name)
    })

    if (targets.length === 0) {
      return
    }

    loading.value = true

    try {
      await Promise.all(
        targets.map(async (attraction) => {
          try {
            const photoQuery = `${tripPlan.city} ${attraction.name}`.trim()
            const photoUrl = await getPoiPhoto(photoQuery)

            if (photoUrl) {
              attractionPhotos.value[attraction.name] = photoUrl
            } else {
              failedNames.value.add(attraction.name)
            }
          } catch (error) {
            console.error(`获取${attraction.name}图片失败:`, error)
            failedNames.value.add(attraction.name)
          }
        })
      )
    } finally {
      loading.value = false
    }
  }

  return {
    attractionPhotos,
    failedCount,
    loading,
    loadAttractionPhotos
  }
}
