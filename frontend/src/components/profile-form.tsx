"use client";

import { useCallback, useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { apiFetch } from "@/lib/api";
import type { FixedExpense, Profile } from "@/lib/types";

function fmt(n: number): string {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(n);
}

export function ProfileForm() {
  const [income, setIncome] = useState("");
  const [source, setSource] = useState("");
  const [payDate, setPayDate] = useState("");
  const [saved, setSaved] = useState(false);

  const [expenses, setExpenses] = useState<FixedExpense[]>([]);
  const [expName, setExpName] = useState("");
  const [expAmount, setExpAmount] = useState("");
  const [expDueDay, setExpDueDay] = useState("");

  const fetchProfile = useCallback(async () => {
    try {
      const data = await apiFetch<Profile>("/api/profile");
      setIncome(String(data.monthly_income));
      setSource(data.income_source || "");
      setPayDate(data.income_pay_date ? String(data.income_pay_date) : "");
    } catch {
      // Profile doesn't exist yet
    }
  }, []);

  const fetchExpenses = useCallback(async () => {
    try {
      const data = await apiFetch<FixedExpense[]>("/api/profile/fixed-expenses");
      setExpenses(data);
    } catch {
      // empty
    }
  }, []);

  useEffect(() => {
    fetchProfile();
    fetchExpenses();
  }, [fetchProfile, fetchExpenses]);

  const handleSaveProfile = async () => {
    await apiFetch("/api/profile", {
      method: "POST",
      body: JSON.stringify({
        monthly_income: parseFloat(income),
        income_source: source || null,
        income_pay_date: payDate ? parseInt(payDate) : null,
      }),
    });
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  const handleAddExpense = async () => {
    if (!expName || !expAmount) return;
    await apiFetch("/api/profile/fixed-expenses", {
      method: "POST",
      body: JSON.stringify({
        name: expName,
        amount: parseFloat(expAmount),
        due_day: expDueDay ? parseInt(expDueDay) : null,
      }),
    });
    setExpName("");
    setExpAmount("");
    setExpDueDay("");
    fetchExpenses();
  };

  const handleDeleteExpense = async (id: string) => {
    await apiFetch(`/api/profile/fixed-expenses/${id}`, { method: "DELETE" });
    fetchExpenses();
  };

  const totalFixed = expenses.reduce((sum, e) => sum + e.amount, 0);

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Monthly Income</CardTitle>
          <CardDescription>Set your expected monthly take-home pay.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-4 md:grid-cols-3">
            <div className="space-y-2">
              <Label htmlFor="income">Monthly Income ($)</Label>
              <Input
                id="income"
                type="number"
                placeholder="5000"
                value={income}
                onChange={(e) => setIncome(e.target.value)}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="source">Income Source</Label>
              <Input
                id="source"
                placeholder="Employer name"
                value={source}
                onChange={(e) => setSource(e.target.value)}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="paydate">Pay Date (day of month)</Label>
              <Input
                id="paydate"
                type="number"
                min="1"
                max="31"
                placeholder="15"
                value={payDate}
                onChange={(e) => setPayDate(e.target.value)}
              />
            </div>
          </div>
          <Button onClick={handleSaveProfile} disabled={!income}>
            {saved ? "Saved!" : "Save Profile"}
          </Button>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Fixed Expenses</CardTitle>
          <CardDescription>
            Recurring monthly expenses (rent, utilities, subscriptions). Total: {fmt(totalFixed)}
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {expenses.length > 0 && (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Name</TableHead>
                  <TableHead>Amount</TableHead>
                  <TableHead>Due Day</TableHead>
                  <TableHead />
                </TableRow>
              </TableHeader>
              <TableBody>
                {expenses.map((exp) => (
                  <TableRow key={exp.id}>
                    <TableCell className="font-medium">{exp.name}</TableCell>
                    <TableCell>{fmt(exp.amount)}</TableCell>
                    <TableCell>{exp.due_day || "—"}</TableCell>
                    <TableCell>
                      <Button
                        variant="ghost"
                        size="sm"
                        className="text-destructive"
                        onClick={() => handleDeleteExpense(exp.id)}
                      >
                        Remove
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
          <div className="flex gap-3 items-end">
            <div className="space-y-2 flex-1">
              <Label>Name</Label>
              <Input placeholder="Rent" value={expName} onChange={(e) => setExpName(e.target.value)} />
            </div>
            <div className="space-y-2 w-32">
              <Label>Amount ($)</Label>
              <Input type="number" placeholder="1200" value={expAmount} onChange={(e) => setExpAmount(e.target.value)} />
            </div>
            <div className="space-y-2 w-28">
              <Label>Due Day</Label>
              <Input type="number" min="1" max="31" placeholder="1" value={expDueDay} onChange={(e) => setExpDueDay(e.target.value)} />
            </div>
            <Button onClick={handleAddExpense} disabled={!expName || !expAmount}>
              Add
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
