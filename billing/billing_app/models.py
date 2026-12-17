from django.db import models
from django.utils import timezone

class Login(models.Model):
    username = models.CharField(max_length=50)
    password = models.CharField(max_length=50)
    utype = models.CharField(max_length=50)

    def __str__(self):
        return self.username

class Admin(models.Model):
    username = models.CharField(max_length=50)
    password = models.CharField(max_length=50)
    utype = models.CharField(max_length=50)

    def __str__(self):
        return self.username


# Create your models here.
class Companymaster(models.Model):
    companyname=models.CharField(max_length=250,null=True)
    printcompanyname = models.CharField(max_length=250, null=True)
    address1 = models.CharField(max_length=250, null=True)
    address2 = models.CharField(max_length=250, null=True)
    address3 = models.CharField(max_length=250, null=True)
    mobile = models.CharField(max_length=250, null=True)  # Add this field
    pincode = models.CharField(max_length=250, null=True)
    gsttype = models.CharField(max_length=250, null=True)
    salesentry = models.CharField(max_length=250, null=True)
    placesupply = models.CharField(max_length=250, null=True)
    salesterms = models.CharField(max_length=250, null=True)
    bankdetails = models.CharField(max_length=250, null=True)
    tax = models.CharField(max_length=250, null=True)
    invoice_no_prefix = models.CharField(max_length=250, null=True)
    dpi = models.CharField(max_length=250, null=True)
    roundoff = models.CharField(max_length=250, null=True)
    discount = models.CharField(max_length=250, null=True)
    showgst = models.CharField(max_length=250, null=True)
    descbill = models.CharField(max_length=250, null=True)
    saleinvoice = models.CharField(max_length=250, null=True)
    logo = models.CharField(max_length=250, null=True)
    billNo = models.CharField(max_length=250, null=True)
    GST = models.CharField(max_length=250, null=True)


    def __str__(self):
        return self.companyname

class CompanymasterRecovery(models.Model):
    companyname=models.CharField(max_length=250,null=True)
    printcompanyname = models.CharField(max_length=250, null=True)
    address1 = models.CharField(max_length=250, null=True)
    address2 = models.CharField(max_length=250, null=True)
    address3 = models.CharField(max_length=250, null=True)
    mobile = models.CharField(max_length=250, null=True)
    pincode = models.CharField(max_length=250, null=True)
    gsttype = models.CharField(max_length=250, null=True)
    salesentry = models.CharField(max_length=250, null=True)
    placesupply = models.CharField(max_length=250, null=True)
    salesterms = models.CharField(max_length=250, null=True)
    bankdetails = models.CharField(max_length=250, null=True)
    tax = models.CharField(max_length=250, null=True)
    invoice_no_prefix = models.CharField(max_length=250, null=True)
    dpi = models.CharField(max_length=250, null=True)
    roundoff = models.CharField(max_length=250, null=True)
    discount = models.CharField(max_length=250, null=True)
    showgst = models.CharField(max_length=250, null=True)
    descbill = models.CharField(max_length=250, null=True)
    saleinvoice = models.CharField(max_length=250, null=True)
    logo = models.CharField(max_length=250, null=True)
    billNo = models.CharField(max_length=250, null=True)
    GST = models.CharField(max_length=250, null=True)


    def __str__(self):
        return self.companyname


class State(models.Model):
    statename=models.CharField(max_length=250,null=True)
    gstcode=models.CharField(max_length=250,null=True)
    active=models.CharField(max_length=250,null=True)

class StateRecovery(models.Model):
    statename=models.CharField(max_length=250,null=True)
    gstcode=models.CharField(max_length=250,null=True)
    active=models.CharField(max_length=250,null=True)


class Contact(models.Model):
    companyname=models.CharField(max_length=250,null=True)
    prefix=models.CharField(max_length=250,null=True)
    person=models.CharField(max_length=250,null=True)
    number=models.CharField(max_length=250,null=True)
    website=models.CharField(max_length=250,null=True)
    email=models.CharField(max_length=250,null=True)
    note1=models.CharField(max_length=250,null=True)
    note2=models.CharField(max_length=250,null=True)
    address=models.CharField(max_length=250,null=True)
    gsttype=models.CharField(max_length=250,null=True)
    active=models.CharField(max_length=250,null=True)
    gst_number = models.CharField(max_length=15, null=True, blank=True)  # GST Number
    state_name = models.CharField(max_length=100, null=True, blank=True)  # State Name

