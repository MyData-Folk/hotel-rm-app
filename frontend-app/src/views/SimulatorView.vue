<script setup>
import { ref, watch, computed } from 'vue'
import { Play, Download } from 'lucide-vue-next'
import { useApi } from '../composables/useApi'
import HotelSelector from '../components/HotelSelector.vue'

const { get, post, postForBlob } = useApi()

const hotelId = ref('')
const hotelData = ref(null)
const hotelConfig = ref(null)

const partner = ref('')
const roomType = ref('')
const ratePlan = ref('')
const startDate = ref('')
const endDate = ref('')
const applyCommission = ref(true)
const applyPartnerDiscount = ref(true)
const promoDiscount = ref(0)

const plans = ref([])
const results = ref(null)
const loading = ref(false)
const error = ref('')

const partners = computed(() => {
  if (!hotelConfig.value?.partners) return []
  return Object.entries(hotelConfig.value.partners).map(([name, info]) => ({
    name,
    commission: info.commission || 0,
  }))
})

const roomTypes = computed(() => {
  if (!hotelData.value?.rooms) return []
  const order = hotelConfig.value?.displayOrder?.rooms
  if (order) return order.filter(r => hotelData.value.rooms[r])
  return Object.keys(hotelData.value.rooms)
})

watch(hotelId, async (id) => {
  if (!id) { hotelData.value = null; hotelConfig.value = null; return }
  try {
    const [data, config] = await Promise.all([
      get('/data', { hotel_id: id }),
      get('/config', { hotel_id: id }),
    ])
    hotelData.value = data
    hotelConfig.value = config
    roomType.value = ''
    partner.value = ''
    ratePlan.value = ''
    results.value = null
  } catch (e) {
    error.value = e.message
  }
})

watch([roomType, partner], async () => {
  if (!roomType.value || !hotelId.value) { plans.value = []; return }
  try {
    const data = await get('/plans/partner', {
      hotel_id: hotelId.value,
      room_type: roomType.value,
      partner_name: partner.value || '',
    })
    plans.value = data.plans || []
    ratePlan.value = ''
  } catch (e) {
    plans.value = []
  }
})

async function runSimulation() {
  if (!hotelId.value || !roomType.value || !ratePlan.value || !startDate.value || !endDate.value) {
    error.value = 'Veuillez remplir tous les champs requis'
    return
  }
  loading.value = true
  error.value = ''
  try {
    results.value = await post('/simulate', {
      hotel_id: hotelId.value,
      room: roomType.value,
      plan: ratePlan.value,
      start: startDate.value,
      end: endDate.value,
      partner_name: partner.value || null,
      apply_commission: applyCommission.value,
      apply_partner_discount: applyPartnerDiscount.value,
      promo_discount: promoDiscount.value,
    })
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

async function exportExcel() {
  if (!results.value) return
  try {
    const blob = await postForBlob('/export/simulation', results.value)
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `simulation_${new Date().toISOString().slice(0, 10)}.xlsx`
    a.click()
    URL.revokeObjectURL(url)
  } catch (e) {
    error.value = 'Erreur lors de l\'export'
  }
}

function formatCurrency(val) {
  if (val == null) return '-'
  return new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'EUR' }).format(val)
}
</script>

