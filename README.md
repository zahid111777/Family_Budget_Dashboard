# Family Budget Dashboard

A comprehensive full-stack application for managing family budgets, tracking transactions, analyzing spending patterns, and planning financial goals.

## 🎯 Project Overview

Family Budget Dashboard is a modern, feature-rich financial management application that helps families:
- Track income and expenses
- Create and monitor budgets
- Manage recurring bills and savings goals
- Analyze spending patterns with AI-powered insights
- Import transactions from CSV files
- Generate financial reports and forecasts
- Manage multiple user accounts with role-based access

## 📋 Features

- **User Management**: Authentication, authorization, and role-based access control (Admin, User)
- **Budget Management**: Create budgets by category, track spending against budgets
- **Transaction Tracking**: Record and categorize income and expenses
- **Bill Management**: Manage recurring bills and payment schedules
- **Savings Goals**: Set and monitor savings objectives
- **Analytics**: Comprehensive spending analysis and trend visualization
- **AI Insights**: LLM-powered financial insights and anomaly detection
- **Data Import**: CSV import for bulk transaction uploads
- **Encryption**: Secure data storage with encryption services
- **Multi-Provider LLM Support**: Integration with OpenAI, Anthropic, Groq, and OpenRouter

## 🏗️ Architecture

### Tech Stack

**Backend:**
- Python 3.11+
- FastAPI
- SQLAlchemy ORM
- PostgreSQL/SQLite database
- Pydantic for data validation

**Frontend:**
- Next.js 14+
- TypeScript
- React 18+
- Tailwind CSS
- UI Components (shadcn/ui)

## 📁 Project Structure

```
Family_Budget_Dashboard/
├── backend/                    # Python FastAPI backend
│   ├── models/                # SQLAlchemy database models
│   │   ├── user.py
│   │   ├── transaction.py
│   │   ├── budget.py
│   │   ├── category.py
│   │   ├── recurring_bill.py
│   │   └── savings_goal.py
│   ├── routers/               # API route handlers
│   │   ├── auth.py
│   │   ├── transactions.py
│   │   ├── budgets.py
│   │   ├── categories.py
│   │   ├── bills.py
│   │   ├── savings.py
│   │   ├── analytics.py
│   │   ├── insights.py
│   │   ├── export.py
│   │   ├── settings.py
│   │   └── admin.py
│   ├── schemas/               # Pydantic request/response schemas
│   ├── services/              # Business logic services
│   │   ├── auth_service.py
│   │   ├── llm_service.py    # AI insights
│   │   ├── budget_analytics_service.py
│   │   ├── forecast_service.py
│   │   ├── anomaly_service.py
│   │   ├── categorization_service.py
│   │   ├── csv_import_service.py
│   │   └── encryption_service.py
│   ├── main.py               # FastAPI app entry point
│   ├── database.py           # Database configuration
│   ├── requirements.txt       # Python dependencies
│   └── seed_data.py          # Database seed script
│
├── frontend/                  # Next.js TypeScript frontend
│   ├── app/                  # Next.js app directory
│   │   ├── (auth)/           # Authentication pages
│   │   │   ├── login/
│   │   │   └── register/
│   │   ├── dashboard/        # Main dashboard and pages
│   │   │   ├── transactions/
│   │   │   ├── budgets/
│   │   │   ├── bills/
│   │   │   ├── savings/
│   │   │   ├── analytics/
│   │   │   ├── insights/
│   │   │   ├── import/
│   │   │   ├── settings/
│   │   │   └── admin/
│   │   ├── layout.tsx        # Root layout
│   │   └── page.tsx          # Home page
│   ├── components/           # Reusable React components
│   │   ├── ui/              # UI component library
│   │   ├── Navbar.tsx
│   │   ├── Sidebar.tsx
│   │   └── RoleGuard.tsx
│   ├── hooks/               # Custom React hooks
│   │   ├── useAuth.ts
│   │   ├── useTransactions.ts
│   │   └── useAnalytics.ts
│   ├── lib/                 # Utility functions
│   │   ├── api.ts          # API client
│   │   ├── auth.ts         # Auth utilities
│   │   └── utils.ts        # General utilities
│   ├── public/              # Static files
│   ├── package.json         # Node.js dependencies
│   ├── tsconfig.json        # TypeScript configuration
│   ├── next.config.ts       # Next.js configuration
│   └── postcss.config.mjs   # PostCSS configuration
│
├── README.md                # This file
├── code_explainer.md        # Code documentation
└── Family_Budget_Dashboard_Copilot_Prompt_Version2.md
```