class ContactRecovery(models.Model):
    companyname=models.CharField(max_length=250,null=True)
    prefix=models.CharField(max_length=250,null=True)
    person=models.CharField(max_length=250,null=True)
    number=models.CharField(max_length=250,null=True)
    website=models.CharField(max_length=250,null=True)
    email=models.CharField(max_length=250,null=True)
    note1=models.CharField(max_length=250,null=True)
    note2=models.CharField(max_length=250,null=True)
    address=models.CharField(max_length=250,null=True)
    gsttype=models.CharField(max_length=250,null=True)
    active=models.CharField(max_length=250,null=True)
    gst_number = models.CharField(max_length=15, null=True, blank=True)  # GST Number
    state_name = models.CharField(max_length=100, null=True, blank=True)  # State Name


class UOM(models.Model):
    uom=models.CharField(max_length=250,null=True)
    gstuom=models.CharField(max_length=250,null=True)
    active=models.CharField(max_length=250,null=True)

class UOMRecovery(models.Model):
    uom=models.CharField(max_length=250,null=True)
    gstuom=models.CharField(max_length=250,null=True)
    active=models.CharField(max_length=250,null=True)

class Item(models.Model):
    itemname = models.CharField(max_length=250, null=True)
    prefix = models.CharField(max_length=250, null=True)
    hsn = models.IntegerField(null=True)
    uom = models.CharField(max_length=250, null=True)
    good = models.CharField(max_length=250, null=True)
    rate = models.CharField(max_length=250, null=True)
    ratefrom = models.CharField(max_length=250, null=True)
    description = models.CharField(max_length=400, null=True, blank=True)
    gst = models.DecimalField(max_digits=10,decimal_places=2, null=True, blank=True)
    cgst = models.DecimalField(max_digits=10, decimal_places=2, null=True,blank=True)
    sgst = models.DecimalField(max_digits=10,decimal_places=2, null=True, blank=True)
    igst = models.DecimalField(max_digits=10, decimal_places=2,null=True, blank=True)
    active = models.CharField(max_length=250, null=True)

    def __str__(self):
        return self.itemname

class ItemRecovery(models.Model):
    itemname = models.CharField(max_length=250, null=True)
    prefix = models.CharField(max_length=250, null=True)
    hsn = models.IntegerField(null=True)
    uom = models.CharField(max_length=250, null=True)
    good = models.CharField(max_length=250, null=True)
    rate = models.CharField(max_length=250, null=True)
    ratefrom = models.CharField(max_length=250, null=True)
    description = models.CharField(max_length=400, null=True, blank=True)
    gst = models.DecimalField(max_digits=10,decimal_places=2, null=True, blank=True)
    cgst = models.DecimalField(max_digits=10, decimal_places=2, null=True,blank=True)
    sgst = models.DecimalField(max_digits=10,decimal_places=2, null=True, blank=True)
    igst = models.DecimalField(max_digits=10, decimal_places=2,null=True, blank=True)
    active = models.CharField(max_length=250, null=True)

    def __str__(self):
        return self.itemname


class Bank(models.Model):
    bankname=models.CharField(max_length=250,null=True)
    accountNo = models.CharField(max_length=50)  # or bigger if you want
    IFSC = models.CharField(max_length=250,null=True)
    address = models.CharField(max_length=250,null=True)
    details = models.CharField(max_length=250,null=True)
    active = models.CharField(max_length=250,null=True)

class BankRecovery(models.Model):
    bankname=models.CharField(max_length=250,null=True)
    accountNo = models.IntegerField(null=True)
    IFSC = models.CharField(max_length=250,null=True)
    address = models.CharField(max_length=250,null=True)
    details = models.CharField(max_length=250,null=True)
    active = models.CharField(max_length=250,null=True)


class Expense(models.Model):
    expense = models.CharField(max_length=250,null=True)
    active = models.CharField(max_length=250, null=True)

class ExpenseRecovery(models.Model):
    expense = models.CharField(max_length=250,null=True)
    active = models.CharField(max_length=250, null=True)


class Income(models.Model):
    income = models.CharField(max_length=250,null=True)
    active = models.CharField(max_length=250, null=True)

