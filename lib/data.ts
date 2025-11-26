// Insurance MIS Data - Based on actual data structure from Python app
// Mimicking the structure from data_processor.py

export interface PolicyData {
  id: string
  login_date: Date
  sold_at: Date
  policy_start_date: Date
  policy_end_date: Date
  premium_amount: number
  paying_amount: number
  payin_commission: number
  payout_commission: number
  product: string
  product_category: string
  company_name: string
  business_type: string
  sold_by_name: string
  sold_by: string
  state: string
  policy_status: string
  idv?: number
  sum_insured?: number
  gst: number
  third_party_premium?: number
  own_damage_premium?: number
  commission_percentage?: number
  branch_name?: string
  reports_to?: string
}

// Sample data generator
export function generateSampleData(): PolicyData[] {
  const products = [
    { name: "Two Wheeler - Comprehensive", category: "Two Wheeler" },
    { name: "Four Wheeler - Private Car", category: "Four Wheeler" },
    { name: "Commercial Vehicle - GCV", category: "Commercial Vehicle" },
    { name: "Health Insurance - Individual", category: "Health" },
    { name: "Health Insurance - Family Floater", category: "Health" },
    { name: "Life Insurance - Term Plan", category: "Life" },
    { name: "Travel Insurance", category: "Travel" },
  ]

  const companies = [
    "HDFC ERGO",
    "ICICI Lombard",
    "Bajaj Allianz",
    "New India Assurance",
    "Tata AIG",
    "Oriental Insurance",
    "United India Insurance",
  ]

  const sellers = [
    { id: "S001", name: "Rajesh Kumar", manager: "M001" },
    { id: "S002", name: "Priya Singh", manager: "M001" },
    { id: "S003", name: "Amit Patel", manager: "M002" },
    { id: "S004", name: "Neha Sharma", manager: "M002" },
    { id: "S005", name: "Vikram Reddy", manager: "M001" },
    { id: "S006", name: "Anita Desai", manager: "M002" },
    { id: "S007", name: "Ravi Verma", manager: "M001" },
    { id: "S008", name: "Sunita Rao", manager: "M002" },
  ]

  const states = ["Maharashtra", "Karnataka", "Delhi", "Tamil Nadu", "Gujarat", "Telangana", "West Bengal", "Rajasthan"]

  const businessTypes = ["New Business", "Renewal", "Rollover"]

  const data: PolicyData[] = []

  // Generate 1000 sample policies over last 12 months
  const today = new Date()
  for (let i = 0; i < 1000; i++) {
    const daysAgo = Math.floor(Math.random() * 365)
    const soldDate = new Date(today)
    soldDate.setDate(soldDate.getDate() - daysAgo)

    const product = products[Math.floor(Math.random() * products.length)]
    const seller = sellers[Math.floor(Math.random() * sellers.length)]
    const company = companies[Math.floor(Math.random() * companies.length)]
    const state = states[Math.floor(Math.random() * states.length)]
    const businessType = businessTypes[Math.floor(Math.random() * businessTypes.length)]

    // Generate premium based on product type
    let basePremium = 0
    switch (product.category) {
      case "Two Wheeler":
        basePremium = 2000 + Math.random() * 5000
        break
      case "Four Wheeler":
        basePremium = 8000 + Math.random() * 25000
        break
      case "Commercial Vehicle":
        basePremium = 15000 + Math.random() * 50000
        break
      case "Health":
        basePremium = 5000 + Math.random() * 30000
        break
      case "Life":
        basePremium = 10000 + Math.random() * 100000
        break
      case "Travel":
        basePremium = 500 + Math.random() * 3000
        break
      default:
        basePremium = 5000 + Math.random() * 20000
    }

    const premium = Math.round(basePremium)
    const gst = Math.round(premium * 0.18)
    const payinCommission = Math.round(premium * (0.15 + Math.random() * 0.15)) // 15-30%
    const payoutCommission = Math.round(payinCommission * (0.2 + Math.random() * 0.5)) // 20-70% of payin

    const policyStart = new Date(soldDate)
    policyStart.setDate(policyStart.getDate() + Math.floor(Math.random() * 30))

    const policyEnd = new Date(policyStart)
    policyEnd.setFullYear(policyEnd.getFullYear() + 1)

    data.push({
      id: `POL${String(i + 1).padStart(6, "0")}`,
      login_date: soldDate,
      sold_at: soldDate,
      policy_start_date: policyStart,
      policy_end_date: policyEnd,
      premium_amount: premium,
      paying_amount: premium + gst,
      payin_commission: payinCommission,
      payout_commission: payoutCommission,
      product: product.name,
      product_category: product.category,
      company_name: company,
      business_type: businessType,
      sold_by_name: seller.name,
      sold_by: seller.id,
      state: state,
      policy_status: Math.random() > 0.1 ? "Active" : "Expired",
      gst: gst,
      commission_percentage: Math.round((payinCommission / premium) * 100),
      branch_name: `${state} Branch`,
      reports_to: seller.manager,
    })
  }

  return data
}

// Analytics functions
export class InsuranceAnalytics {
  private data: PolicyData[]

  constructor(data: PolicyData[]) {
    this.data = data
  }

  getTotalRevenue(): number {
    return this.data.reduce((sum, policy) => sum + policy.premium_amount, 0)
  }

  getTotalPolicies(): number {
    return this.data.length
  }

  getUniqueCustomers(): number {
    // Estimate unique customers (in real app, would use customer_id)
    return Math.floor(this.data.length * 0.75)
  }

