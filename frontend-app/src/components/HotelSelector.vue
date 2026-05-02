<script setup>
import { onMounted } from 'vue'
import { useHotels } from '../composables/useHotels'

const props = defineProps({ modelValue: String })
const emit = defineEmits(['update:modelValue'])

const { hotels, loading, loadHotels } = useHotels()

onMounted(() => {
  if (hotels.value.length === 0) loadHotels()
})
</script>

<template>
  <div>
    <label class="block text-sm font-medium text-gray-700 mb-1">Hôtel</label>
    <select
      :value="modelValue"
      @change="emit('update:modelValue', $event.target.value)"
      class="w-full rounded-lg border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 text-sm"
      :disabled="loading"
    >
      <option value="">-- Sélectionner un hôtel --</option>
      <option v-for="id in hotels" :key="id" :value="id">{{ id }}</option>
    </select>
  </div>
</template>
