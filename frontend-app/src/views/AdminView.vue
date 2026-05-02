<script setup>
import { ref, onMounted } from 'vue'
import { Plus, Trash2, Upload, RefreshCw, CheckCircle } from 'lucide-vue-next'
import { useApi } from '../composables/useApi'
import { useHotels } from '../composables/useHotels'

const { post, del, upload, get } = useApi()
const { hotels, loadHotels } = useHotels()

const newHotelId = ref('')
const excelHotelId = ref('')
const jsonHotelId = ref('')
const excelFile = ref(null)
const jsonFile = ref(null)
const message = ref({ text: '', type: '' })
const creating = ref(false)
const uploading = ref({ excel: false, json: false })
const healthStatus = ref(null)

onMounted(loadHotels)

function showMessage(text, type = 'info') {
  message.value = { text, type }
  setTimeout(() => { message.value = { text: '', type: '' } }, 5000)
}

async function createHotel() {
  if (!newHotelId.value.trim()) return
  creating.value = true
  try {
    await post('/hotels', null, { hotel_id: newHotelId.value.trim() })
    showMessage(`Hotel "${newHotelId.value}" cree avec succes`, 'success')
    newHotelId.value = ''
    await loadHotels()
  } catch (e) {
    showMessage(e.message, 'error')
  } finally {
    creating.value = false
  }
}

async function deleteHotel(id) {
  if (!confirm(`Supprimer l'hotel "${id}" ? Cette action est irreversible.`)) return
  try {
    await del(`/hotels/${encodeURIComponent(id)}`)
    showMessage(`Hotel "${id}" supprime`, 'success')
    await loadHotels()
  } catch (e) {
    showMessage(e.message, 'error')
  }
}

async function uploadExcel() {
  if (!excelHotelId.value || !excelFile.value) {
    showMessage('Selectionnez un hotel et un fichier', 'error')
    return
  }
  uploading.value.excel = true
  try {
    const result = await upload('/upload/excel', excelFile.value, { hotel_id: excelHotelId.value })
    showMessage(`Import reussi: ${result.rooms_found} chambres, ${result.dates_processed} dates`, 'success')
    excelFile.value = null
  } catch (e) {
    showMessage(e.message, 'error')
  } finally {
    uploading.value.excel = false
  }
}

async function uploadJson() {
  if (!jsonHotelId.value || !jsonFile.value) {
    showMessage('Selectionnez un hotel et un fichier', 'error')
    return
  }
  uploading.value.json = true
  try {
    const result = await upload('/upload/config', jsonFile.value, { hotel_id: jsonHotelId.value })
    showMessage(`Config importee: ${result.partners_count} partenaires`, 'success')
    jsonFile.value = null
  } catch (e) {
    showMessage(e.message, 'error')
  } finally {
    uploading.value.json = false
  }
}

async function checkHealth() {
  try {
    healthStatus.value = await get('/health')
  } catch (e) {
    healthStatus.value = { status: 'error', database: 'unreachable' }
  }
}

onMounted(checkHealth)
</script>

