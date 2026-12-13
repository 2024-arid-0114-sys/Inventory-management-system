import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import db

APP_TITLE = 'Inventory Management System'

class InventoryApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry('1080x680')
        self.minsize(900, 580)
        self.current_user_id = None
        self.current_username = None
        self.container = ttk.Frame(self, padding=14)
        self.container.pack(fill='both', expand=True)
        self.login_screen()

    def clear(self):
        for child in self.container.winfo_children():
            child.destroy()

    def login_screen(self):
        self.clear()
        panel = ttk.Frame(self.container, padding=40)
        panel.place(relx=.5, rely=.5, anchor='center')
        ttk.Label(panel, text='Inventory Management System', font=('Segoe UI', 22, 'bold')).grid(row=0,column=0,columnspan=2,pady=(0,20))
        ttk.Label(panel, text='Username').grid(row=1,column=0,sticky='e',padx=8,pady=7)
        user = ttk.Entry(panel,width=32); user.grid(row=1,column=1,pady=7)
        ttk.Label(panel, text='Password').grid(row=2,column=0,sticky='e',padx=8,pady=7)
        pw = ttk.Entry(panel,width=32,show='*'); pw.grid(row=2,column=1,pady=7)
        def login():
            try:
                rows,_ = db.query("SELECT userid, username FROM dbo.[user] WHERE username=? AND [password]=?",(user.get().strip(),pw.get()))
                if rows:
                    self.current_user_id, self.current_username = rows[0][0], rows[0][1]
                    self.dashboard()
                else: messagebox.showerror('Login failed','Invalid username or password.')
            except Exception as e: messagebox.showerror('Database connection',str(e))
        ttk.Button(panel,text='Login',command=login).grid(row=3,column=0,columnspan=2,pady=15,sticky='ew')
        ttk.Label(panel,text='Demo: admin01 / pass001',foreground='gray').grid(row=4,column=0,columnspan=2)

    def dashboard(self):
        self.clear()
        ttk.Label(self.container,text=f'Welcome, {self.current_username}',font=('Segoe UI',20,'bold')).pack(anchor='w',pady=(0,6))
        ttk.Label(self.container,text='Choose a module below.',font=('Segoe UI',11)).pack(anchor='w',pady=(0,22))
        buttons = [('Products',self.products),('Suppliers',self.suppliers),('Orders & Stock',self.orders),('Inventory Report',self.report)]
        for label,fn in buttons:
            ttk.Button(self.container,text=label,command=fn).pack(fill='x',ipady=12,pady=7)
        ttk.Button(self.container,text='Logout',command=self.login_screen).pack(fill='x',pady=(20,0))

    def page_header(self,title):
        ttk.Label(self.container,text=title,font=('Segoe UI',18,'bold')).pack(anchor='w',pady=(0,12))
        ttk.Button(self.container,text='← Dashboard',command=self.dashboard).pack(anchor='w',pady=(0,10))

    def table(self,parent,rows,columns):
        frame=ttk.Frame(parent); frame.pack(fill='both',expand=True,pady=8)
        tree=ttk.Treeview(frame,columns=columns,show='headings')
        for col in columns:
            tree.heading(col,text=col); tree.column(col,width=130,anchor='center')
        vs=ttk.Scrollbar(frame,orient='vertical',command=tree.yview); tree.configure(yscrollcommand=vs.set)
        tree.pack(side='left',fill='both',expand=True); vs.pack(side='right',fill='y')
        for row in rows: tree.insert('', 'end',values=tuple(row))
        return tree

    def products(self):
        self.clear(); self.page_header('Products')
        form=ttk.LabelFrame(self.container,text='Product entry / operations',padding=10); form.pack(fill='x')
        fields={}
        specs=[('Product Name','name'),('Category','category'),('Price','price'),('Quantity','quantity'),('Reorder Level','reorder')]
        for i,(label,key) in enumerate(specs):
            ttk.Label(form,text=label).grid(row=0,column=i,sticky='w',padx=4)
            ent=ttk.Entry(form,width=18); ent.grid(row=1,column=i,padx=4,pady=4); fields[key]=ent
        search=ttk.Entry(form,width=24); search.grid(row=3,column=0,padx=4,pady=5)
        treebox=ttk.Frame(self.container); treebox.pack(fill='both',expand=True)
        tree=None
        def load(term=''):
            nonlocal tree
            try:
                sql="SELECT productid,productname,category,price,quantity,reorderlevel FROM dbo.product WHERE productname LIKE ? ORDER BY productid"
                rows,cols=db.query(sql,(f'%{term}%',));
                if tree: tree.destroy()
                tree=self.table(treebox,rows,cols)
            except Exception as e: messagebox.showerror('Error',str(e))
        def add():
            try:
                vals=(fields['name'].get().strip(),fields['category'].get().strip(),float(fields['price'].get()),int(fields['quantity'].get()),int(fields['reorder'].get()))
                db.procedure('AddProduct',vals,fetch=False); messagebox.showinfo('Success','Product added.'); load()
            except Exception as e: messagebox.showerror('Error',str(e))
        def update_price():
            try:
                pid=int(selected_id()); newprice=float(fields['price'].get()); db.procedure('UpdateProductPrice',(pid,newprice),fetch=False); messagebox.showinfo('Success','Price updated.'); load()
            except Exception as e: messagebox.showerror('Error','Select a product and enter a valid new price.\n'+str(e))
        def adjust():
            try:
                pid=int(selected_id()); delta=int(fields['quantity'].get()); db.procedure('AdjustProductQuantity',(pid,delta),fetch=False); messagebox.showinfo('Success','Stock adjusted.'); load()
            except Exception as e: messagebox.showerror('Error','Select a product and enter quantity change (negative allowed).\n'+str(e))
        def delete():
            try:
                pid=int(selected_id())
                if messagebox.askyesno('Confirm','Delete selected product?'):
                    db.query('DELETE FROM dbo.product WHERE productid=?',(pid,),fetch=False); load()
            except Exception as e: messagebox.showerror('Error','Select a product. '+str(e))
        def selected_id():
            if not tree: raise ValueError('No product selected')
            sel=tree.selection()
            if not sel: raise ValueError('Select a row in the product table')
            return tree.item(sel[0],'values')[0]
        buttons=ttk.Frame(form); buttons.grid(row=2,column=0,columnspan=5,sticky='w',pady=5)
        ttk.Button(buttons,text='Add (Stored Procedure)',command=add).pack(side='left',padx=3)
        ttk.Button(buttons,text='Update Price',command=update_price).pack(side='left',padx=3)
        ttk.Button(buttons,text='Adjust Stock',command=adjust).pack(side='left',padx=3)
        ttk.Button(buttons,text='Delete Selected',command=delete).pack(side='left',padx=3)
        ttk.Button(buttons,text='Search',command=lambda:load(search.get())).pack(side='left',padx=3)
        ttk.Button(buttons,text='Show All',command=lambda:load()).pack(side='left',padx=3)
        load()

    def suppliers(self):
        self.clear(); self.page_header('Suppliers')
        form=ttk.LabelFrame(self.container,text='Add / search suppliers',padding=10); form.pack(fill='x')
        labels=['Supplier Name','Phone','Email','Address']; keys=['name','phone','email','address']; entries={}
        for i,(label,key) in enumerate(zip(labels,keys)):
            ttk.Label(form,text=label).grid(row=0,column=i,sticky='w',padx=4)
            e=ttk.Entry(form,width=22); e.grid(row=1,column=i,padx=4,pady=4); entries[key]=e
        search=ttk.Entry(form,width=25); search.grid(row=3,column=0,padx=4,pady=4)
        tableframe=ttk.Frame(self.container); tableframe.pack(fill='both',expand=True)
        tree=None
        def load(term=''):
            nonlocal tree
            try:
                rows,cols=db.query("SELECT supplierid,suppliername,phone,email,address FROM dbo.supplier WHERE suppliername LIKE ? ORDER BY supplierid",(f'%{term}%',))
                if tree: tree.destroy()
                tree=self.table(tableframe,rows,cols)
            except Exception as e: messagebox.showerror('Error',str(e))
        def add():
            try:
                vals=tuple(entries[k].get().strip() or None for k in keys)
                db.procedure('AddSupplier',vals,fetch=False); messagebox.showinfo('Success','Supplier added.'); load()
            except Exception as e: messagebox.showerror('Error',str(e))
        def delete():
            try:
                sel=tree.selection()
                if not sel: raise ValueError('Select supplier row first')
                sid=tree.item(sel[0],'values')[0]
                if messagebox.askyesno('Confirm','Delete selected supplier?'):
                    db.query('DELETE FROM dbo.supplier WHERE supplierid=?',(sid,),fetch=False); load()
            except Exception as e: messagebox.showerror('Error',str(e))
        ttk.Button(form,text='Add Supplier (Procedure)',command=add).grid(row=2,column=0,pady=5)
        ttk.Button(form,text='Search',command=lambda:load(search.get())).grid(row=3,column=1,padx=4)
        ttk.Button(form,text='Show All',command=lambda:load()).grid(row=3,column=2,padx=4)
        ttk.Button(form,text='Delete Selected',command=delete).grid(row=2,column=2,pady=5)
        load()

    def orders(self):
        self.clear(); self.page_header('Orders & Stock')
        frame=ttk.LabelFrame(self.container,text='Create and manage orders',padding=10); frame.pack(fill='x')
        ttk.Label(frame,text='Supplier ID (purchase)').grid(row=0,column=0,padx=4)
        supplier=ttk.Entry(frame,width=12); supplier.grid(row=1,column=0,padx=4)
        ttk.Label(frame,text='Product ID').grid(row=0,column=1,padx=4)
        product=ttk.Entry(frame,width=12); product.grid(row=1,column=1,padx=4)
        ttk.Label(frame,text='Quantity').grid(row=0,column=2,padx=4)
        qty=ttk.Entry(frame,width=12); qty.grid(row=1,column=2,padx=4)
        ttk.Label(frame,text='Unit Price (purchase)').grid(row=0,column=3,padx=4)
        price=ttk.Entry(frame,width=12); price.grid(row=1,column=3,padx=4)
        ttk.Label(frame,text='Purchase Order ID').grid(row=0,column=4,padx=4)
        po_id=ttk.Entry(frame,width=12); po_id.grid(row=1,column=4,padx=4)
        ttk.Label(frame,text='Sales Order ID').grid(row=0,column=5,padx=4)
        so_id=ttk.Entry(frame,width=12); so_id.grid(row=1,column=5,padx=4)
        msg=ttk.Label(frame,text='Use IDs shown in order tables below.'); msg.grid(row=4,column=0,columnspan=6,pady=5)
        def action(fn,params,success):
            try:
                db.procedure(fn,params,fetch=False); messagebox.showinfo('Success',success); load_orders()
            except Exception as e: messagebox.showerror('Operation failed',str(e))
        ttk.Button(frame,text='Create Purchase Order',command=lambda:action('CreatePurchaseOrder',(int(supplier.get()),self.current_user_id,date.today()),'Purchase order created.')).grid(row=2,column=0,pady=6)
        ttk.Button(frame,text='Add PO Detail',command=lambda:action('AddPurchaseOrderDetail',(int(po_id.get()),int(product.get()),int(qty.get()),float(price.get())),'Purchase detail added.')).grid(row=2,column=1,pady=6)
        ttk.Button(frame,text='Receive PO Stock',command=lambda:action('ReceivePurchaseOrderStock',(int(po_id.get()),),'Stock received and updated.')).grid(row=2,column=2,pady=6)
        ttk.Button(frame,text='Create Sales Order',command=lambda:action('CreateSalesOrder',(self.current_user_id,date.today()),'Sales order created.')).grid(row=2,column=3,pady=6)
        ttk.Button(frame,text='Add Sales Detail',command=lambda:action('AddSalesOrderDetail',(int(so_id.get()),int(product.get()),int(qty.get())),'Sale recorded and stock deducted.')).grid(row=2,column=4,pady=6)
        ttk.Button(frame,text='Complete Sales Order',command=lambda:action('UpdateOrderStatus',('sales',int(so_id.get()),'completed'),'Sales order status completed.')).grid(row=2,column=5,pady=6)
        box=ttk.Frame(self.container); box.pack(fill='both',expand=True,pady=10)
        def load_orders():
            for child in box.winfo_children(): child.destroy()
            try:
                p,pc=db.query('SELECT purchaseorderid,supplierid,userid,orderdate,status,totalamount FROM dbo.purchase_order ORDER BY purchaseorderid')
                s,sc=db.query('SELECT salesorderid,userid,orderdate,status,totalamount FROM dbo.sales_order ORDER BY salesorderid')
                ttk.Label(box,text='Purchase Orders',font=('Segoe UI',11,'bold')).pack(anchor='w')
                self.table(box,p,pc)
                ttk.Label(box,text='Sales Orders',font=('Segoe UI',11,'bold')).pack(anchor='w')
                self.table(box,s,sc)
            except Exception as e: messagebox.showerror('Error',str(e))
        load_orders()

    def report(self):
        self.clear(); self.page_header('Inventory Report')
        try:
            rows,cols=db.query('SELECT * FROM dbo.fn_InventoryReport() ORDER BY productid')
            self.table(self.container,rows,cols)
            reorder,rc=db.query('SELECT * FROM dbo.fn_ProductsToReorder() ORDER BY productid')
            ttk.Label(self.container,text='Products at/below reorder level',font=('Segoe UI',11,'bold')).pack(anchor='w',pady=8)
            self.table(self.container,reorder,rc)
        except Exception as e: messagebox.showerror('Report error',str(e))

if __name__=='__main__':
    app=InventoryApp(); app.mainloop()
