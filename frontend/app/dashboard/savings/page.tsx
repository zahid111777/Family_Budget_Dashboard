"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Progress } from "@/components/ui/progress";
import { Plus, Target, Trash2 } from "lucide-react";

export default function SavingsPage() {
  const [goals, setGoals] = useState<any[]>([]);
  const [forecasts, setForecasts] = useState<Record<number, any>>({});
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [contribGoalId, setContribGoalId] = useState<number | null>(null);
  const [contribAmount, setContribAmount] = useState("");
  const [form, setForm] = useState({
    name: "", target_amount: "", monthly_contribution: "",
    target_date: "", priority: "medium",
  });

  const fetchData = async () => {
    try {
      const res = await api.get("/savings");
      setGoals(res.data);
      const fc: Record<number, any> = {};
      for (const g of res.data) {
        try {
          const fRes = await api.get(`/savings/${g.id}/forecast`);
          fc[g.id] = fRes.data;
        } catch { /* skip */ }
      }
      setForecasts(fc);
    } catch (err) { console.error(err); }
    finally { setLoading(false); }
  };

  useEffect(() => { fetchData(); }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/savings", {
        name: form.name,
        target_amount: parseFloat(form.target_amount),
        monthly_contribution: form.monthly_contribution ? parseFloat(form.monthly_contribution) : null,
        target_date: form.target_date || null,
        priority: form.priority,
      });
      setShowForm(false);
      setForm({ name: "", target_amount: "", monthly_contribution: "", target_date: "", priority: "medium" });
      fetchData();
    } catch (err: any) { alert(err.response?.data?.detail || "Failed"); }
  };

  const handleContribute = async () => {
    if (!contribGoalId || !contribAmount) return;
    try {
      await api.post(`/savings/${contribGoalId}/contribute`, { amount: parseFloat(contribAmount) });
      setContribGoalId(null);
      setContribAmount("");
      fetchData();
    } catch (err: any) { alert(err.response?.data?.detail || "Failed"); }
  };

  const handleDelete = async (id: number) => {
    if (!confirm("Delete this savings goal?")) return;
    await api.delete(`/savings/${id}`);
    fetchData();
  };

  if (loading) return <div className="text-center py-10">Loading...</div>;

  const priorityColor = (p: string) => p === "high" ? "bg-red-100 text-red-700" : p === "medium" ? "bg-yellow-100 text-yellow-700" : "bg-blue-100 text-blue-700";

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Savings Goals</h1>
        <Dialog open={showForm} onOpenChange={setShowForm}>
          <DialogTrigger render={<Button className="bg-emerald-600 hover:bg-emerald-700"><Plus className="h-4 w-4 mr-2" />New Goal</Button>} />
          <DialogContent>
            <DialogHeader><DialogTitle>Create Savings Goal</DialogTitle></DialogHeader>
            <form onSubmit={handleCreate} className="space-y-4">
              <div><Label>Goal Name</Label><Input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Emergency Fund" required /></div>
              <div><Label>Target Amount</Label><Input type="number" step="0.01" value={form.target_amount} onChange={(e) => setForm({ ...form, target_amount: e.target.value })} required /></div>
              <div><Label>Monthly Contribution (optional)</Label><Input type="number" step="0.01" value={form.monthly_contribution} onChange={(e) => setForm({ ...form, monthly_contribution: e.target.value })} /></div>
              <div><Label>Target Date (optional)</Label><Input type="date" value={form.target_date} onChange={(e) => setForm({ ...form, target_date: e.target.value })} /></div>
              <div>
                <Label>Priority</Label>
                <Select value={form.priority} onValueChange={(v) => v && setForm({ ...form, priority: v })}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="high">High</SelectItem>
                    <SelectItem value="medium">Medium</SelectItem>
                    <SelectItem value="low">Low</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <Button type="submit" className="w-full bg-emerald-600 hover:bg-emerald-700">Create Goal</Button>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {goals.map((g) => (
          <Card key={g.id} className="bg-white">
            <CardHeader className="pb-2">
              <div className="flex items-center justify-between">
                <CardTitle className="text-lg flex items-center gap-2"><Target className="h-5 w-5 text-emerald-600" />{g.name}</CardTitle>
                <div className="flex items-center gap-2">
                  <Badge className={priorityColor(g.priority)}>{g.priority}</Badge>
                  <Button variant="ghost" size="sm" onClick={() => handleDelete(g.id)}><Trash2 className="h-4 w-4 text-red-500" /></Button>
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <div className="flex justify-between text-sm mb-1">
                  <span>{g.current_amount.toLocaleString()} saved</span>
                  <span>{g.target_amount.toLocaleString()} target</span>
                </div>
                <Progress value={g.progress_percentage} className="h-3" />
                <p className="text-right text-xs text-gray-500 mt-1">{g.progress_percentage}%</p>
              </div>

              {forecasts[g.id] && !forecasts[g.id].error && forecasts[g.id].realistic_months && (
                <div className="bg-emerald-50 p-3 rounded-lg text-sm space-y-1">
                  <p className="font-medium text-emerald-700">Projection</p>
                  <p>Optimistic: {forecasts[g.id].optimistic_date || "N/A"}</p>
                  <p>Realistic: {forecasts[g.id].realistic_date || "N/A"}</p>
                  <p>Pessimistic: {forecasts[g.id].pessimistic_date || "N/A"}</p>
                  {forecasts[g.id].required_monthly && (
                    <p className="text-emerald-600 font-medium">Required: {forecasts[g.id].required_monthly.toLocaleString()}/month</p>
                  )}
                </div>
              )}

              {contribGoalId === g.id ? (
                <div className="flex gap-2">
                  <Input type="number" step="0.01" value={contribAmount} onChange={(e) => setContribAmount(e.target.value)} placeholder="Amount" />
                  <Button onClick={handleContribute} className="bg-emerald-600 hover:bg-emerald-700">Add</Button>
                  <Button variant="outline" onClick={() => setContribGoalId(null)}>Cancel</Button>
                </div>
              ) : (
                <Button variant="outline" className="w-full" onClick={() => setContribGoalId(g.id)}>Add Contribution</Button>
              )}
            </CardContent>
          </Card>
        ))}
      </div>

      {goals.length === 0 && (
        <Card className="bg-white"><CardContent className="py-10 text-center text-gray-400">No savings goals yet. Create one to start tracking!</CardContent></Card>
      )}
    </div>
  );
}