## 🚀 Getting Started

### Prerequisites
- Python 3.11 or higher
- Node.js 18 or higher
- npm or yarn package manager
- PostgreSQL (or SQLite for development)

### Backend Setup

1. **Navigate to backend folder:**
   ```bash
   cd backend
   ```

2. **Create and activate virtual environment:**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   Create a `.env` file in the backend folder with:
   ```
   DATABASE_URL=sqlite:///./budget.db
   SECRET_KEY=your-secret-key-here
   ALGORITHM=HS256
   # LLM Provider settings (choose one)
   OPENAI_API_KEY=your-key
   # or
   GROQ_API_KEY=your-key
   # or other providers...
   ```

5. **Initialize database:**
   ```bash
   python seed_data.py
   ```

6. **Run the backend server:**
   ```bash
   uvicorn main:app --reload
   ```
   Backend will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend folder:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   # or
   yarn install
   ```

3. **Set up environment variables:**
   Create a `.env.local` file:
   ```
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

4. **Run the development server:**
   ```bash
   npm run dev
   # or
   yarn dev
   ```
   Frontend will be available at `http://localhost:3000`

## 📚 API Documentation

Once the backend is running, interactive API documentation is available at:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Key API Endpoints

- **Auth**: `/api/auth/*` - User authentication and authorization
- **Transactions**: `/api/transactions/*` - Transaction CRUD operations
- **Budgets**: `/api/budgets/*` - Budget management
- **Categories**: `/api/categories/*` - Category management
- **Bills**: `/api/bills/*` - Recurring bill management
- **Savings**: `/api/savings/*` - Savings goals
- **Analytics**: `/api/analytics/*` - Financial analytics
- **Insights**: `/api/insights/*` - AI-powered insights
- **Export**: `/api/export/*` - Report generation
- **Admin**: `/api/admin/*` - Administrative functions

## 🔑 Key Features Explained

### Authentication & Authorization
- JWT-based authentication
- Role-based access control (Admin, User)
- Secure password hashing

### LLM Integration
Supports multiple LLM providers for AI insights:
- OpenAI GPT models
- Anthropic Claude
- Groq API
- OpenRouter

### Analytics Engine
- Spending trend analysis
- Budget vs. actual comparison
- Category-wise breakdown
- Time-series forecasting
- Anomaly detection

### Data Import
- CSV import for bulk transactions
- Automatic categorization
- Data validation and error handling

## 🔒 Security Features

- Password encryption with bcrypt
- JWT token-based authentication
- Role-based access control
- Data encryption for sensitive fields
- CORS configuration
- Request validation

## 📖 Additional Documentation

- [Code Explainer](./code_explainer.md) - Detailed code documentation
- [Frontend README](./frontend/README.md) - Frontend-specific documentation
- [Copilot Prompt](./Family_Budget_Dashboard_Copilot_Prompt_Version2.md) - AI assistant prompts

## 🛠️ Development

### Running Tests

**Backend:**
```bash
cd backend
python -m pytest
# or run specific test files
python test_api.py
python test_register.py
```

**Frontend:**
```bash
cd frontend
npm run test
```

### Building for Production

**Backend:**
```bash
cd backend
# Create requirements lock file
pip freeze > requirements-lock.txt
```

**Frontend:**
```bash
cd frontend
npm run build
npm run start
```

## 📊 Database Schema

The application uses SQLAlchemy ORM with models for:
- **Users** - User accounts with roles
- **Transactions** - Income/expense records
- **Budgets** - Budget allocations by category
- **Categories** - Transaction categories
- **Recurring Bills** - Scheduled bills
- **Savings Goals** - Savings targets
- **Relationships** - Proper foreign keys and cascading

## 🤝 Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## 📄 License

This project is proprietary and confidential.

## 🆘 Support

For issues or questions:
1. Check the [Code Explainer](./code_explainer.md)
2. Review API documentation at `/docs`
3. Check backend and frontend logs
4. Review test files for usage examples

## 🎓 Learning Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [React Documentation](https://react.dev/)
- [TypeScript Documentation](https://www.typescriptlang.org/docs/)
