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
import { Separator } from "@/components/ui/separator";
import { apiFetch } from "@/lib/api";
import type { GoalProgress, SurplusAllocation } from "@/lib/types";

function fmt(n: number): string {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(n);
}

export default function GoalsPage() {
  const [goals, setGoals] = useState<GoalProgress[]>([]);
  const [surplus, setSurplus] = useState<SurplusAllocation | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      apiFetch<GoalProgress[]>("/api/budget/goals/progress").catch(() => []),
      apiFetch<SurplusAllocation>("/api/budget/surplus").catch(() => null),
    ]).then(([g, s]) => {
      setGoals(g);
      setSurplus(s);
      setLoading(false);
    });
  }, []);

  if (loading) {
    return (
      <div className="p-8">
        <h1 className="text-3xl font-bold tracking-tight">Goals</h1>
        <p className="text-muted-foreground mt-1">Loading...</p>
      </div>
    );
  }

  return (
    <div className="p-8 space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Goals</h1>
        <p className="text-muted-foreground mt-1">
          Track progress toward your financial goals.
        </p>
      </div>

      {goals.length === 0 ? (
        <Card>
          <CardContent>
            <p className="text-sm text-muted-foreground py-12 text-center">
              Define your financial goals in Settings to start tracking.
            </p>
          </CardContent>
        </Card>
      ) : (
        <>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {goals.map((goal) => (
              <Card key={goal.id}>
                <CardHeader className="pb-3">
                  <div className="flex items-start justify-between">
                    <div>
                      <CardTitle className="text-base">{goal.name}</CardTitle>
                      <CardDescription className="capitalize">{goal.type}</CardDescription>
                    </div>
                    <Badge variant={goal.on_track ? "secondary" : "destructive"}>
                      {goal.on_track ? "On Track" : "Behind"}
                    </Badge>
                  </div>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-muted-foreground">Progress</span>
                      <span className="font-medium">{goal.percentage_complete.toFixed(0)}%</span>
                    </div>
                    <Progress value={Math.min(goal.percentage_complete, 100)} className="h-2" />
                    <div className="flex justify-between text-xs text-muted-foreground mt-1">
                      <span>{fmt(goal.current_amount)}</span>
                      <span>{fmt(goal.target_amount)}</span>
                    </div>
                  </div>

                  <Separator />

                  <div className="space-y-1.5 text-sm">
                    {goal.target_date && (
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Target date</span>
                        <span>{goal.target_date}</span>
                      </div>
                    )}
                    {goal.projected_completion_date && (
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Projected</span>
                        <span>{goal.projected_completion_date}</span>
                      </div>
                    )}
                    {goal.monthly_contribution_needed !== null && goal.monthly_contribution_needed > 0 && (
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Needed/month</span>
                        <span className="font-medium">{fmt(goal.monthly_contribution_needed)}</span>
                      </div>
                    )}
                    <div className="flex justify-between">
                      <span className="text-muted-foreground">Priority</span>
                      <span>{goal.priority}</span>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>

          {surplus && surplus.allocations.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>Surplus Allocation</CardTitle>
                <CardDescription>
                  You have {fmt(surplus.total_surplus)} in surplus this month. Here&apos;s how your agent recommends allocating it.
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {surplus.allocations.map((alloc, i) => (
                    <div key={i} className="flex items-center justify-between py-2 border-b last:border-0">
                      <div>
                        <p className="text-sm font-medium">{alloc.goal_name}</p>
                        <p className="text-xs text-muted-foreground">{alloc.reason}</p>
                      </div>
                      <span className="text-sm font-bold text-green-600 dark:text-green-400">
                        {fmt(alloc.recommended_amount)}
                      </span>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}
        </>
      )}
    </div>
  );
}
