# MJ Electricals Ghana Limited — Integrated Business Management System

A complete, production-ready business management platform built for MJ Electricals Ghana Limited, an electrical retail and distribution company. This system handles point-of-sale operations, inventory management, e-commerce, and payroll through three integrated applications sharing a single PostgreSQL database.

---

## Table of Contents

- [Problem Statement](#problem-statement)
- [Solution Overview](#solution-overview)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Applications](#applications)
- [Database Design](#database-design)
- [Offline-First POS](#offline-first-pos)
- [Getting Started](#getting-started)
- [Deployment](#deployment)
- [Security](#security)
- [License](#license)

---

## Problem Statement

MJ Electricals Ghana Limited faced several operational challenges common to retail businesses in emerging markets:

### 1. **Unreliable Internet Connectivity**
Retail locations in Ghana experience frequent internet outages. Traditional cloud-only POS systems become unusable during outages, stopping all sales operations and creating significant revenue loss.

### 2. **Data Silos and Manual Processes**
- Inventory data was manually synced between physical stores and online presence
- Product information had to be duplicated across multiple systems
- Stock levels were inconsistent between retail and e-commerce channels
- Customer orders from the website required manual processing

### 3. **Payroll Complexity**
- Manual time tracking and attendance was error-prone
- Calculating Ghana-specific statutory deductions (PAYE tax, SSNIT contributions) was complex and time-consuming
- No integration between HR data and financial systems

### 4. **Multi-Location Coordination**
- Managing stock across multiple branches required phone calls and spreadsheets
- Inter-branch transfers were tracked manually
- Real-time inventory visibility was impossible
- Centralized reporting required consolidating data from multiple sources

---

## Solution Overview

This system solves these problems through:

### **1. Offline-First Point of Sale**
The POS operates on local SQLite databases, syncing to the cloud every 30 seconds in the background. Stores can continue selling during internet outages with automatic reconciliation when connectivity returns.

### **2. Single Source of Truth**
All three applications (POS, Website, Payroll) share one PostgreSQL database hosted on Neon. Product data, inventory levels, and customer information exist in one place with no duplication or manual syncing.

### **3. Real-Time Integration**
- Products published from the POS appear instantly on the e-commerce website
- Website orders flow directly into the POS for fulfillment
- Stock deductions from online sales update inventory across all branches in real-time
- Employee clock-in/out data feeds directly into payroll calculations

### **4. Automated Compliance**
The payroll system automatically calculates:
- Ghana PAYE (Pay As You Earn) progressive tax brackets
- SSNIT (Social Security) contributions (5.5% employee, 13% employer)
- Overtime pay, loan deductions, and statutory holidays
- Generates compliant payslips and audit trails

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                     PostgreSQL Database (Neon Cloud)                │
│  ┌────────────────┬──────────────────┬─────────────────────────┐   │
│  │  POS Tables    │  website_*       │  payroll_*              │   │
│  │  - products    │  - website_users │  - payroll_employees    │   │
│  │  - variants    │  - website_orders│  - payroll_attendance   │   │
│  │  - inventory   │  - website_items │  - payroll_runs         │   │
│  │  - sales       │  - website_coupons│ - payroll_payslips     │   │
│  │  - branches    │  - website_reviews│ - payroll_leave        │   │
│  │  - customers   │  - website_settings│ - payroll_loans       │   │
│  │  - transfers   │  - website_messages│ - payroll_settings    │   │
│  │  - expenses    │                  │  - payroll_holidays     │   │
│  └────────────────┴──────────────────┴─────────────────────────┘   │
└──────▲──────────────────────▲───────────────────────▲──────────────┘
       │                      │                       │
       │ Background sync      │ Direct read/write    │ Direct read/write
       │ (30s interval)       │ (async endpoints)    │ (async endpoints)
       │                      │                       │
┌──────┴────────────┐  ┌──────┴────────────┐  ┌──────┴────────────┐
│  POS Backend      │  │  Website Backend  │  │  Payroll Backend  │
│  Port: 8000       │  │  Port: 8001       │  │  Port: 8002       │
│  ┌──────────────┐ │  │  ┌──────────────┐ │  │  ┌──────────────┐ │
│  │ FastAPI      │ │  │  │ FastAPI      │ │  │  │ FastAPI      │ │
│  │ SQLAlchemy   │ │  │  │ SQLAlchemy   │ │  │  │ SQLAlchemy   │ │
│  │ (hybrid:     │ │  │  │ (sync engine)│ │  │  │ (async engine)│ │
│  │ sync+async)  │ │  │  │              │ │  │  │              │ │
│  │              │ │  │  │              │ │  │  │              │ │
│  │ Local SQLite ├─┤  │  │              │ │  │  │              │ │
│  │ (when local  │ │  │  │              │ │  │  │              │ │
│  │  mode active)│ │  │  │              │ │  │  │              │ │
│  └──────────────┘ │  │  └──────────────┘ │  │  └──────────────┘ │
│  - Products       │  │  - Public Catalog │  │  - Employees      │
│  - Inventory      │  │  - Cart/Checkout  │  │  - Attendance     │
│  - Sales          │  │  - User Accounts  │  │  - Leave/Loans    │
│  - Shifts         │  │  - Order Tracking │  │  - Payroll Runs   │
│  - Transfers      │  │  - Reviews        │  │  - Payments       │
│  - Purchasing     │  │  - Contact Forms  │  │  - Tax Calc       │
│  - Reports        │  │                   │  │                   │
│  - Website Admin  │  │                   │  │                   │
└────────▲──────────┘  └─────────▲─────────┘  └─────────▲─────────┘
         │                       │                       │
         │                       │                       │
┌────────┴──────────┐  ┌─────────┴─────────┐  ┌─────────┴─────────┐
│  POS Frontend     │  │  Website Frontend │  │  Payroll Frontend │
│  Port: 3000       │  │  Port: 3001       │  │  Port: 3002       │
│  ┌──────────────┐ │  │  ┌──────────────┐ │  │  ┌──────────────┐ │
│  │ Next.js 16   │ │  │  │ Next.js 16   │ │  │  │ Next.js 16   │ │
│  │ React 19     │ │  │  │ React 19     │ │  │  │ React 19     │ │
│  │ TypeScript   │ │  │  │ TypeScript   │ │  │  │ TypeScript   │ │
│  │ Tailwind CSS │ │  │  │ Tailwind CSS │ │  │  │ Tailwind CSS │ │
│  └──────────────┘ │  │  └──────────────┘ │  │  └──────────────┘ │
│  - Point of Sale  │  │  - Product Browse │  │  - Employee Dash  │
│  - Stock Mgmt     │  │  - Shopping Cart  │  │  - QR Clock-in    │
│  - Customer DB    │  │  - Checkout       │  │  - Leave Requests │
│  - Reports/Charts │  │  - My Account     │  │  - Payslip View   │
│  - Multi-branch   │  │  - Order History  │  │  - Loan Tracking  │
│  - Website Admin  │  │                   │  │  - Admin Tools    │
└───────────────────┘  └───────────────────┘  └───────────────────┘
```

### Architecture Principles

1. **Shared Database, Isolated Domains**
   - One PostgreSQL database, table namespaces per application (`website_*`, `payroll_*`)
   - POS owns core business entities (products, inventory, branches)
   - Website and Payroll read POS tables but own their domain-specific data

2. **Offline-First POS**
   - Each POS terminal runs SQLite locally for zero-latency writes
   - Background sync process reconciles with cloud every 30 seconds
   - Conflict resolution via optimistic locking and automatic ID allocation

3. **Async-First for Scale**
   - Website backend uses synchronous SQLAlchemy (catalog endpoints are read-heavy)
   - Payroll backend uses async SQLAlchemy with asyncpg for concurrent processing
   - POS backend uses hybrid approach (sync for SQLite, async for PostgreSQL)

4. **API-First Integration**
   - Each backend exposes RESTful JSON APIs
   - POS manages website configuration through dedicated admin endpoints
   - Frontends are thin clients that consume APIs exclusively

---

## Technology Stack

### Backend Stack
| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Language** | Python 3.13 | Modern async support, type hints, pattern matching |
| **Framework** | FastAPI | High-performance async web framework, automatic OpenAPI docs |
| **ORM** | SQLAlchemy 2.0 | Mature ORM with async support, type-safe queries |
| **Database** | PostgreSQL (Neon) | Cloud-hosted, auto-scaling, connection pooling |
| **Local DB** | SQLite | Embedded database for offline POS terminals |
| **Validation** | Pydantic 2.0 | Runtime type checking, JSON schema generation |
| **Server** | Uvicorn | ASGI server with hot reload for development |
| **Package Manager** | uv | Fast Python package installer (10-100x faster than pip) |
| **Auth** | JWT + bcrypt | Stateless authentication with secure password hashing |
| **Rate Limiting** | SlowAPI | Prevent abuse and DOS attacks |
| **Image Storage** | Cloudinary | CDN-backed product image hosting |

### Frontend Stack
| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Framework** | Next.js 16 (App Router) | React framework with SSR, server components, optimized bundling |
| **UI Library** | React 19 | Modern React with concurrent features |
| **Language** | TypeScript 5.3+ | Type safety across frontend codebase |
| **Styling** | Tailwind CSS | Utility-first CSS framework for rapid UI development |
| **State Management** | React Context + Server Components | Minimal client-side state, leverage server components |
| **HTTP Client** | fetch API | Native browser API for API calls |

### Database & Infrastructure
| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Primary DB** | PostgreSQL 16 | Relational database with JSON support |
| **DB Host** | Neon | Serverless Postgres with connection pooling, auto-pause |
| **Driver (Async)** | asyncpg | Fastest PostgreSQL driver for Python |
| **Driver (Sync)** | psycopg3 | Modern PostgreSQL adapter |
| **Local DB** | SQLite + WAL mode | Concurrent reads, single writer for POS terminals |

### Desktop & Deployment
| Component | Technology | Purpose |
|-----------|-----------|---------|
| **POS Launcher** | C# (.NET) | Windows tray application for one-click POS startup |
| **Installer** | Inno Setup | Professional Windows installer (MJ-POS-Setup.exe) |
| **Process Manager** | PowerShell scripts | Start/stop all services, log management |

---

## Applications

### 1. POS (Point of Sale) — `http://127.0.0.1:8000` / `http://localhost:3000`

**Purpose:** Complete retail management system for in-store operations and back-office administration.

**Key Features:**
- **Sales Processing:** Fast barcode scanning, multiple payment methods, receipt printing
- **Inventory Management:** Real-time stock levels, reorder alerts, stock adjustments
- **Multi-Branch:** Manage products and inventory across multiple retail locations
- **Stock Transfers:** Inter-branch transfer requests and fulfillment
- **Purchasing:** Create purchase orders, receive goods, supplier management
- **Customer Management:** Customer accounts, credit sales, purchase history
- **Cashier Shifts:** Clock in/out, cash counting, shift reports with variance tracking
- **Returns & Refunds:** Process returns with reason tracking and stock reinstatement
- **Expenses:** Record business expenses with categorization
- **Reports:** Sales reports, inventory valuation, top products, branch performance
- **Website Administration:** Publish products to website, manage orders, review settings

**Offline Mode:**
- Operates on local SQLite database when internet is unavailable
- Background sync every 30 seconds when online
- Automatic conflict resolution
- Local backups every hour to prevent data loss
- See [POS/README-OFFLINE.md](POS/README-OFFLINE.md) for detailed offline architecture

**Technical Details:**
- Backend: FastAPI with hybrid sync/async SQLAlchemy
- Frontend: Next.js with Server-Side Rendering
- Database: SQLite (local mode) or PostgreSQL (cloud mode)
- Desktop: C# launcher (MJ POS.exe) starts backend + frontend silently

### 2. Website (E-Commerce) — `http://127.0.0.1:8001` / `http://localhost:3001`

**Purpose:** Public-facing online store for customers to browse products and place orders.

**Key Features:**
- **Product Catalog:** Browse products by category, brand, search with filters
- **Dynamic Pricing & Stock:** Real-time prices and availability from POS inventory
- **Shopping Cart:** Add to cart, quantity adjustment, cart persistence
- **User Accounts:** Registration, login, profile management, order history
- **Checkout:** Guest or account checkout, delivery/pickup options, order placement
- **Order Tracking:** Customers can view order status (pending, processing, shipped, delivered)
- **Product Reviews:** Customers can rate and review products after purchase
- **Contact Forms:** Customer inquiries sent to admin
- **Coupon System:** Discount codes managed from POS
- **Related Products:** Smart product recommendations based on category, brand, price
- **Sitemap Generation:** SEO-friendly sitemap for search engines

**Integration with POS:**
- Reads `products`, `product_variants`, `branch_inventory`, `branches` tables directly
- Only products marked `is_published_to_website = true` appear
- Orders created on website appear in POS for fulfillment
- POS admin manages website settings, processes orders, responds to messages

**Technical Details:**
- Backend: FastAPI with synchronous SQLAlchemy (read-heavy workload)
- Frontend: Next.js with Server-Side Rendering for SEO
- Database: PostgreSQL (shared with POS)
- Caching: Short-lived in-memory cache (3-30 seconds) to reduce DB load

### 3. Payroll (HR & Attendance) — `http://127.0.0.1:8002` / `http://localhost:3002`

**Purpose:** Employee management, time tracking, and automated payroll processing compliant with Ghana labor law.

**Key Features:**
- **Employee Management:** Add employees with personal details, job info, salary structure
- **QR Code Attendance:** Employees check in/out by scanning QR codes with their phones
- **Geofencing:** Clock-ins validated against office GPS coordinates with configurable radius
- **Manual Attendance:** Admin can record attendance manually with reason tracking
- **Attendance Reports:** Daily registers, late arrivals, early departures, absenteeism
- **Leave Management:** Leave requests (sick, annual, unpaid), approval workflow, leave balances
- **Loan Tracking:** Employee loans with installment deductions, early payment option
- **Payroll Runs:** Generate monthly payroll with automatic calculations:
  - Basic salary, overtime, allowances, bonuses
  - PAYE tax (progressive brackets per Ghana Revenue Authority)
  - SSNIT deductions (5.5% employee, 13% employer)
  - Loan installments, advances, other deductions
- **Payslips:** PDF payslips with detailed breakdown, accessible to employees
- **Payment Processing:** Mark payments complete, track payment methods (bank transfer, cash, mobile money)
- **Statutory Holidays:** Ghana public holidays pre-loaded, affects attendance calculations
- **Audit Logs:** Complete history of all payroll changes for compliance

**Ghana-Specific Compliance:**
- PAYE Tax: Progressive tax brackets (0%, 5%, 10%, 17.5%, 25%, 30%, 35%)
- SSNIT: Social Security contributions (5.5% employee, 13% employer)
- Minimum Wage: Configurable per Ghana labor regulations
- Working Days: Defaults to 26 days/month (excludes Sundays per Ghana labor law)

**Technical Details:**
- Backend: FastAPI with async SQLAlchemy + asyncpg
- Frontend: Next.js with Server-Side Rendering
- Database: PostgreSQL (shared), owns `payroll_*` tables
- Authentication: Separate JWT tokens, role-based access (admin, employee)

---

## Database Design

### Single Database, Multi-Tenant Tables

All three applications share one PostgreSQL database hosted on Neon:

```
DATABASE_URL=postgresql+asyncpg://neondb_owner:<password>@<host>.neon.tech/neondb?ssl=require
```

**Table Ownership:**
- **POS owns core tables** (no prefix): `products`, `product_variants`, `categories`, `brands`, `branches`, `branch_inventory`, `sales`, `sale_items`, `customers`, `users`, `roles`, `stock_transfers`, `purchase_orders`, `expenses`, `shifts`, `returns`, `audit_logs`
  
- **Website owns** (prefix `website_`): `website_users`, `website_orders`, `website_order_items`, `website_coupons`, `website_reviews`, `website_messages`, `website_settings`
  
- **Payroll owns** (prefix `payroll_`): `payroll_employees`, `payroll_attendance`, `payroll_leave_requests`, `payroll_loans`, `payroll_runs`, `payroll_payslips`, `payroll_settings`, `payroll_holidays`, `payroll_audit_logs`

### Cross-Application Data Flow

1. **POS → Website:**
   - Website reads `products`, `product_variants`, `branch_inventory`, `branches` for catalog
   - Only products with `is_published_to_website = true` appear online
   - Real-time stock levels: sum of `branch_inventory.quantity` across active branches

2. **Website → POS:**
   - Website creates orders in `website_orders` and `website_order_items`
   - POS admin views these orders in "Website Management" section
   - When POS marks order shipped, `payment_status` and `fulfillment_status` update
   - Stock deduction: POS deducts from `branch_inventory` and records in `allocations` JSON

3. **POS ↔ Payroll:**
   - Currently isolated (no direct data sharing)
   - Future: Link `payroll_employees` to `users` table for unified accounts
   - Expense tracking in POS could feed into payroll cost reporting

### Database Connection Strategy

**Shared `.env` Configuration:**
```bash
# Root .env file (shared by all three backends)
DATABASE_URL=postgresql+asyncpg://user:pass@host/db?ssl=require
```

**Per-Backend Configuration:**
- **POS:** Reads `.env` from project root (4 levels up from `POS/backend/app/core/config.py`)
  - Uses `POS_SECRET_KEY`, `POS_ACCESS_TOKEN_EXPIRE_MINUTES`
  - Supports dual mode: `POS_MODE=local` (SQLite) or `POS_MODE=cloud` (PostgreSQL)
  
- **Website:** Reads `.env` from project root (4 levels up)
  - Uses `WEBSITE_SECRET_KEY`, `WEBSITE_ACCESS_TOKEN_EXPIRE_MINUTES`
  - Synchronous SQLAlchemy engine (psycopg3) for catalog reads
  
- **Payroll:** Reads `.env` from project root (4 levels up)
  - Uses `PAYROLL_SECRET_KEY`, `PAYROLL_ACCESS_TOKEN_EXPIRE_MINUTES`
  - Async SQLAlchemy engine (asyncpg) for concurrent payroll processing

**Why asyncpg?**
- 3x faster than psycopg for async workloads
- Requires `postgresql+asyncpg://` in connection string
- SSL parameter: `ssl=require` (not `sslmode=require`)

---

## Offline-First POS

### Problem: Internet Outages Stop Sales

Traditional cloud-only POS systems fail completely during internet outages. In Ghana, where connectivity is unreliable, this means:
- Lost sales during outage (customers leave)
- No access to product information or pricing
- Cannot record transactions for later processing

### Solution: Local-First with Cloud Sync

**How It Works:**

1. **Local SQLite Database**
   - Each POS terminal has its own SQLite database: `POS\backend\data\mjpos_local.db`
   - All sales transactions write to SQLite first (< 10ms latency)
   - SQLite uses WAL (Write-Ahead Logging) mode for concurrent reads during writes

2. **Background Sync (Every 30 Seconds)**
   - Separate Python process polls local database for changes
   - Pushes new records (sales, expenses, shifts) to cloud PostgreSQL
   - Pulls down changes (products, prices, inventory) from cloud
   - Continues sales immediately if sync fails

3. **Automatic ID Allocation**
   - Each POS terminal claims a unique ID block from cloud on first start
   - Example: Terminal 1 gets IDs 1000-1999, Terminal 2 gets 2000-2999
   - Local transactions use IDs from allocated block → no collisions
   - Detailed in [POS/README-OFFLINE.md](POS/README-OFFLINE.md#id-allocation)

4. **Conflict Resolution**
   - Inventory uses optimistic locking: `expected_version` vs `current_version`
   - If versions mismatch, sync fails and alerts admin
   - Admin resolves conflicts in POS UI (accept local vs cloud)

5. **Automatic Backups**
   - SQLite database backed up to `POS\backend\data\backups\` every hour
   - Keeps last 7 days of backups
   - Protects against disk failure, ransomware, accidental deletion

**Technical Implementation:**

```python
# POS\backend\app\core\database.py

IS_LOCAL = settings.POS_MODE == "local"
ACTIVE_DATABASE_URL = settings.LOCAL_DATABASE_URL if IS_LOCAL else settings.DATABASE_URL

# Local mode
if IS_LOCAL:
    engine = create_engine("sqlite:///./data/mjpos_local.db")
    # Background sync task runs every 30 seconds
    asyncio.create_task(sync_loop())
else:
    # Cloud mode: direct PostgreSQL
    engine = create_engine(settings.DATABASE_URL)
```

**Desktop Launcher (`MJ POS.exe`):**
- C# tray application that starts Python backend + Node.js frontend silently
- Shows system tray icon for status monitoring
- One-click start/stop, no terminal windows visible
- Installed via `MJ-POS-Setup.exe` (Inno Setup installer)
- Portable: runs from any folder, no admin rights needed

**See [POS/README-OFFLINE.md](POS/README-OFFLINE.md) for complete offline architecture documentation.**

---

## Getting Started

### Prerequisites

- **Windows 10/11** (PowerShell 5.1+)
- **[uv](https://docs.astral.sh/uv/)** (Python package manager, 10-100x faster than pip)
- **Node.js 20+** (22 LTS recommended for Next.js 16)
- **PostgreSQL Database** (Neon free tier works, or any PostgreSQL 14+)
- **Git** (for cloning repository)

### 1. Clone Repository

```powershell
git clone https://github.com/yourusername/mj-electricals.git
cd mj-electricals
```

### 2. Install uv (Python Package Manager)

```powershell
# Using PowerShell (run as Administrator or add to user PATH)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

After installation, restart your terminal or run:
```powershell
refreshenv  # If using Chocolatey
```

Verify installation:
```powershell
uv --version  # Should show uv 0.5.x or higher
```

### 3. Configure Environment Variables

Create a single `.env` file at the project root:

```powershell
# Copy the template (create this manually based on the structure below)
New-Item -ItemType File -Path ".env"
```

Add the following to `.env`:

```bash
# ================================================================
# MJ Electricals - Shared Environment Configuration
# ================================================================

# ----------------------------------------------------------------
# Database Configuration (Shared PostgreSQL - Neon)
# ----------------------------------------------------------------
DATABASE_URL=postgresql+asyncpg://user:password@host.neon.tech/neondb?ssl=require

# ----------------------------------------------------------------
# General Settings
# ----------------------------------------------------------------
ENVIRONMENT=development

# ----------------------------------------------------------------
# POS Backend Configuration
# ----------------------------------------------------------------
POS_SECRET_KEY=<generate-with-secrets.token_urlsafe-48-chars>
POS_ACCESS_TOKEN_EXPIRE_MINUTES=480

# Cloudinary (Product Images)
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret

# POS Mode: "local" (offline-first SQLite) or "cloud" (direct PostgreSQL)
POS_MODE=local
LOCAL_DATABASE_URL=sqlite:///./data/mjpos_local.db

# ----------------------------------------------------------------
# Website Backend Configuration
# ----------------------------------------------------------------
WEBSITE_SECRET_KEY=<generate-different-secret-key>
WEBSITE_ACCESS_TOKEN_EXPIRE_MINUTES=480
ADMIN_API_KEY=<generate-admin-key>
WEBSITE_ADMIN_KEY=<same-as-admin-api-key>

# ----------------------------------------------------------------
# Payroll Backend Configuration
# ----------------------------------------------------------------
PAYROLL_SECRET_KEY=<generate-different-secret-key>
PAYROLL_ACCESS_TOKEN_EXPIRE_MINUTES=720
PAYROLL_ADMIN_USERNAME=admin
PAYROLL_ADMIN_PASSWORD=<change-this>

# Work Schedule
WORK_START_TIME=08:00
WORKING_DAYS_PER_MONTH=26

# ----------------------------------------------------------------
# Company Information
# ----------------------------------------------------------------
COMPANY_NAME=MJ Electricals Ghana Limited
COMPANY_TIN=
COMPANY_PHONE=
COMPANY_EMAIL=
COMPANY_ADDRESS=

# ----------------------------------------------------------------
# CORS Origins (for development) - JSON array format
# ----------------------------------------------------------------
CORS_ORIGINS=["http://localhost:3000","http://127.0.0.1:3000","http://localhost:3001","http://127.0.0.1:3001","http://localhost:3002","http://127.0.0.1:3002"]

# ----------------------------------------------------------------
# API URLs (for inter-service communication)
# ----------------------------------------------------------------
POS_API_URL=http://127.0.0.1:8000
WEBSITE_API_URL=http://127.0.0.1:8001
PAYROLL_API_URL=http://127.0.0.1:8002
```

**Generate secure secret keys:**

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Run this three times to generate unique keys for `POS_SECRET_KEY`, `WEBSITE_SECRET_KEY`, `PAYROLL_SECRET_KEY`.

### 4. Install Dependencies

Install Python dependencies for all three backends:

```powershell
# POS Backend
cd POS\backend
uv sync
cd ..\..

# Website Backend
cd Website\backend
uv sync
cd ..\..

# Payroll Backend
cd Payroll\backend
uv sync
cd ..\..
```

Install Node.js dependencies for all three frontends:

```powershell
# POS Frontend
cd POS\frontend
npm ci
cd ..\..

# Website Frontend
cd Website\frontend
npm ci
cd ..\..

# Payroll Frontend
cd Payroll\frontend
npm ci
cd ..\..
```

### 5. Build POS Desktop Launcher

```powershell
powershell -ExecutionPolicy Bypass -File POS\Launcher\build-launcher.ps1
```

This creates `POS\MJ POS.exe` (C# tray application).

### 6. Start All Services

```powershell
powershell -ExecutionPolicy Bypass -File Start-All.ps1
```

This script:
- Starts POS backend (port 8000), Website backend (8001), Payroll backend (8002)
- Starts POS frontend (port 3000), Website frontend (3001), Payroll frontend (3002)
- Each service opens in its own PowerShell window for log visibility
- Skips services that are already running (idempotent)

**First run:** Next.js builds each frontend for production (2-3 minutes per app). Subsequent starts are fast.

### 7. Access Applications

| Application | URL | Default Credentials |
|------------|-----|-------------------|
| **POS** | http://localhost:3000 | (Create user on first run) |
| **Website** | http://localhost:3001 | (Registration open to customers) |
| **Payroll** | http://localhost:3002 | admin / (from `PAYROLL_ADMIN_PASSWORD`) |

**API Documentation (Development Mode):**
- POS API: http://127.0.0.1:8000/docs
- Website API: http://127.0.0.1:8001/docs
- Payroll API: http://127.0.0.1:8002/docs

### 8. Stop All Services

```powershell
powershell -ExecutionPolicy Bypass -File Stop-All.ps1
```

---

## Deployment

### POS Deployment (In-Store Terminals)

1. **Build Installer:**
   ```powershell
   powershell -ExecutionPolicy Bypass -File POS\installer\build-installer.ps1
   ```

2. **Distribute `MJ-POS-Setup.exe`:**
   - Installer includes Python runtime, Node.js, all dependencies
   - No admin rights required
   - Installs to `%LOCALAPPDATA%\MJPOS\`
   - Creates desktop shortcut

3. **First Launch:**
   - Terminal connects to cloud database
   - Downloads initial product/inventory data
   - Allocates unique ID block
   - Ready to sell offline

**Security Note:** Installer contains restricted database credentials (`mjpos_till` role) with limited permissions (POS tables only, no payroll or customer personal data).

### Website Deployment (Public Hosting)

**Recommended Stack:**
- Frontend: Vercel (Next.js optimized) or Netlify
- Backend: Railway, Render, or Fly.io (supports long-running processes)
- Database: Neon (already hosted)

**Environment Variables for Production:**
```bash
ENVIRONMENT=production
DATABASE_URL=postgresql+asyncpg://...?ssl=require
WEBSITE_SECRET_KEY=<strong-secret>
CORS_ORIGINS=["https://yourdomain.com"]
```

**Backend Deployment:**
```bash
# Railway example
railway up
```

**Frontend Deployment:**
```bash
# Vercel example
cd Website/frontend
vercel --prod
```

### Payroll Deployment (Internal Access)

**Recommended:** Host on internal network or VPN-protected server.

- **Internal Server:** Windows Server 2019+, IIS + reverse proxy to Uvicorn
- **Cloud (if needed):** Railway/Render with IP whitelist
- **Database:** Same Neon database (isolate with `payroll_*` table permissions)

---

## Security

### Authentication & Authorization

1. **Separate JWT Tokens Per App:**
   - Each backend signs JWTs with its own `SECRET_KEY`
   - Tokens are not interchangeable (POS token won't work on Website)
   - Tokens stored in browser `localStorage`, sent as `Authorization: Bearer <token>`

2. **Password Security:**
   - bcrypt hashing with cost factor 12
   - Login lockout after 5 failed attempts (15 minute lockout)
   - Password reset tokens (SHA-256 hash, 1 hour expiration)

3. **Role-Based Access Control (POS):**
   - Roles: `admin`, `manager`, `cashier`
   - Permissions enforced at API level + UI level
   - Audit logs track all sensitive operations

4. **API Key Authentication (POS ↔ Website Admin):**
   - `ADMIN_API_KEY` / `WEBSITE_ADMIN_KEY` for server-to-server calls
   - Never exposed to browser
   - Used for POS to manage website orders/settings

### Database Security

1. **Restricted Till Role:**
   ```sql
   CREATE ROLE mjpos_till WITH LOGIN PASSWORD '...';
   GRANT SELECT, INSERT, UPDATE ON products, product_variants, branch_inventory, 
         branches, sales, sale_items, customers, shifts, expenses TO mjpos_till;
   REVOKE ALL ON payroll_*, website_users, website_orders FROM mjpos_till;
   ```

2. **Connection Pooling:**
   - SQLAlchemy pool: 10 connections, 20 max overflow
   - Neon automatically scales compute based on connection count
   - `pool_pre_ping=True` to handle Neon's auto-pause

3. **SSL Enforcement:**
   - All connections require `ssl=require` parameter
   - Neon rejects unencrypted connections

### Secrets Management

- **Local Development:** `.env` files (git-ignored)
- **Production:** Environment variables set in hosting platform
- **POS Installer:** Encrypted credentials in `POS\installer\secrets\` (git-ignored)

**Never commit:**
- `.env` files
- Database passwords
- API keys (Cloudinary, payment gateways)
- JWT secret keys

---

## Repository Structure

```
MJ Electricals/
├── .env                        # Shared environment config (git-ignored)
├── .gitignore                  # Excludes .env, secrets, build artifacts
├── README.md                   # This file
├── Start-All.ps1               # Start all services
├── Stop-All.ps1                # Stop all services
│
├── POS/                        # Point of Sale Application
│   ├── backend/
│   │   ├── app/
│   │   │   ├── core/           # Config, database, cache, auth
│   │   │   ├── models/         # SQLAlchemy models
│   │   │   ├── routers/        # FastAPI route handlers
│   │   │   ├── schemas/        # Pydantic request/response models
│   │   │   ├── services/       # Business logic
│   │   │   └── main.py         # FastAPI app entry point
│   │   ├── data/               # SQLite database (local mode)
│   │   │   └── backups/        # Automatic backups
│   │   ├── pyproject.toml      # Python dependencies (uv)
│   │   └── .venv/              # Virtual environment (uv managed)
│   │
│   ├── frontend/
│   │   ├── app/                # Next.js App Router pages
│   │   ├── components/         # React components
│   │   ├── lib/                # API client, utilities
│   │   ├── public/             # Static assets
│   │   ├── package.json        # Node dependencies
│   │   └── .next/              # Next.js build output
│   │
│   ├── Launcher/               # Desktop launcher (C#)
│   │   ├── Launcher.cs         # Tray app logic
│   │   └── build-launcher.ps1  # Build script
│   │
│   ├── installer/              # POS installer builder
│   │   ├── build-installer.ps1 # Creates MJ-POS-Setup.exe
│   │   ├── MJPOS.iss           # Inno Setup script
│   │   └── secrets/            # DB credentials (git-ignored)
│   │
│   ├── MJ POS.exe              # Launcher executable
│   └── README-OFFLINE.md       # Offline architecture docs
│
├── Website/                    # E-Commerce Application
│   ├── backend/
│   │   ├── app/
│   │   │   ├── core/           # Config, database, cache
│   │   │   ├── models/         # SQLAlchemy models (website_*)
│   │   │   ├── routers/        # API endpoints
│   │   │   │   ├── catalog.py  # Product browsing
│   │   │   │   ├── checkout.py # Order placement
│   │   │   │   ├── auth.py     # User login/register
│   │   │   │   └── admin.py    # POS admin API
│   │   │   ├── services/       # Business logic
│   │   │   └── main.py
│   │   └── pyproject.toml
│   │
│   └── frontend/
│       ├── app/
│       │   ├── (pages)/        # Public pages
│       │   ├── account/        # User account pages
│       │   └── products/       # Product detail pages
│       ├── components/
│       └── package.json
│
├── Payroll/                    # Payroll & Attendance Application
│   ├── backend/
│   │   ├── app/
│   │   │   ├── core/           # Config, database, statutory calcs
│   │   │   ├── models/         # SQLAlchemy models (payroll_*)
│   │   │   ├── routers/        # API endpoints
│   │   │   │   ├── auth.py     # Employee/admin login
│   │   │   │   ├── attendance.py # Clock in/out, attendance records
│   │   │   │   ├── payroll.py  # Payroll runs, payslips
│   │   │   │   ├── employees.py # Employee CRUD
│   │   │   │   ├── leave.py    # Leave requests
│   │   │   │   ├── loans.py    # Employee loans
│   │   │   │   └── worker.py   # Employee self-service API
│   │   │   ├── services/       # Payroll calculations, tax logic
│   │   │   └── main.py
│   │   └── pyproject.toml
│   │
│   └── frontend/
│       ├── app/
│       │   ├── admin/          # Admin pages (HR, payroll)
│       │   └── employee/       # Employee dashboard
│       ├── components/
│       └── package.json
│
└── logs/                       # Service logs (created at runtime)
    ├── pos-backend.out.log
    ├── website-backend.out.log
    └── payroll-backend.out.log
```

---

## License

**Proprietary Software**

© 2024-2025 MJ Electricals Ghana Limited. All rights reserved.

This software and associated documentation files (the "Software") are proprietary and confidential. Unauthorized copying, modification, distribution, or use of this Software, via any medium, is strictly prohibited without explicit written permission from MJ Electricals Ghana Limited.

---

## Support

For technical support or questions:
- **Internal:** Contact IT Department
- **Development Issues:** Create an issue in this repository (if internal Git server)

## Changelog

**v2.0.0** (December 2024)
- Migrated all backends from pip to uv for 10x faster dependency resolution
- Consolidated three separate `.env` files into single root `.env`
- Migrated Payroll backend to async SQLAlchemy with asyncpg
- Implemented async endpoints for Payroll auth (login, SSO, password change)
- Added debug logging for database connection troubleshooting
- Changed terminal output from log files to live PowerShell windows

**v1.0.0** (Initial Release)
- Three integrated applications: POS, Website, Payroll
- Offline-first POS with SQLite + background sync
- E-commerce platform with real-time POS integration
- Ghana-compliant payroll with PAYE/SSNIT calculations
- Desktop installer for POS terminals
