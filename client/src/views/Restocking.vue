<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <div class="card budget-card">
        <div class="budget-header">
          <label for="budget-slider" class="budget-label">{{ t('restocking.budget') }}</label>
          <span class="budget-value">{{ money(budget) }}</span>
        </div>
        <input
          id="budget-slider"
          v-model.number="budget"
          type="range"
          min="0"
          :max="maxBudget"
          step="100"
          class="budget-slider"
        >
        <div class="budget-range">
          <span>{{ money(0) }}</span>
          <span>{{ money(maxBudget) }}</span>
        </div>
      </div>

      <div class="stats-grid">
        <div class="stat-card info">
          <div class="stat-label">{{ t('restocking.selectedTotal') }}</div>
          <div class="stat-value">{{ money(selectedTotal) }}</div>
        </div>
        <div class="stat-card success">
          <div class="stat-label">{{ t('restocking.remainingBudget') }}</div>
          <div class="stat-value">{{ money(budget - selectedTotal) }}</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t('restocking.leadTime') }}</div>
          <div class="stat-value">{{ t('restocking.days', { count: maxLeadTime }) }}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('restocking.recommended') }} ({{ selectedLines.length }})</h3>
          <button
            type="button"
            class="place-order"
            :disabled="selectedLines.length === 0 || submitting"
            @click="placeOrder"
          >
            {{ submitting ? t('restocking.placing') : t('restocking.placeOrder') }}
          </button>
        </div>

        <div v-if="submitError" class="error submit-message">{{ submitError }}</div>
        <div v-if="lastOrder" class="submit-message success-message">
          {{ t('restocking.orderPlaced', { number: lastOrder.order_number }) }}
          <router-link to="/orders">{{ t('restocking.viewOrders') }}</router-link>
        </div>

        <div v-if="recommendations.length === 0" class="empty">{{ t('restocking.empty') }}</div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th class="col-check"></th>
                <th>{{ t('demand.table.sku') }}</th>
                <th>{{ t('demand.table.itemName') }}</th>
                <th>{{ t('demand.table.trend') }}</th>
                <th>{{ t('restocking.table.quantity') }}</th>
                <th>{{ t('restocking.table.unitCost') }}</th>
                <th>{{ t('restocking.table.lineTotal') }}</th>
                <th>{{ t('restocking.table.leadTime') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="line in recommendations"
                :key="line.sku"
                :class="{ excluded: excludedSkus.has(line.sku) }"
              >
                <td class="col-check">
                  <input
                    type="checkbox"
                    :checked="!excludedSkus.has(line.sku)"
                    :aria-label="line.name"
                    @change="toggleLine(line.sku)"
                  >
                </td>
                <td><strong>{{ line.sku }}</strong></td>
                <td>{{ translateProductName(line.name) }}</td>
                <td><span :class="['badge', line.trend]">{{ t(`trends.${line.trend}`) }}</span></td>
                <td>{{ line.quantity }}</td>
                <td>{{ money(line.unitCost, 2) }}</td>
                <td><strong>{{ money(line.lineTotal, 2) }}</strong></td>
                <td>{{ t('restocking.days', { count: line.leadTimeDays }) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrencyWithDecimals } from '../utils/currency'

const TREND_RANK = { increasing: 0, stable: 1, decreasing: 2 }

export default {
  name: 'Restocking',
  setup() {
    const { t, currentCurrency, translateProductName } = useI18n()
    const loading = ref(true)
    const error = ref(null)
    const forecasts = ref([])
    const budget = ref(2000)
    const excludedSkus = ref(new Set())
    const submitting = ref(false)
    const submitError = ref(null)
    const lastOrder = ref(null)

    const money = (amount, decimals = 0) =>
      formatCurrencyWithDecimals(amount, currentCurrency.value, decimals)

    // Items whose forecast exceeds current demand, most urgent first
    const shortfalls = computed(() =>
      forecasts.value
        .map(f => ({
          sku: f.item_sku,
          name: f.item_name,
          trend: f.trend,
          unitCost: f.unit_cost,
          leadTimeDays: f.lead_time_days,
          shortfall: f.forecasted_demand - f.current_demand
        }))
        .filter(item => item.shortfall > 0)
        .sort((a, b) =>
          (TREND_RANK[a.trend] ?? 3) - (TREND_RANK[b.trend] ?? 3) ||
          b.shortfall * b.unitCost - a.shortfall * a.unitCost
        )
    )

    const maxBudget = computed(() => {
      const total = shortfalls.value.reduce((sum, item) => sum + item.shortfall * item.unitCost, 0)
      return Math.ceil(total / 100) * 100
    })

    // Greedy fill: the first item that no longer fits gets what is left
    const recommendations = computed(() => {
      let remaining = budget.value
      const lines = []
      for (const item of shortfalls.value) {
        const quantity = Math.min(item.shortfall, Math.floor(remaining / item.unitCost))
        if (quantity <= 0) continue
        const lineTotal = Math.round(quantity * item.unitCost * 100) / 100
        remaining -= lineTotal
        lines.push({ ...item, quantity, lineTotal })
      }
      return lines
    })

    const selectedLines = computed(() =>
      recommendations.value.filter(line => !excludedSkus.value.has(line.sku))
    )

    const selectedTotal = computed(() =>
      Math.round(selectedLines.value.reduce((sum, line) => sum + line.lineTotal, 0) * 100) / 100
    )

    const maxLeadTime = computed(() =>
      selectedLines.value.reduce((max, line) => Math.max(max, line.leadTimeDays), 0)
    )

    const toggleLine = (sku) => {
      const next = new Set(excludedSkus.value)
      next.has(sku) ? next.delete(sku) : next.add(sku)
      excludedSkus.value = next
    }

    const placeOrder = async () => {
      try {
        submitting.value = true
        submitError.value = null
        lastOrder.value = await api.createRestockingOrder({
          budget: budget.value,
          items: selectedLines.value.map(line => ({ sku: line.sku, quantity: line.quantity }))
        })
      } catch (err) {
        submitError.value = err.response?.data?.detail || t('restocking.orderFailed')
      } finally {
        submitting.value = false
      }
    }

    const loadForecasts = async () => {
      try {
        loading.value = true
        forecasts.value = await api.getDemandForecasts()
      } catch (err) {
        error.value = 'Failed to load demand forecasts: ' + err.message
      } finally {
        loading.value = false
      }
    }

    onMounted(loadForecasts)

    return {
      t,
      translateProductName,
      loading,
      error,
      budget,
      maxBudget,
      money,
      recommendations,
      selectedLines,
      selectedTotal,
      maxLeadTime,
      excludedSkus,
      toggleLine,
      submitting,
      submitError,
      lastOrder,
      placeOrder
    }
  }
}
</script>

<style scoped>
.budget-card {
  margin-bottom: 1.5rem;
}

.budget-header {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 1rem;
}

.budget-label {
  font-size: 0.875rem;
  font-weight: 600;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.budget-value {
  font-size: 1.75rem;
  font-weight: 700;
  color: #0f172a;
}

.budget-slider {
  width: 100%;
  accent-color: #0f172a;
  cursor: pointer;
}

.budget-range {
  display: flex;
  justify-content: space-between;
  font-size: 0.813rem;
  color: #64748b;
  margin-top: 0.5rem;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.place-order {
  background: #0f172a;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 0.625rem 1.25rem;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}

.place-order:hover:not(:disabled) {
  background: #334155;
}

.place-order:disabled {
  background: #cbd5e1;
  cursor: not-allowed;
}

.submit-message {
  margin: 0 0 1rem;
}

.success-message {
  padding: 0.75rem 1rem;
  background: #d1fae5;
  color: #065f46;
  border-radius: 8px;
  font-weight: 500;
}

.success-message a {
  margin-left: 0.5rem;
  color: #065f46;
  font-weight: 600;
}

.col-check {
  width: 40px;
}

tr.excluded td {
  color: #94a3b8;
}

.empty {
  padding: 2rem;
  text-align: center;
  color: #64748b;
}
</style>
