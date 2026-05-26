"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from "recharts";
import { Plus } from "lucide-react";

export default function BudgetsPage() {
  const [budgets, setBudgets] = useState<any[]>([]);
  const [bva, setBva] = useState<any[]>([]);
  const [categories, setCategories] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const now = new Date();
  const [month, setMonth] = useState(now.getMonth() + 1);
  const [year, setYear] = useState(now.getFullYear());
  const [form, setForm] = useState({ category_id: "", budgeted_amount: "" });

  const fetchData = async () => {
    try {
      const [bRes, bvaRes, cRes] = await Promise.all([
        api.get(`/budgets?month=${month}&year=${year}`),
        api.get(`/budgets/vs-actual?month=${month}&year=${year}`),
        api.get("/categories"),
      ]);
      setBudgets(bRes.data);
      setBva(bvaRes.data);
      setCategories(cRes.data);
    } catch (err) { console.error(err); }
    finally { setLoading(false); }
  };

  useEffect(() => { fetchData(); }, [month, year]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/budgets", {
        category_id: parseInt(form.category_id),
        month, year,
        budgeted_amount: parseFloat(form.budgeted_amount),
      });
      setShowForm(false);
      setForm({ category_id: "", budgeted_amount: "" });
      fetchData();
    } catch (err: any) {
      alert(err.response?.data?.detail || "Failed");
    }
  };

  const getColor = (status: string) => {
    if (status === "under_budget") return "#22C55E";
    if (status === "on_target") return "#EAB308";
    return "#EF4444";
  };

  if (loading) return <div className="text-center py-10">Loading...</div>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Budget Management</h1>
        <div className="flex items-center gap-4">
          <Select value={String(month)} onValueChange={(v) => v && setMonth(parseInt(v))}>
            <SelectTrigger className="w-32"><SelectValue /></SelectTrigger>
            <SelectContent>
              {Array.from({ length: 12 }, (_, i) => (
                <SelectItem key={i + 1} value={String(i + 1)}>
                  {new Date(2026, i).toLocaleString("default", { month: "long" })}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          <Input type="number" value={year} onChange={(e) => setYear(parseInt(e.target.value))} className="w-24" />
          <Dialog open={showForm} onOpenChange={setShowForm}>
            <DialogTrigger render={<Button className="bg-emerald-600 hover:bg-emerald-700"><Plus className="h-4 w-4 mr-2" />Set Budget</Button>} />
            <DialogContent>
              <DialogHeader><DialogTitle>Set Category Budget</DialogTitle></DialogHeader>
              <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                  <Label>Category</Label>
                  <Select value={form.category_id} onValueChange={(v) => v && setForm({ ...form, category_id: v })}>
                    <SelectTrigger><SelectValue placeholder="Select category" /></SelectTrigger>
                    <SelectContent>{categories.filter(c => c.category_type === "expense").map(c => (<SelectItem key={c.id} value={String(c.id)}>{c.icon} {c.name}</SelectItem>))}</SelectContent>
                  </Select>
                </div>
                <div><Label>Budget Amount</Label><Input type="number" step="0.01" value={form.budgeted_amount} onChange={(e) => setForm({ ...form, budgeted_amount: e.target.value })} required /></div>
                <Button type="submit" className="w-full bg-emerald-600 hover:bg-emerald-700">Save Budget</Button>
              </form>
            </DialogContent>
          </Dialog>
        </div>
      </div>

      {/* Budget vs Actual Chart */}
      {bva.length > 0 && (
        <Card className="bg-white">
          <CardHeader><CardTitle>Budget vs Actual</CardTitle></CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={400}>
              <BarChart data={bva} layout="vertical" margin={{ left: 100 }}>
                <XAxis type="number" />
                <YAxis dataKey="category_name" type="category" width={100} />
                <Tooltip formatter={(v: any) => Number(v).toLocaleString()} />
                <Bar dataKey="budgeted_amount" fill="#E5E7EB" name="Budget" />
                <Bar dataKey="actual_amount" name="Actual">
                  {bva.map((entry, i) => (
                    <Cell key={i} fill={getColor(entry.status)} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      )}

      {/* Budget Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {bva.map((b) => (
          <Card key={b.category_id} className="bg-white">
            <CardContent className="pt-6">
              <div className="flex justify-between items-start mb-2">
                <h3 className="font-medium">{b.category_name}</h3>
                <span className={`text-xs px-2 py-1 rounded-full ${
                  b.status === "under_budget" ? "bg-green-100 text-green-700" :
                  b.status === "on_target" ? "bg-yellow-100 text-yellow-700" :
                  "bg-red-100 text-red-700"
                }`}>{b.status.replace("_", " ")}</span>
              </div>
              <div className="space-y-1">
                <div className="flex justify-between text-sm">
                  <span className="text-gray-500">Spent</span>
                  <span className="font-medium">{b.actual_amount.toLocaleString()}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-gray-500">Budget</span>
                  <span className="font-medium">{b.budgeted_amount.toLocaleString()}</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2 mt-2">
                  <div
                    className={`h-2 rounded-full ${b.status === "under_budget" ? "bg-green-500" : b.status === "on_target" ? "bg-yellow-500" : "bg-red-500"}`}
                    style={{ width: `${Math.min(b.percentage, 100)}%` }}
                  />
                </div>
                <p className="text-xs text-gray-400 text-right">{b.percentage}%</p>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {bva.length === 0 && (
        <Card className="bg-white"><CardContent className="py-10 text-center text-gray-400">No budgets set for this month. Click &quot;Set Budget&quot; to get started.</CardContent></Card>
      )}
    </div>
  );
}
