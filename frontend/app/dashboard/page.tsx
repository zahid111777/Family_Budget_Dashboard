"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import Link from "next/link";
import { TrendingUp, TrendingDown, DollarSign, Heart, AlertTriangle, CalendarDays } from "lucide-react";
import { PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Legend } from "recharts";

const COLORS = ["#22C55E", "#EF4444", "#3B82F6", "#EAB308", "#8B5CF6", "#EC4899", "#06B6D4", "#F97316", "#14B8A6", "#A855F7"];

export default function DashboardPage() {
  const [overview, setOverview] = useState<any>(null);
  const [upcoming, setUpcoming] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const now = new Date();
    Promise.all([
      api.get(`/analytics/overview?month=${now.getMonth() + 1}&year=${now.getFullYear()}`),
      api.get("/bills/upcoming?days=30"),
    ]).then(([ov, bills]) => {
      setOverview(ov.data);
      setUpcoming(bills.data);
    }).catch(console.error).finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-center py-10">Loading dashboard...</div>;

  const healthColor = (overview?.health_score ?? 0) >= 70 ? "text-green-600" : (overview?.health_score ?? 0) >= 40 ? "text-yellow-600" : "text-red-600";

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Financial Overview</h1>

      {/* Top Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard title="Total Income" value={overview?.total_income ?? 0} icon={<TrendingUp className="h-5 w-5 text-green-600" />} color="text-green-600" />
        <StatCard title="Total Expenses" value={overview?.total_expenses ?? 0} icon={<TrendingDown className="h-5 w-5 text-red-600" />} color="text-red-600" />
        <StatCard title="Surplus/Deficit" value={overview?.surplus ?? 0} icon={<DollarSign className="h-5 w-5 text-blue-600" />} color={overview?.surplus >= 0 ? "text-green-600" : "text-red-600"} />
        <Card className="bg-white">
          <CardContent className="pt-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">Health Score</p>
                <p className={`text-3xl font-bold ${healthColor}`}>{overview?.health_score ?? 0}</p>
              </div>
              <Heart className={`h-8 w-8 ${healthColor}`} />
            </div>
            <p className="text-xs text-gray-400 mt-1">out of 100</p>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Category Donut */}
        <Card className="bg-white">
          <CardHeader><CardTitle className="text-lg">Spending by Category</CardTitle></CardHeader>
          <CardContent>
            {overview?.category_breakdown?.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie data={overview.category_breakdown} dataKey="amount" nameKey="category_name" cx="50%" cy="50%" outerRadius={100} innerRadius={60} label={(props: any) => `${props.category_name} ${props.percentage?.toFixed(0) ?? 0}%`}>
                    {overview.category_breakdown.map((_: any, i: number) => (
                      <Cell key={i} fill={COLORS[i % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(v: any) => Number(v).toLocaleString()} />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <p className="text-gray-400 text-center py-10">No spending data yet</p>
            )}
          </CardContent>
        </Card>

        {/* Upcoming Bills */}
        <Card className="bg-white">
          <CardHeader><CardTitle className="text-lg flex items-center gap-2"><CalendarDays className="h-5 w-5" /> Upcoming Bills</CardTitle></CardHeader>
          <CardContent>
            {upcoming.length > 0 ? (
              <div className="space-y-3">
                {upcoming.slice(0, 5).map((bill: any) => (
                  <div key={bill.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                    <div>
                      <p className="font-medium">{bill.name}</p>
                      <p className="text-sm text-gray-500">Due: {bill.due_date} ({bill.days_until_due} days)</p>
                    </div>
                    <span className={`font-semibold ${bill.status === "overdue" ? "text-red-600" : bill.status === "due_today" ? "text-yellow-600" : "text-gray-700"}`}>
                      {bill.amount.toLocaleString()}
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-gray-400 text-center py-10">No upcoming bills</p>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Top Transactions */}
      {overview?.top_transactions?.length > 0 && (
        <Card className="bg-white">
          <CardHeader><CardTitle className="text-lg">Top Transactions This Month</CardTitle></CardHeader>
          <CardContent>
            <div className="space-y-2">
              {overview.top_transactions.map((tx: any) => (
                <div key={tx.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div>
                    <p className="font-medium">{tx.description || "No description"}</p>
                    <p className="text-sm text-gray-500">{tx.date}</p>
                  </div>
                  <span className={`font-semibold ${tx.type === "income" ? "text-green-600" : "text-red-600"}`}>
                    {tx.type === "income" ? "+" : "-"}{tx.amount.toLocaleString()}
                  </span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Quick Actions */}
      <div className="flex gap-4">
        <Link href="/dashboard/transactions"><Button className="bg-emerald-600 hover:bg-emerald-700">Add Transaction</Button></Link>
        <Link href="/dashboard/import"><Button variant="outline">Import Bank Statement</Button></Link>
      </div>
    </div>
  );
}

function StatCard({ title, value, icon, color }: { title: string; value: number; icon: React.ReactNode; color: string }) {
  return (
    <Card className="bg-white">
      <CardContent className="pt-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm text-gray-500">{title}</p>
            <p className={`text-2xl font-bold ${color}`}>{value.toLocaleString()}</p>
          </div>
          {icon}
        </div>
      </CardContent>
    </Card>
  );
}
