import { ref } from 'vue'
import { useApi } from './useApi'

const hotels = ref([])
const loading = ref(false)

export function useHotels() {
  const { get } = useApi()

  async function loadHotels() {
    loading.value = true
    try {
      hotels.value = await get('/hotels')
    } catch (e) {
      console.error('Erreur chargement hotels:', e)
      hotels.value = []
    } finally {
      loading.value = false
    }
  }

  return { hotels, loading, loadHotels }
}
