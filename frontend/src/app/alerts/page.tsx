"use client";

import { useCallback, useEffect, useState } from "react";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { apiFetch } from "@/lib/api";
import type { Alert } from "@/lib/types";

const SEVERITY_STYLES = {
  critical: "bg-red-100 text-red-800 border-red-200 dark:bg-red-950 dark:text-red-300 dark:border-red-800",
  warning: "bg-yellow-100 text-yellow-800 border-yellow-200 dark:bg-yellow-950 dark:text-yellow-300 dark:border-yellow-800",
  info: "bg-blue-100 text-blue-800 border-blue-200 dark:bg-blue-950 dark:text-blue-300 dark:border-blue-800",
} as const;

const TYPE_LABELS: Record<string, string> = {
  budget_warning: "Budget",
  spending_spike: "Spending",
  goal_behind: "Goal",
  surplus_available: "Surplus",
  large_transaction: "Transaction",
};

export default function AlertsPage() {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [filter, setFilter] = useState<"all" | "unread">("unread");
  const [loading, setLoading] = useState(true);

  const fetchAlerts = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams({ limit: "50" });
      if (filter === "unread") params.set("read", "false");
      const data = await apiFetch<Alert[]>(`/api/alerts?${params}`);
      setAlerts(data);
    } catch {
      // empty
    } finally {
      setLoading(false);
    }
  }, [filter]);

  useEffect(() => {
    fetchAlerts();
  }, [fetchAlerts]);

  const handleMarkRead = async (alertId: string) => {
    try {
      await apiFetch(`/api/alerts/${alertId}/read`, { method: "PATCH" });
      setAlerts((prev) => prev.map((a) => a.id === alertId ? { ...a, read: true } : a));
    } catch {
      // empty
    }
  };

  const handleMarkAllRead = async () => {
    const unread = alerts.filter((a) => !a.read);
    await Promise.all(
      unread.map((a) => apiFetch(`/api/alerts/${a.id}/read`, { method: "PATCH" }).catch(() => {}))
    );
    setAlerts((prev) => prev.map((a) => ({ ...a, read: true })));
  };

  const unreadCount = alerts.filter((a) => !a.read).length;

  return (
    <div className="p-8 space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Alerts</h1>
          <p className="text-muted-foreground mt-1">
            Notifications and warnings from your financial agent.
          </p>
        </div>
        {unreadCount > 0 && (
          <Button variant="outline" size="sm" onClick={handleMarkAllRead}>
            Mark all read
          </Button>
        )}
      </div>

      <Tabs value={filter} onValueChange={(v) => setFilter(v as "all" | "unread")}>
        <TabsList>
          <TabsTrigger value="unread">
            Unread {unreadCount > 0 && `(${unreadCount})`}
          </TabsTrigger>
          <TabsTrigger value="all">All</TabsTrigger>
        </TabsList>
      </Tabs>

      <Card>
        <CardHeader>
          <CardTitle>Alert Inbox</CardTitle>
          <CardDescription>
            {loading ? "Loading..." : `${alerts.length} alert${alerts.length !== 1 ? "s" : ""}`}
          </CardDescription>
        </CardHeader>
        <CardContent>
          {!loading && alerts.length === 0 ? (
            <p className="text-sm text-muted-foreground py-12 text-center">
              {filter === "unread" ? "No unread alerts. You're all caught up." : "No alerts yet. Your agent will notify you when action is needed."}
            </p>
          ) : (
            <div className="space-y-3">
              {alerts.map((alert) => (
                <div
                  key={alert.id}
                  className={`rounded-lg border p-4 ${SEVERITY_STYLES[alert.severity]} ${alert.read ? "opacity-60" : ""}`}
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-1">
                        <span className="font-medium text-sm">{alert.title}</span>
                        <Badge variant="outline" className="text-xs shrink-0">
                          {TYPE_LABELS[alert.type] || alert.type}
                        </Badge>
                      </div>
                      <p className="text-sm opacity-80">{alert.message}</p>
                      <p className="text-xs opacity-60 mt-1">
                        {new Date(alert.created_at).toLocaleString()}
                      </p>
                    </div>
                    {!alert.read && (
                      <Button
                        variant="ghost"
                        size="sm"
                        className="shrink-0"
                        onClick={() => handleMarkRead(alert.id)}
                      >
                        Dismiss
                      </Button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