class IncomeRecovery(models.Model):
    income = models.CharField(max_length=250,null=True)
    active = models.CharField(max_length=250, null=True)



# You may need to create a Contact model or use an existing one if you have contacts with more specific fields like name, GST number, etc.

class Sale(models.Model):
    companygst = models.CharField(max_length=250, null=True)
    last_inv = models.CharField(max_length=250, null=True)
    payment = models.CharField(max_length=250, null=True)
    po_number = models.CharField(max_length=250, null=True)
    indc_number = models.CharField(max_length=250, null=True)
    invoice_no_prefix = models.CharField(max_length=250, null=True)
    bill_date = models.DateField(max_length=250, null=True)
    invoice_number = models.CharField(max_length=250, null=True)
    contact = models.CharField(max_length=250, null=True)
    address = models.CharField(max_length=250, null=True)
    companyname = models.CharField(max_length=250, null=True)
    contact_name = models.CharField(max_length=250, null=True)
    gst_number = models.CharField(max_length=250, null=True)
    statename = models.CharField(max_length=250, null=True)
    mobile = models.CharField(max_length=250, null=True)
    pan_no = models.CharField(max_length=250, null=True)
    aadhar_no = models.CharField(max_length=250, null=True)
    e_way_bill_no = models.CharField(max_length=250, null=True)
    vehicle_no = models.CharField(max_length=250, null=True)
    order_ref_no = models.CharField(max_length=250, null=True)
    transporter = models.CharField(max_length=250, null=True)
    itemname = models.CharField(max_length=250, null=True)
    description = models.CharField(max_length=250, null=True)
    gst = models.CharField(max_length=250, null=True)
    qty = models.CharField(max_length=250, null=True)
    rate = models.CharField(max_length=250, null=True)
    amt = models.CharField(max_length=250, null=True)
    ti = models.CharField(max_length=250, null=True)
    b_rate = models.CharField(max_length=250, null=True)
    igst_percent = models.CharField(max_length=250, null=True)
    sgst_percent = models.CharField(max_length=250, null=True)
    cgst_percent = models.CharField(max_length=250, null=True)
    igst_amount = models.CharField(max_length=250, null=True)
    sgst_amount = models.CharField(max_length=250, null=True)
    cgst_amount = models.CharField(max_length=250, null=True)
    total_gst = models.CharField(max_length=250, null=True)
    st = models.CharField(max_length=250, null=True)
    sub_total = models.CharField(max_length=250, null=True)
    round_off_amount = models.CharField(max_length=250, null=True)
    bill_total = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # Change this to DecimalField
    delivery_address = models.CharField(max_length=250, null=True)
    salesterms = models.CharField(max_length=250, null=True)
    bankdetails = models.CharField(max_length=250, null=True)
    is_active = models.CharField(max_length=10, choices=[('active', 'Active'), ('cancelled', 'Cancelled')], default='active')

    def __str__(self):
        return f"Sale {self.invoice_number} for {self.companyname}"


