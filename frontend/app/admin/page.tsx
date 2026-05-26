"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import RoleGuard from "@/components/RoleGuard";
import { Shield, Users } from "lucide-react";

export default function AdminPage() {
  const [stats, setStats] = useState<any>(null);
  const [users, setUsers] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get("/admin/stats"),
      api.get("/admin/users"),
    ]).then(([s, u]) => {
      setStats(s.data);
      setUsers(u.data);
    }).catch(console.error).finally(() => setLoading(false));
  }, []);

  const handleDeactivate = async (userId: number) => {
    if (!confirm("Deactivate this user?")) return;
    try {
      await api.put(`/admin/users/${userId}/deactivate`);
      setUsers(users.map(u => u.id === userId ? { ...u, is_active: false } : u));
    } catch (err: any) { alert(err.response?.data?.detail || "Failed"); }
  };

  if (loading) return <div className="text-center py-10">Loading...</div>;

  return (
    <RoleGuard allowedRoles={["admin"]}>
      <div className="space-y-6 p-6">
        <h1 className="text-2xl font-bold flex items-center gap-2"><Shield className="h-6 w-6 text-emerald-600" />Admin Panel</h1>

        {stats && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Card className="bg-white"><CardContent className="pt-6 text-center">
              <p className="text-3xl font-bold text-emerald-600">{stats.total_users}</p>
              <p className="text-sm text-gray-500">Total Users</p>
            </CardContent></Card>
            <Card className="bg-white"><CardContent className="pt-6 text-center">
              <p className="text-3xl font-bold text-green-600">{stats.active_users}</p>
              <p className="text-sm text-gray-500">Active Users</p>
            </CardContent></Card>
            <Card className="bg-white"><CardContent className="pt-6 text-center">
              <p className="text-3xl font-bold text-blue-600">{stats.total_transactions}</p>
              <p className="text-sm text-gray-500">Total Transactions</p>
            </CardContent></Card>
          </div>
        )}

        <Card className="bg-white">
          <CardHeader><CardTitle className="flex items-center gap-2"><Users className="h-5 w-5" />User Management</CardTitle></CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Name</TableHead>
                  <TableHead>Email</TableHead>
                  <TableHead>Role</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Joined</TableHead>
                  <TableHead></TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {users.map((u) => (
                  <TableRow key={u.id}>
                    <TableCell className="font-medium">{u.full_name}</TableCell>
                    <TableCell>{u.email}</TableCell>
                    <TableCell><Badge variant="secondary">{u.role}</Badge></TableCell>
                    <TableCell>
                      <Badge className={u.is_active ? "bg-green-100 text-green-700" : "bg-red-100 text-red-700"}>
                        {u.is_active ? "Active" : "Inactive"}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-sm">{new Date(u.created_at).toLocaleDateString()}</TableCell>
                    <TableCell>
                      {u.is_active && u.role !== "admin" && (
                        <Button variant="ghost" size="sm" className="text-red-500" onClick={() => handleDeactivate(u.id)}>Deactivate</Button>
                      )}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      </div>
    </RoleGuard>
  );
}
