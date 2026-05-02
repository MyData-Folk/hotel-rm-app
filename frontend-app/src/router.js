import { createRouter, createWebHistory } from 'vue-router'
import SimulatorView from './views/SimulatorView.vue'
import AvailabilityView from './views/AvailabilityView.vue'
import AdminView from './views/AdminView.vue'

const routes = [
  { path: '/', redirect: '/simulator' },
  { path: '/simulator', name: 'Simulator', component: SimulatorView },
  { path: '/availability', name: 'Availability', component: AvailabilityView },
  { path: '/admin', name: 'Admin', component: AdminView },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
