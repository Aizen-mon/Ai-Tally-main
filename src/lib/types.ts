export type Customer = {
  id: string;
  name: string;
  company: string;
  email: string;
  phone: string;
  balance: number;
  status: "active" | "overdue" | "new";
  lastInvoice: string | null;
};

export type InventoryItem = {
  id: string;
  sku: string;
  name: string;
  category: string;
  stock: number;
  reorderLevel: number;
  price: number;
  unit: string;
};

export type Invoice = {
  id: string;
  number: string;
  customer: string;
  customerId: string;
  date: string;
  amount: number;
  status: "paid" | "pending" | "overdue";
};

export type Payment = {
  id: string;
  amount: number;
  date: string;
  method: string | null;
  reference: string | null;
};

export type SyncItem = {
  id: string;
  type: string;
  payload_json: string;
  status: "pending" | "failed" | "done";
  attempts: number;
  last_error: string | null;
  created_at: string;
  updated_at: string;
};

export type RevenuePoint = { month: string; key: string; billed: number; collected: number };

export const formatINR = (n: number) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(n);