<template>
  <div class="space-y-6">
    <h1 class="text-2xl font-bold text-gray-900">Administration</h1>

    <div v-if="message.text" class="px-4 py-3 rounded-lg text-sm font-medium" :class="{
      'bg-green-50 text-green-800 border border-green-200': message.type === 'success',
      'bg-red-50 text-red-800 border border-red-200': message.type === 'error',
      'bg-blue-50 text-blue-800 border border-blue-200': message.type === 'info',
    }">
      {{ message.text }}
    </div>

    <!-- System Status -->
    <div class="bg-white rounded-xl shadow-sm border p-6">
      <div class="flex items-center justify-between mb-4">
        <h2 class="text-lg font-semibold text-gray-900">Statut Systeme</h2>
        <button @click="checkHealth" class="text-sm text-indigo-600 hover:text-indigo-800 flex items-center gap-1">
          <RefreshCw class="w-4 h-4" /> Rafraichir
        </button>
      </div>
      <div v-if="healthStatus" class="flex gap-6 text-sm">
        <div>
          <span class="text-gray-500">API:</span>
          <span class="ml-2 font-medium" :class="healthStatus.status === 'ok' ? 'text-green-600' : 'text-red-600'">
            {{ healthStatus.status === 'ok' ? 'En ligne' : 'Hors ligne' }}
          </span>
        </div>
        <div>
          <span class="text-gray-500">Base de donnees:</span>
          <span class="ml-2 font-medium" :class="healthStatus.database === 'healthy' ? 'text-green-600' : 'text-red-600'">
            {{ healthStatus.database === 'healthy' ? 'Connectee' : 'Erreur' }}
          </span>
        </div>
        <div>
          <span class="text-gray-500">Version:</span>
          <span class="ml-2 font-medium">{{ healthStatus.version }}</span>
        </div>
      </div>
    </div>

    <!-- Hotel Management -->
    <div class="bg-white rounded-xl shadow-sm border p-6">
      <h2 class="text-lg font-semibold text-gray-900 mb-4">Gestion des Hotels</h2>

      <div class="flex gap-3 mb-6">
        <input
          v-model="newHotelId"
          type="text"
          placeholder="Nouvel ID d'hotel..."
          class="flex-1 rounded-lg border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 text-sm"
          @keyup.enter="createHotel"
        />
        <button
          @click="createHotel"
          :disabled="creating || !newHotelId.trim()"
          class="inline-flex items-center px-4 py-2 bg-indigo-600 text-white font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition text-sm"
        >
          <Plus class="w-4 h-4 mr-1" />
          {{ creating ? 'Creation...' : 'Creer' }}
        </button>
      </div>

      <div v-if="hotels.length" class="border rounded-lg overflow-hidden">
        <table class="min-w-full divide-y divide-gray-200 text-sm">
          <thead class="bg-gray-50">
            <tr>
              <th class="px-4 py-3 text-left font-medium text-gray-500">ID Hotel</th>
              <th class="px-4 py-3 text-right font-medium text-gray-500">Actions</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-200">
            <tr v-for="hotel in hotels" :key="hotel" class="hover:bg-gray-50">
              <td class="px-4 py-3 font-medium text-gray-900">{{ hotel }}</td>
              <td class="px-4 py-3 text-right">
                <button
                  @click="deleteHotel(hotel)"
                  class="inline-flex items-center px-3 py-1 border border-red-300 rounded-md text-sm text-red-700 hover:bg-red-50"
                >
                  <Trash2 class="w-3.5 h-3.5 mr-1" />
                  Supprimer
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-else class="text-gray-500 text-sm">Aucun hotel enregistre.</p>
    </div>

    <!-- File Uploads -->
    <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
      <!-- Excel Upload -->
      <div class="bg-white rounded-xl shadow-sm border p-6">
        <h2 class="text-lg font-semibold text-gray-900 mb-4">Import Donnees (Excel/CSV)</h2>
        <div class="space-y-3">
          <select v-model="excelHotelId" class="w-full rounded-lg border-gray-300 shadow-sm text-sm">
            <option value="">-- Selectionnez un hotel --</option>
            <option v-for="h in hotels" :key="h" :value="h">{{ h }}</option>
          </select>
          <input
            type="file"
            accept=".xlsx,.csv"
            @change="excelFile = $event.target.files[0]"
            class="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:font-medium file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100"
          />
          <button
            @click="uploadExcel"
            :disabled="uploading.excel || !excelHotelId || !excelFile"
            class="inline-flex items-center px-4 py-2 bg-indigo-600 text-white font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition text-sm"
          >
            <Upload class="w-4 h-4 mr-2" />
            {{ uploading.excel ? 'Import...' : 'Importer' }}
          </button>
        </div>
      </div>

      <!-- JSON Config Upload -->
      <div class="bg-white rounded-xl shadow-sm border p-6">
        <h2 class="text-lg font-semibold text-gray-900 mb-4">Import Configuration (JSON)</h2>
        <div class="space-y-3">
          <select v-model="jsonHotelId" class="w-full rounded-lg border-gray-300 shadow-sm text-sm">
            <option value="">-- Selectionnez un hotel --</option>
            <option v-for="h in hotels" :key="h" :value="h">{{ h }}</option>
          </select>
          <input
            type="file"
            accept=".json"
            @change="jsonFile = $event.target.files[0]"
            class="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:font-medium file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100"
          />
          <button
            @click="uploadJson"
            :disabled="uploading.json || !jsonHotelId || !jsonFile"
            class="inline-flex items-center px-4 py-2 bg-indigo-600 text-white font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition text-sm"
          >
            <Upload class="w-4 h-4 mr-2" />
            {{ uploading.json ? 'Upload...' : 'Uploader' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
