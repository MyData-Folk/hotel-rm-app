<script setup>
import { RouterLink, RouterView } from 'vue-router'
import { BarChart3, Calendar, Settings } from 'lucide-vue-next'
</script>

<template>
  <div class="min-h-screen bg-gray-50">
    <nav class="bg-gradient-to-r from-indigo-600 to-purple-700 shadow-lg">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between h-16">
          <div class="flex items-center gap-2">
            <BarChart3 class="w-6 h-6 text-white" />
            <span class="text-white font-bold text-lg">HotelVision</span>
          </div>
          <div class="flex gap-1">
            <RouterLink
              to="/simulator"
              class="px-4 py-2 rounded-lg text-sm font-medium text-white/80 hover:text-white hover:bg-white/10 transition"
              active-class="!text-white bg-white/20"
            >
              <BarChart3 class="w-4 h-4 inline mr-1" />
              Simulation
            </RouterLink>
            <RouterLink
              to="/availability"
              class="px-4 py-2 rounded-lg text-sm font-medium text-white/80 hover:text-white hover:bg-white/10 transition"
              active-class="!text-white bg-white/20"
            >
              <Calendar class="w-4 h-4 inline mr-1" />
              Disponibilités
            </RouterLink>
            <RouterLink
              to="/admin"
              class="px-4 py-2 rounded-lg text-sm font-medium text-white/80 hover:text-white hover:bg-white/10 transition"
              active-class="!text-white bg-white/20"
            >
              <Settings class="w-4 h-4 inline mr-1" />
              Admin
            </RouterLink>
          </div>
        </div>
      </div>
    </nav>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <RouterView />
    </main>
  </div>
</template>
