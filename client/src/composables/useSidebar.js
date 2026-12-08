import { ref, watch } from 'vue'

const STORAGE_KEY = 'sidebar-collapsed'
const smallScreen = window.matchMedia('(max-width: 1024px)')

// Un choix explicite de l'utilisateur prime ; sinon la taille d'écran décide
const saved = localStorage.getItem(STORAGE_KEY)
const collapsed = ref(saved === null ? smallScreen.matches : saved === 'true')
let userChose = saved !== null

smallScreen.addEventListener('change', (e) => {
  if (!userChose) collapsed.value = e.matches
})

watch(collapsed, (value) => {
  if (userChose) localStorage.setItem(STORAGE_KEY, String(value))
})

/** État replié de la sidebar, partagé et mémorisé entre les rechargements. */
export function useSidebar() {
  const toggle = () => {
    userChose = true
    collapsed.value = !collapsed.value
  }

  return { collapsed, toggle }
}
