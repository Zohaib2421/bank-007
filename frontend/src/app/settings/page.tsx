"use client";

import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { LinkedAccounts } from "@/components/linked-accounts";
import { ProfileForm } from "@/components/profile-form";
import { BudgetCategoriesForm } from "@/components/budget-categories-form";
import { GoalsForm } from "@/components/goals-form";

export default function SettingsPage() {
  return (
    <div className="p-8 space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Settings</h1>
        <p className="text-muted-foreground mt-1">
          Configure your profile, accounts, budgets, and goals.
        </p>
      </div>

      <Tabs defaultValue="accounts">
        <TabsList>
          <TabsTrigger value="accounts">Linked Accounts</TabsTrigger>
          <TabsTrigger value="profile">Profile</TabsTrigger>
          <TabsTrigger value="budgets">Budget Categories</TabsTrigger>
          <TabsTrigger value="goals">Goals</TabsTrigger>
        </TabsList>

        <TabsContent value="accounts" className="mt-4">
          <LinkedAccounts />
        </TabsContent>

        <TabsContent value="profile" className="mt-4">
          <ProfileForm />
        </TabsContent>

        <TabsContent value="budgets" className="mt-4">
          <BudgetCategoriesForm />
        </TabsContent>

        <TabsContent value="goals" className="mt-4">
          <GoalsForm />
        </TabsContent>
      </Tabs>
    </div>
  );
}
