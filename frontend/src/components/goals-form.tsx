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
import { Badge } from "@/components/ui/badge";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { apiFetch } from "@/lib/api";
import type { Goal } from "@/lib/types";

function fmt(n: number): string {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(n);
}

const GOAL_TYPES = ["savings", "investment", "emergency", "purchase"];

export function GoalsForm() {
  const [goals, setGoals] = useState<Goal[]>([]);
  const [name, setName] = useState("");
  const [goalType, setGoalType] = useState("savings");
  const [target, setTarget] = useState("");
  const [current, setCurrent] = useState("");
  const [targetDate, setTargetDate] = useState("");
  const [priority, setPriority] = useState("1");

  const fetchGoals = useCallback(async () => {
    try {
      const data = await apiFetch<Goal[]>("/api/profile/goals");
      setGoals(data);
    } catch {
      // empty
    }
  }, []);

  useEffect(() => {
    fetchGoals();
  }, [fetchGoals]);

  const handleAdd = async () => {
    if (!name || !target) return;
    await apiFetch("/api/profile/goals", {
      method: "POST",
      body: JSON.stringify({
        name,
        goal_type: goalType,
        target_amount: parseFloat(target),
        current_amount: current ? parseFloat(current) : 0,
        target_date: targetDate || null,
        priority: parseInt(priority) || 1,
      }),
    });
    setName("");
    setTarget("");
    setCurrent("");
    setTargetDate("");
    setPriority("1");
    fetchGoals();
  };

  const handleDelete = async (id: string) => {
    await apiFetch(`/api/profile/goals/${id}`, { method: "DELETE" });
    fetchGoals();
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Financial Goals</CardTitle>
        <CardDescription>
          Set savings, investment, emergency fund, and purchase targets.
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        {goals.length > 0 && (
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Goal</TableHead>
                <TableHead>Type</TableHead>
                <TableHead>Progress</TableHead>
                <TableHead>Target Date</TableHead>
                <TableHead>Priority</TableHead>
                <TableHead />
              </TableRow>
            </TableHeader>
            <TableBody>
              {goals.map((goal) => (
                <TableRow key={goal.id}>
                  <TableCell className="font-medium">{goal.name}</TableCell>
                  <TableCell>
                    <Badge variant="outline" className="capitalize">{goal.type}</Badge>
                  </TableCell>
                  <TableCell>
                    {fmt(goal.current_amount)} / {fmt(goal.target_amount)}
                  </TableCell>
                  <TableCell>{goal.target_date || "—"}</TableCell>
                  <TableCell>{goal.priority}</TableCell>
                  <TableCell>
                    <Button
                      variant="ghost"
                      size="sm"
                      className="text-destructive"
                      onClick={() => handleDelete(goal.id)}
                    >
                      Remove
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        )}

        <div className="space-y-4 rounded-lg border p-4">
          <p className="text-sm font-medium">Add Goal</p>
          <div className="grid gap-3 md:grid-cols-3">
            <div className="space-y-2">
              <Label>Goal Name</Label>
              <Input placeholder="Emergency Fund" value={name} onChange={(e) => setName(e.target.value)} />
            </div>
            <div className="space-y-2">
              <Label>Type</Label>
              <div className="flex flex-wrap gap-1.5 pt-1">
                {GOAL_TYPES.map((t) => (
                  <Badge
                    key={t}
                    variant={goalType === t ? "default" : "outline"}
                    className="cursor-pointer capitalize"
                    onClick={() => setGoalType(t)}
                  >
                    {t}
                  </Badge>
                ))}
              </div>
            </div>
            <div className="space-y-2">
              <Label>Target Amount ($)</Label>
              <Input type="number" placeholder="10000" value={target} onChange={(e) => setTarget(e.target.value)} />
            </div>
          </div>
          <div className="grid gap-3 md:grid-cols-3">
            <div className="space-y-2">
              <Label>Current Amount ($)</Label>
              <Input type="number" placeholder="0" value={current} onChange={(e) => setCurrent(e.target.value)} />
            </div>
            <div className="space-y-2">
              <Label>Target Date</Label>
              <Input type="date" value={targetDate} onChange={(e) => setTargetDate(e.target.value)} />
            </div>
            <div className="space-y-2">
              <Label>Priority (1 = highest)</Label>
              <Input type="number" min="1" max="10" value={priority} onChange={(e) => setPriority(e.target.value)} />
            </div>
          </div>
          <Button onClick={handleAdd} disabled={!name || !target}>
            Add Goal
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
