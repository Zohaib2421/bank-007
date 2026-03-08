import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function AlertsPage() {
  return (
    <div className="p-8 space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Alerts</h1>
        <p className="text-muted-foreground mt-1">
          Notifications and warnings from your financial agent.
        </p>
      </div>
      <Card>
        <CardHeader>
          <CardTitle>Alert Inbox</CardTitle>
          <CardDescription>
            Budget warnings, spending alerts, and goal updates appear here.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground py-12 text-center">
            No alerts yet. Your agent will notify you when action is needed.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
