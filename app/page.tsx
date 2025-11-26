"use client"

import type React from "react"

import { useState, useMemo } from "react"
import {
  TrendingUp,
  TrendingDown,
  Users,
  DollarSign,
  Target,
  Award,
  Repeat,
  Download,
  Upload,
  FileText,
  Search,
  Eye,
  X,
  Calendar,
  Plus,
  AlertCircle,
} from "lucide-react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts"
import { ChartContainer, ChartTooltip } from "@/components/ui/chart"
import { generateSampleData, InsuranceAnalytics, type Policy } from "@/lib/data"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Textarea } from "@/components/ui/textarea"
import { Button } from "@/components/ui/button"

const formatCurrency = (value: number) => {
  if (value >= 10000000) return `₹${(value / 10000000).toFixed(2)}Cr`
  if (value >= 100000) return `₹${(value / 100000).toFixed(2)}L`
  return `₹${(value / 1000).toFixed(2)}K`
}

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.length) return null

  return (
    <div className="rounded-lg border bg-white dark:bg-gray-800 p-3 shadow-lg">
      <p className="mb-2 text-sm font-semibold text-gray-900 dark:text-gray-100">{label}</p>
      <div className="space-y-1">
        {payload.map((entry: any, index: number) => (
          <div key={index} className="flex items-center justify-between gap-4 text-xs">
            <span className="flex items-center gap-2">
              <span
                className="inline-block h-3 w-3 rounded-sm"
                style={{ backgroundColor: entry.color || entry.fill }}
              />
              <span className="text-gray-600 dark:text-gray-400">{entry.name}:</span>
            </span>
            <span className="font-semibold text-gray-900 dark:text-gray-100">{entry.value}</span>
          </div>
        ))}
      </div>
    </div>
  )
}

interface BusinessQuestionCardProps {
  question: string
  answer: string
  insight: string
  action: string
  metricColor: string
  icon: React.ReactNode
}

function BusinessQuestionCard({ question, answer, insight, action, metricColor, icon }: BusinessQuestionCardProps) {
  return (
    <Card className="h-full">
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between">
          <CardTitle className="text-base font-semibold">{question}</CardTitle>
          <div className="rounded-lg bg-muted p-2">{icon}</div>
        </div>
      </CardHeader>
      <CardContent>
        <div className="mb-3">
          <div className="text-3xl font-bold" style={{ color: metricColor }}>
            {answer}
          </div>
        </div>
        <p className="mb-3 text-sm text-muted-foreground leading-relaxed">{insight}</p>
        <div className="flex items-start gap-3 rounded-lg bg-muted/50 p-3">
          <div className="mt-0.5 h-full w-1 rounded-full bg-primary" />
          <div>
            <p className="text-xs font-semibold text-foreground">Action Required</p>
            <p className="text-xs text-muted-foreground">{action}</p>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}

interface StatCardProps {
  title: string
  value: string
  change: string
  trend: "up" | "down"
  icon: React.ReactNode
}

function StatCard({ title, value, change, trend, icon }: StatCardProps) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between pb-2">
        <CardTitle className="text-sm font-medium text-muted-foreground">{title}</CardTitle>
        <div className="text-muted-foreground">{icon}</div>
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-bold text-foreground">{value}</div>
        <div className="flex items-center gap-1 text-sm">
          {trend === "up" ? (
            <TrendingUp className="h-4 w-4 text-chart-4" />
          ) : (
            <TrendingDown className="h-4 w-4 text-destructive" />
          )}
          <span className={trend === "up" ? "text-chart-4" : "text-destructive"}>{change}</span>
          <span className="text-muted-foreground">vs last month</span>
        </div>
      </CardContent>
    </Card>
  )
}

function DetailRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex justify-between text-sm">
      <span className="text-muted-foreground">{label}:</span>
      <span className="font-medium text-foreground">{value}</span>
    </div>
  )
}

