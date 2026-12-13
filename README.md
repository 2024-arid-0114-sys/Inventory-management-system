# Inventory Management System — Python GUI

A Python Tkinter desktop application connected to Microsoft SQL Server. The GUI includes:

- Login
- Dashboard navigation
- Products: add using `AddProduct` stored procedure, search, update price through `UpdateProductPrice`, adjust quantity through `AdjustProductQuantity`, delete
- Suppliers: add using `AddSupplier`, search, delete
- Orders & Stock: create purchase/sales orders, add order details, receive purchase stock, complete sales orders
- Inventory report and reorder list using SQL functions

## Setup

1. Install Python 3.10+.
2. Install the Microsoft SQL Server ODBC driver (ODBC Driver 17 or 18).
3. Open SQL Server Management Studio (SSMS) and run `Database.sql`. It creates `InventoryDB`, its tables, stored procedures/functions and sample records.
4. Edit `config.py` and set `SERVER` to your SQL Server instance. Common values: `r'.\\SQLEXPRESS'`, `r'localhost'`, or `r'(localdb)\\MSSQLLocalDB'`. Keep Windows authentication enabled if using your Windows login. Otherwise set `USE_WINDOWS_AUTH=False` and enter SQL username/password.
5. In this project folder, run in terminal:
   ```
   python -m pip install -r requirements.txt
   python main.py
   ```

## Demo login
- Username: `admin01`
- Password: `pass001`

## Important
This is a student project starter. Test it with your SQL Server installation before submission. Database constraints can reject operations (for example, deleting products/suppliers referenced by orders). `Database.sql` is included from the prior project and has demo credentials stored as plain text; do not use this authentication pattern for a real business application. If the database already exists, running the script drops/recreates its tables—back up your data first.
