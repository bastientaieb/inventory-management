# CLAUDE.md - Client

Vue 3 + Vite frontend. Run `npm run dev` (port 3000) or `npm run build` from `client/`. Repo-wide rules are in the root `CLAUDE.md`.

- **Vue style**: views and `App.vue` use `export default { setup() { ... return {...} } }`; components use `<script setup>`. Match the file you edit; in `setup()` files, anything the template uses must be returned
- **Imports**: relative paths only. Vite has no `@/` alias, and there is no `@vueuse` or other UI library: only `vue`, `vue-router`, `axios`
- **API calls**: go through `src/api.js` (base URL hard-coded to `http://localhost:8001/api`). It skips any filter whose value is `'all'`
- **Filters**: `useFilters()` returns module-level refs shared by all views. Views `watch` them and reload; do not copy them into local state
- **i18n**: UI text goes through `t('section.key')` from `useI18n()`. Add every new key to both `src/locales/en.js` and `src/locales/ja.js`
- **Money**: API amounts are USD. Display them with `formatCurrency` from `src/utils/currency.js`, which converts to JPY (fixed rate) when the locale is `ja`. A raw `toLocaleString` stays in dollars in Japanese
- **Auth**: `useAuth` is a mock user with locale-dependent fields; there is no login or token
- **Styles**: global styles live in `App.vue`, component styles are `scoped`. Charts are hand-written SVG, no chart library
