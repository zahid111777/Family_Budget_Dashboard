"use client";
import { useState, useCallback } from "react";
import api from "@/lib/api";

export function useAnalytics() {
  const [loading, setLoading] = useState(false);

  const getOverview = useCallback(async (month: number, year: number) => {
    setLoading(true);
    try {
      const res = await api.get(`/analytics/overview?month=${month}&year=${year}`);
      return res.data;
    } finally {
      setLoading(false);
    }
  }, []);

  const getHealthScore = useCallback(async () => {
    const res = await api.get("/analytics/health-score");
    return res.data;
  }, []);

  const getHeatmap = useCallback(async () => {
    const res = await api.get("/analytics/heatmap");
    return res.data;
  }, []);

  const getAnomalies = useCallback(async () => {
    const res = await api.get("/analytics/anomalies");
    return res.data;
  }, []);

  const getCategoryBreakdown = useCallback(async (months: number = 6) => {
    const res = await api.get(`/analytics/category-breakdown?months=${months}`);
    return res.data;
  }, []);

  return { loading, getOverview, getHealthScore, getHeatmap, getAnomalies, getCategoryBreakdown };
}
