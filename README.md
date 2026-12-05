# Farmers Productive Cooperative Tracker

## CSE3101 Semester Project

A Django-based, database-driven web application for managing the operations of an agricultural farmers' cooperative.

### Group Members
- Saswat Mishra
- Suchitra Patil
- Micah Gobardhan
- Jon Ramsingh

## 1. Project Overview

The Farmers Productive Cooperative Tracker provides a centralised system for managing farmers, agricultural produce, deliveries, sales and inventory.

The application helps cooperative administrators and staff maintain organised records, monitor available stock, track transactions and generate operational reports.

## 2. Technologies Used

- Python
- Django 6.1.3
- PostgreSQL
- HTML and Django Templates
- python-dotenv
- Django Authentication and Authorisation
- Git and GitHub

## 3. Application Architecture

The application follows Django's Model-Template-View architecture.

- **Models:** Define database entities and relationships.
- **Views:** Process requests and implement application logic.
- **Templates:** Present information and forms to users.
- **Forms:** Validate submitted data.
- **Middleware:** Supports authentication, sessions and security.
- **PostgreSQL:** Stores persistent application data.

The application uses server-side validation and role-based access control.

## 4. Main Features

### 4.1 Account Management
- Farmer account registration.
- User login and logout.
- Authenticated account profile.
- Custom user model with four roles.
- Password validation using Django's built-in validators.

Public registration automatically assigns the Farmer role and prevents users from registering themselves as administrators or staff.

### 4.2 Farmer Management
- Register and list farmers.
- Search and filter farmer records.
- View individual farmer details.
- Update farmer information.
- Activate and deactivate farmer records.
- Delete eligible farmer records.
- Link farmer records to login accounts.

### 4.3 Crop Management
- Add and view agricultural produce types.
- Update crop information and unit prices.
- Search and filter crops.
- Activate and deactivate crops.
- View available stock and related delivery and sales information.

### 4.4 Sales Management
- Record sales transactions.
- View sales lists and individual transactions.
- Search sales by crop or buyer.
- Update eligible sales.
- Delete sales with confirmation.
- Calculate transaction totals.

### 4.5 Delivery Management
- Record deliveries from registered farmers.
- View and filter delivery records.
- Filter by farmer, crop and date range.
- View delivery records associated with individual farmers.
- Edit eligible delivery records.
- Delete eligible delivery records with confirmation.

### 4.6 Inventory Management
- View current stock by crop.
- Record stock movements into and out of inventory.
- View stock movement history.
- Edit eligible inventory records.
- Delete eligible records with confirmation.
- Validate stock availability before accepting changes.

### 4.7 Reports

The application provides three operational reports:

1. **Monthly delivery report:** Delivery quantities, transaction counts and values by produce type for a selected month.
2. **Farmer delivery report:** Delivery activity and totals for each farmer within a selected date range.
3. **Stock report:** Delivered quantities, sales, stock adjustments and available stock.

## 5. User Roles and Permissions

The application defines four user roles.

### Administrator
- Manage farmer and crop records.
- View and manage sales.
- View operational reports.
- Record, edit and delete delivery and stock movement records.
- Access administrative functionality.

### Cooperative Manager
- View, register, edit and manage farmer records.
- Manage crop records.
- View and record sales.
- Edit sales.
- View operational reports.
- View delivery and inventory information.

### Staff Member
- View and register farmers.
- Edit and deactivate farmers they registered.
- View crops.
- Record sales and edit sales they recorded.
- Record deliveries and stock movements.
- Edit their own recorded delivery and stock movement records.
- View stock and movement information.

### Farmer
- Register and access a farmer account.
- View their own linked farmer record.
- View their own delivery history.
- Access their account profile.

Permissions are enforced by server-side views and are not based solely on navigation visibility.

## 6. Business Rules and Data Integrity

The application implements the following business rules:

- Public farmer registration automatically assigns the Farmer role.
- Staff members cannot edit farmer records registered by other staff members.
- Staff members cannot delete farmer records.
- Farmers can access only their own linked delivery records.
- Only administrators and managers can manage crop records.
- Staff members can edit only sales they recorded.
- Only administrators and managers can delete sales or access reports.
- Only administrators can delete delivery and stock movement records.
- Farmers and crops referenced by protected transaction records cannot be deleted.
- Stock availability is calculated using deliveries, sales and stock adjustments.
- Transactions that would worsen an insufficient stock balance are rejected.
- Inventory changes use database transactions and row locking to help preserve data consistency.

## 7. Database

PostgreSQL is used as the database engine, as required by the project specification.

The main application entities include:

