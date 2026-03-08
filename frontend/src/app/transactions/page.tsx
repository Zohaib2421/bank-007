"use client";

import { useCallback, useEffect, useState } from "react";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { apiFetch } from "@/lib/api";
import type { Transaction } from "@/lib/types";

function fmt(n: number): string {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(n);
}

const PAGE_SIZE = 25;

export default function TransactionsPage() {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [total, setTotal] = useState(0);
  const [search, setSearch] = useState("");
  const [offset, setOffset] = useState(0);
  const [loading, setLoading] = useState(true);

  const fetchTransactions = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams({
        limit: String(PAGE_SIZE),
        offset: String(offset),
      });
      if (search) params.set("search", search);
      const data = await apiFetch<{ transactions: Transaction[]; total: number }>(
        `/api/transactions?${params}`
      );
      setTransactions(data.transactions);
      setTotal(data.total);
    } catch {
      // empty
    } finally {
      setLoading(false);
    }
  }, [search, offset]);

  useEffect(() => {
    fetchTransactions();
  }, [fetchTransactions]);

  useEffect(() => {
    setOffset(0);
  }, [search]);

  const totalPages = Math.ceil(total / PAGE_SIZE);
  const currentPage = Math.floor(offset / PAGE_SIZE) + 1;

  return (
    <div className="p-8 space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Transactions</h1>
        <p className="text-muted-foreground mt-1">
          Browse and search your transaction history.
        </p>
      </div>

      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>All Transactions</CardTitle>
              <CardDescription>{total} transaction{total !== 1 ? "s" : ""} found</CardDescription>
            </div>
            <div className="w-64">
              <Input
                placeholder="Search transactions..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
          </div>
        </CardHeader>
        <CardContent>
          {loading && transactions.length === 0 ? (
            <p className="text-sm text-muted-foreground py-12 text-center">
              Loading transactions...
            </p>
          ) : transactions.length === 0 ? (
            <p className="text-sm text-muted-foreground py-12 text-center">
              {search ? "No transactions match your search." : "Link your financial accounts to view transactions."}
            </p>
          ) : (
            <>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Date</TableHead>
                    <TableHead>Description</TableHead>
                    <TableHead>Category</TableHead>
                    <TableHead className="text-right">Amount</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {transactions.map((txn) => (
                    <TableRow key={txn.id}>
                      <TableCell className="text-muted-foreground whitespace-nowrap">
                        {txn.date}
                      </TableCell>
                      <TableCell>
                        <div>
                          <p className="font-medium">{txn.merchant_name || txn.name}</p>
                          {txn.merchant_name && txn.merchant_name !== txn.name && (
                            <p className="text-xs text-muted-foreground">{txn.name}</p>
                          )}
                        </div>
                      </TableCell>
                      <TableCell>
                        {txn.personal_finance_category ? (
                          <Badge variant="outline" className="text-xs">
                            {txn.personal_finance_category.primary.replace(/_/g, " ")}
                          </Badge>
                        ) : txn.category.length > 0 ? (
                          <Badge variant="outline" className="text-xs">
                            {txn.category[0]}
                          </Badge>
                        ) : null}
                      </TableCell>
                      <TableCell className={`text-right font-medium ${txn.amount > 0 ? "text-red-600 dark:text-red-400" : "text-green-600 dark:text-green-400"}`}>
                        {txn.amount > 0 ? "-" : "+"}{fmt(Math.abs(txn.amount))}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>

              {totalPages > 1 && (
                <div className="flex items-center justify-between mt-4">
                  <p className="text-sm text-muted-foreground">
                    Page {currentPage} of {totalPages}
                  </p>
                  <div className="flex gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      disabled={offset === 0}
                      onClick={() => setOffset(Math.max(0, offset - PAGE_SIZE))}
                    >
                      Previous
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      disabled={currentPage >= totalPages}
                      onClick={() => setOffset(offset + PAGE_SIZE)}
                    >
                      Next
                    </Button>
                  </div>
                </div>
              )}
            </>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