class SaleRecovery(models.Model):
    companygst = models.CharField(max_length=250, null=True)
    last_inv = models.CharField(max_length=250, null=True)
    payment = models.CharField(max_length=250, null=True)
    po_number = models.CharField(max_length=250, null=True)
    indc_number = models.CharField(max_length=250, null=True)
    invoice_no_prefix = models.CharField(max_length=250, null=True)
    bill_date = models.CharField(max_length=250, null=True)
    invoice_number = models.CharField(max_length=250, null=True)
    contact = models.CharField(max_length=250, null=True)
    address = models.CharField(max_length=250, null=True)
    companyname = models.CharField(max_length=250, null=True)
    contact_name = models.CharField(max_length=250, null=True)
    gst_number = models.CharField(max_length=250, null=True)
    statename = models.CharField(max_length=250, null=True)
    mobile = models.CharField(max_length=250, null=True)
    pan_no = models.CharField(max_length=250, null=True)
    aadhar_no = models.CharField(max_length=250, null=True)
    e_way_bill_no = models.CharField(max_length=250, null=True)
    vehicle_no = models.CharField(max_length=250, null=True)
    order_ref_no = models.CharField(max_length=250, null=True)
    transporter = models.CharField(max_length=250, null=True)
    itemname = models.CharField(max_length=250, null=True)
    description = models.CharField(max_length=250, null=True)
    gst = models.CharField(max_length=250, null=True)
    qty = models.CharField(max_length=250, null=True)
    rate = models.CharField(max_length=250, null=True)
    amt = models.CharField(max_length=250, null=True)
    ti = models.CharField(max_length=250, null=True)
    b_rate = models.CharField(max_length=250, null=True)
    sgst_percent = models.CharField(max_length=250, null=True)
    cgst_percent = models.CharField(max_length=250, null=True)
    sgst_amount = models.CharField(max_length=250, null=True)
    cgst_amount = models.CharField(max_length=250, null=True)
    total_gst = models.CharField(max_length=250, null=True)
    st = models.CharField(max_length=250, null=True)
    sub_total = models.CharField(max_length=250, null=True)
    round_off_amount = models.CharField(max_length=250, null=True)
    bill_total = models.CharField(max_length=250, null=True)
    delivery_address = models.CharField(max_length=250, null=True)
    salesterms = models.CharField(max_length=250, null=True)
    bankdetails = models.CharField(max_length=250, null=True)
    is_active = models.CharField(max_length=10, choices=[('active', 'Active'), ('cancelled', 'Cancelled')], default='active')

    def __str__(self):
        return f"Sale {self.invoice_number} for {self.companyname}"



class SalesPO(models.Model):
    companygst = models.CharField(max_length=250, null=True)
    last_inv = models.CharField(max_length=250, null=True)
    p_prefix = models.CharField(max_length=100, null=True)
    po_date = models.CharField(max_length=250, null=True)
    po_number = models.CharField(max_length=100, null=True)
    companyname = models.CharField(max_length=250, null=True)
    contact = models.CharField(max_length=250, null=True)
    contact_name = models.CharField(max_length=250, null=True)
    gst_number = models.CharField(max_length=250, null=True)
    delivery_date = models.CharField(max_length=250, null=True)
    kind = models.CharField(max_length=250, null=True)
    po_text = models.CharField(max_length=250, null=True)
    itemname = models.CharField(max_length=200, null=True)
    item_id = models.CharField(max_length=200, null=True)
    description = models.TextField()
    gst = models.CharField(max_length=250, null=True)
    qty = models.CharField(max_length=250, null=True)  # Now supports decimal as string
    rate = models.CharField(max_length=250, null=True)
    delivery_address = models.CharField(max_length=250, null=True)
    salesterms = models.CharField(max_length=250, null=True)
    is_active = models.CharField(max_length=10, choices=[('active', 'Active'), ('cancelled', 'Cancelled')], default='active')
    balance = models.IntegerField(default=0)  # Balance = qty - bill_qty
    bill_qty = models.IntegerField(default=0)

    def save(self, *args, **kwargs):
        try:
            qty_val = float(self.qty) if self.qty else 0
        except (ValueError, TypeError):
            qty_val = 0

        self.balance = int(qty_val) - self.bill_qty
        super(SalesPO, self).save(*args, **kwargs)

    def __str__(self):
        return f"PO {self.po_number} - {self.contact_name}"

class IncomingDC(models.Model):
    companygst = models.CharField(max_length=250, null=True)
    print_mode = models.CharField(max_length=250, null=True)
    payment = models.CharField(max_length=250, null=True)
    indc_number = models.CharField(max_length=250, null=True)
    indc_date = models.CharField(max_length=250, null=True)
    contact = models.IntegerField(null=True)
    companyname = models.CharField(max_length=250, null=True)
    contact_name = models.CharField(max_length=250, null=True)
    gst_number = models.CharField(max_length=250, null=True)
    statename = models.CharField(max_length=250, null=True)
    mobile = models.CharField(max_length=250, null=True)
    pan_no = models.CharField(max_length=250, null=True)
    aadhar_no = models.CharField(max_length=250, null=True)
    e_way_bill_no = models.CharField(max_length=250, null=True)
    vehicle_no = models.CharField(max_length=250, null=True)
    order_ref_no = models.CharField(max_length=250, null=True)
    transporter = models.CharField(max_length=250, null=True)
    itemname = models.CharField(max_length=250, null=True)
    description = models.CharField(max_length=250, null=True)
    qty = models.CharField(max_length=250, null=True)
    remark = models.CharField(max_length=250, null=True)
    invoice_address = models.CharField(max_length=250, null=True)
    delivery_address = models.CharField(max_length=250, null=True)
    salesterms = models.CharField(max_length=250, null=True)
    is_active = models.CharField(max_length=10, choices=[('active', 'Active'), ('cancelled', 'Cancelled')], default='active')

    # New fields
    bill_qty = models.IntegerField(default=0)
    balance_qty = models.IntegerField(default=0)

    def save(self, *args, **kwargs):
        # Calculate balance_qty before saving
        self.balance_qty = int(self.qty) - int(self.bill_qty)  # Ensure both are integers
        super(IncomingDC, self).save(*args, **kwargs)

    def __str__(self):
        return f"DC Number: {self.indc_number}, Company: {self.companygst}"

