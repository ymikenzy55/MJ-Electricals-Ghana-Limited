# MJ Electricals Ghana Limited - Business Management System

Complete business management solution with POS, Website, and Payroll systems.

## 🎯 Systems Overview

### 1. Point of Sale (POS)
- **Location**: `POS/`
- **Purpose**: In-store sales management
- **Features**:
  - Offline-capable (works without internet)
  - Multi-branch support
  - Inventory management
  - Sales tracking & reporting
  - Desktop app available for download
- **Ports**: Frontend `3000`, Backend `8000`

### 2. Website
- **Location**: `Website/`
- **Purpose**: E-commerce platform
- **Features**:
  - Public product catalog
  - Customer orders
  - Admin portal for product management
  - Integration with POS inventory
- **Ports**: Frontend `3001`, Backend `8001`

### 3. Payroll
- **Location**: `Payroll/`
- **Purpose**: Employee management
- **Features**:
  - Employee records
  - Attendance tracking
  - Payroll calculations
  - Leave management
- **Ports**: Frontend `3002`, Backend `8002`

## 🚀 Quick Start

### Prerequisites
- **Backend**: Python 3.11+, uv
- **Frontend**: Node.js 18+, npm
- **Database**: PostgreSQL

### 1. Environment Setup

Create `.env` in project root:
```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/mj_electricals

# Secrets (generate random strings)
POS_SECRET_KEY=your-secret-key-here
WEBSITE_SECRET_KEY=your-secret-key-here
PAYROLL_SECRET_KEY=your-secret-key-here

# Optional: Cloudinary for image uploads
CLOUDINARY_CLOUD_NAME=
CLOUDINARY_API_KEY=
CLOUDINARY_API_SECRET=
```

### 2. Install Dependencies

**Backends:**
```bash
cd POS/backend && uv sync
cd Website/backend && uv sync
cd Payroll/backend && uv sync
```

**Frontends:**
```bash
cd POS/frontend && npm install
cd Website/frontend && npm install
cd Payroll/frontend && npm install
```

### 3. Run Database Migrations

```bash
cd POS/backend
uv run alembic upgrade head
```

### 4. Start All Servers

**Option A: Use PowerShell Script (Windows)**
```powershell
.\start-all-servers.ps1
```

**Option B: Manual Start**
```bash
# In separate terminals:
cd POS/backend && uv run uvicorn app.main:app --port 8000
cd Website/backend && uv run uvicorn app.main:app --port 8001
cd Payroll/backend && uv run uvicorn app.main:app --port 8002

cd POS/frontend && npm run dev
cd Website/frontend && npm run dev -- -p 3001
cd Payroll/frontend && npm run dev -- -p 3002
```

### 5. Access Systems

- **POS**: http://localhost:3000
- **Website**: http://localhost:3001
- **Payroll**: http://localhost:3002

## 📦 Desktop App

### For End Users
1. Visit http://localhost:3000/login
2. After login, click "Download Now"
3. Run the downloaded `MJ-POS-Setup.exe`
4. Works offline with automatic cloud sync

### For Developers
See `POS/desktop-app/README.md` for building the desktop installer.

## 🌐 Deployment

### Backend (Render)
1. Push each backend to separate GitHub repo
2. Create PostgreSQL database on Render
3. Deploy as Web Service with:
   ```bash
   Build: pip install uv && uv pip install --system -r requirements.txt
   Start: uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```
4. Set environment variables (DATABASE_URL, SECRET_KEY, etc.)
5. Run migrations: `alembic upgrade head`

### Frontend (Vercel)
1. Push each frontend to separate GitHub repo
2. Import project in Vercel
3. Set `NEXT_PUBLIC_API_URL` to your Render backend URL
4. Deploy (auto-detects Next.js)
5. Update CORS in backend with Vercel URL

**Files provided**: `render.yaml`, `vercel.json`, `requirements.txt`

## 📁 Project Structure

```
MJ Electricals/
├── POS/
│   ├── backend/          # FastAPI backend
│   ├── frontend/         # Next.js frontend
│   └── desktop-app/      # Electron desktop app
├── Website/
│   ├── backend/          # FastAPI backend
│   └── frontend/         # Next.js frontend
├── Payroll/
│   ├── backend/          # FastAPI backend
│   └── frontend/         # Next.js frontend
├── .env                  # Shared environment variables
├── .gitignore           # Git ignore rules
├── DEPLOYMENT.md        # Deployment guide
└── start-all-servers.ps1 # Quick start script
```

## 🔑 Default Login

After running migrations, create an admin user:

```bash
cd POS/backend
uv run python -c "
from app.core.database import SessionLocal
from app.models import User, Role
from sqlalchemy import select
import bcrypt

db = SessionLocal()
admin_role = db.execute(select(Role).where(Role.name == 'Administrator')).scalar_one()
hashed = bcrypt.hashpw('admin123'.encode(), bcrypt.gensalt()).decode()

user = User(
    username='admin',
    password_hash=hashed,
    email='admin@mjelectricals.com',
    role_id=admin_role.id,
    branch_id=None,
    is_active=True
)
db.add(user)
db.commit()
print('Admin user created: username=admin, password=admin123')
"
```

**⚠️ Change the password immediately after first login!**

## 🛠️ Development

### Running Tests
```bash
cd POS/backend
uv run pytest
```

### Database Migrations
```bash
cd POS/backend
uv run alembic revision --autogenerate -m "description"
uv run alembic upgrade head
```

### Code Quality
```bash
# Format code
ruff format .

# Lint
ruff check .
```

## 🔄 Auto-Updates

**Desktop App Auto-Update Flow:**
1. Users download desktop app (bundles backend .exe)
2. Frontend runs on Vercel (always latest)
3. When you update:
   - Frontend: Push to GitHub → Auto-deploys → Users get on refresh
   - Backend: Rebuild desktop app or update Render backend

## 📊 Features

### POS System
- ✅ Offline-first architecture
- ✅ Real-time inventory sync
- ✅ Multi-branch support
- ✅ Role-based permissions
- ✅ Sales reports & analytics
- ✅ Product management
- ✅ Customer management
- ✅ Receipt printing
- ✅ Cash drawer/shifts management

### Website
- ✅ Public product catalog
- ✅ Shopping cart
- ✅ Customer orders
- ✅ Admin product management
- ✅ Category management
- ✅ Image uploads (Cloudinary)
- ✅ Responsive design

### Payroll
- ✅ Employee management
- ✅ Attendance tracking (GPS)
- ✅ Payroll calculations
- ✅ Leave management
- ✅ SSNIT & PAYE calculations
- ✅ Payslip generation
- ✅ Reports & analytics

## 🤝 Support

For issues or questions:
- Check [DEPLOYMENT.md](./DEPLOYMENT.md) for deployment help
- Review backend logs in Render dashboard
- Check browser console for frontend errors

## 📝 License

Proprietary - MJ Electricals Ghana Limited

---

**Built with ❤️ for MJ Electricals Ghana Limited**