- User
- Farmer
- Crop
- Delivery
- Sale
- StockMovement

Foreign-key relationships associate transactions with farmers, crops and the users who recorded them.

## 8. Project Setup

### 8.1 Prerequisites

Install the following before setting up the project:

- Python
- PostgreSQL
- Git
- pip

### 8.2 Clone the Repository

```bash
git clone https://github.com/saswatsugaccount/CSE3101-Group-2-Project.git
cd CSE3101-Group-2-Project
```

### 8.3 Create and Activate a Virtual Environment

On Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 8.4 Install Dependencies

```bash
pip install -r requirements.txt
```

### 8.5 Configure Environment Variables

Create a local `.env` file using `.env.example` as a reference.

Configure the following variables with the appropriate local values:

```env
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=coop_tracker
DB_USER=your_postgresql_username
DB_PASSWORD=your_postgresql_password
DB_HOST=localhost
DB_PORT=5432
```

Do not commit the `.env` file or share database passwords.

### 8.6 Create the PostgreSQL Database

Create a PostgreSQL database named:

```sql
CREATE DATABASE coop_tracker;
```

Ensure that the database credentials in `.env` have permission to access this database.

### 8.7 Apply Database Migrations

```bash
python manage.py migrate
```

### 8.8 Create an Administrator Account

```bash
python manage.py createsuperuser
```

Follow the prompts to create the account.

### 8.9 Run the Development Server

```bash
python manage.py runserver
```

Open the following address in a browser:

```text
http://127.0.0.1:8000/
```

## 9. Testing and Verification

The integrated project was checked using Django's system checks, migration checks and automated tests.

### Verification Results

- Django system check: No issues identified.
- Migration check: No changes detected.
- Automated tests: 21 tests passed.
- Account and authentication tests: 12 passed.
- Inventory tests: 9 passed.

The automated tests cover account functionality, role permissions, farmer registration, inventory operations, stock validation and related application behaviour.

These results describe the checks performed during development; additional browser, device and end-to-end testing should also be documented where performed.

## 10. Project Structure

The repository is organised into the following main directories and files:

```text
CSE3101-Group-2-Project/
â”‚
â”œâ”€â”€ accounts/
â”‚   â”œâ”€â”€ migrations/
â”‚   â”œâ”€â”€ forms.py
â”‚   â”œâ”€â”€ models.py
â”‚   â”œâ”€â”€ tests.py
â”‚   â”œâ”€â”€ urls.py
â”‚   â””â”€â”€ views.py
â”‚
â”œâ”€â”€ config/
â”‚   â”œâ”€â”€ settings.py
â”‚   â””â”€â”€ urls.py
â”‚
â”œâ”€â”€ coop/
â”‚   â”œâ”€â”€ migrations/
â”‚   â”œâ”€â”€ inventory_permissions.py
â”‚   â”œâ”€â”€ inventory_services.py
â”‚   â”œâ”€â”€ inventory_urls.py
â”‚   â”œâ”€â”€ inventory_views.py
â”‚   â”œâ”€â”€ farmer_views.py
â”‚   â”œâ”€â”€ models.py
â”‚   â”œâ”€â”€ tests.py
â”‚   â””â”€â”€ views.py
â”‚
â”œâ”€â”€ templates/
â”‚
â”œâ”€â”€ .env.example
â”œâ”€â”€ .gitignore
â”œâ”€â”€ manage.py
â”œâ”€â”€ requirements.txt
â””â”€â”€ README.md
```

### Main Components

- `accounts/`: User accounts, registration, authentication and role management.
- `config/`: Django project settings and root URL configuration.
- `coop/`: Farmer, crop, sales, delivery, inventory and reporting functionality.
- `templates/`: HTML templates used to display application pages.
- `requirements.txt`: Python package dependencies.
- `.env.example`: Example environment variable configuration.
- `manage.py`: Django command-line utility.

## 11. Security and Deployment Considerations

The application uses Django's authentication system and server-side permission checks to restrict access to protected operations.

Additional deployment considerations include:

- Use a secure, unique Django secret key.
- Set `DEBUG=False` in production.
- Configure `ALLOWED_HOSTS` for the deployment environment.
- Keep database credentials in environment variables.
- Use HTTPS for deployed applications.
- Restrict database permissions to the applicationâ€™s requirements.
- Do not expose `.env` files or passwords in the Git repository.

The Django development server is intended for local development and testing, not production hosting.

## 12. Repository

**GitHub Repository:**
https://github.com/saswatsugaccount/CSE3101-Group-2-Project

---

*Developed as a group project for CSE3101 at the University of Guyana.*
