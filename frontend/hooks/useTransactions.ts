"use client";
import { useState, useEffect, useCallback } from "react";
import api from "@/lib/api";

export function useTransactions(filters?: Record<string, string>) {
  const [transactions, setTransactions] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const fetch = useCallback(async () => {
    try {
      setLoading(true);
      const params = new URLSearchParams(filters || {});
      const res = await api.get(`/transactions?${params}`);
      setTransactions(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    fetch();
  }, [fetch]);

  return { transactions, loading, refetch: fetch };
}