class PurchaseInvoice(models.Model):
    bill_date = models.DateField()
    invoice_number = models.CharField(max_length=250, null=True)
    companygst = models.CharField(max_length=250, null=True)
    contact_id = models.CharField(max_length=250, null=True) # Replace with an appropriate default
    contact_name = models.CharField(max_length=250, null=True)
    gst_number = models.CharField(max_length=250, null=True, blank=True)
    statename = models.CharField(max_length=250, null=True)
    rcm = models.CharField(max_length=10, choices=[('active', 'Active'), ('cancelled', 'Cancelled')], default='active')
    status = models.CharField(max_length=10, choices=[('active', 'Active'), ('cancelled', 'Cancelled')], default='active')
    round_off = models.CharField(max_length=250, null=True)
    total_payable = models.CharField(max_length=250, null=True)
    itemname = models.CharField(max_length=200, null=True)
    description = models.CharField(max_length=200, null=True)
    gst = models.CharField(max_length=250, null=True)
    qty = models.CharField(max_length=250, null=True)
    bup = models.CharField(max_length=250, null=True)
    tamt = models.CharField(max_length=250, null=True)
    ti = models.CharField(max_length=250, null=True)
    damt = models.CharField(max_length=250, null=True)
    tax_value = models.CharField(max_length=250, null=True)
    igst_percent = models.CharField(max_length=250, null=True)
    sgst_percent = models.CharField(max_length=250, null=True)
    cgst_percent = models.CharField(max_length=250, null=True)
    igst_amount = models.CharField(max_length=250, null=True)
    sgst_amount = models.CharField(max_length=250, null=True)
    cgst_amount = models.CharField(max_length=250, null=True)
    total_gst = models.CharField(max_length=250, null=True)
    total_tax_value = models.CharField(max_length=250, null=True)
    total_gst_value = models.CharField(max_length=250, null=True)

    def __str__(self):
        return f"Invoice {self.invoice_number}"


class SalesQuotation(models.Model):
    companygst = models.CharField(max_length=250, null=True)
    last_inv = models.CharField(max_length=250, null=True)
    q_prefix = models.CharField(max_length=100, null=True)
    q_date = models.DateField(null=True)  # DateField for quotation date
    q_number = models.CharField(max_length=100, null=True)
    companyname = models.CharField(max_length=250, null=True)
    contact_id=models.CharField(max_length=250, null=True)
    contact_name = models.CharField(max_length=250, null=True)
    gst_number = models.CharField(max_length=250, null=True)
    statename = models.CharField(max_length=250, null=True)  # Place of supply
    ref_no = models.CharField(max_length=250, null=True)
    kind = models.CharField(max_length=250, null=True)
    q_text = models.CharField(max_length=250, null=True)
    itemname = models.CharField(max_length=200, null=True)
    description = models.CharField(max_length=200, null=True)
    gst = models.CharField(max_length=250, null=True)
    qty = models.CharField(max_length=250, null=True)  # Ensure qty is stored as an integer
    rate = models.CharField(max_length=250, null=True)
    amt = models.CharField(max_length=250, null=True)
    tamt = models.CharField(max_length=250, null=True)
    address = models.CharField(max_length=250, null=True)
    salesterms = models.CharField(max_length=250, null=True)
    is_active = models.CharField(max_length=10, choices=[('active', 'Active'), ('cancelled', 'Cancelled')], default='active')
    total_amt = models.CharField(max_length=250, null=True)

    def __str__(self):
        return f"Quotation {self.q_number} - {self.contact_name}"



