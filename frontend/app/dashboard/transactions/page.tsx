"use client";
import { useEffect, useState, useCallback } from "react";
import api from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Badge } from "@/components/ui/badge";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Plus, Trash2 } from "lucide-react";

export default function TransactionsPage() {
  const [transactions, setTransactions] = useState<any[]>([]);
  const [categories, setCategories] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [filterType, setFilterType] = useState("");
  const [form, setForm] = useState({
    category_id: "", transaction_type: "expense", amount: "",
    description: "", transaction_date: new Date().toISOString().split("T")[0],
    payment_method: "cash",
  });

  const fetchData = useCallback(async () => {
    try {
      const params = filterType ? `?transaction_type=${filterType}` : "";
      const [txRes, catRes] = await Promise.all([
        api.get(`/transactions${params}`),
        api.get("/categories"),
      ]);
      setTransactions(txRes.data);
      setCategories(catRes.data);
    } catch (err) { console.error(err); }
    finally { setLoading(false); }
  }, [filterType]);

  useEffect(() => { fetchData(); }, [fetchData]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/transactions", {
        ...form,
        category_id: form.category_id ? parseInt(form.category_id) : null,
        amount: parseFloat(form.amount),
      });
      setShowForm(false);
      setForm({ category_id: "", transaction_type: "expense", amount: "", description: "", transaction_date: new Date().toISOString().split("T")[0], payment_method: "cash" });
      fetchData();
    } catch (err: any) {
      alert(err.response?.data?.detail || "Failed to add transaction");
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm("Delete this transaction?")) return;
    await api.delete(`/transactions/${id}`);
    fetchData();
  };

  if (loading) return <div className="text-center py-10">Loading...</div>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Transactions</h1>
        <Dialog open={showForm} onOpenChange={setShowForm}>
          <DialogTrigger render={<Button className="bg-emerald-600 hover:bg-emerald-700"><Plus className="h-4 w-4 mr-2" />Add Transaction</Button>} />
          <DialogContent>
            <DialogHeader><DialogTitle>Add Transaction</DialogTitle></DialogHeader>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="flex gap-2">
                <Button type="button" variant={form.transaction_type === "expense" ? "default" : "outline"} className={form.transaction_type === "expense" ? "bg-red-600" : ""} onClick={() => setForm({ ...form, transaction_type: "expense" })}>Expense</Button>
                <Button type="button" variant={form.transaction_type === "income" ? "default" : "outline"} className={form.transaction_type === "income" ? "bg-green-600" : ""} onClick={() => setForm({ ...form, transaction_type: "income" })}>Income</Button>
              </div>
              <div><Label>Amount</Label><Input type="number" step="0.01" value={form.amount} onChange={(e) => setForm({ ...form, amount: e.target.value })} required /></div>
              <div><Label>Description</Label><Input value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} /></div>
              <div>
                <Label>Category</Label>
                <Select value={form.category_id} onValueChange={(v) => v && setForm({ ...form, category_id: v })}>
                  <SelectTrigger><SelectValue placeholder="Select category" /></SelectTrigger>
                  <SelectContent>{categories.filter(c => c.category_type === form.transaction_type).map(c => (<SelectItem key={c.id} value={String(c.id)}>{c.icon} {c.name}</SelectItem>))}</SelectContent>
                </Select>
              </div>
              <div><Label>Date</Label><Input type="date" value={form.transaction_date} onChange={(e) => setForm({ ...form, transaction_date: e.target.value })} /></div>
              <div>
                <Label>Payment Method</Label>
                <Select value={form.payment_method} onValueChange={(v) => v && setForm({ ...form, payment_method: v })}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="cash">Cash</SelectItem>
                    <SelectItem value="bank_transfer">Bank Transfer</SelectItem>
                    <SelectItem value="credit_card">Credit Card</SelectItem>
                    <SelectItem value="debit_card">Debit Card</SelectItem>
                    <SelectItem value="mobile_wallet">Mobile Wallet</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <Button type="submit" className="w-full bg-emerald-600 hover:bg-emerald-700">Add Transaction</Button>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      {/* Filter */}
      <div className="flex gap-2">
        <Button variant={filterType === "" ? "default" : "outline"} size="sm" onClick={() => setFilterType("")}>All</Button>
        <Button variant={filterType === "income" ? "default" : "outline"} size="sm" onClick={() => setFilterType("income")}>Income</Button>
        <Button variant={filterType === "expense" ? "default" : "outline"} size="sm" onClick={() => setFilterType("expense")}>Expenses</Button>
      </div>

      {/* Table */}
      <Card className="bg-white">
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Date</TableHead>
                <TableHead>Description</TableHead>
                <TableHead>Category</TableHead>
                <TableHead>Amount</TableHead>
                <TableHead>Method</TableHead>
                <TableHead></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {transactions.map((tx) => (
                <TableRow key={tx.id}>
                  <TableCell className="text-sm">{tx.transaction_date}</TableCell>
                  <TableCell>{tx.description || "-"}</TableCell>
                  <TableCell><Badge variant="secondary">{tx.category_name || "Uncategorized"}</Badge></TableCell>
                  <TableCell className={`font-semibold ${tx.transaction_type === "income" ? "text-green-600" : "text-red-600"}`}>
                    {tx.transaction_type === "income" ? "+" : "-"}{tx.amount.toLocaleString()}
                  </TableCell>
                  <TableCell className="text-sm text-gray-500">{tx.payment_method || "-"}</TableCell>
                  <TableCell>
                    <Button variant="ghost" size="sm" onClick={() => handleDelete(tx.id)}><Trash2 className="h-4 w-4 text-red-500" /></Button>
                  </TableCell>
                </TableRow>
              ))}
              {transactions.length === 0 && (
                <TableRow><TableCell colSpan={6} className="text-center text-gray-400 py-8">No transactions yet</TableCell></TableRow>
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );
}
