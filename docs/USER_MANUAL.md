# Recharge App — User Guide

**For shop staff and agents**  
This guide explains how to use the app in plain language. You do not need to know accounting or computers in depth.

---

## What is this app?

Recharge App helps you run a **mobile recharge shop** or **agent point** in one place:

- Sell **mobile recharge** (GP, Robi, Airtel, Banglalink, Teletalk)
- Do **bKash, Nagad, Rocket** work (Cash In, Cash Out, Send Money, Payment)
- See **today’s sales, profit, and balances**
- Keep **cash and records** correct for each **branch** (shop location)

When you **Submit** a sale, the system saves it and updates accounts automatically. You only need to enter the sale correctly.

---

## How to open the app

1. Log in to ERPNext (your shop system).
2. On the left menu, open **Recharge App**.
3. You will see shortcuts for:
   - **Recharge Dashboard** — today’s summary
   - **Mobile Recharge Entry** — sell recharge
   - **Wallet Transaction** — bKash / Nagad / Rocket
   - **Reports** — end-of-day and profit reports

---

## Before you start (first day)

Ask your **manager or admin** to confirm these are set up once:

- Your **company** and **cash account** are linked in **Recharge App Settings**
- **Operators** (GP, Robi, etc.) and **wallet providers** (bKash, Nagad, Rocket) exist
- Your **branch** names are ready (e.g. Main Branch, Branch 1)

You normally **do not** need to change settings. If something says “account not set,” tell your admin.

---

## Dashboard — check today at a glance

**Open:** Recharge App → **Recharge Dashboard**

Use this in the **morning** and **evening**.

| What you see | What it means |
|--------------|----------------|
| Total Recharge | How much recharge you sold today |
| Total Cash In | How much MFS cash-in you did today |
| Total Cash Out | How much MFS cash-out you did today |
| Total Profit | Your commission/profit today (recharge + MFS) |
| Cash Balance | Cash in hand (for selected branch) |
| Wallet Balance | Combined bKash/Nagad/Rocket balance (for branch) |

**Branch:** At the top, pick your shop (**Main Branch**, **Branch 1**, or **Branch 2**). Numbers change for that branch only.

**Refresh:** Click **Refresh** to update balances after new sales.

---

## Sell mobile recharge

**Open:** Recharge App → **Mobile Recharge Entry** → **New**

### What to fill in

| Field | What to do |
|-------|------------|
| **Date** | Usually today (already filled) |
| **Operator** | Choose GP, Robi, Airtel, Banglalink, or Teletalk |
| **Amount** | Recharge amount (e.g. 100, 500) |
| **Commission %** | Often fills automatically; your profit is based on this |
| **Mobile Number** | Customer number (optional but good to keep) |
| **Payment Mode** | How the customer paid — see below |
| **Branch** | Your shop; usually **Main Branch** |
| **Customer** | Only if customer will pay **later** (Due) |

### Payment Mode — pick the right one

| Mode | When to use |
|------|-------------|
| **Cash** | Customer paid cash now (most common) |
| **Due** | Customer will pay later — you **must** select the customer |
| **Float** | Special/internal use — ask manager before using |

### Steps

1. Click **New**.
2. Select **Operator** and type **Amount**.
3. Check **Commission** / profit looks right.
4. Choose **Payment Mode** and **Branch**.
5. Click **Save**, then **Submit**.

**Important:** After **Submit**, you cannot edit. If wrong, **Cancel** (if allowed) and enter again, or ask manager.

---

## bKash / Nagad / Rocket (Wallet Transaction)

**Open:** Recharge App → **Wallet Transaction** → **New**

### Service types

| Service | What customer wants |
|---------|---------------------|
| **Cash In** | Customer gives cash → money goes to their MFS account |
| **Cash Out** | Customer takes cash from their MFS balance |
| **Send Money** | Money sent to another number |
| **Payment** | Bill or merchant payment |

### What to fill in

| Field | What to do |
|-------|------------|
| **Provider** | bKash, Nagad, or Rocket |
| **Service Type** | Cash In, Cash Out, Send Money, or Payment |
| **Amount** | Transaction amount |
| **Rate % / Profit** | Often calculated for you; for **Send Money** manager may tell you to enter profit |
| **Branch** | Your shop |

### Steps

1. Click **New**.
2. Choose **Provider** (e.g. bKash) and **Service Type**.
3. Enter **Amount**.
4. Check **Profit** (your charge/commission).
5. Select **Branch**.
6. **Save** → **Submit**.

For **Cash Out**, the screen may show **Customer Paid** = amount + your profit. Collect that total from the customer.

---

## When balance is low — buy more float

If GP/Robi recharge balance or bKash/Nagad balance is low, buy more stock (float).

### Operator recharge balance (GP, Robi, etc.)

1. Open **Mobile Operator** (e.g. GP).
2. Click **Balance Purchase**.
3. Enter **Amount**, **Date**, **Branch**.
4. **Payment Mode:** Cash (paid from shop cash) or Supplier Credit (ask manager).
5. Submit.

