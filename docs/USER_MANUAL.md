# Recharge App — User Manual

A complete guide for running **mobile recharge**, **MFS (bKash / Nagad / Rocket)**, and **accounting** in ERPNext using the Recharge App.

---

## Table of Contents

1. [Overview](#1-overview)
2. [Installation & First-Time Setup](#2-installation--first-time-setup)
3. [Recharge App Workspace](#3-recharge-app-workspace)
4. [Dashboard](#4-dashboard)
5. [Master Data](#5-master-data)
6. [Mobile Recharge](#6-mobile-recharge)
7. [Wallet / MFS Transactions](#7-wallet--mfs-transactions)
8. [Balance Purchase (Stock)](#8-balance-purchase-stock)
9. [Multi-Branch (Cost Center)](#9-multi-branch-cost-center)
10. [Accounting](#10-accounting)
11. [Cash Expenses](#11-cash-expenses)
12. [Reports](#12-reports)
13. [Daily Workflow](#13-daily-workflow)
14. [Troubleshooting](#14-troubleshooting)

---

## 1. Overview

Recharge App helps mobile recharge shops and agent points manage:

| Module | What it does |
|--------|----------------|
| **Mobile Recharge** | GP, Robi, Airtel, Banglalink, Teletalk flexiload with commission |
| **MFS / Wallet** | bKash, Nagad, Rocket — Cash In, Cash Out, Send Money, Payment |
| **Stock** | Buy operator/wallet balance (float) from cash or supplier credit |
| **Accounting** | Automatic Journal Entries on every submit |
| **Reports** | Daily cash, profit, commission, operator & provider wise summaries |
| **Multi-Branch** | Track cash, wallet & profit per branch using ERPNext **Cost Center** |

Every submitted transaction creates a **Journal Entry** in ERPNext. No manual bookkeeping is needed for routine recharge and MFS work.

---

## 2. Installation & First-Time Setup

### Install the app (Administrator)

```bash
cd /path/to/your/bench
bench get-app /path/to/recharge_app --branch version-16
bench --site your-site install-app recharge_app
bench --site your-site migrate
```

> **Note:** Recharge App requires **ERPNext** to be installed.

### Automatic setup on install / migrate

The app automatically:

- Creates **5 mobile operators** (GP, Robi, Airtel, Banglalink, Teletalk) with default commission %
- Creates **3 wallet providers** (bKash, Nagad, Rocket) with default service rates
- Sets up the **Chart of Accounts** (cash, operator wallets, MFS wallets, income, expense, liabilities)
- Creates **Cost Centers** for branches: **Main Branch**, **Branch 1**, **Branch 2**
- Sets **Main Branch** as the default cost center

### Verify settings

Go to **Recharge App → Recharge App Settings** and confirm:

- **Company** is set
- **Cash Account**, **Recharge Commission**, **Recharge Sales**, **Customer Due**, **Supplier Due** accounts are linked
- Operator and Wallet account parents are configured

If accounts are missing, run:

```bash
bench --site your-site execute recharge_app.install.after_migrate
```

---

## 3. Recharge App Workspace

Open **Recharge App** from the ERPNext desk sidebar.

| Section | Links |
|---------|-------|
| **Dashboard** | Recharge Dashboard (today's summary) |
| **Transactions** | Mobile Recharge Entry, Wallet Transaction |
| **Masters** | Mobile Operator, Wallet Provider |
| **Accounting** | Recharge App Settings |
| **Reports** | Daily Cash Book, Recharge Report, bKash/Nagad/Rocket Reports, Profit Report, Commission Report |

---

## 4. Dashboard

**Path:** Recharge App → **Recharge Dashboard**  
**URL:** `/app/recharge-dashboard`

### Today Summary

| Card | Description |
|------|-------------|
| Total Recharge | Sum of today's mobile recharge amounts |
| Total Cash In | Today's bKash/Nagad/Rocket Cash In volume |
| Total Cash Out | Today's Cash Out volume |
| Total Send Money | Today's Send Money volume |
| Total Profit | Recharge commission + MFS profit (today) |
| Cash Balance | Cash in hand for selected branch |
| Wallet Balance | Combined MFS wallet balance for selected branch |

### Service Balance

Live balance for each service:

| Service | Source |
|---------|--------|
| GP Flexiload | Grameenphone operator account |
| Robi Flexiload | Robi operator account |
| Banglalink | Banglalink operator account |
| Teletalk | Teletalk operator account |
| bKash Agent | bKash wallet account |
| Nagad Agent | Nagad wallet account |
| Rocket Agent | Rocket wallet account |

### Branch filter

Use the **Branch** dropdown at the top to switch between **Main Branch**, **Branch 1**, or **Branch 2**. All figures update for that cost center.

Click **Refresh** to reload live balances.

---

## 5. Master Data

### Mobile Operator

Pre-loaded operators:

| Code | Operator | Default Commission |
|------|----------|-------------------|
| GP | Grameenphone | 3% |
| Robi | Robi | 2.5% |
| Airtel | Airtel | 2.5% |
| BL | Banglalink | 2.5% |
| TT | Teletalk | 2% |

Each operator is linked to a **GL asset account** (operator recharge balance). Commission % auto-fills on new recharge entries but can be changed per transaction.

**Buttons on operator form:**

- **Balance Purchase** — buy more operator float
- **Refresh Balance** — show current GL balance

### Wallet Provider

Pre-loaded providers:

| Code | Provider | Default Rates |
|------|----------|---------------|
| BK | bKash | Cash In 0.40%, Cash Out 1.85% |
| NG | Nagad | Cash In 0.40%, Cash Out 1.85% |
| RK | Rocket | Cash In 0.40%, Cash Out 1.85% |

Service rates are editable per provider under the **Service Rates** child table.

### Cost Center (Branch)

Branches are standard ERPNext **Cost Centers**, not a separate Recharge Branch master.

| Cost Center | Purpose |
|-------------|---------|
| Main Branch | Default branch for all new transactions |
| Branch 1 | Second outlet |
| Branch 2 | Third outlet |

Manage them from **Accounting → Cost Center** if you need to rename or add more.

---

## 6. Mobile Recharge

**Path:** Recharge App → **Mobile Recharge Entry**

### Fields

| Field | Required | Notes |
|-------|----------|-------|
| Date | Yes | Defaults to today |
| Operator | Yes | GP, Robi, Airtel, etc. |
| Amount | Yes | Recharge face value |
| Commission % | No | Auto-filled from operator; profit = Amount × % |
| Mobile Number | No | Optional customer number |
| Payment Mode | Yes | Cash / Due / Float |
| Customer | Due only | Required when Payment Mode = Due |
| Branch | Yes | Cost Center; defaults to **Main Branch** |
| Employee | No | Auto-filled from logged-in user if linked |

### Payment modes

| Mode | When to use | Accounting effect |
|------|-------------|-------------------|
| **Cash** | Customer pays cash now | Dr Cash → Cr Operator Wallet + Cr Commission |
| **Due** | Customer will pay later | Dr Customer Due → Cr Recharge Sales |
| **Float** | Internal float adjustment | Dr Expense + Dr Commission → Cr Operator Wallet |

### Steps

1. Open **Mobile Recharge Entry → New**
2. Select **Operator** and enter **Amount**
3. Confirm **Commission %** and **Profit**
4. Choose **Payment Mode** and **Branch**
5. **Save** → **Submit**

On submit, a **Journal Entry** is created automatically. The **Operator Balance** field is frozen at submit time.

### Cancel

Cancelling a submitted entry also cancels the linked Journal Entry.

---

## 7. Wallet / MFS Transactions

**Path:** Recharge App → **Wallet Transaction**

### Service types

| Service | Description |
|---------|-------------|
| **Cash In** | Customer deposits cash → credited to MFS wallet |
| **Cash Out** | Customer withdraws cash from MFS wallet |
| **Send Money** | Transfer between numbers; profit entered manually |
| **Payment** | Bill / merchant payment |

### Fields

| Field | Notes |
|-------|-------|
| Provider | bKash (BK), Nagad (NG), or Rocket (RK) |
| Service Type | Cash In / Cash Out / Send Money / Payment |
| Amount | Transaction amount |
| Rate % | Auto-filled for Cash In, Cash Out, Payment |
| Profit | Auto-calculated from rate, or manual for Send Money |
| Branch | Cost Center; defaults to **Main Branch** |

### Profit calculation

- **Cash In / Cash Out / Payment:** Profit = Amount × Rate %
- **Cash Out:** Customer Paid = Amount + Profit (shown read-only)
- **Send Money:** Enter profit in the **Cost / Profit** field

### Steps

1. Open **Wallet Transaction → New**
2. Select **Provider** and **Service Type**
3. Enter **Amount** (rate and profit calculate automatically)
4. Select **Branch**
5. **Save** → **Submit**

A Journal Entry is posted on submit. **Provider Balance** is frozen at that moment.

---

## 8. Balance Purchase (Stock)

When operator or MFS wallet balance runs low, buy more float.

### From Mobile Operator

1. Open the operator (e.g. **GP**)
2. Click **Balance Purchase**
3. Fill in:
   - **Branch** (Cost Center)
   - **Date**
   - **Amount**
   - **Payment Mode:** Cash or Supplier Credit
   - **Supplier** (required for Supplier Credit)
4. Submit

### From Wallet Provider

Same steps on **Wallet Provider** (e.g. **bKash**).

### Payment modes

| Mode | Journal Entry |
|------|---------------|
| **Cash** | Dr Operator/Wallet Account → Cr Cash |
| **Supplier Credit** | Dr Operator/Wallet Account → Cr Supplier Due (with Supplier party) |

---

## 9. Multi-Branch (Cost Center)

Each branch is an ERPNext **Cost Center**. The same Cash and Wallet GL accounts are shared; branch separation is done through the **Cost Center** tag on every Journal Entry line.

### How branch works

- Every **Mobile Recharge Entry** and **Wallet Transaction** has a **Branch** field (Cost Center link)
- **Main Branch** is selected automatically on new forms
- Change the branch when recording transactions for Branch 1 or Branch 2
- Reports and Dashboard can be filtered by branch

### Per-branch tracking

| Item | How it is tracked |
|------|-------------------|
| Cash | GL balance filtered by cost center |
| Wallet | GL balance filtered by cost center |
| Profit | Sum of commission/profit for that cost center |
| Today's activity | Dashboard & reports filtered by branch |

No separate chart of accounts per branch is needed.

---

## 10. Accounting

### Auto-created accounts

| Type | Examples |
|------|----------|
| **Assets** | Cash, GP/Robi/… Recharge Balance, bKash/Nagad/Rocket Balance |
| **Income** | Recharge Commission, Recharge Sales, bKash/Nagad/Rocket Commission |
| **Expense** | Recharge Expense, Salary, Rent, Electricity, Internet |
| **Liabilities** | Customer Due, Supplier Due |

### Journal Entry on submit

**Mobile Recharge (Cash)** — example: ৳1,000 recharge, 3% commission:

```
Dr  Cash                     1,000
    Cr  Operator Wallet        970
    Cr  Recharge Commission     30
```

**Wallet Cash Out** — example: ৳5,000 cash out, ৳92.50 profit:

```
Dr  Cash                   5,092.50
    Cr  bKash Wallet       5,000.00
    Cr  bKash Commission      92.50
```

**Balance Purchase (Cash):**

```
Dr  Operator/Wallet Account
    Cr  Cash
```

All entries include the transaction's **Cost Center** on every account row.

### View journal entries

On any submitted Mobile Recharge Entry or Wallet Transaction, open the linked **Journal Entry** from the Accounting section.

---

## 11. Cash Expenses

Record shop expenses (rent, salary, electricity, internet) using standard ERPNext **Journal Entry**:

1. Go to **Accounting → Journal Entry → New**
2. Debit the expense account (e.g. Rent, Salary)
3. Credit **Cash**
4. Add the correct **Cost Center** (branch)
5. Submit

These appear in the **Daily Cash Book** report under **Cash Expenses**.

---

## 12. Reports

All reports are under **Recharge App → Reports**. Use the **Branch** filter (Cost Center) where available.

### Daily Cash Book

Day-end cash position for a selected date and branch.

- Opening / Closing Cash Balance
- Recharge cash received & commission
- Wallet Cash In received
- MFS charges (Cash In, Cash Out, Send Money, Payment)
- Balance purchases paid in cash
- Cash expenses from Journal Entry

### Recharge Report

Operator-wise summary: GP, Robi, Airtel, Banglalink, Teletalk — transaction count, total amount, commission.

### bKash / Nagad / Rocket Report

Provider-specific breakdown by service type (Cash In, Cash Out, Send Money where applicable).

### Profit Report

Recharge profit + wallet profit grouped by period:

- Daily / Weekly / Monthly / Yearly

### Commission Report

| View | Shows |
|------|-------|
| **Operator Wise** | Recharge commission per operator |
| **Service Wise** | MFS profit per provider + service type |

---

## 13. Daily Workflow

A typical day at the shop:

```
Morning
  └─ Open Recharge Dashboard → check balances & yesterday's position

During the day
  ├─ Mobile Recharge Entry  → each flexiload/recharge sale
  ├─ Wallet Transaction     → each bKash/Nagad/Rocket service
  └─ Balance Purchase       → when float is low (operator or wallet)

Evening
  ├─ Daily Cash Book        → reconcile physical cash vs system
  ├─ Profit Report          → check today's earnings
  └─ Journal Entry          → record rent/salary/other expenses if any
```

### Tips

- Always confirm **Branch** before submitting — it defaults to Main Branch
- Use **Refresh Balance** on operator/provider forms to check float before large transactions
- Submit transactions the same day for accurate Daily Cash Book
- Cancel and re-enter if a wrong amount was submitted (do not edit submitted docs)

---

## 14. Troubleshooting

### "Account is not set" error on submit

Run setup to create and link accounts:

```bash
bench --site your-site execute recharge_app.install.after_migrate
```

Then check **Recharge App Settings** and **Mobile Operator / Wallet Provider** asset accounts.

### Branch (Cost Center) is empty

Main Branch should auto-fill. If not:

```bash
bench --site your-site execute recharge_app.install.after_migrate
bench --site your-site clear-cache
```

Hard-refresh the browser (Ctrl+Shift+R).

### Migrate error about Recharge Branch

The old Recharge Branch doctype has been removed. Run:

```bash
bench --site your-site execute recharge_app.patches.remove_recharge_branch_doctypes.execute
bench --site your-site migrate
```

### Dashboard / reports show zero

- Confirm transactions are **Submitted** (not just saved)
- Check the **Branch** filter matches the cost center on your transactions
- Confirm the **date range** in reports includes your transaction dates

### Operator / wallet balance looks wrong

Balances come from the GL account. Run **Balance Purchase** if float was added outside the system, or post a correcting Journal Entry.

---

## Quick Reference

| Task | Where to go |
|------|-------------|
| Sell a recharge | Mobile Recharge Entry |
| bKash Cash In/Out | Wallet Transaction |
| Buy operator float | Mobile Operator → Balance Purchase |
| Buy MFS float | Wallet Provider → Balance Purchase |
| Today's summary | Recharge Dashboard |
| End-of-day cash | Daily Cash Book report |
| Monthly profit | Profit Report |
| Change default commission | Mobile Operator form |
| Change MFS rates | Wallet Provider → Service Rates |
| Add a new branch | Accounting → Cost Center |
| Shop expenses | Journal Entry (ERPNext) |

---

*Recharge App — built for ERPNext. For technical support, contact your system administrator.*
