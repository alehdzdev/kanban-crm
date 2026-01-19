import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'
import Signup from '../views/Signup.vue'
import Layout from '../components/Layout.vue'

import Dashboard from '../views/Dashboard.vue'
import Customers from '../views/Customers.vue'
import Contacts from '../views/Contacts.vue'
import Interactions from '../views/Interactions.vue'
import Leads from '../views/Leads.vue'
import Deals from '../views/Deals.vue'

const routes = [
  // Rutas públicas
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { requiresAuth: false }
  },
  {
    path: '/signup',
    name: 'Signup',
    component: Signup,
    meta: { requiresAuth: false }
  },

  // Rutas protegidas con Layout global
  {
    path: '/',
    component: Layout, 
    meta: { requiresAuth: true },
    children: [
      { path: '', redirect: '/dashboard' },
      { path: 'dashboard', name: 'Dashboard', component: Dashboard },
      { path: 'customers', name: 'Customers', component: Customers },
      { path: 'contacts', name: 'Contacts', component: Contacts },
      { path: 'interactions', name: 'Interactions', component: Interactions },
      { path: 'leads', name: 'Leads', component: Leads },
      { path: 'deals', name: 'Deals', component: Deals }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Guardia de autenticación
router.beforeEach((to, from, next) => {
  const isAuthenticated = localStorage.getItem('access_token')

  if (to.meta.requiresAuth && !isAuthenticated) {
    next('/login')
  } else if (!to.meta.requiresAuth && isAuthenticated && (to.path === '/login' || to.path === '/signup')) {
    next('/dashboard')
  } else {
    next()
  }
})

export default router
