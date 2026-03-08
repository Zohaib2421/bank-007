"use client";

import { useCallback, useEffect, useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { PlaidLinkButton } from "@/components/plaid-link-button";
import { apiFetch } from "@/lib/api";

interface Account {
  id: string;
  item_id: string;
  account_id: string;
  name: string;
  official_name: string | null;
  type: string;
  subtype: string | null;
  mask: string | null;
  institution_id: string | null;
  institution_name: string | null;
}

export function LinkedAccounts() {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [loading, setLoading] = useState(true);
  const [removing, setRemoving] = useState<string | null>(null);

  const fetchAccounts = useCallback(async () => {
    try {
      const data = await apiFetch<Account[]>("/api/plaid/accounts");
      setAccounts(data);
    } catch {
      // Silently handle — accounts will show empty state
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAccounts();
  }, [fetchAccounts]);

  const handleRemove = async (itemId: string) => {
    setRemoving(itemId);
    try {
      await apiFetch(`/api/plaid/accounts/${itemId}`, { method: "DELETE" });
      await fetchAccounts();
    } catch {
      // Error handling deferred to alerts system
    } finally {
      setRemoving(null);
    }
  };

  const accountsByInstitution = accounts.reduce<Record<string, Account[]>>(
    (groups, account) => {
      const key = account.institution_name || account.item_id;
      if (!groups[key]) groups[key] = [];
      groups[key].push(account);
      return groups;
    },
    {}
  );

  return (
    <Card>
      <CardHeader className="flex flex-row items-start justify-between">
        <div>
          <CardTitle>Linked Financial Accounts</CardTitle>
          <CardDescription>
            Connect your bank accounts, credit cards, and investment accounts
            via Plaid.
          </CardDescription>
        </div>
        <PlaidLinkButton onSuccess={fetchAccounts} />
      </CardHeader>
      <CardContent>
        {loading ? (
          <p className="text-sm text-muted-foreground py-8 text-center">
            Loading accounts...
          </p>
        ) : accounts.length === 0 ? (
          <p className="text-sm text-muted-foreground py-8 text-center">
            No accounts linked yet. Click &quot;Link Account&quot; to connect
            your financial institution.
          </p>
        ) : (
          <div className="space-y-6">
            {Object.entries(accountsByInstitution).map(
              ([institution, instAccounts]) => (
                <div key={institution}>
                  <div className="flex items-center justify-between mb-3">
                    <h3 className="text-sm font-semibold">{institution}</h3>
                    <Button
                      variant="ghost"
                      size="sm"
                      className="text-destructive hover:text-destructive"
                      disabled={removing === instAccounts[0].item_id}
                      onClick={() => handleRemove(instAccounts[0].item_id)}
                    >
                      {removing === instAccounts[0].item_id
                        ? "Removing..."
                        : "Unlink"}
                    </Button>
                  </div>
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Account</TableHead>
                        <TableHead>Type</TableHead>
                        <TableHead>Mask</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {instAccounts.map((acct) => (
                        <TableRow key={acct.account_id}>
                          <TableCell className="font-medium">
                            {acct.official_name || acct.name}
                          </TableCell>
                          <TableCell>
                            <Badge variant="secondary">
                              {acct.subtype || acct.type}
                            </Badge>
                          </TableCell>
                          <TableCell className="text-muted-foreground">
                            {acct.mask ? `****${acct.mask}` : "—"}
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </div>
              )
            )}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
