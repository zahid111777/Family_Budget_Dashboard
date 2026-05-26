"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Badge } from "@/components/ui/badge";
import { CalendarDays, Plus, Trash2 } from "lucide-react";

export default function BillsPage() {
  const [bills, setBills] = useState<any[]>([]);
  const [upcoming, setUpcoming] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ name: "", amount: "", due_day: "", frequency: "monthly" });

  const fetchData = async () => {
    try {
      const [bRes, uRes] = await Promise.all([
        api.get("/bills"),
        api.get("/bills/upcoming?days=30"),
      ]);
      setBills(bRes.data);
      setUpcoming(uRes.data);
    } catch (err) { console.error(err); }
    finally { setLoading(false); }
  };

  useEffect(() => { fetchData(); }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/bills", {
        name: form.name,
        amount: parseFloat(form.amount),
        due_day: parseInt(form.due_day),
        frequency: form.frequency,
      });
      setShowForm(false);
      setForm({ name: "", amount: "", due_day: "", frequency: "monthly" });
      fetchData();
    } catch (err: any) { alert(err.response?.data?.detail || "Failed"); }
  };

  const handleDelete = async (id: number) => {
    if (!confirm("Delete this bill?")) return;
    await api.delete(`/bills/${id}`);
    fetchData();
  };

  const statusBadge = (status: string) => {
    if (status === "overdue") return <Badge className="bg-red-100 text-red-700">Overdue</Badge>;
    if (status === "due_today") return <Badge className="bg-yellow-100 text-yellow-700">Due Today</Badge>;
    return <Badge className="bg-green-100 text-green-700">Upcoming</Badge>;
  };

  if (loading) return <div className="text-center py-10">Loading...</div>;

  // Build calendar grid
  const now = new Date();
  const daysInMonth = new Date(now.getFullYear(), now.getMonth() + 1, 0).getDate();
  const firstDayOfWeek = new Date(now.getFullYear(), now.getMonth(), 1).getDay();
  const calendarDays = Array.from({ length: 42 }, (_, i) => {
    const day = i - firstDayOfWeek + 1;
    return day > 0 && day <= daysInMonth ? day : null;
  });
  const billDays = new Set(bills.map(b => b.due_day));

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Recurring Bills</h1>
        <Dialog open={showForm} onOpenChange={setShowForm}>
          <DialogTrigger render={<Button className="bg-emerald-600 hover:bg-emerald-700"><Plus className="h-4 w-4 mr-2" />Add Bill</Button>} />
          <DialogContent>
            <DialogHeader><DialogTitle>Add Recurring Bill</DialogTitle></DialogHeader>
            <form onSubmit={handleCreate} className="space-y-4">
              <div><Label>Bill Name</Label><Input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Rent" required /></div>
              <div><Label>Amount</Label><Input type="number" step="0.01" value={form.amount} onChange={(e) => setForm({ ...form, amount: e.target.value })} required /></div>
              <div><Label>Due Day (1-28)</Label><Input type="number" min="1" max="28" value={form.due_day} onChange={(e) => setForm({ ...form, due_day: e.target.value })} required /></div>
              <div>
                <Label>Frequency</Label>
                <Select value={form.frequency} onValueChange={(v) => setForm({ ...form, frequency: v || "monthly" })}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="monthly">Monthly</SelectItem>
                    <SelectItem value="quarterly">Quarterly</SelectItem>
                    <SelectItem value="annual">Annual</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <Button type="submit" className="w-full bg-emerald-600 hover:bg-emerald-700">Add Bill</Button>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Calendar */}
        <Card className="bg-white">
          <CardHeader><CardTitle className="flex items-center gap-2"><CalendarDays className="h-5 w-5" />{now.toLocaleString("default", { month: "long", year: "numeric" })}</CardTitle></CardHeader>
          <CardContent>
            <div className="grid grid-cols-7 gap-1 text-center text-sm">
              {["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].map(d => (
                <div key={d} className="font-medium text-gray-500 py-2">{d}</div>
              ))}
              {calendarDays.map((day, i) => (
                <div key={i} className={`py-2 rounded ${day ? (billDays.has(day) ? "bg-emerald-100 text-emerald-700 font-bold" : day === now.getDate() ? "bg-blue-100 text-blue-700" : "text-gray-700") : ""}`}>
                  {day || ""}
                  {day && billDays.has(day) && <div className="text-xs">💰</div>}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Upcoming */}
        <Card className="bg-white">
          <CardHeader><CardTitle>Upcoming Bills</CardTitle></CardHeader>
          <CardContent className="space-y-3">
            {upcoming.map((bill) => (
              <div key={bill.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <p className="font-medium">{bill.name}</p>
                  <p className="text-sm text-gray-500">Due: {bill.due_date} ({bill.days_until_due} days)</p>
                </div>
                <div className="flex items-center gap-3">
                  <span className="font-semibold">{bill.amount.toLocaleString()}</span>
                  {statusBadge(bill.status)}
                </div>
              </div>
            ))}
            {upcoming.length === 0 && <p className="text-gray-400 text-center py-4">No upcoming bills</p>}
          </CardContent>
        </Card>
      </div>

      {/* All Bills */}
      <Card className="bg-white">
        <CardHeader><CardTitle>All Recurring Bills</CardTitle></CardHeader>
        <CardContent>
          <div className="space-y-3">
            {bills.map((bill) => (
              <div key={bill.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <p className="font-medium">{bill.name}</p>
                  <p className="text-sm text-gray-500">Due on day {bill.due_day} · {bill.frequency}</p>
                </div>
                <div className="flex items-center gap-3">
                  <span className="font-semibold">{bill.amount.toLocaleString()}</span>
                  <Button variant="ghost" size="sm" onClick={() => handleDelete(bill.id)}><Trash2 className="h-4 w-4 text-red-500" /></Button>
                </div>
              </div>
            ))}
            {bills.length === 0 && <p className="text-gray-400 text-center py-4">No bills added yet</p>}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
