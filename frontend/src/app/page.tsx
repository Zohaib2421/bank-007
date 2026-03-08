"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { apiFetch } from "@/lib/api";
import type { Alert, BudgetOverview, GoalProgress, Transaction } from "@/lib/types";

function fmt(n: number): string {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(n);
}

export default function Dashboard() {
  const [budget, setBudget] = useState<BudgetOverview | null>(null);
  const [goals, setGoals] = useState<GoalProgress[]>([]);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [alerts, setAlerts] = useState<Alert[]>([]);

  useEffect(() => {
    apiFetch<BudgetOverview>("/api/budget/overview").then(setBudget).catch(() => {});
    apiFetch<GoalProgress[]>("/api/budget/goals/progress").then(setGoals).catch(() => {});
    apiFetch<Transaction[]>("/api/transactions/recent?limit=5").then(setTransactions).catch(() => {});
    apiFetch<Alert[]>("/api/alerts?read=false&limit=5").then(setAlerts).catch(() => {});
  }, []);

  const totalGoalProgress = goals.length > 0
    ? goals.reduce((sum, g) => sum + g.percentage_complete, 0) / goals.length
    : 0;

  const budgetWarnings = budget
    ? budget.categories.filter((c) => c.status !== "on_track").length
    : 0;

  return (
    <div className="p-8 space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
        <p className="text-muted-foreground mt-1">
          Your financial overview at a glance.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Monthly Income</CardTitle>
            <Badge variant="secondary">Profile</Badge>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {budget ? fmt(budget.total_income) : "--"}
            </div>
            <p className="text-xs text-muted-foreground mt-1">
              {budget ? `${fmt(budget.total_fixed_expenses)} in fixed expenses` : "Set up your profile"}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Monthly Spending</CardTitle>
            <Badge variant="secondary">This Month</Badge>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {budget ? fmt(budget.total_spent) : "--"}
            </div>
            <p className="text-xs text-muted-foreground mt-1">
              {budget ? `${fmt(budget.discretionary_remaining)} remaining` : "No transactions yet"}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Budget Status</CardTitle>
            <Badge variant={budgetWarnings > 0 ? "destructive" : "secondary"}>
              {budgetWarnings > 0 ? `${budgetWarnings} Warning${budgetWarnings > 1 ? "s" : ""}` : "On Track"}
            </Badge>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {budget ? `${budget.categories.filter((c) => c.status === "on_track").length}/${budget.categories.length}` : "--"}
            </div>
            <p className="text-xs text-muted-foreground mt-1">
              {budget ? "categories on track" : "Set up budget categories"}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Goal Progress</CardTitle>
            <Badge variant="secondary">{goals.length} Goal{goals.length !== 1 ? "s" : ""}</Badge>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {goals.length > 0 ? `${totalGoalProgress.toFixed(0)}%` : "--"}
            </div>
            <p className="text-xs text-muted-foreground mt-1">
              {goals.length > 0 ? "average completion" : "Define goals to track progress"}
            </p>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <div>
              <CardTitle>Recent Transactions</CardTitle>
              <CardDescription>Latest activity across all accounts.</CardDescription>
            </div>
            <Link href="/transactions" className="text-sm text-primary hover:underline">
              View all
            </Link>
          </CardHeader>
          <CardContent>
            {transactions.length === 0 ? (
              <p className="text-sm text-muted-foreground py-8 text-center">
                No transactions to display. Link your accounts to get started.
              </p>
            ) : (
              <div className="space-y-3">
                {transactions.map((txn) => (
                  <div key={txn.id} className="flex items-center justify-between">
                    <div className="min-w-0 flex-1">
                      <p className="text-sm font-medium truncate">
                        {txn.merchant_name || txn.name}
                      </p>
                      <p className="text-xs text-muted-foreground">{txn.date}</p>
                    </div>
                    <span className={`text-sm font-medium ${txn.amount > 0 ? "text-red-600 dark:text-red-400" : "text-green-600 dark:text-green-400"}`}>
                      {txn.amount > 0 ? "-" : "+"}{fmt(Math.abs(txn.amount))}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <div>
              <CardTitle>Active Alerts</CardTitle>
              <CardDescription>Notifications from your financial agent.</CardDescription>
            </div>
            <Link href="/alerts" className="text-sm text-primary hover:underline">
              View all
            </Link>
          </CardHeader>
          <CardContent>
            {alerts.length === 0 ? (
              <p className="text-sm text-muted-foreground py-8 text-center">
                No alerts yet. Your agent will notify you of important changes.
              </p>
            ) : (
              <div className="space-y-3">
                {alerts.map((alert) => (
                  <div key={alert.id} className="flex items-start gap-3">
                    <div className={`mt-0.5 h-2 w-2 rounded-full shrink-0 ${
                      alert.severity === "critical" ? "bg-red-500" :
                      alert.severity === "warning" ? "bg-yellow-500" : "bg-blue-500"
                    }`} />
                    <div className="min-w-0 flex-1">
                      <p className="text-sm font-medium">{alert.title}</p>
                      <p className="text-xs text-muted-foreground truncate">{alert.message}</p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
