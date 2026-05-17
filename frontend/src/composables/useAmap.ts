import { ref } from 'vue'
import { load } from '@amap/amap-jsapi-loader'

type AMapSdk = any

let amapPromise: Promise<AMapSdk> | null = null

export function useAmap() {
  const loading = ref(false)
  const error = ref('')

  const loadAmap = async (key: string) => {
    if (!key) {
      throw new Error('缺少高德地图 Key')
    }

    if (import.meta.env.VITE_AMAP_SECURITY_JS_CODE) {
      window._AMapSecurityConfig = {
        securityJsCode: import.meta.env.VITE_AMAP_SECURITY_JS_CODE
      }
    }

    loading.value = true
    error.value = ''

    try {
      if (!amapPromise) {
        amapPromise = load({
          key,
          version: '2.0',
          plugins: ['AMap.Scale', 'AMap.ToolBar']
        })
      }

      return await amapPromise
    } catch (loadError) {
      amapPromise = null
      error.value = loadError instanceof Error ? loadError.message : '高德地图加载失败'
      throw loadError
    } finally {
      loading.value = false
    }
  }

  return {
    loading,
    error,
    loadAmap
  }
}
