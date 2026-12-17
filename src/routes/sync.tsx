import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";
import { toast } from "sonner";
import { AppShell } from "@/components/app-shell";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { RefreshCw, RotateCw, CheckCircle2, AlertTriangle, Clock } from "lucide-react";
import { Endpoints } from "@/lib/api";
import { useRefreshAll, useSyncQueue } from "@/lib/queries";
import { formatINR, type SyncItem } from "@/lib/types";

export const Route = createFileRoute("/sync")({
  head: () => ({ meta: [{ title: "Sync Queue — Tally AI" }] }),
  component: SyncPage,
});

type Payload = {
  invoice?: { number?: string; amount?: number };
  payment?: { amount?: number; customer_id?: string };
  number?: string;
};

const describe = (item: SyncItem) => {
  let p: Payload = {};
  try {
    p = JSON.parse(item.payload_json) as Payload;
  } catch {
    /* show the generic label */
  }
  if (item.type === "invoice" && p.invoice)
    return {
      label: `${p.invoice.number} → Tally · ${formatINR(p.invoice.amount ?? 0)}`,
      type: "Invoice",
    };
  if (item.type === "payment" && p.payment)
    return { label: `Payment ${formatINR(p.payment.amount ?? 0)} → Tally`, type: "Payment" };
  if (item.type === "invoice_send")
    return { label: `Send ${p.number ?? "invoice"}`, type: "Invoice" };
  return { label: item.type, type: item.type };
};

function SyncPage() {
  const { data: items = [], isLoading, isError, refetch } = useSyncQueue();
  const refreshAll = useRefreshAll();
  const [running, setRunning] = useState(false);
  const pending = items.filter((i) => i.status === "pending").length;
  const failed = items.filter((i) => i.status === "failed").length;

  const syncNow = async () => {
    setRunning(true);
    try {
      const res = await Endpoints.syncNow();
      const bad = res.results.filter((r) => r.status === "failed").length;
      if (!res.count) toast.info("Nothing to sync");
      else if (bad) toast.warning(`${res.count - bad} synced, ${bad} failed`);
      else toast.success(`${res.count} item(s) synced to Tally`);
      await refreshAll();
    } catch (err) {
      toast.error(`Sync failed: ${(err as Error).message}`);
    } finally {
      setRunning(false);
    }
  };

  return (
    <AppShell
      title="Sync Queue"
      subtitle={`${pending} pending · ${failed} failed`}
      actions={
        <>
          <Button
            variant="outline"
            className="rounded-full"
            onClick={() => refetch().then(() => toast.info("Queue refreshed"))}
          >
            <RefreshCw className="mr-1.5 h-4 w-4" /> Refresh
          </Button>
          <Button
            className="rounded-full bg-primary shadow-elegant"
            onClick={syncNow}
            disabled={running || pending + failed === 0}
          >
            <RotateCw className={`mr-1.5 h-4 w-4 ${running ? "animate-spin" : ""}`} /> Sync Now
          </Button>
        </>
      }
    >
      {isError && (
        <div className="mb-4 rounded-lg border border-destructive/30 bg-destructive/10 px-4 py-3 text-sm text-destructive">
          Can't reach the backend. Start it with <code>python app.py</code> in the backend folder.
        </div>
      )}
      <Card className="reveal border-border/60 shadow-soft">
        <CardContent className="p-0">
          {!isLoading && items.length === 0 ? (
            <p className="px-5 py-10 text-center text-sm text-muted-foreground">
              Nothing in the queue yet. New invoices and payments appear here.
            </p>
          ) : (
            <ul className="divide-y divide-border/60">
              {items.map((it) => {
                const d = describe(it);
                return (
                  <li key={it.id} className="flex items-center gap-3 px-5 py-4">
                    <div className="flex h-9 w-9 items-center justify-center rounded-full bg-muted">
                      {it.status === "done" ? (
                        <CheckCircle2 className="h-4 w-4 text-success" />
                      ) : it.status === "failed" ? (
                        <AlertTriangle className="h-4 w-4 text-destructive" />
                      ) : (
                        <Clock className="h-4 w-4 text-muted-foreground" />
                      )}
                    </div>
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-sm font-medium">{d.label}</p>
                      <p className="truncate text-xs text-muted-foreground">
                        {d.type} · {new Date(it.created_at).toLocaleString("en-IN")}
                        {it.last_error ? ` · ${it.last_error}` : ""}
                      </p>
                    </div>
                    <Badge
                      className={`rounded-full border-0 capitalize ${
                        it.status === "done"
                          ? "bg-success/15 text-success"
                          : it.status === "failed"
                            ? "bg-destructive/15 text-destructive"
                            : "bg-warning/20 text-warning-foreground"
                      }`}
                    >
                      {it.status === "done" ? "synced" : it.status}
                    </Badge>
                  </li>
                );
              })}
            </ul>
          )}
        </CardContent>
      </Card>
    </AppShell>
  );
}
