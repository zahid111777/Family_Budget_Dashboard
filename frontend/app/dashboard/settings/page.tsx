"use client";
import { useEffect, useState } from "react";
import api, { getApiBaseUrl } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { useAuth } from "@/lib/auth";
import { Settings, CheckCircle, XCircle, Server } from "lucide-react";

export default function SettingsPage() {
  const { user, fetchUser } = useAuth();
  const [providers, setProviders] = useState<any[]>([]);
  const [testResult, setTestResult] = useState<any>(null);
  const [testing, setTesting] = useState(false);
  const [profileForm, setProfileForm] = useState({ full_name: "", household_name: "", currency: "" });

  // API connection state
  const LOCALHOST_URL = "http://localhost:8005";
  const SYSTEM_URL = process.env.NEXT_PUBLIC_API_URL || LOCALHOST_URL;
  const [apiMode, setApiMode] = useState<"localhost" | "system" | "custom">("localhost");
  const [customUrl, setCustomUrl] = useState("");
  const [apiSaved, setApiSaved] = useState(false);

  useEffect(() => {
    // Initialise API mode from localStorage
    const saved = typeof window !== "undefined" ? localStorage.getItem("api_base_url") : null;
    if (!saved) {
      setApiMode("localhost");
    } else if (saved === LOCALHOST_URL) {
      setApiMode("localhost");
    } else if (saved === SYSTEM_URL) {
      setApiMode("system");
    } else {
      setApiMode("custom");
      setCustomUrl(saved);
    }
  }, []);

  const handleSaveApiConfig = () => {
    let url = LOCALHOST_URL;
    if (apiMode === "system") url = SYSTEM_URL;
    else if (apiMode === "custom") url = customUrl.trim().replace(/\/$/, "");
    localStorage.setItem("api_base_url", url);
    setApiSaved(true);
    setTimeout(() => setApiSaved(false), 2500);
  };

  useEffect(() => {
    api.get("/settings/providers").then(res => setProviders(res.data)).catch(console.error);
    if (user) {
      setProfileForm({
        full_name: user.full_name,
        household_name: user.household_name || "",
        currency: user.currency,
      });
    }
  }, [user]);

  const handleUpdateProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.put("/auth/me", profileForm);
      fetchUser();
      alert("Profile updated!");
    } catch (err: any) { alert(err.response?.data?.detail || "Failed"); }
  };

  const handleTest = async () => {
    setTesting(true);
    setTestResult(null);
    try {
      const res = await api.post("/settings/providers/test");
      setTestResult(res.data);
    } catch (err: any) { setTestResult({ status: "error", message: "Test failed" }); }
    finally { setTesting(false); }
  };

  const handleExport = async () => {
    try {
      const now = new Date();
      const res = await api.get(`/export/report?month=${now.getMonth() + 1}&year=${now.getFullYear()}`, { responseType: "blob" });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const a = document.createElement("a");
      a.href = url;
      a.download = `budget_report_${now.getMonth() + 1}_${now.getFullYear()}.pdf`;
      a.click();
    } catch (err: any) { alert("Export failed"); }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Settings</h1>

      {/* API Connection */}
      <Card className="bg-white">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Server className="h-5 w-5" />API Connection
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4 max-w-md">
          <p className="text-sm text-gray-500">
            Choose how the frontend connects to the backend. Changes take effect immediately on the next request.
          </p>

          <div className="space-y-3">
            {/* Localhost option */}
            <label className="flex items-start gap-3 p-3 rounded-lg border cursor-pointer hover:bg-gray-50"
              style={{ borderColor: apiMode === "localhost" ? "#059669" : undefined }}>
              <input type="radio" name="apiMode" value="localhost" checked={apiMode === "localhost"}
                onChange={() => setApiMode("localhost")} className="mt-1" />
              <div>
                <p className="font-medium">Localhost</p>
                <p className="text-xs text-gray-500">http://localhost:8005 — use when running the backend locally on this machine</p>
              </div>
            </label>

            {/* System config option */}
            <label className="flex items-start gap-3 p-3 rounded-lg border cursor-pointer hover:bg-gray-50"
              style={{ borderColor: apiMode === "system" ? "#059669" : undefined }}>
              <input type="radio" name="apiMode" value="system" checked={apiMode === "system"}
                onChange={() => setApiMode("system")} className="mt-1" />
              <div>
                <p className="font-medium">System Config</p>
                <p className="text-xs text-gray-500">
                  NEXT_PUBLIC_API_URL={process.env.NEXT_PUBLIC_API_URL || "(not set, falls back to localhost)"}
                </p>
              </div>
            </label>

            {/* Custom URL option */}
            <label className="flex items-start gap-3 p-3 rounded-lg border cursor-pointer hover:bg-gray-50"
              style={{ borderColor: apiMode === "custom" ? "#059669" : undefined }}>
              <input type="radio" name="apiMode" value="custom" checked={apiMode === "custom"}
                onChange={() => setApiMode("custom")} className="mt-1" />
              <div className="flex-1">
                <p className="font-medium">Custom URL</p>
                <Input
                  className="mt-2"
                  placeholder="https://your-api.example.com"
                  value={customUrl}
                  disabled={apiMode !== "custom"}
                  onChange={(e) => setCustomUrl(e.target.value)}
                />
              </div>
            </label>
          </div>

          <div className="flex items-center gap-3">
            <Button onClick={handleSaveApiConfig} className="bg-emerald-600 hover:bg-emerald-700">
              Save Connection
            </Button>
            {apiSaved && (
              <span className="flex items-center gap-1 text-sm text-green-600">
                <CheckCircle className="h-4 w-4" />Saved! Reload the page to reconnect.
              </span>
            )}
          </div>

          <p className="text-xs text-gray-400">
            Current active URL: <span className="font-mono">{getApiBaseUrl()}</span>
          </p>
        </CardContent>
      </Card>

      {/* Profile */}
      <Card className="bg-white">
        <CardHeader><CardTitle className="flex items-center gap-2"><Settings className="h-5 w-5" />Profile Settings</CardTitle></CardHeader>
        <CardContent>
          <form onSubmit={handleUpdateProfile} className="space-y-4 max-w-md">
            <div><Label>Full Name</Label><Input value={profileForm.full_name} onChange={(e) => setProfileForm({ ...profileForm, full_name: e.target.value })} /></div>
            <div><Label>Household Name</Label><Input value={profileForm.household_name} onChange={(e) => setProfileForm({ ...profileForm, household_name: e.target.value })} /></div>
            <div><Label>Currency</Label><Input value={profileForm.currency} onChange={(e) => setProfileForm({ ...profileForm, currency: e.target.value })} /></div>
            <Button type="submit" className="bg-emerald-600 hover:bg-emerald-700">Save Changes</Button>
          </form>
        </CardContent>
      </Card>

      {/* LLM Providers */}
      <Card className="bg-white">
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle>AI Provider Status</CardTitle>
            <Button onClick={handleTest} disabled={testing} variant="outline">
              {testing ? "Testing..." : "Test Connection"}
            </Button>
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {providers.map((p) => (
              <div key={p.provider} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                <div>
                  <p className="font-medium capitalize">{p.provider}</p>
                  <p className="text-sm text-gray-500">{p.model || "N/A"}</p>
                </div>
                {p.available ? (
                  <Badge className="bg-green-100 text-green-700 flex items-center gap-1"><CheckCircle className="h-3 w-3" />Available</Badge>
                ) : (
                  <Badge className="bg-red-100 text-red-700 flex items-center gap-1"><XCircle className="h-3 w-3" />Unavailable</Badge>
                )}
              </div>
            ))}
          </div>

          {testResult && (
            <div className={`p-4 rounded-lg ${testResult.status === "success" ? "bg-green-50" : "bg-red-50"}`}>
              {testResult.status === "success" ? (
                <>
                  <p className="font-medium text-green-700">Connection Successful!</p>
                  <p className="text-sm text-gray-600">Provider: {testResult.provider} ({testResult.model})</p>
                  <p className="text-sm text-gray-600 mt-1">{testResult.response}</p>
                </>
              ) : (
                <p className="text-red-700">{testResult.message}</p>
              )}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Export */}
      <Card className="bg-white">
        <CardHeader><CardTitle>Export</CardTitle></CardHeader>
        <CardContent>
          <Button onClick={handleExport} variant="outline">Download Monthly PDF Report</Button>
        </CardContent>
      </Card>
    </div>
  );
}
