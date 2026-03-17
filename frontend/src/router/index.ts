import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('../pages/LoginPage.vue'),
    },
    {
      path: '/',
      redirect: '/dashboard',
    },
    {
      path: '/dashboard',
      name: 'Dashboard',
      component: () => import('../pages/DashboardPage.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/simulation',
      name: 'Simulation',
      component: () => import('../pages/SimulationPage.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/data-entry',
      name: 'DataEntry',
      component: () => import('../pages/DataEntryPage.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/agent-center',
      name: 'AgentCenter',
      component: () => import('../pages/AgentCenterPage.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/indicators',
      name: 'Indicators',
      component: () => import('../pages/IndicatorsPage.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/entities',
      name: 'Entities',
      component: () => import('../pages/EntitiesPage.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/datasources',
      name: 'Datasources',
      component: () => import('../pages/DatasourcesPage.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/settings/products',
      name: 'SettingsProducts',
      component: () => import('../pages/SettingsProductsPage.vue'),
      meta: { requiresAuth: true },
    },
  ],
})

router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem('token')
  if (to.meta.requiresAuth && !token) {
    next('/login')
  } else if (to.path === '/login' && token) {
    next('/dashboard')
  } else {
    next()
  }
})

export default router
