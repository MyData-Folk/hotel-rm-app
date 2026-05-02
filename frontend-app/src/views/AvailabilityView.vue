<script setup>
import { ref, watch, computed } from 'vue'
import { Calendar } from 'lucide-vue-next'
import { useApi } from '../composables/useApi'
import HotelSelector from '../components/HotelSelector.vue'

const { get, post } = useApi()

const hotelId = ref('')
const hotelData = ref(null)
const startDate = ref('')
const endDate = ref('')
const selectedRooms = ref([])
const results = ref(null)
const loading = ref(false)
const error = ref('')

const roomTypes = computed(() => {
  if (!hotelData.value?.rooms) return []
  return Object.keys(hotelData.value.rooms)
})

watch(hotelId, async (id) => {
  if (!id) { hotelData.value = null; return }
  try {
    hotelData.value = await get('/data', { hotel_id: id })
    selectedRooms.value = Object.keys(hotelData.value.rooms || {})
  } catch (e) {
    error.value = e.message
  }
})

async function checkAvailability() {
  if (!hotelId.value || !startDate.value || !endDate.value) {
    error.value = 'Veuillez sélectionner un hôtel et une période'
    return
  }
  loading.value = true
  error.value = ''
  try {
    results.value = await post('/availability', {
      hotel_id: hotelId.value,
      start_date: startDate.value,
      end_date: endDate.value,
      room_types: selectedRooms.value,
    })
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

function stockClass(val) {
  if (val > 2) return 'bg-green-100 text-green-800'
  if (val > 0) return 'bg-orange-100 text-orange-800'
  return 'bg-red-100 text-red-800'
}
</script>

<template>
  <div class="space-y-6">
    <h1 class="text-2xl font-bold text-gray-900">Disponibilités</h1>

    <div v-if="error" class="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
      {{ error }}
      <button @click="error = ''" class="ml-2 font-bold">&times;</button>
    </div>

    <div class="bg-white rounded-xl shadow-sm border p-6">
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <HotelSelector v-model="hotelId" />
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Date début</label>
          <input v-model="startDate" type="date" class="w-full rounded-lg border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 text-sm" />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Date fin</label>
          <input v-model="endDate" type="date" class="w-full rounded-lg border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 text-sm" />
        </div>
      </div>

      <div v-if="roomTypes.length" class="mt-4">
        <label class="block text-sm font-medium text-gray-700 mb-2">Chambres</label>
        <div class="flex flex-wrap gap-3">
          <label v-for="room in roomTypes" :key="room" class="flex items-center gap-2 text-sm">
            <input type="checkbox" :value="room" v-model="selectedRooms" class="rounded border-gray-300 text-indigo-600" />
            {{ room }}
          </label>
        </div>
      </div>

      <button
        @click="checkAvailability"
        :disabled="loading"
        class="mt-6 inline-flex items-center px-4 py-2 bg-indigo-600 text-white font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition text-sm"
      >
        <Calendar class="w-4 h-4 mr-2" />
        {{ loading ? 'Chargement...' : 'Vérifier' }}
      </button>
    </div>

    <div v-if="results" class="bg-white rounded-xl shadow-sm border overflow-hidden">
      <div class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200 text-sm">
          <thead class="bg-gray-50">
            <tr>
              <th class="px-3 py-2 text-left font-medium text-gray-500 sticky left-0 bg-gray-50">Chambre</th>
              <th v-for="date in results.period.dates" :key="date" class="px-3 py-2 text-center font-medium text-gray-500">
                {{ results.period.date_display[date] }}
              </th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-200">
            <tr v-for="(stocks, room) in results.availability" :key="room" class="hover:bg-gray-50">
              <td class="px-3 py-2 font-medium whitespace-nowrap sticky left-0 bg-white">{{ room }}</td>
              <td v-for="date in results.period.dates" :key="date" class="px-3 py-2 text-center">
                <span class="inline-block px-2 py-0.5 rounded text-xs font-medium" :class="stockClass(stocks[date] || 0)">
                  {{ stocks[date] ?? 0 }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
