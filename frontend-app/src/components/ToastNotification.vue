<script setup>
import { ref, watch } from 'vue'
import { X } from 'lucide-vue-next'

const props = defineProps({ message: String, type: { type: String, default: 'info' } })
const emit = defineEmits(['close'])

const visible = ref(true)

watch(() => props.message, () => {
  visible.value = true
  setTimeout(() => emit('close'), 4000)
})
</script>

<template>
  <div
    v-if="visible && message"
    class="fixed top-4 right-4 z-50 flex items-center gap-3 px-4 py-3 rounded-lg shadow-lg text-sm font-medium"
    :class="{
      'bg-green-50 text-green-800 border border-green-200': type === 'success',
      'bg-red-50 text-red-800 border border-red-200': type === 'error',
      'bg-blue-50 text-blue-800 border border-blue-200': type === 'info',
    }"
  >
    <span>{{ message }}</span>
    <button @click="emit('close')" class="p-0.5 hover:opacity-70">
      <X class="w-4 h-4" />
    </button>
  </div>
</template>
