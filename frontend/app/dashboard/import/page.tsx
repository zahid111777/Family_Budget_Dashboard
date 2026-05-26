"use client";
import { useState } from "react";
import api from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Upload, CheckCircle, AlertTriangle } from "lucide-react";

export default function ImportPage() {
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [categorizing, setCategorizing] = useState(false);
  const [catResult, setCatResult] = useState<any>(null);

  const handleUpload = async () => {
    if (!file) return;
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append("file", file);
      const res = await api.post("/transactions/import", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setResult(res.data);
    } catch (err: any) {
      alert(err.response?.data?.detail || "Import failed");
    } finally {
      setLoading(false);
    }
  };

  const handleCategorize = async () => {
    setCategorizing(true);
    try {
      const res = await api.post("/transactions/categorize");
      setCatResult(res.data);
    } catch (err: any) {
      alert(err.response?.data?.detail || "Categorization failed");
    } finally {
      setCategorizing(false);
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Import Bank Statement</h1>

      <Card className="bg-white">
        <CardHeader><CardTitle>Upload CSV File</CardTitle></CardHeader>
        <CardContent>
          <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
            <Upload className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-600 mb-4">Drag & drop your bank statement CSV or click to browse</p>
            <input
              type="file"
              accept=".csv"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="mb-4"
            />
            {file && (
              <div className="mt-4">
                <p className="text-sm text-gray-500">Selected: {file.name}</p>
                <Button onClick={handleUpload} className="mt-2 bg-emerald-600 hover:bg-emerald-700" disabled={loading}>
                  {loading ? "Importing..." : "Import Transactions"}
                </Button>
              </div>
            )}
          </div>
        </CardContent>
      </Card>

      {result && (
        <Card className="bg-white">
          <CardHeader><CardTitle className="flex items-center gap-2"><CheckCircle className="h-5 w-5 text-green-600" />Import Results</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-3 gap-4">
              <div className="bg-green-50 p-4 rounded-lg text-center">
                <p className="text-2xl font-bold text-green-600">{result.imported_count}</p>
                <p className="text-sm text-gray-600">Imported</p>
              </div>
              <div className="bg-yellow-50 p-4 rounded-lg text-center">
                <p className="text-2xl font-bold text-yellow-600">{result.csv_duplicates_skipped}</p>
                <p className="text-sm text-gray-600">CSV Duplicates Skipped</p>
              </div>
              <div className="bg-blue-50 p-4 rounded-lg text-center">
                <p className="text-2xl font-bold text-blue-600">{result.db_duplicates_skipped}</p>
                <p className="text-sm text-gray-600">DB Duplicates Skipped</p>
              </div>
            </div>

            {result.errors?.length > 0 && (
              <div className="bg-red-50 p-4 rounded-lg">
                <p className="font-medium text-red-600 flex items-center gap-2"><AlertTriangle className="h-4 w-4" />Errors:</p>
                {result.errors.map((err: string, i: number) => (
                  <p key={i} className="text-sm text-red-500">{err}</p>
                ))}
              </div>
            )}

            {result.preview?.preview && (
              <div>
                <p className="font-medium mb-2">Preview (first rows):</p>
                <div className="overflow-x-auto">
                  <Table>
                    <TableHeader>
                      <TableRow>
                        {result.preview.columns.map((col: string) => (
                          <TableHead key={col}>{col}</TableHead>
                        ))}
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {result.preview.preview.slice(0, 5).map((row: any, i: number) => (
                        <TableRow key={i}>
                          {result.preview.columns.map((col: string) => (
                            <TableCell key={col}>{String(row[col] ?? "")}</TableCell>
                          ))}
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </div>
              </div>
            )}

            <Button onClick={handleCategorize} className="bg-emerald-600 hover:bg-emerald-700" disabled={categorizing}>
              {categorizing ? "Categorizing with AI..." : "Auto-Categorize Imported Transactions"}
            </Button>

            {catResult && (
              <div className="bg-emerald-50 p-4 rounded-lg">
                <p className="text-emerald-700 font-medium">{catResult.message}</p>
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}
