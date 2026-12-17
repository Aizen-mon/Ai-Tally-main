import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Endpoints } from "./api";

export const qk = {
  customers: ["customers"] as const,
  inventory: ["inventory"] as const,
  invoices: ["invoices"] as const,
  summary: ["dashboardSummary"] as const,
  revenue: ["revenueSeries"] as const,
  activity: ["recentActivity"] as const,
  sync: ["syncQueue"] as const,
};

export const useCustomers = () =>
  useQuery({ queryKey: qk.customers, queryFn: Endpoints.customers });
export const useInventory = () =>
  useQuery({ queryKey: qk.inventory, queryFn: Endpoints.inventory });
export const useInvoices = () => useQuery({ queryKey: qk.invoices, queryFn: Endpoints.invoices });
export const useSyncQueue = () => useQuery({ queryKey: qk.sync, queryFn: Endpoints.syncQueue });

/** Refetch everything after a write, since one action touches several screens. */
export function useRefreshAll() {
  const client = useQueryClient();
  return () => client.invalidateQueries();
}