<template>
  <div class="space-y-6">
    <h1 class="text-2xl font-bold text-gray-900">Simulation Tarifaire</h1>

    <div v-if="error" class="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
      {{ error }}
      <button @click="error = ''" class="ml-2 font-bold">&times;</button>
    </div>

    <div class="bg-white rounded-xl shadow-sm border p-6">
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <HotelSelector v-model="hotelId" />

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Partenaire</label>
          <select v-model="partner" class="w-full rounded-lg border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 text-sm">
            <option value="">En Direct (0%)</option>
            <option v-for="p in partners" :key="p.name" :value="p.name">
              {{ p.name }} ({{ p.commission }}%)
            </option>
          </select>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Type de chambre</label>
          <select v-model="roomType" class="w-full rounded-lg border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 text-sm">
            <option value="">-- Sélectionner --</option>
            <option v-for="room in roomTypes" :key="room" :value="room">{{ room }}</option>
          </select>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Plan tarifaire</label>
          <select v-model="ratePlan" class="w-full rounded-lg border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 text-sm">
            <option value="">-- Sélectionner --</option>
            <option v-for="plan in plans" :key="plan" :value="plan">{{ plan }}</option>
          </select>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Date début</label>
          <input v-model="startDate" type="date" class="w-full rounded-lg border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 text-sm" />
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Date fin</label>
          <input v-model="endDate" type="date" class="w-full rounded-lg border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 text-sm" />
        </div>
      </div>

      <div class="mt-4 flex flex-wrap items-center gap-4">
        <label class="flex items-center gap-2 text-sm">
          <input type="checkbox" v-model="applyCommission" class="rounded border-gray-300 text-indigo-600" />
          Appliquer commission
        </label>
        <label class="flex items-center gap-2 text-sm">
          <input type="checkbox" v-model="applyPartnerDiscount" class="rounded border-gray-300 text-indigo-600" />
          Appliquer remise partenaire
        </label>
        <div class="flex items-center gap-2 text-sm">
          <label>Promo (%):</label>
          <input v-model.number="promoDiscount" type="number" min="0" max="100" class="w-20 rounded-lg border-gray-300 shadow-sm text-sm" />
        </div>
      </div>

      <div class="mt-6 flex gap-3">
        <button
          @click="runSimulation"
          :disabled="loading"
          class="inline-flex items-center px-4 py-2 bg-indigo-600 text-white font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition text-sm"
        >
          <Play class="w-4 h-4 mr-2" />
          {{ loading ? 'Calcul...' : 'Simuler' }}
        </button>
        <button
          v-if="results"
          @click="exportExcel"
          class="inline-flex items-center px-4 py-2 bg-green-600 text-white font-medium rounded-lg hover:bg-green-700 transition text-sm"
        >
          <Download class="w-4 h-4 mr-2" />
          Exporter Excel
        </button>
      </div>
    </div>

    <div v-if="results" class="bg-white rounded-xl shadow-sm border overflow-hidden">
      <div class="px-6 py-4 border-b bg-gray-50">
        <h2 class="font-semibold text-gray-900">
          {{ results.simulation_info.room }} - {{ results.simulation_info.plan }}
        </h2>
        <p class="text-sm text-gray-500">{{ results.simulation_info.nights }} nuits | Source: {{ results.simulation_info.source }}</p>
      </div>

      <div class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200 text-sm">
          <thead class="bg-gray-50">
            <tr>
              <th class="px-4 py-3 text-left font-medium text-gray-500">Date</th>
              <th class="px-4 py-3 text-right font-medium text-gray-500">Prix Brut</th>
              <th class="px-4 py-3 text-right font-medium text-gray-500">Prix Net</th>
              <th class="px-4 py-3 text-right font-medium text-gray-500">Stock</th>
              <th class="px-4 py-3 text-right font-medium text-gray-500">Dispo</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-200">
            <tr v-for="day in results.results" :key="day.date" class="hover:bg-gray-50">
              <td class="px-4 py-3 whitespace-nowrap">{{ day.date_display }}</td>
              <td class="px-4 py-3 text-right whitespace-nowrap">{{ formatCurrency(day.gross_price) }}</td>
              <td class="px-4 py-3 text-right font-semibold text-indigo-700 whitespace-nowrap">{{ formatCurrency(day.net_price) }}</td>
              <td class="px-4 py-3 text-right whitespace-nowrap" :class="day.stock > 2 ? 'text-green-600' : day.stock > 0 ? 'text-orange-500' : 'text-red-500'">
                {{ day.stock ?? 'N/A' }}
              </td>
              <td class="px-4 py-3 text-right whitespace-nowrap">{{ day.availability }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="px-6 py-4 bg-gray-50 border-t grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
        <div>
          <span class="text-gray-500">Sous-total brut</span>
          <p class="font-semibold">{{ formatCurrency(results.summary.subtotal_brut) }}</p>
        </div>
        <div>
          <span class="text-gray-500">Remises</span>
          <p class="font-semibold text-orange-600">- {{ formatCurrency(results.summary.total_discount) }}</p>
        </div>
        <div>
          <span class="text-gray-500">Commission</span>
          <p class="font-semibold text-red-600">- {{ formatCurrency(results.summary.total_commission) }}</p>
        </div>
        <div>
          <span class="text-gray-500">Total Net</span>
          <p class="font-bold text-lg text-indigo-700">{{ formatCurrency(results.summary.total_net) }}</p>
        </div>
      </div>
    </div>
  </div>
</template>
