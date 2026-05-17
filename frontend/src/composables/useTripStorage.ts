import type { TripPlan } from '@/types'

const TRIP_PLAN_STORAGE_KEY = 'tripPlan'

export function useTripStorage() {
  const saveTripPlan = (tripPlan: TripPlan) => {
    sessionStorage.setItem(TRIP_PLAN_STORAGE_KEY, JSON.stringify(tripPlan))
  }

  const loadTripPlan = (): TripPlan | null => {
    const rawTripPlan = sessionStorage.getItem(TRIP_PLAN_STORAGE_KEY)

    if (!rawTripPlan) {
      return null
    }

    try {
      return JSON.parse(rawTripPlan) as TripPlan
    } catch (error) {
      console.error('读取行程数据失败:', error)
      sessionStorage.removeItem(TRIP_PLAN_STORAGE_KEY)
      return null
    }
  }

  const clearTripPlan = () => {
    sessionStorage.removeItem(TRIP_PLAN_STORAGE_KEY)
  }

  return {
    saveTripPlan,
    loadTripPlan,
    clearTripPlan
  }
}