### MFS balance (bKash, Nagad, Rocket)

1. Open **Wallet Provider** (e.g. bKash).
2. Click **Balance Purchase**.
3. Same as above.

You can click **Refresh Balance** on operator/provider screen to see current balance.

---

## Branches (multiple shop locations)

If you have more than one shop:

- Every recharge and wallet entry has a **Branch** field.
- Always pick the **correct branch** before Submit.
- Default is often **Main Branch** — change it if you work at Branch 1 or Branch 2.
- Dashboard and reports can show **one branch at a time**.

Wrong branch = wrong totals for that shop. Double-check before Submit.

---

## Reports — end of day and checking profit

**Open:** Recharge App → **Reports**

| Report | Use it for |
|--------|------------|
| **Daily Cash Book** | Match physical cash with system at day end |
| **Recharge Report** | How much recharge per operator (GP, Robi, …) |
| **bKash / Nagad / Rocket Report** | MFS activity by service type |
| **Profit Report** | Total profit by day, week, or month |
| **Commission Report** | Commission from recharge and MFS |

### Daily Cash Book (most important at closing)

1. Open **Daily Cash Book**.
2. Set **Date** = today (or the day you are closing).
3. Set **Branch** = your shop.
4. Run the report.
5. Compare **Closing Cash** with cash in your drawer.

If numbers do not match, check:
- Did you Submit all today’s entries?
- Wrong branch selected?
- Expenses recorded? (rent, salary — manager usually enters these)

### Commission Report

- **Operator Wise** — recharge commission per mobile company.
- **Service Wise** — MFS profit per bKash/Nagad/Rocket service.

---

## A simple daily routine

### Morning

1. Open **Recharge Dashboard**.
2. Select your **Branch**.
3. Check **Cash Balance** and **Wallet Balance**.
4. If balance is low, tell manager (may need **Balance Purchase**).

### During the day

- Each **recharge sale** → **Mobile Recharge Entry** → Submit.
- Each **bKash/Nagad/Rocket** job → **Wallet Transaction** → Submit.
- Do not leave entries as **Saved only** — always **Submit** when done.

### Evening

1. Open **Daily Cash Book** for today and your branch.
2. Count cash in hand and compare with report.
3. Open **Profit Report** if manager wants today’s profit.
4. Tell manager if cash does not match.

---

## Common mistakes — avoid these

| Mistake | What happens | What to do |
|---------|--------------|------------|
| Forgot to **Submit** | Sale not in reports | Open draft, Submit |
| Wrong **Branch** | Wrong shop totals | Cancel if possible, re-enter with correct branch |
| Wrong **Amount** | Wrong cash/profit | Cancel submitted doc (if allowed) and re-enter |
| **Due** without customer | System may block | Select customer or use **Cash** |
| Using **Float** without reason | Confusing accounts | Ask manager first |

---

## When something goes wrong

### Message: “Account is not set”

Tell your **admin**. They need to finish setup in **Recharge App Settings**.

### Branch field is empty

Refresh the page (Ctrl + F5). If still empty, tell admin to run setup again.

### Dashboard or report shows zero

- Check transactions are **Submitted** (green/submitted status), not only Saved.
- Check **Branch** filter matches the branch you used on entries.
- Check **Date** on the report includes today.

### Balance looks wrong on screen

Click **Refresh Balance** on the operator or wallet form. If still wrong, manager may need to record a **Balance Purchase** or fix an old mistake.

### You cannot cancel a document

Only users with permission can cancel. Ask your manager.

---

## Quick help — where to click

| I want to… | Go here |
|------------|---------|
| Sell recharge | Mobile Recharge Entry → New |
| bKash Cash In / Cash Out | Wallet Transaction → New |
| See today’s totals | Recharge Dashboard |
| Check cash at closing | Daily Cash Book (report) |
| See monthly profit | Profit Report |
| Buy GP/Robi balance | Mobile Operator → Balance Purchase |
| Buy bKash balance | Wallet Provider → Balance Purchase |
| Change commission % (manager) | Mobile Operator form |
| Change bKash rates (manager) | Wallet Provider → Service Rates |

---

## Words you may see

| Word | Simple meaning |
|------|----------------|
| **Submit** | Confirm and save the sale officially |
| **Cancel** | Reverse a submitted sale (if allowed) |
| **Branch** | Which shop location |
| **Operator** | Mobile company (GP, Robi, …) |
| **Provider** | MFS company (bKash, Nagad, Rocket) |
| **Float** | Prepaid balance you use to serve customers |
| **Commission / Profit** | Your earning on that transaction |
| **Due** | Customer will pay later |
| **Journal Entry** | Behind-the-scenes accounting — staff usually ignore |

---

## Need more help?

- **Day-to-day questions** → your shop manager  
- **Login, access, setup** → system administrator  
- **Wrong accounts or install** → technical support / admin only  

---

*Recharge App — simple guide for shop users. Managers and admins handle settings and installation.*
