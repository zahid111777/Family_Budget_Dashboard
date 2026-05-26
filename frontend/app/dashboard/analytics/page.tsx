"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend } from "recharts";
import { AlertTriangle } from "lucide-react";

const COLORS = ["#22C55E", "#EF4444", "#3B82F6", "#EAB308", "#8B5CF6", "#EC4899", "#06B6D4", "#F97316"];

export default function AnalyticsPage() {
  const [heatmap, setHeatmap] = useState<any[]>([]);
  const [categoryTrend, setCategoryTrend] = useState<any[]>([]);
  const [anomalies, setAnomalies] = useState<any[]>([]);
  const [overview, setOverview] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const now = new Date();
    Promise.all([
      api.get("/analytics/heatmap"),
      api.get("/analytics/category-breakdown?months=6"),
      api.get("/analytics/anomalies"),
      api.get(`/analytics/overview?month=${now.getMonth() + 1}&year=${now.getFullYear()}`),
    ]).then(([h, c, a, o]) => {
      setHeatmap(h.data);
      setCategoryTrend(c.data);
      setAnomalies(a.data);
      setOverview(o.data);
    }).catch(console.error).finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-center py-10">Loading...</div>;

  // Get unique category names from trend data
  const categoryNames = categoryTrend.length > 0
    ? Object.keys(categoryTrend[0]).filter(k => k !== "month")
    : [];

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Deep Analytics</h1>

      {/* Spending Heatmap */}
      <Card className="bg-white">
        <CardHeader><CardTitle>Spending by Day of Week</CardTitle></CardHeader>
        <CardContent>
          <div className="grid grid-cols-7 gap-2">
            {heatmap.map((day) => {
              const maxTotal = Math.max(...heatmap.map(d => d.total), 1);
              const intensity = day.total / maxTotal;
              const bg = intensity > 0.7 ? "bg-red-400" : intensity > 0.4 ? "bg-yellow-300" : intensity > 0.1 ? "bg-green-200" : "bg-gray-100";
              return (
                <div key={day.day} className={`${bg} rounded-lg p-4 text-center`}>
                  <p className="font-medium text-sm">{day.day_name}</p>
                  <p className="text-lg font-bold">{day.total.toLocaleString()}</p>
                  <p className="text-xs text-gray-600">{day.count} txns</p>
                </div>
              );
            })}
          </div>
        </CardContent>
      </Card>

      {/* Category Trend */}
      {categoryTrend.length > 0 && (
        <Card className="bg-white">
          <CardHeader><CardTitle>Category Spending Trend (6 Months)</CardTitle></CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={400}>
              <BarChart data={categoryTrend}>
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip />
                <Legend />
                {categoryNames.slice(0, 8).map((name, i) => (
                  <Bar key={name} dataKey={name} stackId="a" fill={COLORS[i % COLORS.length]} />
                ))}
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      )}

      {/* Anomalies */}
      {anomalies.length > 0 && (
        <Card className="bg-white">
          <CardHeader><CardTitle className="flex items-center gap-2"><AlertTriangle className="h-5 w-5 text-yellow-600" />Spending Anomalies</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            {anomalies.map((a, i) => (
              <div key={i} className={`p-4 rounded-lg ${a.severity === "severe" ? "bg-red-50 border border-red-200" : a.severity === "deficit" ? "bg-orange-50 border border-orange-200" : "bg-yellow-50 border border-yellow-200"}`}>
                <div className="flex items-center justify-between mb-2">
                  <h3 className="font-medium">{a.category_name}</h3>
                  <Badge className={a.severity === "severe" ? "bg-red-100 text-red-700" : a.severity === "deficit" ? "bg-orange-100 text-orange-700" : "bg-yellow-100 text-yellow-700"}>
                    {a.severity}
                  </Badge>
                </div>
                <div className="grid grid-cols-3 gap-4 text-sm">
                  <div><span className="text-gray-500">This Month:</span> <span className="font-medium">{a.current_month_spending.toLocaleString()}</span></div>
                  <div><span className="text-gray-500">3-Month Avg:</span> <span className="font-medium">{a.three_month_average.toLocaleString()}</span></div>
                  <div><span className="text-gray-500">Z-Score:</span> <span className="font-medium">{a.z_score}</span></div>
                </div>
                {a.top_transactions?.length > 0 && (
                  <div className="mt-2 text-sm">
                    <p className="text-gray-500">Top transactions:</p>
                    {a.top_transactions.map((tx: any, j: number) => (
                      <p key={j} className="ml-2">• {tx.description}: {tx.amount.toLocaleString()}</p>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </CardContent>
        </Card>
      )}

      {/* Top Transactions */}
      {overview?.top_transactions?.length > 0 && (
        <Card className="bg-white">
          <CardHeader><CardTitle>Top 5 Largest Transactions This Month</CardTitle></CardHeader>
          <CardContent>
            <div className="space-y-2">
              {overview.top_transactions.map((tx: any, i: number) => (
                <div key={i} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div>
                    <p className="font-medium">{tx.description || "No description"}</p>
                    <p className="text-sm text-gray-500">{tx.date}</p>
                  </div>
                  <span className={`font-semibold ${tx.type === "income" ? "text-green-600" : "text-red-600"}`}>
                    {tx.amount.toLocaleString()}
                  </span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
