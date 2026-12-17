"""
URL configuration for billing project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from billing_app import views
from billing_app.views import fetch_contact, edit_contact,update_vendor_adjustment
from django.urls import re_path


urlpatterns = [
    path('admin/', admin.site.urls),

    path('index',views.index,name='index'),
    path('',views.userlogin,name='userlogin'),
    path('adminlogin', views.adminlogin, name='adminlogin'),
    path('admin_dashboard', views.admin_dashboard, name='admin_dashboard'),
    path('reset', views.reset, name='reset'),


    path('companymaster',views.companymaster,name='companymaster'),

    path('state/', views.state, name='state'),
    path('update_state/', views.update_state, name='update_state'),
    path('delete_state/<int:state_id>/', views.delete_state, name='delete_state'),

    path('contact/', views.contact, name='contact'),
    path('update_contact/', views.update_contact, name='update_contact'),
    path('delete_contact/<int:contact_id>/', views.delete_contact, name='delete_contact'),
    path('get-contact-details/<int:contact_id>/', views.get_contact_details, name='get_contact_details'),
    path('edit-gst/<int:contact_id>/', views.edit_gst, name='edit_gst'),


    # Fetch details for a specific contact

    path('uom',views.uom,name='uom'),
    path('update_uom/', views.update_uom, name='update_uom'),  # Update the name as necessary
    path('delete_uom/<int:uom_id>/', views.delete_uom, name='delete_uom'),

    path('item',views.item,name='item'),
    path('update_item/', views.update_item, name='update_item'),  # Update the name as necessary
    path('delete_item/<int:item_id>/', views.delete_item, name='delete_item'),  # Add this line
    path('get-item-details/', views.get_item_details, name='get-item-details'),
    path('get-item-suggestions/', views.get_item_suggestions, name='get_item_suggestions'),

    path('bank',views.bank,name='bank'),
    path('update_bank',views.update_bank,name='update_bank'),
    path('delete_bank/<int:bank_id>/', views.delete_bank, name='delete_bank'),

    path('expense',views.expense,name='expense'),
    path('update_expense',views.update_expense,name='update_expense'),
    path('delete_expense/<int:expense_id>/', views.delete_expense, name='delete_expense'),

    path('income', views.income, name='income'),
    path('update_income', views.update_income, name='update_income'),

    path('generate_sales_invoice/', views.generate_sales_invoice, name='generate_sales_invoice'),
    path('salesinvoiceprint/<int:invoice_number>/', views.salesinvoiceprint, name='salesinvoiceprint'),
    path('invoice/pdf/<str:invoice_number>/', views.pdf_invoice, name='pdf_invoice'),
    path('bill_print/<int:invoice_number>/', views.bill_print, name='bill_print'),
    path('balajiprint/<int:invoice_number>/', views.balajiprint, name='balajiprint'),
    path('daniprint/<int:invoice_number>/', views.daniprint, name='daniprint'),
    path('list_sales_invoice/', views.list_sales_invoice, name='list_sales_invoice'),
    path('edit-sales-invoice/<str:invoice_number>/', views.edit_sales_invoice, name='edit_sales_invoice'),
    path('get_invoice_items/<str:invoice_number>/', views.get_invoice_items, name='get_invoice_items'),
    path('delete_invoice_item/', views.delete_invoice_item, name='delete_invoice_item'),
    path('restore_invoice_item/', views.restore_invoice_item, name='restore_invoice_item'),
    path('get-po-items/', views.get_po_items, name='get_po_items'),
    path('get-dc-items/', views.get_dc_items, name='get_dc_items'),
    path('get-item-gst/', views.get_item_gst, name='get_item_gst'),
    # Removed <int:item_id> from URL




    path('add-sales-po/', views.add_sales_po, name='add_sales_po'),
    path('get-po-numbers/', views.get_po_numbers, name='get_po_numbers'),
    path('sales-list-po/', views.sales_list_po, name='sales_list_po'),
    path('sales-po-print/<path:po_number>/', views.sales_po_print, name='sales_po_print'),
    path('edit-sales-po/<path:po_number>/', views.edit_sales_po, name='edit_sales_po'),

    path('add_incoming_DC', views.add_incoming_DC, name='add_incoming_DC'),
    path('incoming_dc_print/<str:indc_number>/', views.incoming_dc_print, name='incoming_dc_print'),
    path('list_incoming_DC', views.list_incoming_DC, name='list_incoming_DC'),
    path('get-dc-numbers/', views.get_dc_numbers, name='get_dc_numbers'),
    path('edit_incoming_dc/<str:indc_number>/', views.edit_incoming_dc, name='edit_incoming_dc'),


    path('list_receipt', views.list_receipt, name='list_receipt'),
    path('add_receipt', views.add_receipt, name='add_receipt'),
    path('edit_receipt/<int:receipt_number>/', views.edit_receipt, name='edit_receipt'),

    path('add_purchase_invoice/', views.add_purchase_invoice, name='add_purchase_invoice'),
    path('list_purchase_invoice/', views.list_purchase_invoice, name='list_purchase_invoice'),
    path('purchase_add_po/', views.purchase_add_po, name='purchase_add_po'),
    path('purchase_list_po/', views.purchase_list_po, name='purchase_list_po'),
    path('edit_purchase_po/<str:po_number>/', views.edit_purchase_po, name='edit_purchase_po'),
    path('purchase_po_print/<str:po_number>/', views.purchase_po_print, name='purchase_po_print'),
    re_path(r'^edit_purchase_invoice/(?P<invoice_number>.+)/$', views.edit_purchase_invoice, name='edit_purchase_invoice'),

    path('add_payment', views.add_payment, name='add_payment'),
    path('list_payment', views.list_payment, name='list_payment'),
    path('edit_payment/<int:payment_number>/', views.edit_payment, name='edit_payment'),


    path('add_sales_quotation', views.add_sales_quotation, name='add_sales_quotation'),
    path('list_sales_quotation', views.list_sales_quotation, name='list_sales_quotation'),
    path('edit_sales_quotation/<str:q_number>/', views.edit_sales_quotation, name='edit_sales_quotation'),
    path(
    'print_sales_quotation/<path:q_number>/',
    views.print_sales_quotation,
    name='print_sales_quotation'
),

    path('add_outgoing_DC', views.add_outgoing_DC, name='add_outgoing_DC'),
    path('list_outgoing_DC', views.list_outgoing_DC, name='list_outgoing_DC'),
    path('outgoing-dc-print/<str:outdc_number>/', views.outgoing_dc_print, name='outgoing_dc_print'),
    path('edit_outgoing_dc/<str:outdc_number>/', views.edit_outgoing_dc, name='edit_outgoing_dc'),

    path('add_new_item/', views.add_new_item, name='add_new_item'),
    path('get_uom/', views.get_uom, name='get_uom'),
    path('add-contact/', views.add_new_contact, name='add_new_contact'),

    path('fetch_contact/<int:contact_id>/', fetch_contact, name='fetch_contact'),
    path('edit_contact/', edit_contact, name='edit_contact'),

    path('stock_adjustment', views.stock_adjustment, name='stock_adjustment'),
    path('stock_balance', views.stock_balance, name='stock_balance'),
    path('stock_ledger', views.stock_ledger, name='stock_ledger'),
    path('update_stock_adjustment', views.update_stock_adjustment, name='update_stock_adjustment'),

    path('customer_balance_adjustment', views.customer_balance_adjustment, name='customer_balance_adjustment'),
    path('customer_balance', views.customer_balance, name='customer_balance'),
    path('customer_ledger', views.customer_ledger, name='customer_ledger'),
    path('update_balance_adjustment/', views.update_customer_adjustment, name='update_customer_adjustment'),

    path('vendor_balance_adjustment', views.vendor_balance_adjustment, name='vendor_balance_adjustment'),
    path('vendor_balance', views.vendor_balance, name='vendor_balance'),
    path('vendor_ledger', views.vendor_ledger, name='vendor_ledger'),
    path('update_vendor_adjustment/', update_vendor_adjustment, name='update_vendor_adjustment'),


    path('income_add', views.income_add, name='income_add'),

    path('bank_transfer_add', views.bank_transfer_add, name='bank_transfer_add'),

    path('gstr1/', views.gstr1, name='gstr1'),

    path('gstr2', views.gstr2, name='gstr2'),



    path('bank_balance', views.bank_balance, name='bank_balance'),

    path('bank_ledger', views.bank_ledger, name='bank_ledger'),

    path('sale_invoice', views.sale_invoice, name='sale_invoice'),

    path('make_bill/<str:outdc_number>/', views.make_bill, name='make_bill'),


    path("get_purchase_items/<str:invoice_number>/", views.get_purchase_items, name="get_purchase_items"),

    path('expense_add', views.expense_add, name='expense_add'),
    path('expense_list', views.expense_list, name='expense_list'),
    path('expense_edit/<int:pk>/', views.expense_edit, name='expense_edit'),
    path('expense_entry_delete/<int:pk>/', views.expense_entry_delete, name='expense_entry_delete'),








]