  getRepeatCustomerRate(): number {
    // Mock repeat customer rate calculation
    const uniqueCustomers = this.getUniqueCustomers()
    const totalPolicies = this.getTotalPolicies()
    const repeatRate = ((totalPolicies - uniqueCustomers) / uniqueCustomers) * 100
    return Math.min(repeatRate, 45)
  }

  getProductPerformance() {
    const products = new Map<string, { revenue: number; policies: number }>()

    this.data.forEach((policy) => {
      const existing = products.get(policy.product_category) || { revenue: 0, policies: 0 }
      products.set(policy.product_category, {
        revenue: existing.revenue + policy.premium_amount,
        policies: existing.policies + 1,
      })
    })

    return Array.from(products.entries())
      .map(([product, data]) => ({
        product,
        revenue: data.revenue,
        policies: data.policies,
        avgPremium: data.revenue / data.policies,
      }))
      .sort((a, b) => b.revenue - a.revenue)
  }

  getSellerPerformance() {
    const sellers = new Map<string, { revenue: number; policies: number }>()

    this.data.forEach((policy) => {
      const existing = sellers.get(policy.sold_by_name) || { revenue: 0, policies: 0 }
      sellers.set(policy.sold_by_name, {
        revenue: existing.revenue + policy.premium_amount,
        policies: existing.policies + 1,
      })
    })

    return Array.from(sellers.entries())
      .map(([seller, data]) => ({
        seller,
        revenue: data.revenue,
        policies: data.policies,
        avgPremium: data.revenue / data.policies,
      }))
      .sort((a, b) => b.revenue - a.revenue)
  }

  getMonthlyRevenueTrend() {
    const monthly = new Map<string, { revenue: number; policies: number }>()

    this.data.forEach((policy) => {
      const date = new Date(policy.sold_at)
      const monthKey = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}`
      const monthLabel = date.toLocaleDateString("en-US", { month: "short", year: "numeric" })

      const existing = monthly.get(monthKey) || { revenue: 0, policies: 0 }
      monthly.set(monthKey, {
        revenue: existing.revenue + policy.premium_amount,
        policies: existing.policies + 1,
      })
    })

    return Array.from(monthly.entries())
      .map(([key, data]) => {
        const [year, month] = key.split("-")
        const date = new Date(Number.parseInt(year), Number.parseInt(month) - 1)
        return {
          month: date.toLocaleDateString("en-US", { month: "short" }),
          revenue: data.revenue,
          policies: data.policies,
        }
      })
      .sort((a, b) => {
        const monthOrder = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        return monthOrder.indexOf(a.month) - monthOrder.indexOf(b.month)
      })
      .slice(-6)
  }

  getStateBreakdown() {
    const states = new Map<string, { revenue: number; policies: number; commission: number }>()

    this.data.forEach((policy) => {
      const existing = states.get(policy.state) || { revenue: 0, policies: 0, commission: 0 }
      states.set(policy.state, {
        revenue: existing.revenue + policy.premium_amount,
        policies: existing.policies + 1,
        commission: existing.commission + policy.payin_commission,
      })
    })

    return Array.from(states.entries())
      .map(([state, data]) => ({
        state,
        revenue: data.revenue,
        policies: data.policies,
        commission: data.commission,
        avgPremium: data.revenue / data.policies,
      }))
      .sort((a, b) => b.revenue - a.revenue)
  }

  getBusinessTypeBreakdown() {
    const types = new Map<string, { revenue: number; policies: number }>()

    this.data.forEach((policy) => {
      const existing = types.get(policy.business_type) || { revenue: 0, policies: 0 }
      types.set(policy.business_type, {
        revenue: existing.revenue + policy.premium_amount,
        policies: existing.policies + 1,
      })
    })

    return Array.from(types.entries())
      .map(([type, data]) => ({
        type,
        revenue: data.revenue,
        policies: data.policies,
        percentage: 0, // Will be calculated in component
      }))
      .sort((a, b) => b.revenue - a.revenue)
  }

  getCompanyBreakdown() {
    const companies = new Map<string, { revenue: number; policies: number }>()

    this.data.forEach((policy) => {
      const existing = companies.get(policy.company_name) || { revenue: 0, policies: 0 }
      companies.set(policy.company_name, {
        revenue: existing.revenue + policy.premium_amount,
        policies: existing.policies + 1,
      })
    })

    return Array.from(companies.entries())
      .map(([company, data]) => ({
        company,
        revenue: data.revenue,
        policies: data.policies,
        avgPremium: data.revenue / data.policies,
      }))
      .sort((a, b) => b.revenue - a.revenue)
  }

  getProductDetailedBreakdown() {
    const products = new Map<string, { revenue: number; policies: number; commission: number }>()

    this.data.forEach((policy) => {
      const existing = products.get(policy.product) || { revenue: 0, policies: 0, commission: 0 }
      products.set(policy.product, {
        revenue: existing.revenue + policy.premium_amount,
        policies: existing.policies + 1,
        commission: existing.commission + policy.payin_commission,
      })
    })

    return Array.from(products.entries())
      .map(([product, data]) => ({
        product,
        revenue: data.revenue,
        policies: data.policies,
        commission: data.commission,
        avgPremium: data.revenue / data.policies,
        margin: (data.commission / data.revenue) * 100,
      }))
      .sort((a, b) => b.revenue - a.revenue)
  }
}

export const formatCurrency = (value: number): string => {
  if (value >= 10000000) return `₹${(value / 10000000).toFixed(2)}Cr`
  if (value >= 100000) return `₹${(value / 100000).toFixed(2)}L`
  if (value >= 1000) return `₹${(value / 1000).toFixed(2)}K`
  return `₹${value.toFixed(2)}`
}

export const sampleInsuranceData = generateSampleData()