class Receipt(models.Model):
    r_prefix = models.CharField(max_length=250, null=True)
    receipt_date = models.DateField(null=True)
    receipt_number = models.CharField(max_length=250, null=True)
    credited_date = models.DateField(null=True)
    contact_name = models.CharField(max_length=250, null=True)
    contact = models.CharField(max_length=250, null=True)
    bank_name = models.CharField(max_length=250, null=True)
    mode = models.CharField(max_length=20, choices=[('CASH', 'CASH'), ('CHEQUE / DD', 'CHEQUE / DD'), ('NEFT / RTGS', 'NEFT / RTGS')], blank=True)
    receipt_amount = models.CharField(max_length=250, null=True)
    ref_number = models.CharField(max_length=250, null=True)
    invoice_number = models.CharField(max_length=250, null=True)
    status = models.CharField(max_length=10, choices=[('active', 'Active'), ('cancelled', 'Cancelled')], default='active')

    def __str__(self):
        return f"Receipt {self.receipt_number}"

class Payment(models.Model):
    p_prefix = models.CharField(max_length=250, null=True)
    payment_date = models.DateField(null=True)
    payment_number = models.CharField(max_length=250, null=True)
    credited_date = models.DateField(null=True)
    contact_name = models.CharField(max_length=250, null=True)
    contact = models.CharField(max_length=250, null=True)
    bank_name = models.CharField(max_length=250, null=True)
    mode = models.CharField(max_length=20, choices=[('CASH', 'CASH'), ('CHEQUE / DD', 'CHEQUE / DD'), ('NEFT / RTGS', 'NEFT / RTGS')], blank=True)
    payment_amount = models.CharField(max_length=250, null=True)
    pref_number = models.CharField(max_length=250, null=True)
    status = models.CharField(max_length=10, choices=[('active', 'Active'), ('cancelled', 'Cancelled')], default='active')
    invoice_number = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )
    def __str__(self):
        return f"Receipt {self.receipt_number}"

class PurchasePO(models.Model):
    companygst = models.CharField(max_length=250, null=True)
    last_inv = models.CharField(max_length=250, null=True)
    p_prefix = models.CharField(max_length=100, null=True)
    po_date = models.CharField(max_length=250, null=True)
    po_number = models.CharField(max_length=100, null=True)
    companyname = models.CharField(max_length=250, null=True)
    contact = models.CharField(max_length=250, null=True)
    contact_name = models.CharField(max_length=250, null=True)
    gst_number = models.CharField(max_length=250, null=True)
    delivery_date = models.CharField(max_length=250, null=True)
    kind = models.CharField(max_length=250, null=True)
    po_text = models.CharField(max_length=250, null=True)
    itemname = models.CharField(max_length=200, null=True)
    description = models.CharField(max_length=200, null=True)
    gst = models.CharField(max_length=250, null=True)
    qty = models.CharField(max_length=250, null=True)
    rate = models.CharField(max_length=250, null=True)
    po_address = models.CharField(max_length=250, null=True)
    purchase_terms = models.CharField(max_length=250, null=True)
    status = models.CharField(max_length=10, choices=[('active', 'Active'), ('cancelled', 'Cancelled')], default='active')
    # balance = models.IntegerField(default=0)  # Balance = qty - bill_qty
    # bill_qty = models.IntegerField(default=0)

    # def save(self, *args, **kwargs):
    #     # Calculate balance before saving
    #     self.balance = self.qty - self.bill_qty
    #     super(SalesPO, self).save(*args, **kwargs)

    def __str__(self):
        return f"PO {self.po_number} - {self.contact_name}"

from django.db import models

