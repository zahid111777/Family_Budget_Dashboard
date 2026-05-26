"use client";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { BarChart3, PiggyBank, Lightbulb, Upload } from "lucide-react";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-emerald-50 to-white">
      <div className="max-w-6xl mx-auto px-6 pt-20 pb-16 text-center">
        <h1 className="text-5xl font-bold text-gray-900 mb-6">
          Finally Know Where Your Family&apos;s Money Goes
        </h1>
        <p className="text-xl text-gray-600 mb-8 max-w-2xl mx-auto">
          Auto-categorize bank statements, track budgets, detect spending spikes,
          and get AI money-saving advice — all in one dashboard.
        </p>
        <div className="flex gap-4 justify-center">
          <Link href="/register">
            <Button size="lg" className="bg-emerald-600 hover:bg-emerald-700 text-white px-8">
              Start Tracking
            </Button>
          </Link>
          <Link href="/login">
            <Button size="lg" variant="outline" className="px-8">
              Sign In
            </Button>
          </Link>
        </div>
      </div>
      <div className="max-w-6xl mx-auto px-6 pb-20">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {[
            { icon: <Upload className="h-8 w-8 text-emerald-600" />, title: "CSV Import", desc: "Upload bank statements and auto-detect transaction formats" },
            { icon: <BarChart3 className="h-8 w-8 text-emerald-600" />, title: "Budget Tracking", desc: "Set budgets per category and track spending in real-time" },
            { icon: <PiggyBank className="h-8 w-8 text-emerald-600" />, title: "Savings Goals", desc: "Set targets and project when you'll reach your goals" },
            { icon: <Lightbulb className="h-8 w-8 text-emerald-600" />, title: "AI Insights", desc: "Get personalized saving tips based on your spending patterns" },
          ].map((f) => (
            <div key={f.title} className="bg-white rounded-lg p-6 shadow-sm border border-gray-100">
              <div className="mb-4">{f.icon}</div>
              <h3 className="font-semibold text-lg mb-2">{f.title}</h3>
              <p className="text-gray-600 text-sm">{f.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
