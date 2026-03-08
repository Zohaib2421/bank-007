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
import type { BudgetCategory } from "@/lib/types";

function fmt(n: number): string {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(n);
}

const PLAID_CATEGORIES = [
  "FOOD_AND_DRINK",
  "GENERAL_MERCHANDISE",
  "TRANSPORTATION",
  "ENTERTAINMENT",
  "PERSONAL_CARE",
  "MEDICAL",
  "TRAVEL",
  "RENT_AND_UTILITIES",
  "HOME_IMPROVEMENT",
  "GENERAL_SERVICES",
  "EDUCATION",
  "GOVERNMENT_AND_NON_PROFIT",
];

export function BudgetCategoriesForm() {
  const [categories, setCategories] = useState<BudgetCategory[]>([]);
  const [name, setName] = useState("");
  const [limit, setLimit] = useState("");
  const [selectedPlaid, setSelectedPlaid] = useState<string[]>([]);

  const fetchCategories = useCallback(async () => {
    try {
      const data = await apiFetch<BudgetCategory[]>("/api/profile/budget-categories");
      setCategories(data);
    } catch {
      // empty
    }
  }, []);

  useEffect(() => {
    fetchCategories();
  }, [fetchCategories]);

  const togglePlaid = (cat: string) => {
    setSelectedPlaid((prev) =>
      prev.includes(cat) ? prev.filter((c) => c !== cat) : [...prev, cat]
    );
  };

  const handleAdd = async () => {
    if (!name || !limit) return;
    await apiFetch("/api/profile/budget-categories", {
      method: "POST",
      body: JSON.stringify({
        name,
        monthly_limit: parseFloat(limit),
        plaid_categories: selectedPlaid,
      }),
    });
    setName("");
    setLimit("");
    setSelectedPlaid([]);
    fetchCategories();
  };

  const handleDelete = async (id: string) => {
    await apiFetch(`/api/profile/budget-categories/${id}`, { method: "DELETE" });
    fetchCategories();
  };

  const totalBudgeted = categories.reduce((sum, c) => sum + c.monthly_limit, 0);

  return (
    <Card>
      <CardHeader>
        <CardTitle>Budget Categories</CardTitle>
        <CardDescription>
          Define spending categories and monthly limits. Total budgeted: {fmt(totalBudgeted)}
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        {categories.length > 0 && (
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Category</TableHead>
                <TableHead>Monthly Limit</TableHead>
                <TableHead>Plaid Mappings</TableHead>
                <TableHead />
              </TableRow>
            </TableHeader>
            <TableBody>
              {categories.map((cat) => (
                <TableRow key={cat.id}>
                  <TableCell className="font-medium">{cat.name}</TableCell>
                  <TableCell>{fmt(cat.monthly_limit)}</TableCell>
                  <TableCell>
                    <div className="flex flex-wrap gap-1">
                      {cat.plaid_categories.map((pc) => (
                        <Badge key={pc} variant="outline" className="text-xs">
                          {pc.replace(/_/g, " ")}
                        </Badge>
                      ))}
                      {cat.plaid_categories.length === 0 && (
                        <span className="text-xs text-muted-foreground">Auto-mapped</span>
                      )}
                    </div>
                  </TableCell>
                  <TableCell>
                    <Button
                      variant="ghost"
                      size="sm"
                      className="text-destructive"
                      onClick={() => handleDelete(cat.id)}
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
          <p className="text-sm font-medium">Add Category</p>
          <div className="flex gap-3 items-end">
            <div className="space-y-2 flex-1">
              <Label>Category Name</Label>
              <Input placeholder="Dining & Groceries" value={name} onChange={(e) => setName(e.target.value)} />
            </div>
            <div className="space-y-2 w-36">
              <Label>Monthly Limit ($)</Label>
              <Input type="number" placeholder="500" value={limit} onChange={(e) => setLimit(e.target.value)} />
            </div>
            <Button onClick={handleAdd} disabled={!name || !limit}>
              Add
            </Button>
          </div>
          <div className="space-y-2">
            <Label className="text-xs text-muted-foreground">
              Map Plaid transaction categories to this budget category (optional):
            </Label>
            <div className="flex flex-wrap gap-1.5">
              {PLAID_CATEGORIES.map((pc) => (
                <Badge
                  key={pc}
                  variant={selectedPlaid.includes(pc) ? "default" : "outline"}
                  className="cursor-pointer text-xs"
                  onClick={() => togglePlaid(pc)}
                >
                  {pc.replace(/_/g, " ")}
                </Badge>
              ))}
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
