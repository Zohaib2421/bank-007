"use client";

import { useEffect, useState } from "react";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";
import { apiFetch } from "@/lib/api";
import type { BudgetOverview } from "@/lib/types";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from "recharts";

function fmt(n: number): string {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(n);
}

const STATUS_COLORS = {
  on_track: "hsl(142, 71%, 45%)",
  warning: "hsl(38, 92%, 50%)",
  over_budget: "hsl(0, 72%, 51%)",
} as const;

export default function BudgetPage() {
  const [budget, setBudget] = useState<BudgetOverview | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiFetch<BudgetOverview>("/api/budget/overview")
      .then(setBudget)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="p-8">
        <h1 className="text-3xl font-bold tracking-tight">Budget</h1>
        <p className="text-muted-foreground mt-1">Loading...</p>
      </div>
    );
  }

  if (!budget || budget.categories.length === 0) {
    return (
      <div className="p-8 space-y-8">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Budget</h1>
          <p className="text-muted-foreground mt-1">
            Track spending against your budget categories.
          </p>
        </div>
        <Card>
          <CardContent>
            <p className="text-sm text-muted-foreground py-12 text-center">
              Set up your budget categories in Settings to start tracking.
            </p>
          </CardContent>
        </Card>
      </div>
    );
  }

  const chartData = budget.categories
    .filter((c) => c.monthly_limit > 0)
    .map((c) => ({
      name: c.category_name.length > 12 ? c.category_name.slice(0, 12) + "..." : c.category_name,
      spent: c.amount_spent,
      limit: c.monthly_limit,
      status: c.status,
    }));

  return (
    <div className="p-8 space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Budget</h1>
        <p className="text-muted-foreground mt-1">
          {budget.month} — Track spending against your budget categories.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Total Spent</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{fmt(budget.total_spent)}</div>
            <p className="text-xs text-muted-foreground mt-1">
              of {fmt(budget.total_budget_allocated)} budgeted
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Fixed Expenses</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{fmt(budget.total_fixed_expenses)}</div>
            <p className="text-xs text-muted-foreground mt-1">monthly obligations</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Remaining</CardTitle>
          </CardHeader>
          <CardContent>
            <div className={`text-2xl font-bold ${budget.discretionary_remaining < 0 ? "text-red-600 dark:text-red-400" : ""}`}>
              {fmt(budget.discretionary_remaining)}
            </div>
            <p className="text-xs text-muted-foreground mt-1">discretionary balance</p>
          </CardContent>
        </Card>
      </div>

      {chartData.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Spending vs Budget</CardTitle>
            <CardDescription>How your spending compares to category limits.</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={chartData} margin={{ top: 5, right: 20, left: 10, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" className="stroke-border" />
                <XAxis dataKey="name" className="text-xs fill-muted-foreground" tick={{ fontSize: 12 }} />
                <YAxis className="text-xs fill-muted-foreground" tick={{ fontSize: 12 }} tickFormatter={(v: number) => `$${v}`} />
                <Tooltip
                  formatter={(value) => fmt(Number(value))}
                  contentStyle={{ borderRadius: "8px", border: "1px solid hsl(var(--border))" }}
                />
                <Bar dataKey="limit" name="Budget" fill="hsl(var(--muted))" radius={[4, 4, 0, 0]} />
                <Bar dataKey="spent" name="Spent" radius={[4, 4, 0, 0]}>
                  {chartData.map((entry, i) => (
                    <Cell key={i} fill={STATUS_COLORS[entry.status as keyof typeof STATUS_COLORS]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader>
          <CardTitle>Category Breakdown</CardTitle>
          <CardDescription>Per-category spending and status.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          {budget.categories.map((cat) => (
            <div key={cat.category_name} className="space-y-2">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className="text-sm font-medium">{cat.category_name}</span>
                  <Badge
                    variant={cat.status === "on_track" ? "secondary" : "destructive"}
                    className="text-xs"
                  >
                    {cat.status === "on_track" ? "On Track" : cat.status === "warning" ? "Warning" : "Over Budget"}
                  </Badge>
                </div>
                <span className="text-sm text-muted-foreground">
                  {fmt(cat.amount_spent)} / {cat.monthly_limit > 0 ? fmt(cat.monthly_limit) : "No limit"}
                </span>
              </div>
              {cat.monthly_limit > 0 && (
                <Progress
                  value={Math.min(cat.percentage_used, 100)}
                  className={`h-2 ${cat.status === "over_budget" ? "[&>div]:bg-red-500" : cat.status === "warning" ? "[&>div]:bg-yellow-500" : ""}`}
                />
              )}
            </div>
          ))}
        </CardContent>
      </Card>
    </div>
  );
}
