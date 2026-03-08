"use client";

import { useEffect, useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Separator } from "@/components/ui/separator";
import { apiFetch } from "@/lib/api";

interface AgentRun {
  started_at: string;
  finished_at?: string;
  status: string;
  duration_seconds?: number;
  steps?: Record<string, Record<string, unknown>>;
}

interface AgentStatusData {
  agent_active: boolean;
  last_run: AgentRun | null;
  next_scheduled_run: string | null;
  total_runs: number;
  successful_runs: number;
  failed_runs: number;
}

export function AgentStatus() {
  const [status, setStatus] = useState<AgentStatusData | null>(null);
  const [running, setRunning] = useState(false);

  const fetchStatus = async () => {
    try {
      const data = await apiFetch<AgentStatusData>("/api/agent/status");
      setStatus(data);
    } catch {
      // Backend may not be reachable
    }
  };

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  const handleManualRun = async () => {
    setRunning(true);
    try {
      await apiFetch("/api/agent/run", { method: "POST" });
      await fetchStatus();
    } catch {
      // empty
    } finally {
      setRunning(false);
    }
  };

  const lastRunStatus = status?.last_run?.status;

  return (
    <Dialog>
      <DialogTrigger className="flex items-center gap-2 px-3 py-2 w-full rounded-md text-sm text-muted-foreground hover:bg-accent hover:text-accent-foreground transition-colors cursor-pointer">
        <span className={`h-2 w-2 rounded-full ${
          !status ? "bg-gray-400" :
          lastRunStatus === "completed" ? "bg-green-500" :
          lastRunStatus === "failed" ? "bg-red-500" :
          lastRunStatus === "running" ? "bg-yellow-500 animate-pulse" :
          "bg-gray-400"
        }`} />
        <span className="flex-1 text-left">Agent</span>
        <Badge variant="outline" className="text-xs">
          {!status ? "..." :
           lastRunStatus === "running" ? "Running" :
           status.agent_active ? "Active" : "Inactive"}
        </Badge>
      </DialogTrigger>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Financial Agent</DialogTitle>
          <DialogDescription>
            Your agent runs daily to sync accounts, track budgets, and generate alerts.
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-4">
          <div className="grid grid-cols-3 gap-4 text-center">
            <div>
              <p className="text-2xl font-bold">{status?.total_runs ?? 0}</p>
              <p className="text-xs text-muted-foreground">Total Runs</p>
            </div>
            <div>
              <p className="text-2xl font-bold text-green-600 dark:text-green-400">
                {status?.successful_runs ?? 0}
              </p>
              <p className="text-xs text-muted-foreground">Successful</p>
            </div>
            <div>
              <p className="text-2xl font-bold text-red-600 dark:text-red-400">
                {status?.failed_runs ?? 0}
              </p>
              <p className="text-xs text-muted-foreground">Failed</p>
            </div>
          </div>

          <Separator />

          {status?.last_run && (
            <div className="space-y-2 text-sm">
              <p className="font-medium">Last Run</p>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Status</span>
                <Badge variant={status.last_run.status === "completed" ? "secondary" : "destructive"}>
                  {status.last_run.status}
                </Badge>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Started</span>
                <span>{new Date(status.last_run.started_at).toLocaleString()}</span>
              </div>
              {status.last_run.duration_seconds !== undefined && (
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Duration</span>
                  <span>{status.last_run.duration_seconds.toFixed(1)}s</span>
                </div>
              )}
              {status.last_run.steps && (
                <div className="mt-2 space-y-1">
                  <p className="text-xs font-medium text-muted-foreground">Pipeline Steps</p>
                  {Object.entries(status.last_run.steps).map(([step, data]) => (
                    <div key={step} className="flex justify-between text-xs">
                      <span className="text-muted-foreground capitalize">{step.replace(/_/g, " ")}</span>
                      <span className="font-mono">
                        {Object.entries(data as Record<string, unknown>)
                          .filter(([k]) => k !== "results")
                          .map(([k, v]) => `${k}: ${v}`)
                          .join(", ")}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {status?.next_scheduled_run && (
            <>
              <Separator />
              <div className="flex justify-between text-sm">
                <span className="text-muted-foreground">Next scheduled run</span>
                <span>{new Date(status.next_scheduled_run).toLocaleString()}</span>
              </div>
            </>
          )}

          <Separator />

          <Button
            onClick={handleManualRun}
            disabled={running}
            className="w-full"
          >
            {running ? "Running pipeline..." : "Run Agent Now"}
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}
