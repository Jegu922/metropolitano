// src/router/index.js
import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

import AppLayout from '../layouts/AppLayout.vue' 
import AuthLayout from '../layouts/AuthLayout.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/dashboard',
      component: AppLayout, 
      meta: { requiresAuth: true },
      children: [
        {
          path: 'dashboard',
          name: 'dashboard',
          component: () => import('../views/DashboardView.vue'),
        },
        {
          path: 'monitoreo', 
          name: 'monitoreo',
          component: () => import('../views/MonitoreoView.vue'),
        },
        { 
          path: 'control-central',
          name: 'control-central',
          component: () => import('../views/ControlCentralView.vue'),
        },
        { 
          path: 'gestion-flota',
          name: 'gestion-flota',
          component: () => import('../views/GestionFlotaView.vue'),
        },
        { 
          path: 'analitica',
          name: 'analitica',
          component: () => import('../views/AnaliticaView.vue'),
        }
        
      ]
    },
    {
      path: '/auth',
      component: AuthLayout,
      children: [
        { path: '/login', name: 'login', component: () => import('../components/LoginPage.vue') },
        { path: '/register', name: 'register', component: () => import('../components/RegisterPage.vue') },
      ]
    },
  ]
})

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next({ name: 'login' })
  } else if ((to.name === 'login' || to.name === 'register') && authStore.isAuthenticated) {
    next({ name: 'dashboard' })
  } else {
    next()
  }
})

export default router