class OutgoingDC(models.Model):
    companygst = models.CharField(max_length=250, null=True)
    print_mode = models.CharField(max_length=250, null=True)
    payment = models.CharField(max_length=250, null=True)
    outdc_number = models.CharField(max_length=250, null=True)
    outdc_date = models.CharField(max_length=250, null=True)
    contact_id = models.CharField(max_length=250, null=True)
    companyname = models.CharField(max_length=250, null=True)
    contact_name = models.CharField(max_length=250, null=True)
    gst_number = models.CharField(max_length=250, null=True)
    statename = models.CharField(max_length=250, null=True)
    mobile = models.CharField(max_length=250, null=True)
    pan_no = models.CharField(max_length=250, null=True)
    aadhar_no = models.CharField(max_length=250, null=True)
    e_way_bill_no = models.CharField(max_length=250, null=True)
    vehicle_no = models.CharField(max_length=250, null=True)
    order_ref_no = models.CharField(max_length=250, null=True)
    transporter = models.CharField(max_length=250, null=True)
    itemname = models.CharField(max_length=250, null=True)
    description = models.CharField(max_length=250, null=True)
    gst = models.CharField(max_length=250, null=True)
    qty = models.CharField(max_length=250, null=True)
    remark = models.CharField(max_length=250, null=True)
    makebill = models.CharField(max_length=250, null=True)
    invoice_address = models.CharField(max_length=250, null=True)
    delivery_address = models.CharField(max_length=250, null=True)
    salesterms = models.CharField(max_length=250, null=True)
    status = models.CharField(max_length=10, choices=[('active', 'Active'), ('cancelled', 'Cancelled')], default='active')

    # ✅ Add this field
    invoice_number = models.CharField(max_length=250, null=True, blank=True)

    def __str__(self):
        return f"DC Number: {self.outdc_number}, Company: {self.companygst}"

class StockAdjustment(models.Model):
    itemname = models.CharField(max_length=250, null=True)
    adjustment_type = models.CharField(max_length=250, null=True)
    adjustment_date = models.DateField(max_length=250, null=True)
    qty = models.CharField(max_length=250, null=True)
    note = models.CharField(max_length=250, null=True)
    status = models.CharField(max_length=10, choices=[('active', 'Active'), ('cancelled', 'Cancelled')],default='active')

    def __str__(self):
        return self.itemname



class CustomerBalanceAdjustment(models.Model):
    contact_id = models.IntegerField()
    contact_name = models.CharField(max_length=255)
    adjustment_type = models.CharField(max_length=50)
    adjustment_date = models.DateField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    invoice_number = models.CharField(max_length=50, blank=True, null=True)
    note = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=[('active', 'Active'), ('cancelled', 'Cancelled')],default='active')

    def __str__(self):
        return f"{self.contact_name} - {self.adjustment_type} - {self.amount}"

class VendorBalanceAdjustment(models.Model):
    contact_id = models.IntegerField()
    contact_name = models.CharField(max_length=255)
    adjustment_type = models.CharField(max_length=50)
    adjustment_date = models.DateField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    invoice_number = models.CharField(max_length=50, blank=True, null=True)
    note = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=[('active', 'Active'), ('cancelled', 'Cancelled')],default='active')

    def __str__(self):
        return f"{self.contact_name} - {self.adjustment_type} - {self.amount}"

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


def rate():
    return models.DecimalField(max_digits=7, decimal_places=4, default=0, blank=True,
                               validators=[MinValueValidator(0), MaxValueValidator(100)])


def amount():
    return models.DecimalField(max_digits=16, decimal_places=2, default=0, blank=True,
                               validators=[MinValueValidator(0)])


class ExpenseEntry(models.Model):
    company_gst = models.ForeignKey('Companymaster', on_delete=models.PROTECT)
    date = models.DateField(default=timezone.now, db_index=True)
    head = models.ForeignKey('Expense', on_delete=models.PROTECT)
    expense_name = models.CharField(max_length=250)
    inv_number = models.CharField(max_length=100, blank=True, db_index=True)
    inv_date = models.DateField(null=True, blank=True)
    bank = models.ForeignKey('Bank', on_delete=models.PROTECT, null=True, blank=True)
    description = models.TextField(blank=True)
    gst_number = models.CharField(max_length=30, blank=True)
    gst_company = models.CharField(max_length=250, blank=True)
    gst_percentage = rate()
    igst_percentage = rate()
    cgst_percentage = rate()
    sgst_percentage = rate()
    base_amount = amount()
    igst_amount = amount()
    cgst_amount = amount()
    sgst_amount = amount()
    total_amount = models.DecimalField(max_digits=16, decimal_places=2,
                                       validators=[MinValueValidator(0)])
    status = models.BooleanField(default=True)

    class Meta:
        ordering = ['-date', '-pk']

    def __str__(self):
        return f'{self.pk} - {self.expense_name}'