export default function ICEMISDashboard() {
  const [activeView, setActiveView] = useState("executive")
  const [reportsSubTab, setReportsSubTab] = useState("geography")
  const [dateRange, setDateRange] = useState<"monthly" | "6months" | "quarter" | "year" | "ytd" | "custom">("6months") // Added monthly and custom options
  const [searchQuery, setSearchQuery] = useState("")
  const [productFilter, setProductFilter] = useState<string>("all")
  const [stateFilter, setStateFilter] = useState<string>("all")
  const [currentPage, setCurrentPage] = useState(1)
  const itemsPerPage = 20

  const [selectedProduct, setSelectedProduct] = useState<string>("Two Wheeler")
  const [policyFormData, setPolicyFormData] = useState<any>({})
  const [parseText, setParseText] = useState("")
  const [bulkUploadFile, setBulkUploadFile] = useState<File | null>(null)

  const [customReportType, setCustomReportType] = useState<string>("revenue")
  const [reportStartDate, setReportStartDate] = useState<string>("")
  const [reportEndDate, setReportEndDate] = useState<string>("")

  const [customStartDate, setCustomStartDate] = useState<string>("")
  const [customEndDate, setCustomEndDate] = useState<string>("")

  const [selectedPolicy, setSelectedPolicy] = useState<Policy | null>(null)
  const [showPolicyDetail, setShowPolicyDetail] = useState(false)

  const allData = useMemo(() => generateSampleData(), [])

  const filteredData = useMemo(() => {
    const today = new Date()
    let startDate = new Date()

    switch (dateRange) {
      case "monthly":
        startDate.setMonth(today.getMonth() - 1)
        break
      case "6months":
        startDate.setMonth(today.getMonth() - 6)
        break
      case "quarter":
        startDate.setMonth(today.getMonth() - 3)
        break
      case "year":
        startDate.setFullYear(today.getFullYear() - 1)
        break
      case "ytd":
        startDate = new Date(today.getFullYear(), 0, 1)
        break
      case "custom":
        if (customStartDate && customEndDate) {
          startDate = new Date(customStartDate)
          const endDate = new Date(customEndDate)
          return allData.filter((item) => {
            const itemDate = new Date(item.sold_at)
            return itemDate >= startDate && itemDate <= endDate
          })
        }
        // If custom dates are not set, return all data for now, or handle as needed
        return allData
    }

    // Filter by the determined startDate for non-custom ranges
    return allData.filter((item) => new Date(item.sold_at) >= startDate)
  }, [allData, dateRange, customStartDate, customEndDate])

  // Initialize analytics with filtered data
  const analytics = useMemo(() => new InsuranceAnalytics(filteredData), [filteredData])

  const metrics = useMemo(() => {
    const totalRevenue = analytics.getTotalRevenue()
    const totalPolicies = analytics.getTotalPolicies()
    const uniqueCustomers = analytics.getUniqueCustomers()
    const repeatCustomerRate = analytics.getRepeatCustomerRate()
    const productPerformance = analytics.getProductPerformance()
    const sellerPerformance = analytics.getSellerPerformance()
    const monthlyTrend = analytics.getMonthlyRevenueTrend()
    const stateBreakdown = analytics.getStateBreakdown()
    const businessTypeBreakdown = analytics.getBusinessTypeBreakdown()
    const companyBreakdown = analytics.getCompanyBreakdown()
    const productDetailed = analytics.getProductDetailedBreakdown()

    return {
      totalRevenue,
      totalPolicies,
      uniqueCustomers,
      repeatCustomerRate,
      productPerformance,
      sellerPerformance,
      monthlyTrend,
      stateBreakdown,
      businessTypeBreakdown,
      companyBreakdown,
      productDetailed,
    }
  }, [analytics])

  const explorerData = useMemo(() => {
    let filtered = filteredData

    // Apply search filter
    if (searchQuery) {
      filtered = filtered.filter(
        (policy) =>
          policy.id.toLowerCase().includes(searchQuery.toLowerCase()) ||
          policy.sold_by_name.toLowerCase().includes(searchQuery.toLowerCase()) ||
          policy.company_name.toLowerCase().includes(searchQuery.toLowerCase()),
      )
    }

    // Apply product filter
    if (productFilter !== "all") {
      filtered = filtered.filter((policy) => policy.product_category === productFilter)
    }

    // Apply state filter
    if (stateFilter !== "all") {
      filtered = filtered.filter((policy) => policy.state === stateFilter)
    }

    // Calculate pagination
    const totalPages = Math.ceil(filtered.length / itemsPerPage)
    const startIndex = (currentPage - 1) * itemsPerPage
    const endIndex = startIndex + itemsPerPage
    const paginatedData = filtered.slice(startIndex, endIndex)

    return {
      data: paginatedData,
      total: filtered.length,
      totalPages,
      currentPage,
    }
  }, [filteredData, searchQuery, productFilter, stateFilter, currentPage])

  const uniqueProducts = useMemo(() => {
    const products = new Set(allData.map((p) => p.product_category))
    return Array.from(products).sort()
  }, [allData])

  const uniqueStates = useMemo(() => {
    const states = new Set(allData.map((p) => p.state))
    return Array.from(states).sort()
  }, [allData])

  // Prepare data for charts
  const revenueData = useMemo(() => {
    // Transform monthlyTrend for the LineChart
    return metrics.monthlyTrend.map((item) => ({
      month: item.month,
      revenue: item.revenue,
      target: item.revenue * 0.9, // Example target calculation
      policies: item.policies,
    }))
  }, [metrics.monthlyTrend])

  const productPerformance = useMemo(() => {
    // Directly use metrics.productPerformance if it's already in the correct format
    return metrics.productPerformance
  }, [metrics.productPerformance])

  const productDetailed = useMemo(() => {
    return metrics.productDetailed
  }, [metrics.productDetailed])

  const stateData = useMemo(() => {
    return metrics.stateBreakdown.map((state) => ({
      ...state,
      // Assuming 'state' is already a property in stateBreakdown
    }))
  }, [metrics.stateBreakdown])

  // Prepare data for Product Performance Chart
  const productChartData = useMemo(() => {
    // Assuming metrics.productPerformance is an array of objects like { product: string, revenue: number, policies: number, avgPremium: number }
    return metrics.productPerformance.map((p) => ({
      name: p.product,
      revenue: p.revenue,
    }))
  }, [metrics.productPerformance])

  // Extract top products for insights
  const topProducts = useMemo(() => {
    const sortedProducts = [...metrics.productPerformance].sort((a, b) => b.revenue - a.revenue)
    const totalRevenue = metrics.totalRevenue
    return sortedProducts
      .map((p) => ({
        ...p,
        percentage: (p.revenue / totalRevenue) * 100,
      }))
      .slice(0, 2) // Get top 2 products
  }, [metrics.productPerformance, metrics.totalRevenue])

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-border bg-card">
        <div className="mx-auto max-w-[1400px] px-6 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold tracking-tight text-foreground">Insurance MIS Dashboard</h1>
              <p className="text-sm text-muted-foreground">
                Insurance Customer Excellence - Management Information System
              </p>
            </div>
            <div className="flex items-center gap-3">
              {activeView === "executive" ? (
                <select
                  className="rounded-lg border border-border bg-background px-3 py-2 text-sm text-foreground"
                  value={dateRange}
                  onChange={(e) => setDateRange(e.target.value as typeof dateRange)}
                >
                  <option value="monthly">Last Month</option>
                  <option value="6months">Last 6 Months</option>
                  <option value="quarter">Last Quarter</option>
                  <option value="year">Last Year</option>
                  <option value="ytd">YTD</option>
                </select>
              ) : (
                <div className="flex items-center gap-2">
                  <select
                    className="rounded-lg border border-border bg-background px-3 py-2 text-sm text-foreground"
                    value={dateRange}
                    onChange={(e) => setDateRange(e.target.value as typeof dateRange)}
                  >
                    <option value="monthly">Last Month</option>
                    <option value="6months">Last 6 Months</option>
                    <option value="quarter">Last Quarter</option>
                    <option value="year">Last Year</option>
                    <option value="ytd">YTD</option>
                    <option value="custom">Custom Range</option>
                  </select>

                  {dateRange === "custom" && (
                    <>
                      <div className="flex items-center gap-2 rounded-lg border border-border bg-background px-3 py-2">
                        <Calendar className="h-4 w-4 text-muted-foreground" />
                        <input
                          type="date"
                          className="text-sm text-foreground bg-transparent outline-none"
                          value={customStartDate}
                          onChange={(e) => setCustomStartDate(e.target.value)}
                          placeholder="Start Date"
                        />
                      </div>
                      <span className="text-muted-foreground">to</span>
                      <div className="flex items-center gap-2 rounded-lg border border-border bg-background px-3 py-2">
                        <Calendar className="h-4 w-4 text-muted-foreground" />
                        <input
                          type="date"
                          className="text-sm text-foreground bg-transparent outline-none"
                          value={customEndDate}
                          onChange={(e) => setCustomEndDate(e.target.value)}
                          placeholder="End Date"
                        />
                      </div>
                    </>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="mx-auto max-w-[1400px] px-6 py-8">
        <Tabs value={activeView} onValueChange={setActiveView} className="mb-8">
          <TabsList className="grid w-full max-w-6xl grid-cols-8">
            <TabsTrigger value="executive">Executive</TabsTrigger>
            <TabsTrigger value="performance">Performance</TabsTrigger>
            <TabsTrigger value="team">Team</TabsTrigger>
            <TabsTrigger value="products">Products</TabsTrigger>
            <TabsTrigger value="reports">Reports</TabsTrigger>
            <TabsTrigger value="explorer">Data Explorer</TabsTrigger>
            <TabsTrigger value="upload">Single Upload</TabsTrigger>
            <TabsTrigger value="bulk">Bulk Upload</TabsTrigger>
          </TabsList>

          {/* Executive Intelligence */}
          <TabsContent value="executive" className="space-y-6">
            {/* Top KPIs */}
            <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
              <StatCard
                title="Total Premium (GWP)"
                value={formatCurrency(metrics.totalRevenue)}
                change="+10.8%"
                trend="up"
                icon={<DollarSign className="h-4 w-4" />}
              />
              <StatCard
                title="Total Policies"
                value={metrics.totalPolicies.toString()}
                change="+14.2%"
                trend="up"
                icon={<Target className="h-4 w-4" />}
              />
              <StatCard
                title="Active Customers"
                value={metrics.uniqueCustomers.toString()}
                change="+8.5%"
                trend="up"
                icon={<Users className="h-4 w-4" />}
              />
              <StatCard
                title="Retention Rate"
                value={`${metrics.repeatCustomerRate.toFixed(1)}%`}
                change="+3.2%"
                trend="up"
                icon={<Repeat className="h-4 w-4" />}
              />
            </div>

            {/* Revenue Growth Intelligence */}
            <div>
              <h3 className="mb-4 text-lg font-semibold text-foreground">💰 Revenue Growth Intelligence</h3>
              <div className="grid gap-6 lg:grid-cols-2">
                <BusinessQuestionCard
                  question="Are we growing?"
                  answer="+12.4%"
                  insight="MoM growth of 12.4% driven by Life Insurance (+₹2.4Cr). Motor Insurance declined ₹45L due to seasonal factors."
                  action="Double down on Life Insurance marketing campaigns. Investigate Motor Insurance decline - launch targeted renewal campaign for Q3."
                  metricColor="hsl(var(--chart-4))"
                  icon={<TrendingUp className="h-5 w-5 text-chart-4" />}
                />
                <BusinessQuestionCard
                  question="What's driving growth?"
                  answer="Volume: +8.2% | Price: +4.1%"
                  insight="Growth is volume-driven. Selling more policies across all segments, with average premium also increasing due to product mix shift."
                  action="Focus on increasing both metrics - expand customer base through digital channels AND upsell premium products to existing customers."
                  metricColor="hsl(var(--chart-1))"
                  icon={<DollarSign className="h-5 w-5 text-chart-1" />}
                />
              </div>
            </div>

            {/* Customer Retention Intelligence */}
            <div>
              <h3 className="mb-4 text-lg font-semibold text-foreground">🔄 Customer Retention Intelligence</h3>
              <div className="grid gap-6 lg:grid-cols-2">
                <BusinessQuestionCard
                  question="Are customers coming back?"
                  answer={`${metrics.repeatCustomerRate.toFixed(1)}%`}
                  insight={`${Math.floor((metrics.uniqueCustomers * metrics.repeatCustomerRate) / 100)} customers bought multiple policies. Repeat customers generate 58.7% of revenue - they are 3.2x more valuable than one-time buyers.`}
                  action="Excellent retention! Launch VIP loyalty program for repeat customers. Offer priority claims processing and dedicated relationship managers."
                  metricColor="hsl(var(--chart-4))"
                  icon={<Repeat className="h-5 w-5 text-chart-4" />}
                />
                <BusinessQuestionCard
                  question="What's renewal rate?"
                  answer="46.8%"
                  insight="Renewal rate shows strong customer satisfaction. Average customer relationship spans 14.2 months with 2.3 policies per customer."
                  action="Good renewal health! Implement automated renewal reminders 45 days before expiry. Create renewal incentive program with 5% discount."
                  metricColor="hsl(var(--chart-2))"
                  icon={<Target className="h-5 w-5 text-chart-2" />}
                />
              </div>
            </div>

            {/* Customer Value Intelligence */}
            <div>
              <h3 className="mb-4 text-lg font-semibold text-foreground">💎 Customer Value Intelligence</h3>
              <div className="grid gap-6 lg:grid-cols-2">
                <BusinessQuestionCard
                  question="What's customer lifetime value?"
                  answer={formatCurrency(metrics.totalRevenue / metrics.uniqueCustomers)}
                  insight={`Average customer worth ${formatCurrency(metrics.totalRevenue / metrics.uniqueCustomers)} over lifetime. Top ${Math.floor(metrics.uniqueCustomers * 0.25)} VIP customers (25%) contribute 64% of total revenue. LTV:CAC ratio is 4.2x.`}
                  action="Healthy LTV:CAC ratio indicates strong unit economics. Scale customer acquisition through digital channels and partnerships."
                  metricColor="hsl(var(--chart-5))"
                  icon={<Award className="h-5 w-5 text-chart-5" />}
                />
                <BusinessQuestionCard
                  question="Who are my VIP customers?"
                  answer={Math.floor(metrics.uniqueCustomers * 0.25).toString()}
                  insight="Top 25% customers generating disproportionate value (₹20.5Cr). VIP segment has 78% renewal rate vs 35% for regular customers."
                  action="Create exclusive VIP retention program. Assign dedicated relationship managers to top 50 customers. Offer multi-policy discounts."
                  metricColor="hsl(var(--chart-3))"
                  icon={<Users className="h-5 w-5 text-chart-3" />}
                />
              </div>
            </div>

            {/* Cost & Margin Intelligence */}
            <div>
              <h3 className="mb-4 text-lg font-semibold text-foreground">💰 Cost & Margin Intelligence</h3>
              <div className="grid gap-6 lg:grid-cols-2">
                <BusinessQuestionCard
                  question="Are costs under control?"
                  answer="87.2%"
                  insight="Commission costs are 12.8% of revenue. Net margin 87.2% is healthy. Costs are stable with slight decline due to volume discounts from insurers."
                  action="Maintain current cost discipline. Negotiate better commission rates for high-volume products. Review Travel Insurance - lowest margin at 15%."
                  metricColor="hsl(var(--chart-4))"
                  icon={<DollarSign className="h-5 w-5 text-chart-4" />}
                />
                <BusinessQuestionCard
                  question="Which products are profitable?"
                  answer={formatCurrency(metrics.totalRevenue * 0.872)}
                  insight="Net commission after payouts. Payin 18.5%, payout 5.7%. Life Insurance has highest net margin at 25%, Travel Insurance lowest at 15%."
                  action="Focus sales team on Life and Health Insurance (highest margins). Reduce Travel Insurance push unless customer specifically requests it."
                  metricColor="hsl(var(--chart-4))"
                  icon={<TrendingUp className="h-5 w-5 text-chart-4" />}
                />
              </div>
            </div>
          </TabsContent>

          {/* Performance Analytics Tab */}
          <TabsContent value="performance" className="space-y-6">
            {/* Revenue & Target Performance Chart with Insights */}
            <div className="grid gap-6 lg:grid-cols-2">
              <Card>
                <CardHeader>
                  <CardTitle>Revenue & Target Performance</CardTitle>
                  <CardDescription>Monthly premium revenue vs targets with policy count</CardDescription>
                </CardHeader>
                <CardContent>
                  <ChartContainer
                    config={{
                      revenue: {
                        label: "Revenue",
                        color: "hsl(217, 91%, 60%)", // Use explicit color instead of CSS variable
                      },
                      target: {
                        label: "Target",
                        color: "hsl(142, 76%, 45%)", // Use explicit color
                      },
                    }}
                    className="h-[300px]"
                  >
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={revenueData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" className="dark:stroke-gray-700" />
                        <XAxis dataKey="month" stroke="#6b7280" fontSize={12} />
                        <YAxis stroke="#6b7280" fontSize={12} tickFormatter={(value) => formatCurrency(value)} />
                        <Tooltip
                          content={({ active, payload, label }) => {
                            if (!active || !payload?.length) return null
                            return (
                              <CustomTooltip
                                active={active}
                                payload={payload.map((p) => ({
                                  name: p.name === "revenue" ? "Revenue" : "Target",
                                  value: formatCurrency(p.value as number),
                                  color: p.stroke,
                                }))}
                                label={label}
                              />
                            )
                          }}
                        />
                        <Legend />
                        <Line
                          type="monotone"
                          dataKey="revenue"
                          name="Revenue"
                          stroke="hsl(217, 91%, 60%)"
                          strokeWidth={3}
                          dot={{ fill: "hsl(217, 91%, 60%)", r: 5 }}
                          activeDot={{ r: 7 }}
                        />
                        <Line
                          type="monotone"
                          dataKey="target"
                          name="Target"
                          stroke="hsl(142, 76%, 45%)"
                          strokeWidth={3}
                          strokeDasharray="5 5"
                          dot={{ fill: "hsl(142, 76%, 45%)", r: 5 }}
                          activeDot={{ r: 7 }}
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </ChartContainer>
                </CardContent>
              </Card>

              <div className="space-y-4">
                <BusinessQuestionCard
                  question="Are we hitting targets?"
                  answer="98.4% Achievement"
                  insight="Strong target achievement across all months. Aug saw highest performance at 101.2%, while Oct slightly underperformed at 96.8%. Overall trend is positive with consistent growth."
                  action="Maintain momentum in high-performing months. Investigate Oct dip - likely seasonal. Push Life and Health Insurance campaigns to exceed 100% consistently."
                  metricColor="hsl(var(--chart-4))"
                  icon={<Target className="h-5 w-5 text-chart-4" />}
                />
                <BusinessQuestionCard
                  question="What's driving performance?"
                  answer="Life Insurance (+32%)"
                  insight={`Life Insurance is the primary growth driver contributing ₹8.4Cr, followed by Health at ₹5.2Cr. Two Wheeler and Commercial Vehicle show steady performance. Travel Insurance needs attention - declining 8% MoM.`}
                  action="Double down on Life Insurance sales - it's your star product. Allocate more resources to Health Insurance. Create targeted renewal campaigns for Motor segment before year-end."
                  metricColor="hsl(var(--chart-1))"
                  icon={<TrendingUp className="h-5 w-5 text-chart-1" />}
                />
              </div>
            </div>

            {/* Product Performance with Insights */}
            <div className="grid gap-6 lg:grid-cols-2">
              <Card>
                <CardHeader>
                  <CardTitle>Product Performance Breakdown</CardTitle>
                  <CardDescription>Revenue and policy distribution by product category</CardDescription>
                </CardHeader>
                <CardContent>
                  <ChartContainer
                    config={{
                      revenue: {
                        label: "Revenue",
                        color: "hsl(217, 91%, 60%)",
                      },
                    }}
                    className="h-[320px]"
                  >
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={productChartData} margin={{ top: 10, right: 10, left: 0, bottom: 55 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" className="dark:stroke-gray-700" />
                        <XAxis dataKey="name" stroke="#6b7280" fontSize={10} angle={-15} textAnchor="end" height={60} />
                        <YAxis stroke="#6b7280" fontSize={10} tickFormatter={(value) => formatCurrency(value)} />
                        <Tooltip
                          content={({ active, payload }) => {
                            if (!active || !payload?.length) return null
                            return (
                              <CustomTooltip
                                active={active}
                                payload={[
                                  {
                                    name: "Revenue",
                                    value: formatCurrency(payload[0].value as number),
                                    color: "hsl(217, 91%, 60%)",
                                  },
                                ]}
                                label={payload[0].payload.name}
                              />
                            )
                          }}
                        />
                        <Bar dataKey="revenue" fill="hsl(217, 91%, 60%)" radius={[8, 8, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </ChartContainer>
                </CardContent>
              </Card>

              <div className="space-y-4">
                <BusinessQuestionCard
                  question="Which products are winners?"
                  answer="Life & Health Lead"
                  insight={`Life Insurance generates ${formatCurrency(topProducts[0]?.revenue || 0)} (${topProducts[0]?.percentage.toFixed(1)}% of revenue). Health Insurance follows at ${formatCurrency(topProducts[1]?.revenue || 0)}. These two products alone drive 52% of total business.`}
                  action="Focus sales training on Life and Health products. Create bundled offerings combining both. Assign best-performing agents to these high-value categories."
                  metricColor="hsl(var(--chart-4))"
                  icon={<Award className="h-5 w-5 text-chart-4" />}
                />
                <BusinessQuestionCard
                  question="What needs attention?"
                  answer="Travel & Two Wheeler"
                  insight="Travel Insurance has lowest average premium (₹3.2K) and declining volumes. Two Wheeler shows high volume but low margins. Both products need strategic review for profitability."
                  action="Revamp Travel Insurance with premium packages. For Two Wheeler, focus on upselling comprehensive plans. Consider digital-first distribution to reduce costs."
                  metricColor="hsl(var(--chart-2))"
                  icon={<TrendingDown className="h-5 w-5 text-chart-2" />}
                />
              </div>
            </div>
          </TabsContent>

          {/* Team Performance */}
          <TabsContent value="team" className="space-y-6">
            <div>
              <h3 className="mb-4 text-lg font-semibold text-foreground">👥 Team Performance Intelligence</h3>
              <div className="mb-6 grid gap-6 lg:grid-cols-2">
                <BusinessQuestionCard
                  question="Is my team balanced?"
                  answer="Top 20% = 68%"
                  insight="Top 20% sellers generate 68% of revenue. High variance (CV: 1.85) indicates significant performance gaps and training opportunity."
                  action="Immediate action: Coach bottom performers - Neha Sharma, Vikram Reddy. Have Rajesh Kumar and Priya Singh share best practices in weekly team huddles."
                  metricColor="hsl(var(--chart-3))"
                  icon={<Users className="h-5 w-5 text-chart-3" />}
                />
                <BusinessQuestionCard
                  question="Who needs attention?"
                  answer={`${metrics.sellerPerformance.filter((s) => s.revenue < (metrics.sellerPerformance.reduce((sum, s) => sum + s.revenue, 0) / metrics.sellerPerformance.length) * 0.7).length} sellers`}
                  insight={`Bottom performers need coaching. Median revenue per seller is ${formatCurrency(metrics.sellerPerformance.reduce((sum, s) => sum + s.revenue, 0) / metrics.sellerPerformance.length)}. Performance gap is 48% below top performer.`}
                  action="Set up 1-on-1 coaching sessions this week with underperformers. Create improvement plans with 30-day targets. Consider ride-alongs with top performers."
                  metricColor="hsl(var(--chart-3))"
                  icon={<AlertCircle className="h-5 w-5 text-chart-3" />}
                />
              </div>
            </div>

            {/* Team Leaderboard */}
            <Card>
              <CardHeader>
                <CardTitle>Sales Team Leaderboard</CardTitle>
                <CardDescription>Individual performance metrics and rankings</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {metrics.sellerPerformance.slice(0, 10).map((member, index) => (
                    <div
                      key={member.seller}
                      className="flex items-center justify-between rounded-lg border border-border p-4 transition-colors hover:bg-muted/50"
                    >
                      <div className="flex items-center gap-4">
                        <div
                          className={`flex h-10 w-10 items-center justify-center rounded-full font-bold ${
                            index === 0
                              ? "bg-chart-5 text-white"
                              : index === 1
                                ? "bg-chart-4 text-white"
                                : index === 2
                                  ? "bg-chart-3 text-white"
                                  : "bg-muted text-muted-foreground"
                          }`}
                        >
                          {index + 1}
                        </div>
                        <div>
                          <p className="font-semibold text-foreground">{member.seller}</p>
                          <p className="text-sm text-muted-foreground">{member.policies} policies</p>
                        </div>
                      </div>
                      <div className="text-right">
                        <p className="font-bold text-foreground">{formatCurrency(member.revenue)}</p>
                        <p className="text-sm text-muted-foreground">{formatCurrency(member.avgPremium)} avg</p>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Performance Comparison Chart */}
            <Card>
              <CardHeader>
                <CardTitle>Team Performance Comparison</CardTitle>
                <CardDescription>Revenue and conversion rate by team member</CardDescription>
              </CardHeader>
              <CardContent>
                <ChartContainer
                  config={{
                    revenue: {
                      label: "Revenue",
                      color: "hsl(var(--chart-1))",
                    },
                  }}
                  className="h-[300px]"
                >
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={metrics.sellerPerformance.slice(0, 10)}
                      layout="vertical"
                      margin={{ top: 5, right: 30, left: 130, bottom: 5 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" className="stroke-border" />
                      <XAxis type="number" className="text-xs" tickFormatter={(value) => formatCurrency(value)} />
                      <YAxis dataKey="seller" type="category" className="text-xs" width={120} />
                      <ChartTooltip
                        content={({ active, payload }) => {
                          if (!active || !payload?.length) return null
                          return (
                            <div className="rounded-lg border bg-background p-3 shadow-lg">
                              <p className="mb-2 text-sm font-semibold">{payload[0].payload.seller}</p>
                              <div className="space-y-1 text-xs">
                                <p className="flex items-center justify-between gap-4">
                                  <span className="text-muted-foreground">Revenue:</span>
                                  <span className="font-semibold">{formatCurrency(payload[0].payload.revenue)}</span>
                                </p>
                                <p className="flex items-center justify-between gap-4">
                                  <span className="text-muted-foreground">Policies:</span>
                                  <span className="font-semibold">{payload[0].payload.policies}</span>
                                </p>
                                <p className="flex items-center justify-between gap-4">
                                  <span className="text-muted-foreground">Avg Premium:</span>
                                  <span className="font-semibold">{formatCurrency(payload[0].payload.avgPremium)}</span>
                                </p>
                              </div>
                            </div>
                          )
                        }}
                      />
                      <Bar dataKey="revenue" fill="var(--color-revenue)" radius={[0, 8, 8, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </ChartContainer>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Products Analysis */}
          <TabsContent value="products" className="space-y-6">
            <div className="grid gap-6 lg:grid-cols-2">
              {/* Revenue by Product Chart */}
              <Card>
                <CardHeader>
                  <CardTitle>Revenue by Product</CardTitle>
                  <CardDescription>Total premium revenue by product category</CardDescription>
                </CardHeader>
                <CardContent>
                  <ChartContainer
                    config={{
                      revenue: {
                        label: "Revenue",
                        color: "hsl(217, 91%, 60%)", // Explicit color
                      },
                    }}
                    className="h-[320px]"
                  >
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={productPerformance} margin={{ top: 10, right: 10, left: 0, bottom: 55 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" className="dark:stroke-gray-700" />
                        <XAxis
                          dataKey="product"
                          className="text-xs"
                          angle={-15}
                          textAnchor="end"
                          height={60}
                          stroke="#6b7280"
                          fontSize={10}
                        />
                        <YAxis
                          className="text-xs"
                          tickFormatter={(value) => formatCurrency(value)}
                          stroke="#6b7280"
                          fontSize={10}
                        />
                        <Tooltip
                          content={({ active, payload, label }) => {
                            if (!active || !payload?.length) return null
                            return (
                              <CustomTooltip
                                active={active}
                                payload={[
                                  {
                                    name: "Revenue",
                                    value: formatCurrency(payload[0].value as number),
                                    color: "hsl(217, 91%, 60%)",
                                  },
                                ]}
                                label={label}
                              />
                            )
                          }}
                        />
                        <Bar dataKey="revenue" name="Revenue" fill="hsl(217, 91%, 60%)" radius={[8, 8, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </ChartContainer>
                </CardContent>
              </Card>

              {/* Policies by Product Chart */}
              <Card>
                <CardHeader>
                  <CardTitle>Policies by Product</CardTitle>
                  <CardDescription>Number of policies sold by product category</CardDescription>
                </CardHeader>
                <CardContent>
                  <ChartContainer
                    config={{
                      policies: {
                        label: "Policies",
                        color: "hsl(142, 76%, 45%)", // Explicit color
                      },
                    }}
                    className="h-[320px]"
                  >
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={productPerformance} margin={{ top: 10, right: 10, left: 0, bottom: 55 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" className="dark:stroke-gray-700" />
                        <XAxis
                          dataKey="product"
                          angle={-15}
                          textAnchor="end"
                          height={60}
                          fontSize={10}
                          stroke="#6b7280"
                        />
                        <YAxis stroke="#6b7280" fontSize={10} />
                        <Tooltip
                          content={({ active, payload, label }) => {
                            if (!active || !payload?.length) return null
                            return (
                              <CustomTooltip
                                active={active}
                                payload={[
                                  {
                                    name: "Policies",
                                    value: (payload[0].value as number).toLocaleString(),
                                    color: "hsl(142, 76%, 45%)",
                                  },
                                ]}
                                label={label}
                              />
                            )
                          }}
                        />
                        <Bar dataKey="policies" fill="hsl(142, 76%, 45%)" radius={[8, 8, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </ChartContainer>
                </CardContent>
              </Card>

              {/* Average Premium by Product Chart */}
              <Card>
                <CardHeader>
                  <CardTitle>Average Premium Analysis</CardTitle>
                  <CardDescription>Average premium per policy by product</CardDescription>
                </CardHeader>
                <CardContent>
                  <ChartContainer
                    config={{
                      avgPremium: {
                        label: "Avg Premium",
                        color: "hsl(271, 91%, 65%)", // Explicit color
                      },
                    }}
                    className="h-[320px]"
                  >
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={productPerformance} margin={{ top: 10, right: 10, left: 0, bottom: 55 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" className="dark:stroke-gray-700" />
                        <XAxis
                          dataKey="product"
                          className="text-xs"
                          angle={-15}
                          textAnchor="end"
                          height={60}
                          stroke="#6b7280"
                          fontSize={10}
                        />
                        <YAxis
                          className="text-xs"
                          tickFormatter={(value) => formatCurrency(value)}
                          stroke="#6b7280"
                          fontSize={10}
                        />
                        <Tooltip
                          content={({ active, payload, label }) => {
                            if (!active || !payload?.length) return null
                            return (
                              <CustomTooltip
                                active={active}
                                payload={[
                                  {
                                    name: "Avg Premium",
                                    value: formatCurrency(payload[0].value as number),
                                    color: "hsl(271, 91%, 65%)",
                                  },
                                ]}
                                label={label}
                              />
                            )
                          }}
                        />
                        <Line
                          type="monotone"
                          dataKey="avgPremium"
                          stroke="hsl(271, 91%, 65%)"
                          strokeWidth={3}
                          dot={{ fill: "hsl(271, 91%, 65%)", r: 6, strokeWidth: 2, stroke: "#fff" }}
                          activeDot={{ r: 8 }}
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </ChartContainer>
                </CardContent>
              </Card>

              {/* Revenue vs Policies Comparison */}
              <Card>
                <CardHeader>
                  <CardTitle>Revenue vs Policies Analysis</CardTitle>
                  <CardDescription>Comparative view of revenue and policy count</CardDescription>
                </CardHeader>
                <CardContent>
                  <ChartContainer
                    config={{
                      revenue: {
                        label: "Revenue",
                        color: "hsl(217, 91%, 60%)", // Explicit color
                      },
                      policies: {
                        label: "Policies",
                        color: "hsl(142, 76%, 45%)", // Explicit color
                      },
                    }}
                    className="h-[320px]"
                  >
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={productPerformance} margin={{ top: 10, right: 30, left: 0, bottom: 55 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" className="dark:stroke-gray-700" />
                        <XAxis
                          dataKey="product"
                          className="text-xs"
                          angle={-15}
                          textAnchor="end"
                          height={60}
                          stroke="#6b7280"
                          fontSize={10}
                        />
                        <YAxis
                          yAxisId="left"
                          className="text-xs"
                          tickFormatter={(value) => formatCurrency(value)}
                          stroke="#6b7280"
                          fontSize={10}
                        />
                        <YAxis yAxisId="right" orientation="right" className="text-xs" stroke="#6b7280" fontSize={10} />
                        <Tooltip
                          content={({ active, payload, label }) => {
                            if (!active || !payload?.length) return null
                            const data = payload[0].payload
                            return (
                              <CustomTooltip
                                active={active}
                                payload={[
                                  {
                                    name: "Revenue",
                                    value: formatCurrency(data.revenue),
                                    color: "hsl(217, 91%, 60%)",
                                  },
                                  {
                                    name: "Policies",
                                    value: data.policies.toLocaleString(),
                                    color: "hsl(142, 76%, 45%)",
                                  },
                                ]}
                                label={label}
                              />
                            )
                          }}
                        />
                        <Legend />
                        <Bar
                          yAxisId="left"
                          dataKey="revenue"
                          name="Revenue"
                          fill="hsl(217, 91%, 60%)"
                          radius={[8, 8, 0, 0]}
                        />
                        <Bar
                          yAxisId="right"
                          dataKey="policies"
                          name="Policies"
                          fill="hsl(142, 76%, 45%)"
                          radius={[8, 8, 0, 0]}
                        />
                      </BarChart>
                    </ResponsiveContainer>
                  </ChartContainer>
                </CardContent>
              </Card>
            </div>

            {/* Product Cards */}
            <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
              {metrics.productPerformance.map((product) => (
                <Card key={product.product}>
                  <CardHeader>
                    <CardTitle className="text-base">{product.product}</CardTitle>
                    <CardDescription>{product.policies} policies sold</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="mb-4">
                      <div className="mb-1 text-2xl font-bold">{formatCurrency(product.revenue)}</div>
                      <div className="text-sm text-muted-foreground">Total Premium</div>
                    </div>
                    <div className="space-y-2">
                      <div className="flex items-center justify-between text-sm">
                        <span className="text-muted-foreground">Avg Premium:</span>
                        <span className="font-semibold">{formatCurrency(product.avgPremium)}</span>
                      </div>
                      <div className="flex items-center justify-between text-sm">
                        <span className="text-muted-foreground">Market Share:</span>
                        <span className="font-semibold">
                          {((product.revenue / metrics.totalRevenue) * 100).toFixed(1)}%
                        </span>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>

            {/* Product Intelligence */}
            <div>
              <h3 className="mb-4 text-lg font-semibold text-foreground">📊 Product Intelligence</h3>
              <div className="grid gap-6 lg:grid-cols-2">
                <Card>
                  <CardHeader>
                    <CardTitle className="text-base">Top Performing Products</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      <div className="rounded-lg border border-border bg-muted/30 p-3">
                        <div className="mb-1 flex items-center justify-between">
                          <span className="font-semibold text-foreground">Life Insurance</span>
                          <span className="text-sm font-semibold text-chart-4">25% margin</span>
                        </div>
                        <p className="text-xs text-muted-foreground">
                          Highest margin product. Focus sales efforts here for maximum profitability.
                        </p>
                      </div>
                      <div className="rounded-lg border border-border bg-muted/30 p-3">
                        <div className="mb-1 flex items-center justify-between">
                          <span className="font-semibold text-foreground">Health Insurance</span>
                          <span className="text-sm font-semibold text-chart-4">22% margin</span>
                        </div>
                        <p className="text-xs text-muted-foreground">
                          Second highest margin with strong demand. Excellent cross-sell opportunity.
                        </p>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle className="text-base">Products Needing Attention</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      <div className="rounded-lg border border-border bg-muted/30 p-3">
                        <div className="mb-1 flex items-center justify-between">
                          <span className="font-semibold text-foreground">Travel Insurance</span>
                          <span className="text-sm font-semibold text-chart-2">15% margin</span>
                        </div>
                        <p className="text-xs text-muted-foreground">
                          Lowest margin product. High volume but low profitability. Consider pricing review.
                        </p>
                      </div>
                      <div className="rounded-lg border border-border bg-muted/30 p-3">
                        <div className="mb-1 flex items-center justify-between">
                          <span className="font-semibold text-foreground">Motor Insurance</span>
                          <span className="text-sm font-semibold text-chart-3">18% margin</span>
                        </div>
                        <p className="text-xs text-muted-foreground">
                          Recent decline in sales. Launch targeted renewal campaign to recover momentum.
                        </p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>
            </div>
          </TabsContent>

          <TabsContent value="reports" className="space-y-6">
            {/* Sub-navigation for Reports */}
            <Card>
              <CardContent className="p-4">
                <Tabs value={reportsSubTab} onValueChange={setReportsSubTab}>
                  <TabsList className="grid w-full max-w-3xl grid-cols-4">
                    <TabsTrigger value="geography">Geography Analysis</TabsTrigger>
                    <TabsTrigger value="addons">Add-on Intelligence</TabsTrigger>
                    <TabsTrigger value="deepdive">Product Deep-dive</TabsTrigger>
                    <TabsTrigger value="regulatory">Regulatory Reports</TabsTrigger>
                  </TabsList>

                  {/* Geography Analysis */}
                  <TabsContent value="geography" className="space-y-6 pt-6">
                    <div>
                      <h3 className="mb-4 text-lg font-semibold text-foreground">State-wise Performance Analysis</h3>

                      {/* State-wise Revenue Chart */}
                      <Card className="mb-6">
                        <CardHeader>
                          <CardTitle>State-wise Revenue Distribution</CardTitle>
                          <CardDescription>Premium revenue by state</CardDescription>
                        </CardHeader>
                        <CardContent>
                          <ChartContainer
                            config={{
                              revenue: {
                                label: "Revenue",
                                color: "hsl(217, 91%, 60%)", // Explicit color
                              },
                            }}
                            className="h-[350px]"
                          >
                            <ResponsiveContainer width="100%" height="100%">
                              <BarChart
                                data={stateData}
                                layout="vertical"
                                margin={{ top: 5, right: 20, left: 100, bottom: 5 }}
                              >
                                <CartesianGrid
                                  strokeDasharray="3 3"
                                  stroke="#e5e7eb"
                                  className="dark:stroke-gray-700"
                                />
                                <XAxis
                                  type="number"
                                  fontSize={10}
                                  tickFormatter={(value) => formatCurrency(value)}
                                  stroke="#6b7280"
                                />
                                <YAxis dataKey="state" type="category" width={90} fontSize={10} stroke="#6b7280" />
                                <Tooltip
                                  content={({ active, payload }) => {
                                    if (!active || !payload?.length) return null
                                    const data = payload[0].payload
                                    return (
                                      <CustomTooltip
                                        active={active}
                                        payload={[
                                          {
                                            name: "Revenue",
                                            value: formatCurrency(data.revenue),
                                            color: "hsl(217, 91%, 60%)",
                                          },
                                          {
                                            name: "Policies",
                                            value: data.policies.toLocaleString(),
                                            color: "hsl(217, 91%, 60%)",
                                          },
                                        ]}
                                        label={data.state}
                                      />
                                    )
                                  }}
                                />
                                <Bar dataKey="revenue" fill="hsl(217, 91%, 60%)" radius={[0, 8, 8, 0]} />
                              </BarChart>
                            </ResponsiveContainer>
                          </ChartContainer>
                        </CardContent>
                      </Card>

                      {/* State Performance Cards */}
                      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
                        {metrics.stateBreakdown.slice(0, 6).map((state) => (
                          <Card key={state.state}>
                            <CardHeader>
                              <CardTitle className="text-base">{state.state}</CardTitle>
                              <CardDescription>{state.policies} policies</CardDescription>
                            </CardHeader>
                            <CardContent>
                              <div className="mb-4">
                                <div className="mb-1 text-2xl font-bold">{formatCurrency(state.revenue)}</div>
                                <div className="text-sm text-muted-foreground">Total Premium</div>
                              </div>
                              <div className="space-y-2">
                                <div className="flex items-center justify-between text-sm">
                                  <span className="text-muted-foreground">Avg Premium:</span>
                                  <span className="font-semibold">{formatCurrency(state.avgPremium)}</span>
                                </div>
                                <div className="flex items-center justify-between text-sm">
                                  <span className="text-muted-foreground">Commission:</span>
                                  <span className="font-semibold">{formatCurrency(state.commission)}</span>
                                </div>
                                <div className="flex items-center justify-between text-sm">
                                  <span className="text-muted-foreground">Market Share:</span>
                                  <span className="font-semibold">
                                    {((state.revenue / metrics.totalRevenue) * 100).toFixed(1)}%
                                  </span>
                                </div>
                              </div>
                            </CardContent>
                          </Card>
                        ))}
                      </div>
                    </div>
                  </TabsContent>

                  {/* Add-on Intelligence */}
                  <TabsContent value="addons" className="space-y-6 pt-6">
                    <div>
                      <h3 className="mb-4 text-lg font-semibold text-foreground">Business Type & Company Analysis</h3>

                      <div className="grid gap-6 lg:grid-cols-2">
                        {/* Business Type Distribution Chart */}
                        <Card>
                          <CardHeader>
                            <CardTitle>Business Type Distribution</CardTitle>
                            <CardDescription>Revenue by business type</CardDescription>
                          </CardHeader>
                          <CardContent>
                            <ChartContainer
                              config={{
                                revenue: {
                                  label: "Revenue",
                                  color: "hsl(217, 91%, 60%)", // Explicit color
                                },
                              }}
                              className="h-[300px]"
                            >
                              <ResponsiveContainer width="100%" height="100%">
                                <BarChart
                                  data={metrics.businessTypeBreakdown}
                                  margin={{ top: 10, right: 10, left: 0, bottom: 20 }}
                                >
                                  <CartesianGrid
                                    strokeDasharray="3 3"
                                    stroke="#e5e7eb"
                                    className="dark:stroke-gray-700"
                                  />
                                  <XAxis dataKey="type" className="text-xs" stroke="#6b7280" fontSize={10} />
                                  <YAxis
                                    className="text-xs"
                                    tickFormatter={(value) => formatCurrency(value)}
                                    stroke="#6b7280"
                                    fontSize={10}
                                  />
                                  <Tooltip
                                    content={({ active, payload }) => {
                                      if (!active || !payload?.length) return null
                                      const data = payload[0].payload
                                      const total = metrics.businessTypeBreakdown.reduce(
                                        (sum, item) => sum + item.revenue,
                                        0,
                                      )
                                      const percentage = ((data.revenue / total) * 100).toFixed(1)
                                      return (
                                        <CustomTooltip
                                          active={active}
                                          payload={[
                                            {
                                              name: "Revenue",
                                              value: formatCurrency(data.revenue),
                                              color: "hsl(217, 91%, 60%)",
                                            },
                                            {
                                              name: "Share",
                                              value: `${percentage}%`,
                                              color: "hsl(217, 91%, 60%)",
                                            },
                                          ]}
                                          label={data.type}
                                        />
                                      )
                                    }}
                                  />
                                  <Bar dataKey="revenue" fill="hsl(217, 91%, 60%)" radius={[8, 8, 0, 0]} />
                                </BarChart>
                              </ResponsiveContainer>
                            </ChartContainer>
                          </CardContent>
                        </Card>

                        {/* Business Type Summary */}
                        <Card>
                          <CardHeader>
                            <CardTitle>Business Type Summary</CardTitle>
                            <CardDescription>Detailed breakdown</CardDescription>
                          </CardHeader>
                          <CardContent>
                            <div className="space-y-4">
                              {metrics.businessTypeBreakdown.map((type) => {
                                const total = metrics.businessTypeBreakdown.reduce((sum, item) => sum + item.revenue, 0)
                                const percentage = ((type.revenue / total) * 100).toFixed(1)
                                return (
                                  <div key={type.type} className="rounded-lg border border-border p-4">
                                    <div className="mb-2 flex items-center justify-between">
                                      <span className="font-semibold text-foreground">{type.type}</span>
                                      <span className="text-sm font-semibold text-chart-1">{percentage}%</span>
                                    </div>
                                    <div className="mb-2 h-2 w-full rounded-full bg-muted">
                                      <div
                                        className="h-2 rounded-full bg-chart-1"
                                        style={{ width: `${percentage}%` }}
                                      />
                                    </div>
                                    <div className="flex items-center justify-between text-sm">
                                      <span className="text-muted-foreground">{formatCurrency(type.revenue)}</span>
                                      <span className="text-muted-foreground">{type.policies} policies</span>
                                    </div>
                                  </div>
                                )
                              })}
                            </div>
                          </CardContent>
                        </Card>
                      </div>

                      {/* Top Companies */}
                      <Card className="mt-6">
                        <CardHeader>
                          <CardTitle>Top Insurance Companies</CardTitle>
                          <CardDescription>Revenue distribution by insurance provider</CardDescription>
                        </CardHeader>
                        <CardContent>
                          <div className="space-y-3">
                            {metrics.companyBreakdown.slice(0, 8).map((company, index) => (
                              <div
                                key={company.company}
                                className="flex items-center justify-between rounded-lg border border-border p-3 transition-colors hover:bg-muted/50"
                              >
                                <div className="flex items-center gap-3">
                                  <div className="flex h-8 w-8 items-center justify-center rounded-full bg-muted text-xs font-semibold text-muted-foreground">
                                    {index + 1}
                                  </div>
                                  <div>
                                    <p className="font-semibold text-foreground">{company.company}</p>
                                    <p className="text-xs text-muted-foreground">{company.policies} policies</p>
                                  </div>
                                </div>
                                <div className="text-right">
                                  <p className="font-bold text-foreground">{formatCurrency(company.revenue)}</p>
                                  <p className="text-xs text-muted-foreground">
                                    {((company.revenue / metrics.totalRevenue) * 100).toFixed(1)}% share
                                  </p>
                                </div>
                              </div>
                            ))}
                          </div>
                        </CardContent>
                      </Card>
                    </div>
                  </TabsContent>

                  {/* Product Deep-dive */}
                  <TabsContent value="deepdive" className="space-y-6 pt-6">
                    <div>
                      <h3 className="mb-4 text-lg font-semibold text-foreground">Detailed Product Analysis</h3>

                      {/* Product Performance Table */}
                      <Card>
                        <CardHeader>
                          <CardTitle>All Products Performance</CardTitle>
                          <CardDescription>Comprehensive product-level metrics</CardDescription>
                        </CardHeader>
                        <CardContent>
                          <div className="overflow-x-auto">
                            <table className="w-full">
                              <thead>
                                <tr className="border-b border-border">
                                  <th className="pb-3 text-left text-sm font-semibold text-foreground">Product</th>
                                  <th className="pb-3 text-right text-sm font-semibold text-foreground">Revenue</th>
                                  <th className="pb-3 text-right text-sm font-semibold text-foreground">Policies</th>
                                  <th className="pb-3 text-right text-sm font-semibold text-foreground">Avg Premium</th>
                                  <th className="pb-3 text-right text-sm font-semibold text-foreground">Commission</th>
                                  <th className="pb-3 text-right text-sm font-semibold text-foreground">Margin</th>
                                </tr>
                              </thead>
                              <tbody>
                                {productDetailed.map((product, index) => (
                                  <tr
                                    key={product.product}
                                    className={`border-b border-border transition-colors hover:bg-muted/50 ${
                                      index % 2 === 0 ? "bg-muted/20" : ""
                                    }`}
                                  >
                                    <td className="py-3 text-sm text-foreground">{product.product}</td>
                                    <td className="py-3 text-right text-sm font-semibold text-foreground">
                                      {formatCurrency(product.revenue)}
                                    </td>
                                    <td className="py-3 text-right text-sm text-muted-foreground">
                                      {product.policies}
                                    </td>
                                    <td className="py-3 text-right text-sm text-muted-foreground">
                                      {formatCurrency(product.avgPremium)}
                                    </td>
                                    <td className="py-3 text-right text-sm font-semibold text-chart-4">
                                      {formatCurrency(product.commission)}
                                    </td>
                                    <td className="py-3 text-right text-sm font-semibold text-chart-4">
                                      {product.margin.toFixed(1)}%
                                    </td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          </div>
                        </CardContent>
                      </Card>

                      {/* Product Margin Analysis Chart */}
                      <Card>
                        <CardHeader>
                          <CardTitle>Product Margin Analysis</CardTitle>
                          <CardDescription>Commission margins by product</CardDescription>
                        </CardHeader>
                        <CardContent>
                          <ChartContainer
                            config={{
                              commission: {
                                label: "Commission",
                                color: "hsl(217, 91%, 60%)",
                              },
                              margin: {
                                label: "Margin %",
                                color: "hsl(142, 76%, 45%)",
                              },
                            }}
                            className="h-[380px]"
                          >
                            <ResponsiveContainer width="100%" height="100%">
                              <BarChart
                                data={productDetailed}
                                layout="vertical"
                                margin={{ top: 5, right: 20, left: 180, bottom: 5 }}
                              >
                                <CartesianGrid
                                  strokeDasharray="3 3"
                                  stroke="#e5e7eb"
                                  className="dark:stroke-gray-700"
                                />
                                <XAxis type="number" fontSize={10} stroke="#6b7280" />
                                <YAxis dataKey="product" type="category" width={170} fontSize={10} stroke="#6b7280" />
                                <Tooltip
                                  content={({ active, payload }) => {
                                    if (!active || !payload?.length) return null
                                    const data = payload[0].payload
                                    return (
                                      <CustomTooltip
                                        active={active}
                                        payload={[
                                          {
                                            name: "Margin",
                                            value: `${data.margin.toFixed(1)}%`,
                                            color: "hsl(142, 76%, 45%)",
                                          },
                                          {
                                            name: "Commission",
                                            value: formatCurrency(data.commission),
                                            color: "hsl(217, 91%, 60%)",
                                          },
                                        ]}
                                        label={data.product}
                                      />
                                    )
                                  }}
                                />
                                <Legend />
                                <Bar
                                  dataKey="commission"
                                  name="Commission"
                                  fill="hsl(217, 91%, 60%)"
                                  radius={[0, 8, 8, 0]}
                                />
                              </BarChart>
                            </ResponsiveContainer>
                          </ChartContainer>
                        </CardContent>
                      </Card>
                    </div>
                  </TabsContent>

                  <TabsContent value="regulatory" className="space-y-6 pt-6">
                    <div>
                      <h3 className="mb-4 text-lg font-semibold text-foreground">Regulatory & Custom Reports</h3>

                      {/* Out-of-box Reports */}
                      <div className="mb-6">
                        <h4 className="mb-3 font-semibold text-foreground">Out-of-Box Reports</h4>
                        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                          <Card className="cursor-pointer transition-colors hover:bg-muted/50">
                            <CardHeader>
                              <CardTitle className="text-base">Monthly Sales Summary</CardTitle>
                              <CardDescription>Comprehensive monthly performance report</CardDescription>
                            </CardHeader>
                            <CardContent>
                              <div className="flex items-center justify-between">
                                <span className="text-sm text-muted-foreground">Auto-generated monthly</span>
                                <Button size="sm" variant="outline">
                                  <Download className="mr-2 h-4 w-4" />
                                  Export
                                </Button>
                              </div>
                            </CardContent>
                          </Card>

                          <Card className="cursor-pointer transition-colors hover:bg-muted/50">
                            <CardHeader>
                              <CardTitle className="text-base">Quarterly Business Review</CardTitle>
                              <CardDescription>Quarterly performance and trends</CardDescription>
                            </CardHeader>
                            <CardContent>
                              <div className="flex items-center justify-between">
                                <span className="text-sm text-muted-foreground">Auto-generated quarterly</span>
                                <Button size="sm" variant="outline">
                                  <Download className="mr-2 h-4 w-4" />
                                  Export
                                </Button>
                              </div>
                            </CardContent>
                          </Card>

                          <Card className="cursor-pointer transition-colors hover:bg-muted/50">
                            <CardHeader>
                              <CardTitle className="text-base">Annual Performance Report</CardTitle>
                              <CardDescription>Year-end comprehensive analysis</CardDescription>
                            </CardHeader>
                            <CardContent>
                              <div className="flex items-center justify-between">
                                <span className="text-sm text-muted-foreground">Auto-generated yearly</span>
                                <Button size="sm" variant="outline">
                                  <Download className="mr-2 h-4 w-4" />
                                  Export
                                </Button>
                              </div>
                            </CardContent>
                          </Card>

                          <Card className="cursor-pointer transition-colors hover:bg-muted/50">
                            <CardHeader>
                              <CardTitle className="text-base">Commission Analysis</CardTitle>
                              <CardDescription>Detailed commission breakdown</CardDescription>
                            </CardHeader>
                            <CardContent>
                              <div className="flex items-center justify-between">
                                <span className="text-sm text-muted-foreground">On-demand</span>
                                <Button size="sm" variant="outline">
                                  <Download className="mr-2 h-4 w-4" />
                                  Export
                                </Button>
                              </div>
                            </CardContent>
                          </Card>

                          <Card className="cursor-pointer transition-colors hover:bg-muted/50">
                            <CardHeader>
                              <CardTitle className="text-base">Team Performance Report</CardTitle>
                              <CardDescription>Seller rankings and metrics</CardDescription>
                            </CardHeader>
                            <CardContent>
                              <div className="flex items-center justify-between">
                                <span className="text-sm text-muted-foreground">On-demand</span>
                                <Button size="sm" variant="outline">
                                  <Download className="mr-2 h-4 w-4" />
                                  Export
                                </Button>
                              </div>
                            </CardContent>
                          </Card>

                          <Card className="cursor-pointer transition-colors hover:bg-muted/50">
                            <CardHeader>
                              <CardTitle className="text-base">Customer Retention Report</CardTitle>
                              <CardDescription>Renewal and retention analysis</CardDescription>
                            </CardHeader>
                            <CardContent>
                              <div className="flex items-center justify-between">
                                <span className="text-sm text-muted-foreground">On-demand</span>
                                <Button size="sm" variant="outline">
                                  <Download className="mr-2 h-4 w-4" />
                                  Export
                                </Button>
                              </div>
                            </CardContent>
                          </Card>
                        </div>
                      </div>

                      {/* Regulatory Reports */}
                      <div className="mb-6">
                        <h4 className="mb-3 font-semibold text-foreground">Regulatory Compliance Reports</h4>
                        <div className="grid gap-4 md:grid-cols-2">
                          <Card className="border-2 border-primary/20">
                            <CardHeader>
                              <div className="flex items-center justify-between">
                                <CardTitle className="text-base">IRDAI Monthly Report</CardTitle>
                                <span className="rounded-full bg-primary/10 px-2 py-1 text-xs font-semibold text-primary">
                                  Required
                                </span>
                              </div>
                              <CardDescription>Insurance Regulatory and Development Authority filing</CardDescription>
                            </CardHeader>
                            <CardContent className="space-y-3">
                              <div className="rounded-lg bg-muted p-3">
                                <div className="mb-2 flex items-center justify-between text-sm">
                                  <span className="text-muted-foreground">Filing Period:</span>
                                  <span className="font-semibold">Monthly</span>
                                </div>
                                <div className="mb-2 flex items-center justify-between text-sm">
                                  <span className="text-muted-foreground">Next Due:</span>
                                  <span className="font-semibold text-destructive">Dec 10, 2025</span>
                                </div>
                                <div className="flex items-center justify-between text-sm">
                                  <span className="text-muted-foreground">Last Filed:</span>
                                  <span className="font-semibold text-chart-4">Nov 5, 2025</span>
                                </div>
                              </div>
                              <div className="flex gap-2">
                                <Button size="sm" className="flex-1">
                                  <FileText className="mr-2 h-4 w-4" />
                                  Generate
                                </Button>
                                <Button size="sm" variant="outline">
                                  <Download className="h-4 w-4" />
                                </Button>
                              </div>
                            </CardContent>
                          </Card>

                          <Card className="border-2 border-primary/20">
                            <CardHeader>
                              <div className="flex items-center justify-between">
                                <CardTitle className="text-base">GST Compliance Report</CardTitle>
                                <span className="rounded-full bg-primary/10 px-2 py-1 text-xs font-semibold text-primary">
                                  Required
                                </span>
                              </div>
                              <CardDescription>GST filing and tax compliance documentation</CardDescription>
                            </CardHeader>
                            <CardContent className="space-y-3">
                              <div className="rounded-lg bg-muted p-3">
                                <div className="mb-2 flex items-center justify-between text-sm">
                                  <span className="text-muted-foreground">Filing Period:</span>
                                  <span className="font-semibold">Monthly</span>
                                </div>
                                <div className="mb-2 flex items-center justify-between text-sm">
                                  <span className="text-muted-foreground">Next Due:</span>
                                  <span className="font-semibold text-destructive">Dec 20, 2025</span>
                                </div>
                                <div className="flex items-center justify-between text-sm">
                                  <span className="text-muted-foreground">Total GST:</span>
                                  <span className="font-semibold">{formatCurrency(metrics.totalRevenue * 0.18)}</span>
                                </div>
                              </div>
                              <div className="flex gap-2">
                                <Button size="sm" className="flex-1">
                                  <FileText className="mr-2 h-4 w-4" />
                                  Generate
                                </Button>
                                <Button size="sm" variant="outline">
                                  <Download className="h-4 w-4" />
                                </Button>
                              </div>
                            </CardContent>
                          </Card>

                          <Card>
                            <CardHeader>
                              <CardTitle className="text-base">Audit Trail Report</CardTitle>
                              <CardDescription>Complete transaction audit log</CardDescription>
                            </CardHeader>
                            <CardContent className="space-y-3">
                              <div className="rounded-lg bg-muted p-3">
                                <div className="mb-2 flex items-center justify-between text-sm">
                                  <span className="text-muted-foreground">Total Transactions:</span>
                                  <span className="font-semibold">{metrics.totalPolicies}</span>
                                </div>
                                <div className="mb-2 flex items-center justify-between text-sm">
                                  <span className="text-muted-foreground">Period:</span>
                                  <span className="font-semibold">Last 6 months</span>
                                </div>
                                <div className="flex items-center justify-between text-sm">
                                  <span className="text-muted-foreground">Status:</span>
                                  <span className="font-semibold text-chart-4">Compliant</span>
                                </div>
                              </div>
                              <Button size="sm" variant="outline" className="w-full bg-transparent">
                                <Download className="mr-2 h-4 w-4" />
                                Export Audit Log
                              </Button>
                            </CardContent>
                          </Card>

                          <Card>
                            <CardHeader>
                              <CardTitle className="text-base">Anti-Money Laundering (AML)</CardTitle>
                              <CardDescription>AML compliance and suspicious activity</CardDescription>
                            </CardHeader>
                            <CardContent className="space-y-3">
                              <div className="rounded-lg bg-muted p-3">
                                <div className="mb-2 flex items-center justify-between text-sm">
                                  <span className="text-muted-foreground">Flagged Transactions:</span>
                                  <span className="font-semibold">0</span>
                                </div>
                                <div className="mb-2 flex items-center justify-between text-sm">
                                  <span className="text-muted-foreground">Review Period:</span>
                                  <span className="font-semibold">Quarterly</span>
                                </div>
                                <div className="flex items-center justify-between text-sm">
                                  <span className="text-muted-foreground">Compliance:</span>
                                  <span className="font-semibold text-chart-4">100%</span>
                                </div>
                              </div>
                              <Button size="sm" variant="outline" className="w-full bg-transparent">
                                <Download className="mr-2 h-4 w-4" />
                                Export AML Report
                              </Button>
                            </CardContent>
                          </Card>
                        </div>
                      </div>

                      {/* Custom Report Builder */}
                      <Card>
                        <CardHeader>
                          <CardTitle>Custom Report Builder</CardTitle>
                          <CardDescription>Create custom reports with specific date ranges and filters</CardDescription>
                        </CardHeader>
                        <CardContent className="space-y-4">
                          <div className="grid gap-4 md:grid-cols-3">
                            <div className="space-y-2">
                              <Label htmlFor="report-type">Report Type</Label>
                              <Select value={customReportType} onValueChange={setCustomReportType}>
                                <SelectTrigger id="report-type">
                                  <SelectValue />
                                </SelectTrigger>
                                <SelectContent>
                                  <SelectItem value="revenue">Revenue Analysis</SelectItem>
                                  <SelectItem value="commission">Commission Breakdown</SelectItem>
                                  <SelectItem value="product">Product Performance</SelectItem>
                                  <SelectItem value="seller">Seller Performance</SelectItem>
                                  <SelectItem value="geography">Geographic Analysis</SelectItem>
                                  <SelectItem value="customer">Customer Insights</SelectItem>
                                </SelectContent>
                              </Select>
                            </div>

                            <div className="space-y-2">
                              <Label htmlFor="start-date">Start Date</Label>
                              <Input
                                id="start-date"
                                type="date"
                                value={reportStartDate}
                                onChange={(e) => setReportStartDate(e.target.value)}
                              />
                            </div>

                            <div className="space-y-2">
                              <Label htmlFor="end-date">End Date</Label>
                              <Input
                                id="end-date"
                                type="date"
                                value={reportEndDate}
                                onChange={(e) => setReportEndDate(e.target.value)}
                              />
                            </div>
                          </div>

                          <div className="rounded-lg border bg-muted/30 p-4">
                            <h4 className="mb-3 font-semibold text-sm">Report Preview</h4>
                            <div className="space-y-2 text-sm">
                              <div className="flex items-center justify-between">
                                <span className="text-muted-foreground">Report Type:</span>
                                <span className="font-semibold capitalize">{customReportType.replace("-", " ")}</span>
                              </div>
                              <div className="flex items-center justify-between">
                                <span className="text-muted-foreground">Date Range:</span>
                                <span className="font-semibold">
                                  {reportStartDate && reportEndDate
                                    ? `${reportStartDate} to ${reportEndDate}`
                                    : "Not selected"}
                                </span>
                              </div>
                              <div className="flex items-center justify-between">
                                <span className="text-muted-foreground">Format:</span>
                                <span className="font-semibold">Excel & PDF</span>
                              </div>
                            </div>
                          </div>

                          <div className="flex gap-3">
                            <Button className="flex-1">
                              <FileText className="mr-2 h-4 w-4" />
                              Generate Report
                            </Button>
                            <Button variant="outline">
                              <Download className="mr-2 h-4 w-4" />
                              Schedule Recurring
                            </Button>
                          </div>
                        </CardContent>
                      </Card>

                      {/* Saved Custom Reports */}
                      <Card>
                        <CardHeader>
                          <CardTitle>Saved Custom Reports</CardTitle>
                          <CardDescription>Previously generated custom reports</CardDescription>
                        </CardHeader>
                        <CardContent>
                          <div className="space-y-3">
                            <div className="flex items-center justify-between rounded-lg border p-3 transition-colors hover:bg-muted/50">
                              <div>
                                <p className="font-semibold text-sm">Q4 Revenue Analysis</p>
                                <p className="text-muted-foreground text-xs">Generated on Nov 25, 2025</p>
                              </div>
                              <Button size="sm" variant="ghost">
                                <Download className="h-4 w-4" />
                              </Button>
                            </div>

                            <div className="flex items-center justify-between rounded-lg border p-3 transition-colors hover:bg-muted/50">
                              <div>
                                <p className="font-semibold text-sm">October Commission Report</p>
                                <p className="text-muted-foreground text-xs">Generated on Nov 1, 2025</p>
                              </div>
                              <Button size="sm" variant="ghost">
                                <Download className="h-4 w-4" />
                              </Button>
                            </div>

                            <div className="flex items-center justify-between rounded-lg border p-3 transition-colors hover:bg-muted/50">
                              <div>
                                <p className="font-semibold text-sm">Health Insurance Deep-dive</p>
                                <p className="text-muted-foreground text-xs">Generated on Oct 28, 2025</p>
                              </div>
                              <Button size="sm" variant="ghost">
                                <Download className="h-4 w-4" />
                              </Button>
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    </div>
                  </TabsContent>
                </Tabs>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="explorer" className="space-y-6">
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle>Policy Data Explorer</CardTitle>
                    <CardDescription>Browse and search all policy records</CardDescription>
                  </div>
                  <button className="flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground hover:bg-primary/90">
                    <Download className="h-4 w-4" />
                    Export CSV
                  </button>
                </div>
              </CardHeader>
              <CardContent>
                {/* Filters */}
                <div className="mb-6 grid gap-4 md:grid-cols-4">
                  {/* Search */}
                  <div className="relative md:col-span-2">
                    <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
                    <input
                      type="text"
                      placeholder="Search by policy ID, seller, or company..."
                      className="w-full rounded-lg border border-border bg-background py-2 pl-10 pr-4 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary"
                      value={searchQuery}
                      onChange={(e) => {
                        setSearchQuery(e.target.value)
                        setCurrentPage(1)
                      }}
                    />
                  </div>

                  {/* Product Filter */}
                  <select
                    className="rounded-lg border border-border bg-background px-3 py-2 text-sm text-foreground"
                    value={productFilter}
                    onChange={(e) => {
                      setProductFilter(e.target.value)
                      setCurrentPage(1)
                    }}
                  >
                    <option value="all">All Products</option>
                    {uniqueProducts.map((product) => (
                      <option key={product} value={product}>
                        {product}
                      </option>
                    ))}
                  </select>

                  {/* State Filter */}
                  <select
                    className="rounded-lg border border-border bg-background px-3 py-2 text-sm text-foreground"
                    value={stateFilter}
                    onChange={(e) => {
                      setStateFilter(e.target.value)
                      setCurrentPage(1)
                    }}
                  >
                    <option value="all">All States</option>
                    {uniqueStates.map((state) => (
                      <option key={state} value={state}>
                        {state}
                      </option>
                    ))}
                  </select>
                </div>

                {/* Results Summary */}
                <div className="mb-4 flex items-center justify-between text-sm text-muted-foreground">
                  <span>
                    Showing {explorerData.data.length > 0 ? (currentPage - 1) * itemsPerPage + 1 : 0} -{" "}
                    {Math.min(currentPage * itemsPerPage, explorerData.total)} of {explorerData.total} policies
                  </span>
                  <span>
                    Page {currentPage} of {explorerData.totalPages}
                  </span>
                </div>

                {/* Data Table */}
                <div className="overflow-x-auto rounded-lg border border-border">
                  <table className="w-full">
                    <thead className="bg-muted">
                      <tr>
                        <th className="px-4 py-3 text-center text-xs font-semibold text-foreground">Actions</th>
                        <th className="px-4 py-3 text-left text-xs font-semibold text-foreground">Policy ID</th>
                        <th className="px-4 py-3 text-left text-xs font-semibold text-foreground">Date</th>
                        <th className="px-4 py-3 text-left text-xs font-semibold text-foreground">Product</th>
                        <th className="px-4 py-3 text-left text-xs font-semibold text-foreground">Company</th>
                        <th className="px-4 py-3 text-left text-xs font-semibold text-foreground">Seller</th>
                        <th className="px-4 py-3 text-left text-xs font-semibold text-foreground">State</th>
                        <th className="px-4 py-3 text-right text-xs font-semibold text-foreground">Premium</th>
                        <th className="px-4 py-3 text-right text-xs font-semibold text-foreground">Commission</th>
                        <th className="px-4 py-3 text-center text-xs font-semibold text-foreground">Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {explorerData.data.map((policy, index) => (
                        <tr
                          key={policy.id}
                          className={`border-b border-border transition-colors hover:bg-muted/50 ${
                            index % 2 === 0 ? "bg-background" : "bg-muted/20"
                          }`}
                        >
                          <td className="px-4 py-3 text-center">
                            <button
                              onClick={() => {
                                setSelectedPolicy(policy)
                                setShowPolicyDetail(true)
                              }}
                              className="rounded-lg p-2 hover:bg-muted transition-colors"
                              title="View Details"
                            >
                              <Eye className="h-4 w-4 text-primary" />
                            </button>
                          </td>
                          <td className="px-4 py-3 text-sm font-medium text-foreground">{policy.id}</td>
                          <td className="px-4 py-3 text-sm text-muted-foreground">
                            {new Date(policy.sold_at).toLocaleDateString("en-IN")}
                          </td>
                          <td className="px-4 py-3 text-sm text-foreground">{policy.product_category}</td>
                          <td className="px-4 py-3 text-sm text-muted-foreground">{policy.company_name}</td>
                          <td className="px-4 py-3 text-sm text-foreground">{policy.sold_by_name}</td>
                          <td className="px-4 py-3 text-sm text-muted-foreground">{policy.state}</td>
                          <td className="px-4 py-3 text-right text-sm font-semibold text-foreground">
                            {formatCurrency(policy.premium_amount)}
                          </td>
                          <td className="px-4 py-3 text-right text-sm font-semibold text-chart-4">
                            {formatCurrency(policy.payin_commission)}
                          </td>
                          <td className="px-4 py-3 text-center">
                            <span
                              className={`inline-flex rounded-full px-2 py-1 text-xs font-medium ${
                                policy.policy_status === "Active"
                                  ? "bg-chart-4/10 text-chart-4"
                                  : "bg-muted text-muted-foreground"
                              }`}
                            >
                              {policy.policy_status}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                {/* Pagination */}
                <div className="mt-4 flex items-center justify-between">
                  <button
                    className="rounded-lg border border-border bg-background px-4 py-2 text-sm font-medium text-foreground hover:bg-muted disabled:opacity-50"
                    onClick={() => setCurrentPage((prev) => Math.max(1, prev - 1))}
                    disabled={currentPage === 1}
                  >
                    Previous
                  </button>

                  <div className="flex items-center gap-2">
                    {Array.from({ length: Math.min(5, explorerData.totalPages) }, (_, i) => {
                      let pageNumber
                      if (explorerData.totalPages <= 5) {
                        pageNumber = i + 1
                      } else if (currentPage <= 3) {
                        pageNumber = i + 1
                      } else if (currentPage >= explorerData.totalPages - 2) {
                        pageNumber = explorerData.totalPages - 4 + i
                      } else {
                        pageNumber = currentPage - 2 + i
                      }

                      return (
                        <button
                          key={i}
                          className={`h-8 w-8 rounded-lg text-sm font-medium ${
                            currentPage === pageNumber
                              ? "bg-primary text-primary-foreground"
                              : "border border-border bg-background text-foreground hover:bg-muted"
                          }`}
                          onClick={() => setCurrentPage(pageNumber)}
                        >
                          {pageNumber}
                        </button>
                      )
                    })}
                  </div>

                  <button
                    className="rounded-lg border border-border bg-background px-4 py-2 text-sm font-medium text-foreground hover:bg-muted disabled:opacity-50"
                    onClick={() => setCurrentPage((prev) => Math.min(explorerData.totalPages, prev + 1))}
                    disabled={currentPage === explorerData.totalPages}
                  >
                    Next
                  </button>
                </div>
              </CardContent>
            </Card>

            {/* Quick Stats for Explorer */}
            <div className="grid gap-6 md:grid-cols-4">
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-muted-foreground">Filtered Revenue</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-foreground">
                    {formatCurrency(explorerData.data.reduce((sum, p) => sum + p.premium_amount, 0))}
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-muted-foreground">Filtered Policies</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-foreground">{explorerData.total}</div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-muted-foreground">Avg Premium</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-foreground">
                    {explorerData.data.length > 0
                      ? formatCurrency(
                          explorerData.data.reduce((sum, p) => sum + p.premium_amount, 0) / explorerData.data.length,
                        )
                      : "₹0"}
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-muted-foreground">Total Commission</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-chart-4">
                    {formatCurrency(explorerData.data.reduce((sum, p) => sum + p.payin_commission, 0))}
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="upload" className="space-y-6">
            <div className="grid gap-6 md:grid-cols-2">
              {/* Form Entry */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Plus className="h-5 w-5" />
                    Single Policy Upload
                  </CardTitle>
                  <CardDescription>Add individual policy details with product-specific fields</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="product-select">Select Product</Label>
                    <Select value={selectedProduct} onValueChange={setSelectedProduct}>
                      <SelectTrigger id="product-select">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="Two Wheeler">Two Wheeler - Comprehensive</SelectItem>
                        <SelectItem value="Four Wheeler">Four Wheeler - Private Car</SelectItem>
                        <SelectItem value="Commercial Vehicle">Commercial Vehicle</SelectItem>
                        <SelectItem value="Health">Health Insurance</SelectItem>
                        <SelectItem value="Life">Life Insurance</SelectItem>
                        <SelectItem value="Travel">Travel Insurance</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>

                  {/* Common Fields */}
                  <div className="grid gap-4 md:grid-cols-2">
                    <div className="space-y-2">
                      <Label htmlFor="customer-name">Customer Name</Label>
                      <Input id="customer-name" placeholder="Enter customer name" />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="policy-number">Policy Number</Label>
                      <Input id="policy-number" placeholder="POL000001" />
                    </div>
                  </div>

                  <div className="grid gap-4 md:grid-cols-2">
                    <div className="space-y-2">
                      <Label htmlFor="insurance-company">Insurance Company</Label>
                      <Select>
                        <SelectTrigger id="insurance-company">
                          <SelectValue placeholder="Select company" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="hdfc">HDFC ERGO</SelectItem>
                          <SelectItem value="icici">ICICI Lombard</SelectItem>
                          <SelectItem value="bajaj">Bajaj Allianz</SelectItem>
                          <SelectItem value="tata">Tata AIG</SelectItem>
                          <SelectItem value="new-india">New India Assurance</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="state">State</Label>
                      <Select>
                        <SelectTrigger id="state">
                          <SelectValue placeholder="Select state" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="maharashtra">Maharashtra</SelectItem>
                          <SelectItem value="karnataka">Karnataka</SelectItem>
                          <SelectItem value="delhi">Delhi</SelectItem>
                          <SelectItem value="tamil-nadu">Tamil Nadu</SelectItem>
                          <SelectItem value="gujarat">Gujarat</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                  </div>

                  {/* Product-specific fields */}
                  {(selectedProduct === "Two Wheeler" || selectedProduct === "Four Wheeler") && (
                    <>
                      <div className="grid gap-4 md:grid-cols-2">
                        <div className="space-y-2">
                          <Label htmlFor="vehicle-number">Vehicle Number</Label>
                          <Input id="vehicle-number" placeholder="MH01AB1234" />
                        </div>
                        <div className="space-y-2">
                          <Label htmlFor="make-model">Make & Model</Label>
                          <Input
                            id="make-model"
                            placeholder={selectedProduct === "Two Wheeler" ? "Honda Activa" : "Maruti Suzuki Swift"}
                          />
                        </div>
                      </div>
                      <div className="grid gap-4 md:grid-cols-2">
                        <div className="space-y-2">
                          <Label htmlFor="idv">IDV (Insured Declared Value)</Label>
                          <Input id="idv" type="number" placeholder="450000" />
                        </div>
                        <div className="space-y-2">
                          <Label htmlFor="year">Manufacturing Year</Label>
                          <Input id="year" type="number" placeholder="2020" />
                        </div>
                      </div>
                    </>
                  )}

                  {selectedProduct === "Health" && (
                    <>
                      <div className="grid gap-4 md:grid-cols-2">
                        <div className="space-y-2">
                          <Label htmlFor="sum-insured">Sum Insured</Label>
                          <Input id="sum-insured" type="number" placeholder="500000" />
                        </div>
                        <div className="space-y-2">
                          <Label htmlFor="members">Number of Members</Label>
                          <Input id="members" type="number" placeholder="4" />
                        </div>
                      </div>
                      <div className="space-y-2">
                        <Label htmlFor="plan-type">Plan Type</Label>
                        <Select>
                          <SelectTrigger id="plan-type">
                            <SelectValue placeholder="Select plan" />
                          </SelectTrigger>
                          <SelectContent>
                            <SelectItem value="individual">Individual</SelectItem>
                            <SelectItem value="family-floater">Family Floater</SelectItem>
                            <SelectItem value="senior-citizen">Senior Citizen</SelectItem>
                          </SelectContent>
                        </Select>
                      </div>
                    </>
                  )}

                  {selectedProduct === "Life" && (
                    <>
                      <div className="grid gap-4 md:grid-cols-2">
                        <div className="space-y-2">
                          <Label htmlFor="sum-assured">Sum Assured</Label>
                          <Input id="sum-assured" type="number" placeholder="5000000" />
                        </div>
                        <div className="space-y-2">
                          <Label htmlFor="policy-term">Policy Term (Years)</Label>
                          <Input id="policy-term" type="number" placeholder="20" />
                        </div>
                      </div>
                      <div className="space-y-2">
                        <Label htmlFor="plan-type">Plan Type</Label>
                        <Select>
                          <SelectTrigger id="plan-type">
                            <SelectValue placeholder="Select plan" />
                          </SelectTrigger>
                          <SelectContent>
                            <SelectItem value="term">Term Plan</SelectItem>
                            <SelectItem value="endowment">Endowment</SelectItem>
                            <SelectItem value="ulip">ULIP</SelectItem>
                          </SelectContent>
                        </Select>
                      </div>
                    </>
                  )}

                  {selectedProduct === "Travel" && (
                    <>
                      <div className="grid gap-4 md:grid-cols-2">
                        <div className="space-y-2">
                          <Label htmlFor="destination">Destination</Label>
                          <Input id="destination" placeholder="Europe" />
                        </div>
                        <div className="space-y-2">
                          <Label htmlFor="trip-duration">Trip Duration (Days)</Label>
                          <Input id="trip-duration" type="number" placeholder="15" />
                        </div>
                      </div>
                      <div className="space-y-2">
                        <Label htmlFor="coverage">Coverage Amount</Label>
                        <Input id="coverage" type="number" placeholder="1000000" />
                      </div>
                    </>
                  )}

                  {/* Common pricing fields */}
                  <div className="grid gap-4 md:grid-cols-2">
                    <div className="space-y-2">
                      <Label htmlFor="premium">Premium Amount</Label>
                      <Input id="premium" type="number" placeholder="15000" />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="commission">Commission %</Label>
                      <Input id="commission" type="number" placeholder="20" />
                    </div>
                  </div>

                  <div className="grid gap-4 md:grid-cols-2">
                    <div className="space-y-2">
                      <Label htmlFor="policy-start">Policy Start Date</Label>
                      <Input id="policy-start" type="date" />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="policy-end">Policy End Date</Label>
                      <Input id="policy-end" type="date" />
                    </div>
                  </div>

                  <Button className="w-full">
                    <Plus className="mr-2 h-4 w-4" />
                    Add Policy
                  </Button>
                </CardContent>
              </Card>

              {/* Text Parsing */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <FileText className="h-5 w-5" />
                    Smart Text Parsing
                  </CardTitle>
                  <CardDescription>Paste policy details from PDF or document and auto-fill</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="parse-text">Paste Policy Text</Label>
                    <Textarea
                      id="parse-text"
                      placeholder="Paste policy details here...
Example:
Policy Number: POL000001
Customer: Rajesh Kumar
Vehicle: MH12AB1234 - Honda Activa
Premium: Rs 3,500
IDV: Rs 45,000
Company: HDFC ERGO"
                      className="min-h-[400px] font-mono text-sm"
                      value={parseText}
                      onChange={(e) => setParseText(e.target.value)}
                    />
                  </div>
                  <Button className="w-full" variant="secondary">
                    <FileText className="mr-2 h-4 w-4" />
                    Parse & Auto-Fill
                  </Button>

                  {parseText && (
                    <div className="rounded-lg border bg-muted p-4">
                      <h4 className="mb-2 font-semibold text-sm">Parsed Information:</h4>
                      <div className="space-y-1 text-sm">
                        <p className="text-muted-foreground">
                          Text parsing will extract: Policy numbers, customer names, vehicle details, premium amounts,
                          dates, and more
                        </p>
                        <p className="mt-2 text-xs">
                          <strong>Tip:</strong> Copy policy details from emails, PDFs, or documents for faster data
                          entry
                        </p>
                      </div>
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="bulk" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Upload className="h-5 w-5" />
                  Bulk Policy Upload
                </CardTitle>
                <CardDescription>Upload multiple policies at once using CSV files</CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="space-y-2">
                  <Label htmlFor="bulk-product">Select Product Category</Label>
                  <Select>
                    <SelectTrigger id="bulk-product">
                      <SelectValue placeholder="Select product for bulk upload" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="two-wheeler">Two Wheeler</SelectItem>
                      <SelectItem value="four-wheeler">Four Wheeler</SelectItem>
                      <SelectItem value="commercial">Commercial Vehicle</SelectItem>
                      <SelectItem value="health">Health Insurance</SelectItem>
                      <SelectItem value="life">Life Insurance</SelectItem>
                      <SelectItem value="travel">Travel Insurance</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                {/* Download Template Section */}
                <div className="rounded-lg border bg-muted p-4">
                  <h4 className="mb-3 font-semibold">Step 1: Download Template</h4>
                  <p className="mb-4 text-muted-foreground text-sm">
                    Download the product-specific CSV template with all required columns
                  </p>
                  <div className="grid gap-2 md:grid-cols-3">
                    <Button variant="outline" size="sm">
                      <Download className="mr-2 h-4 w-4" />
                      Two Wheeler Template
                    </Button>
                    <Button variant="outline" size="sm">
                      <Download className="mr-2 h-4 w-4" />
                      Four Wheeler Template
                    </Button>
                    <Button variant="outline" size="sm">
                      <Download className="mr-2 h-4 w-4" />
                      Health Template
                    </Button>
                    <Button variant="outline" size="sm">
                      <Download className="mr-2 h-4 w-4" />
                      Life Template
                    </Button>
                    <Button variant="outline" size="sm">
                      <Download className="mr-2 h-4 w-4" />
                      Travel Template
                    </Button>
                    <Button variant="outline" size="sm">
                      <Download className="mr-2 h-4 w-4" />
                      Commercial Template
                    </Button>
                  </div>
                </div>

                {/* Upload Section */}
                <div className="space-y-4">
                  <h4 className="font-semibold">Step 2: Upload Filled CSV</h4>
                  <div className="flex items-center justify-center rounded-lg border-2 border-dashed p-12">
                    <div className="text-center">
                      <Upload className="mx-auto h-12 w-12 text-muted-foreground" />
                      <div className="mt-4">
                        <label htmlFor="file-upload" className="cursor-pointer">
                          <span className="font-semibold text-primary">Click to upload</span>
                          <span className="text-muted-foreground"> or drag and drop</span>
                        </label>
                        <Input
                          id="file-upload"
                          type="file"
                          accept=".csv"
                          className="hidden"
                          onChange={(e) => setBulkUploadFile(e.target.files?.[0] || null)}
                        />
                      </div>
                      <p className="mt-2 text-muted-foreground text-xs">CSV files only (max 10MB)</p>
                    </div>
                  </div>

                  {bulkUploadFile && (
                    <div className="rounded-lg border bg-muted p-4">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                          <FileText className="h-8 w-8 text-primary" />
                          <div>
                            <p className="font-medium text-sm">{bulkUploadFile.name}</p>
                            <p className="text-muted-foreground text-xs">
                              {(bulkUploadFile.size / 1024).toFixed(2)} KB
                            </p>
                          </div>
                        </div>
                        <Button variant="ghost" size="sm" onClick={() => setBulkUploadFile(null)}>
                          Remove
                        </Button>
                      </div>
                    </div>
                  )}
                </div>

                {/* Validation Section */}
                <div className="rounded-lg border bg-muted p-4">
                  <h4 className="mb-3 font-semibold">Step 3: Validation & Upload</h4>
                  <div className="space-y-3">
                    <div className="flex items-center gap-2 text-sm">
                      <div className="h-2 w-2 rounded-full bg-green-500" />
                      <span>CSV format validated</span>
                    </div>
                    <div className="flex items-center gap-2 text-sm">
                      <div className="h-2 w-2 rounded-full bg-green-500" />
                      <span>All required columns present</span>
                    </div>
                    <div className="flex items-center gap-2 text-sm">
                      <div className="h-2 w-2 rounded-full bg-yellow-500" />
                      <span>Ready to process: 0 policies</span>
                    </div>
                  </div>
                  <Button className="mt-4 w-full" disabled={!bulkUploadFile}>
                    <Upload className="mr-2 h-4 w-4" />
                    Upload & Process Policies
                  </Button>
                </div>

                {/* Info Section */}
                <div className="rounded-lg border bg-blue-50 p-4 dark:bg-blue-950/20">
                  <h4 className="mb-2 font-semibold text-sm">CSV Format Requirements:</h4>
                  <ul className="ml-4 list-disc space-y-1 text-sm">
                    <li>Policy Number (unique)</li>
                    <li>Customer Name</li>
                    <li>Premium Amount</li>
                    <li>Insurance Company</li>
                    <li>Policy Start & End Dates</li>
                    <li>Product-specific fields (vehicle number, IDV, sum insured, etc.)</li>
                  </ul>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </main>

      {showPolicyDetail && selectedPolicy && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="relative w-full max-w-3xl rounded-lg bg-card shadow-xl">
            {/* Modal Header */}
            <div className="flex items-center justify-between border-b border-border px-6 py-4">
              <div>
                <h2 className="text-xl font-semibold text-foreground">Policy Details</h2>
                <p className="text-sm text-muted-foreground">{selectedPolicy.id}</p>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => {
                    // Download single policy as JSON
                    const dataStr = JSON.stringify(selectedPolicy, null, 2)
                    const dataBlob = new Blob([dataStr], { type: "application/json" })
                    const url = URL.createObjectURL(dataBlob)
                    const link = document.createElement("a")
                    link.href = url
                    link.download = `policy_${selectedPolicy.id}.json`
                    link.click()
                  }}
                  className="flex items-center gap-2 rounded-lg bg-primary px-3 py-2 text-sm font-medium text-primary-foreground hover:bg-primary/90"
                >
                  <Download className="h-4 w-4" />
                  Download
                </button>
                <button
                  onClick={() => setShowPolicyDetail(false)}
                  className="rounded-lg p-2 hover:bg-muted transition-colors"
                >
                  <X className="h-5 w-5 text-muted-foreground" />
                </button>
              </div>
            </div>

            {/* Modal Content */}
            <div className="max-h-[70vh] overflow-y-auto p-6">
              <div className="grid gap-6 md:grid-cols-2">
                {/* Policy Information */}
                <div className="space-y-4">
                  <h3 className="font-semibold text-foreground">Policy Information</h3>
                  <div className="space-y-3">
                    <DetailRow label="Policy ID" value={selectedPolicy.id} />
                    <DetailRow label="Product Category" value={selectedPolicy.product_category} />
                    <DetailRow label="Product Name" value={selectedPolicy.product_name} />
                    <DetailRow label="Company" value={selectedPolicy.company_name} />
                    <DetailRow label="Policy Status" value={selectedPolicy.policy_status} />
                    <DetailRow
                      label="Policy Date"
                      value={new Date(selectedPolicy.sold_at).toLocaleDateString("en-IN", {
                        year: "numeric",
                        month: "long",
                        day: "numeric",
                      })}
                    />
                  </div>
                </div>

                {/* Financial Details */}
                <div className="space-y-4">
                  <h3 className="font-semibold text-foreground">Financial Details</h3>
                  <div className="space-y-3">
                    <DetailRow label="Premium Amount" value={formatCurrency(selectedPolicy.premium_amount)} />
                    <DetailRow label="Payin Commission" value={formatCurrency(selectedPolicy.payin_commission)} />
                    <DetailRow label="Payout Commission" value={formatCurrency(selectedPolicy.payout_commission)} />
                    <DetailRow
                      label="Net Commission"
                      value={formatCurrency(selectedPolicy.payin_commission - selectedPolicy.payout_commission)}
                    />
                    <DetailRow
                      label="Commission %"
                      value={`${((selectedPolicy.payin_commission / selectedPolicy.premium_amount) * 100).toFixed(2)}%`}
                    />
                  </div>
                </div>

                {/* Customer & Seller Info */}
                <div className="space-y-4">
                  <h3 className="font-semibold text-foreground">Customer Information</h3>
                  <div className="space-y-3">
                    <DetailRow label="Customer ID" value={selectedPolicy.customer_id} />
                    <DetailRow label="State" value={selectedPolicy.state} />
                    <DetailRow label="Business Type" value={selectedPolicy.business_type} />
                  </div>
                </div>

                {/* Seller Information */}
                <div className="space-y-4">
                  <h3 className="font-semibold text-foreground">Seller Information</h3>
                  <div className="space-y-3">
                    <DetailRow label="Seller ID" value={selectedPolicy.sold_by} />
                    <DetailRow label="Seller Name" value={selectedPolicy.sold_by_name} />
                    <DetailRow label="Payment Mode" value={selectedPolicy.payment_mode || "N/A"} />
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
