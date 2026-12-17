from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from billing_app.models import (Companymaster, State, Contact, UOM, Item, Bank, Expense, Income, Sale, SalesPO,
                                IncomingDC, PurchaseInvoice, SalesQuotation, Receipt, Payment, PurchasePO, OutgoingDC,
                                SaleRecovery, CustomerBalanceAdjustment, StockAdjustment, VendorBalanceAdjustment,
                                StateRecovery, ContactRecovery,
                                UOMRecovery, ItemRecovery, BankRecovery, ExpenseRecovery, IncomeRecovery, Login, Admin)
from django.contrib import messages
from django.http import HttpResponse
from decimal import Decimal
from itertools import groupby
from collections import defaultdict
from django.db.models.functions import Coalesce
from django.urls import reverse
from django.db import transaction
from django.db.models import Value, F, Sum, ExpressionWrapper, FloatField
from django.views.decorators.csrf import csrf_exempt
from django.utils.timezone import now
from django.db.models import Sum, F, ExpressionWrapper, FloatField, Max
from django.db.models import Q, Value, CharField
from itertools import chain
from django.db.models.functions import Lower
from datetime import datetime


# Create your views here.

def index(request):
    return render(request, 'index.html')


def companymaster(request):
    try:
        company = Companymaster.objects.first()  # Fetch first company record
        if not company:
            raise Http404("Company not found.")

        states = State.objects.filter(active='Active')

        if request.method == "POST":
            companyname = request.POST.get('companyName')
            printcompanyname = request.POST.get('printCompanyName')
            address1 = request.POST.get('address1')
            address2 = request.POST.get('address2')
            address3 = request.POST.get('address3')
            pincode = request.POST.get('pincode')
            mobile = request.POST.get('mobile')
            gsttype = request.POST.get('gstRegType')
            salesentry = request.POST.get('noOfSalesEntry')
            placesupply = request.POST.get('defaultPlaceOfSupply')
            salesterms = request.POST.get('saleTerms')
            bankdetails = request.POST.get('bankDetails')
            invoice_no_prefix = request.POST.get('invoice_no_prefix')
            dpi = request.POST.get('dpi')
            roundoff = request.POST.get('roundOff')
            companyGST = request.POST.get('companyGST')

            # Boolean fields
            tax = request.POST.get('saleInclTax') == 'true'
            discount = request.POST.get('showDiscount') == 'true'
            showgst = request.POST.get('showGst') == 'true'
            descbill = request.POST.get('showDescription') == 'true'
            saleinvoice = request.POST.get('printAfterSale') == 'true'
            logo = request.POST.get('showLogo') == 'true'
            billNo = request.POST.get('autoBillNumber') == 'true'

            if company:
                # Update existing record
                company.companyname = companyname
                company.printcompanyname = printcompanyname
                company.address1 = address1
                company.address2 = address2
                company.address3 = address3
                company.pincode = pincode
                company.mobile = mobile
                company.gsttype = gsttype
                company.salesentry = salesentry
                company.placesupply = placesupply
                company.salesterms = salesterms
                company.bankdetails = bankdetails
                company.invoice_no_prefix = invoice_no_prefix
                company.dpi = dpi
                company.roundoff = roundoff
                company.GST = companyGST

                # Update boolean fields
                company.tax = tax
                company.discount = discount
                company.showgst = showgst
                company.descbill = descbill
                company.saleinvoice = saleinvoice
                company.logo = logo
                company.billNo = billNo

                company.save()
                messages.success(request, "Company details updated successfully!")  # Success message
            else:
                # Create a new record if none exists
                company = Companymaster.objects.create(
                    companyname=companyname,
                    printcompanyname=printcompanyname,
                    address1=address1,
                    address2=address2,
                    address3=address3,
                    pincode=pincode,
                    mobile=mobile,
                    gsttype=gsttype,
                    salesentry=salesentry,
                    placesupply=placesupply,
                    salesterms=salesterms,
                    bankdetails=bankdetails,
                    invoice_no_prefix=invoice_no_prefix,
                    dpi=dpi,
                    roundoff=roundoff,
                    GST=companyGST,

                    # Boolean fields
                    tax=tax,
                    discount=discount,
                    showgst=showgst,
                    descbill=descbill,
                    saleinvoice=saleinvoice,
                    logo=logo,
                    billNo=billNo
                )
                messages.success(request, "Company details saved successfully!")  # Success message

        return render(request, 'companymaster.html', {'company': company, 'states': states})

    except Http404 as e:
        # Handle 404 errors and pass them to the template via messages
        messages.error(request, str(e))  # Error message
        return render(request, 'companymaster.html', {'company': None, 'states': states})


# Company Master Ended here

# states starts here
def state(request):
    query = request.GET.get('statelist', '')  # Get the search query from the input field
    states = State.objects.filter(statename__icontains=query) if query else State.objects.all()

    print("States:", states)  # Debug: print the states query result

    if request.method == "POST":
        statename = request.POST.get('statename')
        gstcode = request.POST.get('gstcode')
        active = request.POST.get('active')

        State.objects.create(
            statename=statename,
            gstcode=gstcode,
            active=active
        )
        return redirect('state')

    return render(request, 'state.html', {'state': states, 'search_query': query})


def update_state(request):
    if request.method == 'POST':
        state_id = request.POST.get('state_id')
        statename = request.POST.get('statename')
        gstcode = request.POST.get('gstcode')
        active = request.POST.get('active', None)

        # If the state already exists, update it; otherwise, create a new one
        state = get_object_or_404(State, id=state_id) if state_id else State()

        state.statename = statename
        state.gstcode = gstcode
        state.active = 'Active' if active else 'Inactive'

        state.save()
        return redirect('state')  # Redirect to the state list page after updating

    return redirect('state')  # Redirect to state list page in case of GET request (optional)


def delete_state(request, state_id):
    state = get_object_or_404(State, id=state_id)  # Get the state or return 404

    # Store the details in StateRecovery before deleting
    StateRecovery.objects.create(
        statename=state.statename,
        gstcode=state.gstcode,
        active=state.active
    )

    # Now delete the state
    state.delete()

    return redirect('state')  # Redirect to the state list


# State ends here

# Masters Company Contact starts Here
def contact(request):
    # Get the search query from the input field
    query = request.GET.get('search', '')
    # Filter contacts based on the search query if provided
    contact = Contact.objects.filter(
        companyname__icontains=query
    ) | Contact.objects.filter(
        person__icontains=query
    ) if query else Contact.objects.all()

    if request.method == "POST":
        companyname = request.POST.get('companyname')
        prefix = request.POST.get('prefix')
        person = request.POST.get('person')
        number = request.POST.get('number')
        website = request.POST.get('website')
        email = request.POST.get('email')
        note1 = request.POST.get('note1')
        note2 = request.POST.get('note2')
        address = request.POST.get('address')
        gsttype = request.POST.get('gsttype')
        active = request.POST.get('active')
        gst_number = request.POST.get('gst_number')
        state_name = request.POST.get('state_name')

        Contact.objects.create(
            companyname=companyname,
            prefix=prefix,
            person=person,
            number=number,
            website=website,
            email=email,
            note1=note1,
            note2=note2,
            address=address,
            gsttype=gsttype,
            active=active,
            gst_number=gst_number,
            state_name=state_name
        )
        return redirect('contact')  # Refresh the Contact list page after adding

    return render(request, 'contact.html', {'contact': contact, 'search_query': query})


def get_contact_details(request, contact_id):
    try:
        # ✅ FIX: handle empty or invalid contact_id
        if not contact_id or str(contact_id).strip() == "":
            return JsonResponse({
                'status': 'error',
                'message': 'No contact selected'
            }, status=400)

        # Fetch the contact by ID
        contact = Contact.objects.get(id=int(contact_id))

        # Return the contact details in JSON format
        return JsonResponse({
            'status': 'success',
            'data': {
                'contact_name': contact.person,  # Assuming the 'person' field stores the contact's name
                'mobile': contact.number,  # Assuming the 'number' field stores the mobile number
                'gst_number': contact.gst_number,  # Assuming the 'gst_number' field stores the GST number
                'address': contact.address,  # Ensure address is included here
            }
        })

    except Contact.DoesNotExist:
        # If contact is not found, return an error message with a 404 status code
        return JsonResponse({'status': 'error', 'message': 'Contact not found'}, status=404)

    except Exception as e:
        # ✅ EXTRA SAFETY (does not affect existing logic)
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=500)

def update_contact(request):
    if request.method == 'POST':
        contact_id = request.POST.get('contact_id')
        # Retrieve the contact object to be updated
        contact = Contact.objects.get(id=contact_id)

        # Update the contact fields
        contact.companyname = request.POST.get('companyname')
        contact.prefix = request.POST.get('prefix')
        contact.person = request.POST.get('person')
        contact.number = request.POST.get('number')
        contact.website = request.POST.get('website')
        contact.email = request.POST.get('email')
        contact.note1 = request.POST.get('note1')
        contact.note2 = request.POST.get('note2')
        contact.address = request.POST.get('address')
        contact.gsttype = request.POST.get('gsttype')

        # Handle the "active" checkbox, set "Active" or "Inactive"
        contact.active = 'Active' if request.POST.get('active') else 'Inactive'

        # Save the updated contact
        contact.save()

        # Redirect or render a success message
        return redirect('contact')


def delete_contact(request, contact_id):
    contact = get_object_or_404(Contact, id=contact_id)  # Get the contact or return 404

    # Store the contact details in ContactRecovery before deleting
    ContactRecovery.objects.create(
        companyname=contact.companyname,
        prefix=contact.prefix,
        person=contact.person,
        number=contact.number,
        website=contact.website,
        email=contact.email,
        note1=contact.note1,
        note2=contact.note2,
        address=contact.address,
        gsttype=contact.gsttype,
        active=contact.active,
        gst_number=contact.gst_number,
        state_name=contact.state_name
    )

    # Now delete the contact
    contact.delete()

    return redirect('contact')  # Redirect to the contact list


def edit_gst(request, contact_id):
    contact = get_object_or_404(Contact, id=contact_id)
    states = State.objects.all()

    if request.method == "POST":
        gst_number = request.POST.get("gst_number")
        state_name = request.POST.get("state_name")
        contact.gst_number = gst_number
        contact.state_name = state_name
        contact.save()
        return redirect("contact")

    return render(request, "edit_gst.html", {"contact": contact, "states": states})


# UOM starts here
def uom(request):
    query = request.GET.get('search', '')  # Get the search query from the input field
    # Filter UOMs based on the search query if provided
    uom = UOM.objects.filter(uom__icontains=query) if query else UOM.objects.all()

    if request.method == "POST":
        uom_name = request.POST.get('uom')
        gstuom = request.POST.get('gstuom')
        active = request.POST.get('active')

        UOM.objects.create(
            uom=uom_name,
            gstuom=gstuom,
            active=active
        )
        return redirect('uom')  # Refresh the UOM list page after adding

    return render(request, 'uom.html', {'uom': uom, 'search_query': query})


def update_uom(request):
    if request.method == "POST":
        uom_id = request.POST.get('uom_id')
        uom = request.POST.get('uom')
        gstuom = request.POST.get('gstuom')

        # Check if the checkbox is checked
        is_active = request.POST.get('active', 'Inactive')  # Defaults to 'Inactive' if not checked

        # Save or update the state
        data = UOM.objects.get(id=uom_id)
        data.uom = uom
        data.gstuom = gstuom
        data.active = is_active if is_active == 'Active' else 'Inactive'  # Save as 'Active' or 'Inactive'
        data.save()

        return redirect('uom')  # Replace with your redirect URL


def delete_uom(request, uom_id):
    uom = get_object_or_404(UOM, id=uom_id)

    # Store the UOM details in UOMRecovery before deleting
    UOMRecovery.objects.create(
        uom=uom.uom,
        gstuom=uom.gstuom,
        active=uom.active
    )

    # Now delete the UOM
    uom.delete()

    return redirect('uom')  # Redirect to the UOM list page


# UOM Ends here

# Item starts here
def item(request):
    query = request.GET.get('search', '')  # Get the search query from the input field
    # Filter items based on the search query if provided
    items = Item.objects.filter(
        itemname__icontains=query
    ) if query else Item.objects.all()

    uom = UOM.objects.all()

    if request.method == "POST":
        itemname = request.POST.get('itemname')
        prefix = request.POST.get('prefix')
        hsn = request.POST.get('hsn')
        uom = request.POST.get('uom')
        good = request.POST.get('good')
        rate = request.POST.get('rate')
        ratefrom = request.POST.get('ratefrom')
        description = request.POST.get('desc')
        gst = request.POST.get('gst')
        cgst = request.POST.get('cgst')
        sgst = request.POST.get('sgst')
        igst = request.POST.get('igst')
        active = request.POST.get('active')

        Item.objects.create(
            itemname=itemname,
            prefix=prefix,
            hsn=hsn,
            uom=uom,
            good=good,
            rate=rate,
            ratefrom=ratefrom,
            description=description,
            gst=gst,
            cgst=cgst,
            sgst=sgst,
            igst=igst,
            active=active
        )
        return redirect('item')
    return render(request, 'item.html', {'uom': uom, 'items': items, 'search_query': query})


def update_item(request):
    if request.method == 'POST':
        item_id = request.POST.get('item_id')
        # Retrieve the contact object to be updated
        contact = Item.objects.get(id=item_id)

        # Update the item fields
        contact.itemname = request.POST.get('itemname')
        contact.prefix = request.POST.get('prefix')
        contact.hsn = request.POST.get('hsncode')
        contact.uom = request.POST.get('uom')
        contact.good = request.POST.get('good')
        contact.rate = request.POST.get('rate')
        contact.ratefrom = request.POST.get('ratefrom')
        contact.description = request.POST.get('description')
        contact.gst = request.POST.get('gst')
        contact.cgst = request.POST.get('cgst')
        contact.sgst = request.POST.get('sgst')
        contact.igst = request.POST.get('igst')

        # Handle the "active" checkbox, set "Active" or "Inactive"
        contact.active = 'Active' if request.POST.get('active') else 'Inactive'

        # Save the updated contact
        contact.save()

        # Redirect or render a success message
        return redirect('item')


# Delete item function

def delete_item(request, item_id):
    try:
        # Retrieve the item by ID
        item = Item.objects.get(id=item_id)

        # Store item details in ItemRecovery before deleting
        ItemRecovery.objects.create(
            itemname=item.itemname,
            prefix=item.prefix,
            hsn=item.hsn,
            uom=item.uom,
            good=item.good,
            rate=item.rate,
            ratefrom=item.ratefrom,
            description=item.description,
            gst=item.gst,
            cgst=item.cgst,
            sgst=item.sgst,
            igst=item.igst,
            active=item.active
        )

        # Delete the item
        item.delete()

    except Item.DoesNotExist:
        pass  # Handle if the item does not exist

    return redirect('item')  # Redirect to the item list page


def get_item_details(request):
    item_id = request.GET.get('item_id')

    if not item_id:
        return JsonResponse({'error': 'Item ID is required'}, status=400)

    try:
        item = Item.objects.get(id=item_id)

        return JsonResponse({
            'item_id': item.id,
            'itemname': item.itemname,
            'description': item.description or '',
            'gst': item.gst,
            'rate': item.rate,
        })

    except Item.DoesNotExist:
        return JsonResponse({'error': 'Item not found'}, status=200)
        
        
from django.db.models.functions import Lower

from django.db.models import Q

def get_item_suggestions(request):
    query = request.GET.get('query', '').strip()

    if not query:
        return JsonResponse({"success": True, "items": []})

    words = query.split()  # ✅ split into multiple words

    q_filter = Q()
    for word in words:
        q_filter &= Q(itemname__icontains=word) | Q(description__icontains=word)

    items = Item.objects.filter(q_filter)

    data = []
    for item in items:
        data.append({
            "id": item.id,
            "itemname": item.itemname,
            "description": item.description or ""
        })

    return JsonResponse({
        "success": True,
        "items": data
    })


# def get_item_suggestions(request):
#     query = request.GET.get('query', '')
#     if query:
#         try:
#             # Fetch items that contain the query string
#             items = Item.objects.filter(itemname__icontains=query).values('itemname')
#             item_list = [item['itemname'] for item in items]
# 
#             if item_list:
#                 return JsonResponse({'success': True, 'items': item_list})
#             else:
#                 return JsonResponse({'success': False, 'error': 'No items found'})
#         except Exception as e:
#             # Catch any errors and return a descriptive message
#             return JsonResponse({'success': False, 'error': f"Error fetching items: {str(e)}"})
#     else:
#         return JsonResponse({'success': False, 'error': 'Query parameter is required'})


# def get_item_details(request, name):
#     try:
#         item = Item.objects.get(itemname=name)
#         data = {
#             'description': item.description,
#             'gst': item.gst,
#             'rate': item.rate,
#         }
#         print("Item Details:", data)  # Debugging line
#         return JsonResponse({'success': True, 'data': data})
#     except Item.DoesNotExist:
#         return JsonResponse({'success': False, 'error': f'Item with name "{name}" not found'})
#     except Exception as e:
#         return JsonResponse({'success': False, 'error': str(e)})


def bank(request):
    query = request.GET.get('search', '')  # Get the search query from the input field

    # Filter banks based on the search query if provided
    bank = Bank.objects.filter(
        bankname__icontains=query) if query else Bank.objects.all()  # If no search query, display all banks

    # Check if the request method is POST (form submission)
    if request.method == "POST":
        bankname = request.POST.get('bankname')
        accountNo = request.POST.get('accountNo')
        IFSC = request.POST.get('IFSC')
        address = request.POST.get('address')
        details = request.POST.get('details')
        active = request.POST.get('active')

        # Create a new bank entry
        Bank.objects.create(
            bankname=bankname,
            accountNo=accountNo,
            IFSC=IFSC,
            address=address,
            details=details,
            active=active
        )

        # Add a success message to be displayed to the user
        # messages.success(request, 'Bank added successfully!')

        # Redirect to the same page to prevent resubmission
        return redirect('bank')  # Ensure 'bank' is the correct name of the URL pattern

    return render(request, 'bank.html', {'bank': bank})


def update_bank(request):
    if request.method == 'POST':
        bank_id = request.POST.get('bank_id')
        # Retrieve the contact object to be updated
        bank = Bank.objects.get(id=bank_id)

        # Update the contact fields
        bank.bankname = request.POST.get('bankname')
        bank.accountNo = request.POST.get('accountNo')
        bank.IFSC = request.POST.get('IFSC')
        bank.address = request.POST.get('addres')
        bank.details = request.POST.get('details')

        # Handle the "active" checkbox, set "Active" or "Inactive"
        bank.active = 'Active' if request.POST.get('active') else 'Inactive'

        # Save the updated contact
        bank.save()

        # Redirect or render a success message
        return redirect('bank')


def delete_bank(request, bank_id):
    try:
        # Retrieve the bank by ID
        bank = Bank.objects.get(id=bank_id)

        # Store bank details in BankRecovery before deleting
        BankRecovery.objects.create(
            bankname=bank.bankname,
            accountNo=bank.accountNo,
            IFSC=bank.IFSC,
            address=bank.address,
            details=bank.details,
            active=bank.active
        )

        # Delete the bank record
        bank.delete()

    except Bank.DoesNotExist:
        pass  # Handle if the bank does not exist

    return redirect('bank')  # Redirect to the bank list page


def expense(request):
    query = request.GET.get('search', '')  # Get the search query from the input field

    # Filter expenses based on the search query if provided
    expenses = Expense.objects.filter(
        expense__icontains=query) if query else Expense.objects.all()  # If no search query, display all expenses

    # Check if the request method is POST (form submission)
    if request.method == "POST":
        expense_name = request.POST.get('expense')
        active = request.POST.get('active', 'Inactive')  # Default to 'Inactive'

        # Create a new expense entry
        Expense.objects.create(
            expense=expense_name,
            active=active
        )
        # After saving, add a success message and redirect back to the expense page
        messages.success(request, 'Expense added successfully!')
        return redirect('expense')  # Redirects to the expense page to display updated data

    return render(request, 'expense.html', {'expense': expenses})


def update_expense(request):
    if request.method == "POST":
        expense_id = request.POST.get('expense_id')
        expense_name = request.POST.get('expense')
        is_active = request.POST.get('active', 'Inactive')  # Default to 'Inactive'

        # Retrieve the expense record
        try:
            expense = Expense.objects.get(id=expense_id)
            expense.expense = expense_name
            expense.active = 'Active' if is_active == 'Active' else 'Inactive'
            expense.save()
        except Expense.DoesNotExist:
            pass  # Optionally handle the error if the expense is not found

        return redirect('expense')  # Redirect to the expense list page after updating


def delete_expense(request, expense_id):
    try:
        # Retrieve the expense by ID
        expense = Expense.objects.get(id=expense_id)

        # Store expense details in ExpenseRecovery before deleting
        ExpenseRecovery.objects.create(
            expense=expense.expense,
            active=expense.active
        )

        # Delete the expense record
        expense.delete()

    except Expense.DoesNotExist:
        pass  # Handle if the expense does not exist

    return redirect('expense')  # Redirect to the expense list page


def income(request):
    income = Income.objects.all()  # Get the first company in the database or None
    if request.method == "POST":
        incomev = request.POST.get('income')
        active = request.POST.get('active')

        Income.objects.create(
            income=incomev,
            active=active
        )
    return render(request, 'income.html', {'income': income})


def update_income(request):
    if request.method == "POST":
        income_id = request.POST.get('income_id')
        income = request.POST.get('income')

        # Check if the checkbox is checked
        is_active = request.POST.get('active', 'Inactive')  # Defaults to 'Inactive' if not checked

        # Save or update the state
        data = Income.objects.get(id=income_id)
        data.income = income
        data.active = is_active if is_active == 'Active' else 'Inactive'  # Save as 'Active' or 'Inactive'
        data.save()

        return redirect('income')  # Replace with your redirect URL


from django.db.models import Q


def pdf_invoice(request, invoice_number):
    # Logic to generate the PDF based on the invoice number
    invoice = Sale.objects.get(invoice_number=invoice_number)

    # Generate PDF (this is just an example, you'd likely use a PDF library)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{invoice_number}.pdf"'

    # Add your PDF generation logic here (e.g., using ReportLab or WeasyPrint)
    # For example:
    # pdf = generate_pdf(invoice)
    # response.write(pdf)

    return response


from django.http import JsonResponse
from django.shortcuts import render
# from django.template.loader import render_to_string
# from weasyprint import HTML
from django.db import transaction
from django.urls import reverse
import tempfile
import shutil
import os


# def generate_sales_invoice(request):
#     if request.method == 'POST':
#         try:
#             with transaction.atomic():
#                 # Ensure contact_id is provided and is a valid number
#                 contact_id = request.POST.get('contact')
#                 if not contact_id or not contact_id.isdigit():
#                     raise ValueError("Error fetching invoice: Field 'contact' is required and must be a valid number.")
#
#                 contact = Contact.objects.get(id=contact_id) if contact_id else None
#                 is_active = 'active' if request.POST.get('is_active') else 'cancelled'
#
#                 invoice_data = {
#                     'companygst': request.POST.get('companygst'),
#                     'last_inv': request.POST.get('last_inv'),
#                     'payment': request.POST.get('payment'),
#                     'invoice_no_prefix': request.POST.get('invoice_no_prefix'),
#                     'bill_date': request.POST.get('bill_date'),
#                     'invoice_number': request.POST.get('invoice_number'),
#                     'contact': contact_id,
#                     'address': request.POST.get('address'),
#                     'companyname': contact.companyname if contact else '',
#                     'contact_name': request.POST.get('contact_name'),
#                     'gst_number': request.POST.get('gst_number'),
#                     'statename': request.POST.get('statename'),
#                     'mobile': request.POST.get('mobile'),
#                     'pan_no': request.POST.get('pan_no'),
#                     'aadhar_no': request.POST.get('aadhar_no'),
#                     'e_way_bill_no': request.POST.get('e_way_bill_no'),
#                     'vehicle_no': request.POST.get('vehicle_no'),
#                     'order_ref_no': request.POST.get('order_ref_no'),
#                     'transporter': request.POST.get('transporter'),
#                     'sub_total': request.POST.get('sub_total'),
#                     'round_off_amount': request.POST.get('round_off_amount'),
#                     'bill_total': request.POST.get('bill_total'),
#                     'salesterms': request.POST.get('salesterms'),
#                     'bankdetails': request.POST.get('bankdetails'),
#                     'delivery_address': request.POST.get('delivery_address'),
#                     'is_active': is_active,
#                 }
#
#                 rows = len([key for key in request.POST if key.startswith('itemname_')])
#                 for i in range(rows):
#                     itemname = request.POST.get(f'itemname_{i}')
#                     if itemname:
#                         ti_value = 'on' if request.POST.get(f'ti_{i}') else 'off'
#
#                         row_data = {
#                             'itemname': itemname,
#                             'description': request.POST.get(f'description_{i}'),
#                             'gst': request.POST.get(f'gst_{i}'),
#                             'qty': float(request.POST.get(f'qty_{i}', 0)),
#                             'rate': request.POST.get(f'rate_{i}'),
#                             'amt': request.POST.get(f'amt_{i}'),
#                             'ti': ti_value,
#                             'b_rate': request.POST.get(f'b_rate_{i}'),
#                             'igst_percent': request.POST.get(f'igst_percent_{i}'),
#                             'sgst_percent': request.POST.get(f'sgst_percent_{i}'),
#                             'cgst_percent': request.POST.get(f'cgst_percent_{i}'),
#                             'sgst_amount': request.POST.get(f'sgst_amount_{i}'),
#                             'igst_amount': request.POST.get(f'igst_amount_{i}'),
#                             'cgst_amount': request.POST.get(f'cgst_amount_{i}'),
#                             'total_gst': request.POST.get(f'total_gst_{i}'),
#                             'st': request.POST.get(f'st_{i}'),
#                             'po_number': request.POST.get(f'po_number_{i}'),
#                             'indc_number': request.POST.get(f'indc_number_{i}'),
#                         }
#
#                         complete_data = {**invoice_data, **row_data}
#                         sale_invoice = Sale(**complete_data)
#                         sale_invoice.save()
#
#                         po_number = row_data['po_number']
#                         if po_number:
#                             po_item = SalesPO.objects.filter(po_number=po_number, itemname=itemname).first()
#                             if po_item:
#                                 billed_qty = row_data['qty']
#                                 if billed_qty <= po_item.balance:
#                                     po_item.bill_qty += billed_qty
#                                     po_item.balance -= billed_qty
#                                     po_item.save()
#                                 else:
#                                     raise ValueError(
#                                         f"Insufficient quantity for item {itemname} in PO {po_number}. Available balance: {po_item.balance}")
#                             else:
#                                 raise ValueError(f"Item {itemname} does not exist in PO {po_number}.")
#
#                         indc_number = row_data['indc_number']
#                         description = row_data['description']
#
#                         if indc_number:
#                             dc_item = IncomingDC.objects.filter(
#                                 indc_number=indc_number,
#                                 itemname=itemname
#                             ).filter(
#                                 Q(description__iexact=description) |
#                                 Q(description__icontains=description)
#                             ).first()
#
#                             if not dc_item:
#                                 potential_matches = IncomingDC.objects.filter(
#                                     indc_number=indc_number,
#                                     itemname=itemname
#                                 )
#                                 for entry in potential_matches:
#                                     if entry.description and entry.description.strip().lower() in description.strip().lower():
#                                         dc_item = entry
#                                         break
#
#                             if dc_item:
#                                 billed_qty = row_data['qty']
#                                 if billed_qty <= dc_item.balance_qty:
#                                     dc_item.bill_qty += billed_qty
#                                     dc_item.balance_qty -= billed_qty
#                                     dc_item.save()
#                                 else:
#                                     raise ValueError(
#                                         f"Insufficient quantity for item {itemname} in DC {indc_number}. Available balance: {dc_item.balance_qty}")
#                             else:
#                                 raise ValueError(
#                                     f"Item {itemname} with description '{description}' does not exist in DC {indc_number}.")
#
#                 invoice_number = request.POST.get('invoice_number') or sale_invoice.invoice_number
#                 if invoice_number:
#                     # Render the invoice HTML template
#                     invoice_html = render_to_string('invoice_template.html', {'invoice_data': invoice_data, 'rows': rows})
#
#                     # Generate the PDF file
#                     pdf_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
#                     pdf_path = pdf_file.name
#                     HTML(string=invoice_html).write_pdf(pdf_path)
#
#                     # Move the PDF to the appropriate folder
#                     shutil.move(pdf_path, os.path.join('media', 'invoices', os.path.basename(pdf_path)))
#
#                     # Generate the full URL for the PDF
#                     pdf_url = request.build_absolute_uri(f'/media/invoices/{os.path.basename(pdf_path)}')
#
#                     # Return the JSON response with the redirect URL and the PDF URL
#                     return JsonResponse({
#                         "redirect_url": f"{reverse('balajiprint', args=[invoice_number])}?last_inv={invoice_data['last_inv']}&pdf_url={pdf_url}",
#                         "pdf_url": pdf_url  # Include the PDF URL
#                     })
#                 else:
#                     raise ValueError("Sales Invoice not found.")  # Raise custom error if invoice number is not found
#
#         except ValueError as e:
#             return JsonResponse({"error": str(e)}, status=400)
#
#     sales_pos = SalesPO.objects.values('po_number', 'contact_name').distinct()
#     incoming_dcs = IncomingDC.objects.values('indc_number', 'contact_name').distinct()
#     contacts = Contact.objects.filter(active='Active').order_by('companyname')
#     states = State.objects.filter(active='Active').order_by('statename')
#     company = Companymaster.objects.first()
#
#     last_invoice = Sale.objects.order_by('-id').first()
#     next_invoice_number = int(
#         last_invoice.invoice_number) + 1 if last_invoice and last_invoice.invoice_number.isdigit() else 1
#     formatted_invoice_number = str(next_invoice_number).zfill(2)
#
#     return render(request, 'generate_sales_invoice.html', {
#         'contacts': contacts,
#         'states': states,
#         'company': company,
#         'sales_pos': sales_pos,
#         'incoming_dcs': incoming_dcs,
#         'next_invoice_number': formatted_invoice_number
#     })

#17-04-26
# def generate_sales_invoice(request):
#     if request.method == 'POST':
#         try:
#             with transaction.atomic():
#                 # Ensure contact_id is provided and is a valid number
#                 contact_id = request.POST.get('contact')
#                 if not contact_id or not contact_id.isdigit():
#                     raise ValueError("Error fetching invoice: Field 'contact' is required and must be a valid number.")
# 
#                 contact = Contact.objects.get(id=contact_id) if contact_id else None
#                 is_active = 'active' if request.POST.get('is_active') else 'cancelled'
# 
#                 last_inv_selected = request.POST.get('last_inv', 'print')
#                 payment_selected = request.POST.get('payment', '-----')
# 
#                 # Save selections to session
#                 request.session['last_inv_selected'] = last_inv_selected
#                 request.session['payment_selected'] = payment_selected
# 
#                 invoice_data = {
#                     'companygst': request.POST.get('companygst'),
#                     'last_inv': last_inv_selected,
#                     'payment': payment_selected,
#                     'invoice_no_prefix': request.POST.get('invoice_no_prefix'),
#                     'bill_date': request.POST.get('bill_date'),
#                     'invoice_number': request.POST.get('invoice_number'),
#                     'contact': contact_id,
#                     'address': request.POST.get('address'),
#                     'companyname': contact.companyname if contact else '',
#                     'contact_name': request.POST.get('contact_name'),
#                     'gst_number': request.POST.get('gst_number'),
#                     'statename': request.POST.get('statename'),
#                     'mobile': request.POST.get('mobile'),
#                     'pan_no': request.POST.get('pan_no'),
#                     'aadhar_no': request.POST.get('aadhar_no'),
#                     'e_way_bill_no': request.POST.get('e_way_bill_no'),
#                     'vehicle_no': request.POST.get('vehicle_no'),
#                     'order_ref_no': request.POST.get('order_ref_no'),
#                     'transporter': request.POST.get('transporter'),
#                     'sub_total': request.POST.get('sub_total'),
#                     'round_off_amount': request.POST.get('round_off_amount'),
#                     'bill_total': request.POST.get('bill_total'),
#                     'salesterms': request.POST.get('salesterms'),
#                     'bankdetails': request.POST.get('bankdetails'),
#                     'delivery_address': request.POST.get('delivery_address'),
#                     'is_active': is_active,
#                 }
# 
#                 rows = len([key for key in request.POST if key.startswith('itemname_')])
#                 for i in range(rows):
#                     itemname = request.POST.get(f'itemname_{i}')
#                     if itemname:
#                         ti_value = 'on' if request.POST.get(f'ti_{i}') else 'off'
# 
#                         row_data = {
#                             'itemname': itemname,
#                             'description': request.POST.get(f'description_{i}'),
#                             'gst': request.POST.get(f'gst_{i}'),
#                             'qty': float(request.POST.get(f'qty_{i}', 0)),
#                             'rate': request.POST.get(f'rate_{i}'),
#                             'amt': request.POST.get(f'amt_{i}'),
#                             'ti': ti_value,
#                             'b_rate': request.POST.get(f'b_rate_{i}'),
#                             'igst_percent': request.POST.get(f'igst_percent_{i}'),
#                             'sgst_percent': request.POST.get(f'sgst_percent_{i}'),
#                             'cgst_percent': request.POST.get(f'cgst_percent_{i}'),
#                             'sgst_amount': request.POST.get(f'sgst_amount_{i}'),
#                             'igst_amount': request.POST.get(f'igst_amount_{i}'),
#                             'cgst_amount': request.POST.get(f'cgst_amount_{i}'),
#                             'total_gst': request.POST.get(f'total_gst_{i}'),
#                             'st': request.POST.get(f'st_{i}'),
#                             'po_number': request.POST.get(f'po_number_{i}'),
#                             'indc_number': request.POST.get(f'indc_number_{i}'),
#                         }
# 
#                         complete_data = {**invoice_data, **row_data}
#                         sale_invoice = Sale(**complete_data)
#                         sale_invoice.save()
# 
#                         po_number = row_data['po_number']
#                         if po_number:
#                             po_item = SalesPO.objects.filter(po_number=po_number, itemname=itemname).first()
#                             if po_item:
#                                 billed_qty = row_data['qty']
#                                 if billed_qty <= po_item.balance:
#                                     po_item.bill_qty += billed_qty
#                                     po_item.balance -= billed_qty
#                                     po_item.save()
#                                 else:
#                                     raise ValueError(
#                                         f"Insufficient quantity for item {itemname} in PO {po_number}. Available balance: {po_item.balance}")
#                             else:
#                                 raise ValueError(f"Item {itemname} does not exist in PO {po_number}.")
# 
#                         indc_number = row_data['indc_number']
#                         description = row_data['description']
# 
#                         if indc_number:
#                             dc_item = IncomingDC.objects.filter(
#                                 indc_number=indc_number,
#                                 itemname=itemname
#                             ).filter(
#                                 Q(description__iexact=description) |
#                                 Q(description__icontains=description)
#                             ).first()
# 
#                             if not dc_item:
#                                 potential_matches = IncomingDC.objects.filter(
#                                     indc_number=indc_number,
#                                     itemname=itemname
#                                 )
#                                 for entry in potential_matches:
#                                     if entry.description and entry.description.strip().lower() in description.strip().lower():
#                                         dc_item = entry
#                                         break
# 
#                             if dc_item:
#                                 billed_qty = row_data['qty']
#                                 if billed_qty <= dc_item.balance_qty:
#                                     dc_item.bill_qty += billed_qty
#                                     dc_item.balance_qty -= billed_qty
#                                     dc_item.save()
#                                 else:
#                                     raise ValueError(
#                                         f"Insufficient quantity for item {itemname} in DC {indc_number}. Available balance: {dc_item.balance_qty}")
#                             else:
#                                 raise ValueError(
#                                     f"Item {itemname} with description '{description}' does not exist in DC {indc_number}.")
# 
#                 invoice_number = request.POST.get('invoice_number') or sale_invoice.invoice_number
#                 if invoice_number:
#                     pdf_url = request.build_absolute_uri(reverse('pdf_invoice', args=[invoice_number]))
#                     return JsonResponse({
#                         "redirect_url": f"{reverse('balajiprint', args=[invoice_number])}?last_inv={last_inv_selected}&pdf_url={pdf_url}"
#                     })
#                 else:
#                     raise ValueError("Sales Invoice not found.")
# 
#         except ValueError as e:
#             return JsonResponse({"error": str(e)}, status=400)
# 
#     sales_pos = SalesPO.objects.values('po_number', 'contact_name').distinct()
#     incoming_dcs = IncomingDC.objects.values('indc_number', 'contact_name').distinct()
#     contacts = Contact.objects.filter(active='Active').order_by('companyname')
#     states = State.objects.filter(active='Active').order_by('statename')
#     company = Companymaster.objects.first()
# 
#     last_invoice = Sale.objects.order_by('-id').first()
#     next_invoice_number = int(last_invoice.invoice_number) + 1 if last_invoice and last_invoice.invoice_number.isdigit() else 1
#     formatted_invoice_number = str(next_invoice_number).zfill(3)
# 
#     # Get previous selections from session or default
#     last_inv_selected = request.session.get('last_inv_selected', 'print')
#     payment_selected = request.session.get('payment_selected', '-----')
# 
#     return render(request, 'generate_sales_invoice.html', {
#         'contacts': contacts,
#         'states': states,
#         'company': company,
#         'sales_pos': sales_pos,
#         'incoming_dcs': incoming_dcs,
#         'next_invoice_number': formatted_invoice_number,
#         'last_inv_selected': last_inv_selected,
#         'payment_selected': payment_selected
#     })



#02-05-2023
# def generate_sales_invoice(request):
#     if request.method == 'POST':
#         try:
#             with transaction.atomic():
#                 # Ensure contact_id is provided and is a valid number
#                 contact_id = request.POST.get('contact')
#                 if not contact_id or not contact_id.isdigit():
#                     raise ValueError("Error fetching invoice: Field 'contact' is required and must be a valid number.")
#
#                 contact = Contact.objects.get(id=contact_id) if contact_id else None
#                 is_active = 'active' if request.POST.get('is_active') else 'cancelled'
#
#                 last_inv_selected = request.POST.get('last_inv', 'print')
#                 payment_selected = request.POST.get('payment', '-----')
#
#                 # Save selections to session
#                 request.session['last_inv_selected'] = last_inv_selected
#                 request.session['payment_selected'] = payment_selected
#
#                 invoice_data = {
#                     'companygst': request.POST.get('companygst'),
#                     'last_inv': last_inv_selected,
#                     'payment': payment_selected,
#                     'invoice_no_prefix': request.POST.get('invoice_no_prefix'),
#                     'bill_date': request.POST.get('bill_date'),
#                     'invoice_number': request.POST.get('invoice_number'),
#                     'contact': contact_id,
#                     'address': request.POST.get('address'),
#                     'companyname': contact.companyname if contact else '',
#                     'contact_name': request.POST.get('contact_name'),
#                     'gst_number': request.POST.get('gst_number'),
#                     'statename': request.POST.get('statename'),
#                     'mobile': request.POST.get('mobile'),
#                     'pan_no': request.POST.get('pan_no'),
#                     'aadhar_no': request.POST.get('aadhar_no'),
#                     'e_way_bill_no': request.POST.get('e_way_bill_no'),
#                     'vehicle_no': request.POST.get('vehicle_no'),
#                     'order_ref_no': request.POST.get('order_ref_no'),
#                     'transporter': request.POST.get('transporter'),
#                     'sub_total': request.POST.get('sub_total'),
#                     'round_off_amount': request.POST.get('round_off_amount'),
#                     'bill_total': request.POST.get('bill_total'),
#                     'salesterms': request.POST.get('salesterms'),
#                     'bankdetails': request.POST.get('bankdetails'),
#                     'delivery_address': request.POST.get('delivery_address'),
#                     'is_active': is_active,
#                 }
#
#                 rows = len([key for key in request.POST if key.startswith('itemname_')])
#                 for i in range(rows):
#                     itemname = request.POST.get(f'itemname_{i}')
#                     if itemname:
#                         ti_value = 'on' if request.POST.get(f'ti_{i}') else 'off'
#
#                         row_data = {
#                             'itemname': itemname,
#                             'description': request.POST.get(f'description_{i}'),
#                             'gst': request.POST.get(f'gst_{i}'),
#                             'qty': float(request.POST.get(f'qty_{i}', 0)),
#                             'rate': request.POST.get(f'rate_{i}'),
#                             'amt': request.POST.get(f'amt_{i}'),
#                             'ti': ti_value,
#                             'b_rate': request.POST.get(f'b_rate_{i}'),
#                             'igst_percent': request.POST.get(f'igst_percent_{i}'),
#                             'sgst_percent': request.POST.get(f'sgst_percent_{i}'),
#                             'cgst_percent': request.POST.get(f'cgst_percent_{i}'),
#                             'sgst_amount': request.POST.get(f'sgst_amount_{i}'),
#                             'igst_amount': request.POST.get(f'igst_amount_{i}'),
#                             'cgst_amount': request.POST.get(f'cgst_amount_{i}'),
#                             'total_gst': request.POST.get(f'total_gst_{i}'),
#                             'st': request.POST.get(f'st_{i}'),
#                             'po_number': request.POST.get(f'po_number_{i}'),
#                             'indc_number': request.POST.get(f'indc_number_{i}'),
#                         }
#
#                         complete_data = {**invoice_data, **row_data}
#                         sale_invoice = Sale(**complete_data)
#                         sale_invoice.save()
#
#                         # ✅ FIXED PO LOGIC (ONLY THIS PART CHANGED)
#                         po_number = row_data['po_number']
#                         if po_number:
#                             description = row_data['description']
#
#                             po_item = SalesPO.objects.filter(
#                                 po_number=po_number,
#                                 itemname=itemname
#                             ).filter(
#                                 Q(description__iexact=description) |
#                                 Q(description__icontains=description)
#                             ).first()
#
#                             # fallback (same as DC logic)
#                             if not po_item:
#                                 potential_matches = SalesPO.objects.filter(
#                                     po_number=po_number,
#                                     itemname=itemname
#                                 )
#                                 for entry in potential_matches:
#                                     if entry.description and description:
#                                         if entry.description.strip().lower() in description.strip().lower():
#                                             po_item = entry
#                                             break
#
#                             if po_item:
#                                 billed_qty = row_data['qty']
#                                 if billed_qty <= po_item.balance:
#                                     po_item.bill_qty += billed_qty
#                                     po_item.balance -= billed_qty
#                                     po_item.save()
#                                 else:
#                                     raise ValueError(
#                                         f"Insufficient quantity for item {itemname} in PO {po_number}. Available balance: {po_item.balance}"
#                                     )
#                             else:
#                                 raise ValueError(
#                                     f"Item {itemname} with description '{description}' does not exist in PO {po_number}."
#                                 )
#
#                         # ----------- DC LOGIC (UNCHANGED) -----------
#                         indc_number = row_data['indc_number']
#                         description = row_data['description']
#
#                         if indc_number:
#                             dc_item = IncomingDC.objects.filter(
#                                 indc_number=indc_number,
#                                 itemname=itemname
#                             ).filter(
#                                 Q(description__iexact=description) |
#                                 Q(description__icontains=description)
#                             ).first()
#
#                             if not dc_item:
#                                 potential_matches = IncomingDC.objects.filter(
#                                     indc_number=indc_number,
#                                     itemname=itemname
#                                 )
#                                 for entry in potential_matches:
#                                     if entry.description and entry.description.strip().lower() in description.strip().lower():
#                                         dc_item = entry
#                                         break
#
#                             if dc_item:
#                                 billed_qty = row_data['qty']
#                                 if billed_qty <= dc_item.balance_qty:
#                                     dc_item.bill_qty += billed_qty
#                                     dc_item.balance_qty -= billed_qty
#                                     dc_item.save()
#                                 else:
#                                     raise ValueError(
#                                         f"Insufficient quantity for item {itemname} in DC {indc_number}. Available balance: {dc_item.balance_qty}"
#                                     )
#                             else:
#                                 raise ValueError(
#                                     f"Item {itemname} with description '{description}' does not exist in DC {indc_number}."
#                                 )
#
#                 invoice_number = request.POST.get('invoice_number') or sale_invoice.invoice_number
#                 if invoice_number:
#                     pdf_url = request.build_absolute_uri(reverse('pdf_invoice', args=[invoice_number]))
#                     return JsonResponse({
#                         "redirect_url": f"{reverse('balajiprint', args=[invoice_number])}?last_inv={last_inv_selected}&pdf_url={pdf_url}"
#                     })
#                 else:
#                     raise ValueError("Sales Invoice not found.")
#
#         except ValueError as e:
#             return JsonResponse({"error": str(e)}, status=400)
#
#     sales_pos = SalesPO.objects.values('po_number', 'contact_name').distinct()
#     incoming_dcs = IncomingDC.objects.values('indc_number', 'contact_name').distinct()
#     contacts = Contact.objects.filter(active='Active').order_by('companyname')
#     states = State.objects.filter(active='Active').order_by('statename')
#     company = Companymaster.objects.first()
#
#     last_invoice = Sale.objects.order_by('-id').first()
#     next_invoice_number = int(last_invoice.invoice_number) + 1 if last_invoice and last_invoice.invoice_number.isdigit() else 1
#     formatted_invoice_number = str(next_invoice_number).zfill(3)
#
#     last_inv_selected = request.session.get('last_inv_selected', 'print')
#     payment_selected = request.session.get('payment_selected', '-----')
#
#     return render(request, 'generate_sales_invoice.html', {
#         'contacts': contacts,
#         'states': states,
#         'company': company,
#         'sales_pos': sales_pos,
#         'incoming_dcs': incoming_dcs,
#         'next_invoice_number': formatted_invoice_number,
#         'last_inv_selected': last_inv_selected,
#         'payment_selected': payment_selected
#     })



#09-05-26
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.urls import reverse

from django.http import JsonResponse
from django.db import transaction
from django.urls import reverse
from django.shortcuts import render
from django.db.models.functions import Lower


def generate_sales_invoice(request):

    if request.method == 'POST':

        try:

            with transaction.atomic():

                # Ensure contact_id is provided and is a valid number
                contact_id = request.POST.get('contact')

                if not contact_id or not contact_id.isdigit():
                    raise ValueError(
                        "Error fetching invoice: Field 'contact' is required and must be a valid number."
                    )

                contact = Contact.objects.get(id=contact_id) if contact_id else None

                is_active = 'active' if request.POST.get('is_active') else 'cancelled'

                last_inv_selected = request.POST.get('last_inv', 'print')

                payment_selected = request.POST.get('payment', '-----')

                # Save selections to session
                request.session['last_inv_selected'] = last_inv_selected
                request.session['payment_selected'] = payment_selected

                invoice_data = {

                    'companygst': request.POST.get('companygst'),
                    'last_inv': last_inv_selected,
                    'payment': payment_selected,
                    'invoice_no_prefix': request.POST.get('invoice_no_prefix'),
                    'bill_date': request.POST.get('bill_date'),
                    'invoice_number': request.POST.get('invoice_number'),
                    'contact': contact_id,
                    'address': request.POST.get('address'),
                    'companyname': contact.companyname if contact else '',
                    'contact_name': request.POST.get('contact_name'),
                    'gst_number': request.POST.get('gst_number'),
                    'statename': request.POST.get('statename'),
                    'mobile': request.POST.get('mobile'),
                    'pan_no': request.POST.get('pan_no'),
                    'aadhar_no': request.POST.get('aadhar_no'),
                    'e_way_bill_no': request.POST.get('e_way_bill_no'),
                    'vehicle_no': request.POST.get('vehicle_no'),
                    'order_ref_no': request.POST.get('order_ref_no'),
                    'transporter': request.POST.get('transporter'),
                    'sub_total': request.POST.get('sub_total'),
                    'round_off_amount': request.POST.get('round_off_amount'),
                    'bill_total': request.POST.get('bill_total'),
                    'salesterms': request.POST.get('salesterms'),
                    'bankdetails': request.POST.get('bankdetails'),
                    'delivery_address': request.POST.get('delivery_address'),
                    'is_active': is_active,

                }

                #rows = len([
                 #   key for key in request.POST
                 #   if key.startswith('itemname_')
                #])

                for i in range(100):

                    itemname = request.POST.get(f'itemname_{i}')
                
                    if itemname:
                
                        ti_value = 'on' if request.POST.get(f'ti_{i}') else 'off'
                
                        row_data = {
                
                            'itemname': itemname.strip(),
                
                            'description': request.POST.get(
                                f'description_{i}'
                            ),
                
                            'gst': request.POST.get(f'gst_{i}'),
                
                            'qty': float(
                                request.POST.get(f'qty_{i}', 0)
                            ),
                
                            'rate': request.POST.get(f'rate_{i}'),
                
                            'amt': request.POST.get(f'amt_{i}'),
                
                            'ti': ti_value,
                
                            'b_rate': request.POST.get(f'b_rate_{i}'),
                
                            'igst_percent': request.POST.get(
                                f'igst_percent_{i}'
                            ),
                
                            'sgst_percent': request.POST.get(
                                f'sgst_percent_{i}'
                            ),
                
                            'cgst_percent': request.POST.get(
                                f'cgst_percent_{i}'
                            ),
                
                            'sgst_amount': request.POST.get(
                                f'sgst_amount_{i}'
                            ),
                
                            'igst_amount': request.POST.get(
                                f'igst_amount_{i}'
                            ),
                
                            'cgst_amount': request.POST.get(
                                f'cgst_amount_{i}'
                            ),
                
                            'total_gst': request.POST.get(
                                f'total_gst_{i}'
                            ),
                
                            'st': request.POST.get(f'st_{i}'),
                
                            'po_number': request.POST.get('sales_po'),
                
                            'indc_number': request.POST.get('sales_dc'),
                
                        }
                
                        complete_data = {
                            **invoice_data,
                            **row_data
                        }
                
                        sale_invoice = Sale(**complete_data)
                
                        sale_invoice.save()
                
                        # KEEP YOUR EXISTING PO LOGIC HERE
                        # KEEP YOUR EXISTING DC LOGIC HERE

                        # ==================================================
                        # FINAL UPDATED PO LOGIC
                        # ==================================================
                        # ==================================================
                        # FINAL WORKING PO LOGIC
                        # ==================================================
                        
                        po_number = row_data['po_number']
                        
                        if po_number:
                        
                            description = (
                                row_data['description'] or ''
                            ).strip().lower()
                        
                            itemname_clean = (
                                row_data['itemname'] or ''
                            ).strip().lower()
                        
                            billed_qty = float(row_data['qty'])
                        
                            po_items = SalesPO.objects.filter(
                                po_number=po_number,
                                balance__gt=0
                            )
                        
                            po_item = None
                        
                            # =========================================
                            # PRIORITY 1:
                            # EXACT DESCRIPTION MATCH
                            # =========================================
                        
                            if description:
                        
                                for entry in po_items:
                        
                                    db_desc = (
                                        entry.description or ''
                                    ).strip().lower()
                        
                                    if db_desc == description:
                        
                                        po_item = entry
                                        break
                        
                            # =========================================
                            # PRIORITY 2:
                            # PARTIAL DESCRIPTION MATCH
                            # =========================================
                        
                            if not po_item and description:
                        
                                for entry in po_items:
                        
                                    db_desc = (
                                        entry.description or ''
                                    ).strip().lower()
                        
                                    if db_desc in description:
                        
                                        po_item = entry
                                        break
                        
                                    elif description in db_desc:
                        
                                        po_item = entry
                                        break
                        
                            # =========================================
                            # PRIORITY 3:
                            # ITEMNAME MATCH
                            # =========================================
                        
                            if not po_item:
                        
                                for entry in po_items:
                        
                                    db_item = (
                                        entry.itemname or ''
                                    ).strip().lower()
                        
                                    if db_item == itemname_clean:
                        
                                        po_item = entry
                                        break
                        
                                    elif db_item in itemname_clean:
                        
                                        po_item = entry
                                        break
                        
                                    elif itemname_clean in db_item:
                        
                                        po_item = entry
                                        break
                        
                            # =========================================
                            # ITEM NOT FOUND
                            # =========================================
                        
                            if not po_item:
                        
                                raise ValueError(
                                    f"Item {itemname} does not exist "
                                    f"in PO {po_number}."
                                )
                        
                            # =========================================
                            # UPDATE BALANCE
                            # =========================================
                        
                            current_balance = float(
                                po_item.balance or 0
                            )
                        
                            if billed_qty <= current_balance:
                        
                                po_item.bill_qty = float(
                                    po_item.bill_qty or 0
                                ) + billed_qty
                        
                                po_item.balance = (
                                    current_balance - billed_qty
                                )
                        
                                po_item.save()
                        
                            else:
                        
                                raise ValueError(
                                    f"Insufficient quantity for item "
                                    f"{itemname} in PO {po_number}. "
                                    f"Available balance: "
                                    f"{po_item.balance}"
                                )
                        # ==================================================
                        # FINAL UPDATED DC LOGIC
                        # ==================================================

                        indc_number = row_data['indc_number']

                        if indc_number:

                            description = (
                                row_data['description'] or ''
                            ).strip().lower()

                            itemname_clean = (
                                row_data['itemname'] or ''
                            ).strip().lower()

                            dc_items = IncomingDC.objects.filter(
                                indc_number=indc_number,
                                balance_qty__gt=0
                            ).order_by('-id')

                            dc_item = None

                            # =========================================
                            # PRIORITY 1 -> EXACT DESCRIPTION MATCH
                            # =========================================

                            for entry in dc_items:

                                db_desc = (
                                    entry.description or ''
                                ).strip().lower()

                                if db_desc == description:

                                    dc_item = entry
                                    break

                            # =========================================
                            # PRIORITY 2 -> PARTIAL DESCRIPTION MATCH
                            # =========================================

                            if not dc_item:

                                for entry in dc_items:

                                    db_desc = (
                                        entry.description or ''
                                    ).strip().lower()

                                    if db_desc in description:

                                        dc_item = entry
                                        break

                                    elif description in db_desc:

                                        dc_item = entry
                                        break

                            # =========================================
                            # PRIORITY 3 -> ITEMNAME MATCH
                            # =========================================

                            if not dc_item:

                                for entry in dc_items:

                                    db_item = (
                                        entry.itemname or ''
                                    ).strip().lower()

                                    if db_item == itemname_clean:

                                        dc_item = entry
                                        break

                                    elif db_item in itemname_clean:

                                        dc_item = entry
                                        break

                                    elif itemname_clean in db_item:

                                        dc_item = entry
                                        break

                            if dc_item:

                                billed_qty = float(row_data['qty'])

                                if billed_qty <= dc_item.balance_qty:

                                    dc_item.bill_qty += billed_qty

                                    dc_item.balance_qty -= billed_qty

                                    dc_item.save()

                                else:

                                    raise ValueError(
                                        f"Insufficient quantity for item "
                                        f"{itemname} in DC {indc_number}. "
                                        f"Available balance: "
                                        f"{dc_item.balance_qty}"
                                    )

                            else:

                                raise ValueError(
                                    f"Item {itemname} does not exist "
                                    f"in DC {indc_number}."
                                )

                invoice_number = (
                    request.POST.get('invoice_number')
                    or sale_invoice.invoice_number
                )

                if invoice_number:

                    pdf_url = request.build_absolute_uri(
                        reverse(
                            'pdf_invoice',
                            args=[invoice_number]
                        )
                    )

                    return JsonResponse({

                        "redirect_url":
                            f"{reverse('balajiprint', args=[invoice_number])}"
                            f"?last_inv={last_inv_selected}"
                            f"&pdf_url={pdf_url}"

                    })

                else:

                    raise ValueError("Sales Invoice not found.")

        except ValueError as e:

            return JsonResponse({
                "error": str(e)
            }, status=400)

    sales_pos = SalesPO.objects.values(
        'po_number',
        'contact_name'
    ).distinct()

    incoming_dcs = IncomingDC.objects.values(
        'indc_number',
        'contact_name'
    ).distinct()

    contacts = Contact.objects.filter(
        active='Active'
    ).order_by('companyname')

    states = State.objects.filter(
        active='Active'
    ).order_by('statename')

    company = Companymaster.objects.first()

    last_invoice = Sale.objects.order_by('-id').first()

    next_invoice_number = (
        int(last_invoice.invoice_number) + 1
        if last_invoice
        and last_invoice.invoice_number.isdigit()
        else 1
    )

    formatted_invoice_number = str(
        next_invoice_number
    ).zfill(3)

    last_inv_selected = request.session.get(
        'last_inv_selected',
        'print'
    )

    payment_selected = request.session.get(
        'payment_selected',
        '-----'
    )

    return render(request, 'generate_sales_invoice.html', {

        'contacts': contacts,

        'states': states,

        'company': company,

        'sales_pos': sales_pos,

        'incoming_dcs': incoming_dcs,

        'next_invoice_number': formatted_invoice_number,

        'last_inv_selected': last_inv_selected,

        'payment_selected': payment_selected

    })    
def get_item_gst(request):

    itemname = request.GET.get('itemname')

    if not itemname:
        return JsonResponse({'gst': 0})

    item = Item.objects.annotate(
        lower_name=Lower('itemname')
    ).filter(
        lower_name=itemname.lower()
    ).first()

    if item and item.gst is not None:
        return JsonResponse({
            'gst': float(item.gst)
        })

    return JsonResponse({
        'gst': 0
    })


def get_po_items(request):

    po_number = request.GET.get('po_number')

    po_items = SalesPO.objects.filter(
        po_number=po_number,
        balance__gt=0
    )

    items = []

    for item in po_items:

        items.append({
            'itemname': item.itemname,
            'description': item.description,
            'gst': item.gst,
            'qty': item.balance,
            'rate': item.rate,
            'ti': getattr(item, 'ti', 'off'),
            'po_number': item.po_number,
        })

    return JsonResponse({
        'success': True,
        'items': items
    })


def get_dc_items(request):

    indc_number = request.GET.get('indc_number')

    dc_items = IncomingDC.objects.filter(
        indc_number=indc_number,
        balance_qty__gt=0
    )

    items = []

    for item in dc_items:

        items.append({
            'itemname': item.itemname,
            'description': item.description,
            'gst': getattr(item, 'gst', 0),
            'qty': item.balance_qty,
            'rate': getattr(item, 'rate', 0),
            'ti': getattr(item, 'ti', 'off'),
            'indc_number': item.indc_number,
        })

    return JsonResponse({
        'success': True,
        'items': items
    })

def salesinvoiceprint(request, invoice_number):
    company = Companymaster.objects.first()
    try:
        invoice_number_str = str(invoice_number).zfill(2).strip()
        invoice = Sale.objects.filter(invoice_number__iexact=invoice_number_str).first()
        if not invoice:
            return JsonResponse({"error": "Sales Invoice not found."}, status=404)

        items = Sale.objects.filter(invoice_number=invoice_number_str)
        total_amt = sum(float(item.amt) if item.st else 0 for item in items)
        total_igst = sum(float(item.igst_amount) if item.igst_amount else 0 for item in items)
        total_cgst = sum(float(item.cgst_amount) if item.cgst_amount else 0 for item in items)
        total_sgst = sum(float(item.sgst_amount) if item.sgst_amount else 0 for item in items)
        total_gst = total_cgst + total_sgst + total_igst  # Add IGST to total GST

        item_details = []
        for item in items:
            matching_item = Item.objects.filter(itemname=item.itemname).first()
            detail = {
                'itemname': item.itemname,
                'description': item.description or (matching_item.description if matching_item else None),
            }

            item_details.append({
                'item': item,
                'uom': matching_item.uom if matching_item else None,
                'hsncode': matching_item.hsn if matching_item else None,
                'cgst_percent': item.cgst_percent,  # Ensure CGST percent is passed
                'sgst_percent': item.sgst_percent,  # Ensure SGST percent is passed
                'cgst_amount': item.cgst_amount if item.cgst_amount is not None else 0,  # Ensure CGST amount is passed
                'sgst_amount': item.sgst_amount if item.sgst_amount is not None else 0,  # Ensure SGST amount is passed
                'total_gst': (item.cgst_amount if item.cgst_amount is not None else 0) + (
                    item.sgst_amount if item.sgst_amount is not None else 0),  # Total GST (CGST + SGST)
                'detail': detail,
            })

        total_rows = 15
        blank_rows = max(0, total_rows - len(item_details))
        contact = Contact.objects.filter(id=invoice.contact).first()
        last_inv = request.GET.get('last_inv', invoice.last_inv)
        show_itemname = last_inv in ['print', 'item_only', 'desc_item']
        show_description = last_inv in ['desc_only', 'desc_item']

        delivery_address = invoice.delivery_address if invoice.delivery_address else None

        # invoice_data = {
        #     'invoice': invoice,
        #     'items': item_details,
        #     'contact': contact,
        #     'company': company,
        #     'total_cgst': total_cgst,
        #     'total_sgst': total_sgst,
        #     'total_gst': total_gst,
        #     'total_amt': total_amt,
        #     'copy_type': last_inv,
        #     'blank_rows': blank_rows,
        #     'total_rows': total_rows,
        #     'delivery_address': delivery_address,  # Add delivery address to context
        #     'show_itemname': invoice.last_inv == 'item_only' or invoice.last_inv == 'desc_item',
        #     'show_description': invoice.last_inv == 'desc_only' or invoice.last_inv == 'desc_item'
        # }

        return render(request, 'salesinvoiceprint.html', {
            'invoice': invoice,
            'items': item_details,
            'contact': contact,
            'company': company,
            'total_cgst': total_cgst,
            'total_sgst': total_sgst,
            'total_gst': total_gst,
            'total_igst': total_igst,
            'total_amt': total_amt,
            'show_itemname': show_itemname,
            'show_description': show_description,
            'delivery_address': delivery_address,
            'blank_rows': blank_rows
        })


    except Exception as e:
        print(f"Unexpected error: {e}")
        return JsonResponse({"error": f"Error fetching invoice: {str(e)}"}, status=500)


def bill_print(request, invoice_number):
    company = Companymaster.objects.first()
    try:
        invoice_number_str = str(invoice_number).zfill(2).strip()
        invoice = Sale.objects.filter(invoice_number__iexact=invoice_number_str).first()
        if not invoice:
            return JsonResponse({"error": "Sales Invoice not found."}, status=404)

        items = Sale.objects.filter(invoice_number=invoice_number_str)
        total_amt = sum(float(item.amt) if item.st else 0 for item in items)
        total_igst = sum(float(item.igst_amount) if item.igst_amount else 0 for item in items)
        total_cgst = sum(float(item.cgst_amount) if item.cgst_amount else 0 for item in items)
        total_sgst = sum(float(item.sgst_amount) if item.sgst_amount else 0 for item in items)
        total_gst = total_cgst + total_sgst + total_igst  # Add IGST to total GST

        item_details = []
        for item in items:
            matching_item = Item.objects.filter(itemname=item.itemname).first()
            detail = {
                'itemname': item.itemname,
                'description': item.description or (matching_item.description if matching_item else None),
            }

            item_details.append({
                'item': item,
                'uom': matching_item.uom if matching_item else None,
                'hsncode': matching_item.hsn if matching_item else None,
                'detail': detail,
            })

        total_rows = 15
        blank_rows = max(0, total_rows - len(item_details))
        contact = Contact.objects.filter(id=invoice.contact).first()
        last_inv = request.GET.get('last_inv', invoice.last_inv)
        show_itemname = last_inv in ['print', 'item_only', 'desc_item']
        show_description = last_inv in ['desc_only', 'desc_item']

        delivery_address = invoice.delivery_address if invoice.delivery_address else None

        # invoice_data = {
        #     'invoice': invoice,
        #     'items': item_details,
        #     'contact': contact,
        #     'company': company,
        #     'total_cgst': total_cgst,
        #     'total_sgst': total_sgst,
        #     'total_gst': total_gst,
        #     'total_amt': total_amt,
        #     'copy_type': last_inv,
        #     'blank_rows': blank_rows,
        #     'total_rows': total_rows,
        #     'delivery_address': delivery_address,  # Add delivery address to context
        #     'show_itemname': invoice.last_inv == 'item_only' or invoice.last_inv == 'desc_item',
        #     'show_description': invoice.last_inv == 'desc_only' or invoice.last_inv == 'desc_item'
        # }

        return render(request, 'bill_print.html', {
            'invoice': invoice,
            'items': item_details,
            'contact': contact,
            'company': company,
            'total_cgst': total_cgst,
            'total_sgst': total_sgst,
            'total_gst': total_gst,
            'total_igst': total_igst,
            'total_amt': total_amt,
            'show_itemname': show_itemname,
            'show_description': show_description,
            'delivery_address': delivery_address,
            'blank_rows': blank_rows
        })


    except Exception as e:
        print(f"Unexpected error: {e}")
        return JsonResponse({"error": f"Error fetching invoice: {str(e)}"}, status=500)


from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Sale, Contact, Companymaster, State


def round_float(value):
    try:
        # Ensure the value is not None before converting to float
        if value is None or value == '':
            return 0.0  # Return 0.0 if the value is None or empty
        return round(float(value), 2)
    except (ValueError, TypeError):
        return 0.0  # Return 0.0 if an error occurs


from django.contrib import messages
from django.shortcuts import render, redirect
from datetime import datetime
from .models import Sale, Contact, SalesPO, IncomingDC, Companymaster, State


def round_float(value):
    try:
        return round(float(value), 2)
    except (ValueError, TypeError):
        return 0.0



# def edit_sales_invoice(request, invoice_number):
#     sales_invoice = Sale.objects.filter(invoice_number=invoice_number).first()
# 
#     if not sales_invoice:
#         messages.error(request, "Sales Invoice not found. Please check the invoice number and try again.")
#         return redirect('edit_sales_invoice')
# 
#     if request.method == 'POST':
#         try:
#             sales_invoice.companygst = request.POST.get('companygst')
#             sales_invoice.last_inv = request.POST.get('last_inv')
#             sales_invoice.payment = request.POST.get('payment')
#             sales_invoice.invoice_no_prefix = request.POST.get('invoice_no_prefix')
#             sales_invoice.invoice_number = request.POST.get('invoice_number')
#             sales_invoice.contact_name = request.POST.get('contact_name')
#             sales_invoice.gst_number = request.POST.get('gst_number')
#             sales_invoice.statename = request.POST.get('statename')
#             sales_invoice.mobile = request.POST.get('mobile')
#             sales_invoice.pan_no = request.POST.get('pan_no')
#             sales_invoice.aadhar_no = request.POST.get('aadhar_no')
#             sales_invoice.e_way_bill_no = request.POST.get('e_way_bill_no')
#             sales_invoice.vehicle_no = request.POST.get('vehicle_no')
#             sales_invoice.order_ref_no = request.POST.get('order_ref_no')
#             sales_invoice.transporter = request.POST.get('transporter')
#             sales_invoice.address = request.POST.get('address')
#             sales_invoice.delivery_address = request.POST.get('delivery_address')
#             sales_invoice.salesterms = request.POST.get('salesterms')
#             sales_invoice.bankdetails = request.POST.get('bankdetails')
#             sales_invoice.round_off_amount = round_float(request.POST.get('round_off_amount'))
#             sales_invoice.bill_total = round_float(request.POST.get('bill_total'))
#             sales_invoice.sub_total = round_float(request.POST.get('sub_total'))
# 
#             bill_date = request.POST.get('bill_date')
#             if bill_date:
#                 try:
#                     sales_invoice.bill_date = datetime.strptime(bill_date, '%Y-%m-%d').date()
#                 except ValueError:
#                     messages.error(request, "Invalid date format. Please enter a valid date.")
#                     return redirect('edit_sales_invoice', invoice_number=invoice_number)
# 
#             sales_invoice.is_active = 'active' if 'is_active' in request.POST else 'cancelled'
# 
#             contact_name = request.POST.get('contact_name')
#             contact = Contact.objects.filter(person=contact_name).first()
#             if contact:
#                 sales_invoice.companyname = contact.companyname
#                 sales_invoice.contact = contact.id
#             else:
#                 sales_invoice.companyname = "Default Company"
#                 sales_invoice.contact = None
# 
#             sales_invoice.save()
# 
#             Sale.objects.filter(invoice_number=invoice_number).update(
#                 bill_date=sales_invoice.bill_date,
#                 is_active=sales_invoice.is_active
#             )
# 
#             for i in range(20):
#                 item_id = request.POST.get(f'item_id_{i}')
# 
#                 if item_id:
#                     item = Sale.objects.filter(id=item_id).first()
#                     if item:
#                         old_qty = float(item.qty or 0)
#                         new_qty = float(request.POST.get(f'qty_{i}') or 0)
# 
#                         itemname = request.POST.get(f'itemname_{i}')
#                         ti_value = 'on' if request.POST.get(f'ti_{i}') else 'off'
#                         new_po_number = request.POST.get(f'po_number_{i}')
#                         new_indc_number = request.POST.get(f'indc_number_{i}')
# 
#                         old_po_number = item.po_number
#                         if old_po_number != new_po_number:
#                             if old_po_number:
#                                 old_po_item = SalesPO.objects.filter(po_number=old_po_number, itemname=item.itemname).first()
#                                 if old_po_item:
#                                     old_po_item.bill_qty = (old_po_item.bill_qty or 0) - old_qty
#                                     old_po_item.balance = (old_po_item.balance or 0) + old_qty
#                                     old_po_item.save()
#                             if new_po_number:
#                                 new_po_item = SalesPO.objects.filter(po_number=new_po_number, itemname=itemname).first()
#                                 if new_po_item:
#                                     new_po_item.bill_qty = (new_po_item.bill_qty or 0) + new_qty
#                                     new_po_item.balance = (new_po_item.balance or 0) - new_qty
#                                     new_po_item.save()
#                         else:
#                             if new_po_number:
#                                 po_item = SalesPO.objects.filter(po_number=new_po_number, itemname=itemname).first()
#                                 if po_item:
#                                     po_item.bill_qty = (po_item.bill_qty or 0) + new_qty
#                                     po_item.balance = (po_item.balance or 0) - new_qty
#                                     po_item.save()
# 
#                         old_indc_number = item.indc_number
#                         if old_indc_number != new_indc_number:
#                             if old_indc_number:
#                                 old_dc_item = IncomingDC.objects.filter(indc_number=old_indc_number, itemname=item.itemname).first()
#                                 if old_dc_item:
#                                     old_dc_item.bill_qty = (old_dc_item.bill_qty or 0) - old_qty
#                                     old_dc_item.balance_qty = (old_dc_item.balance_qty or 0) + old_qty
#                                     old_dc_item.save()
#                             if new_indc_number:
#                                 new_dc_item = IncomingDC.objects.filter(indc_number=new_indc_number, itemname=itemname).first()
#                                 if new_dc_item:
#                                     new_dc_item.bill_qty = (new_dc_item.bill_qty or 0) + new_qty
#                                     new_dc_item.balance_qty = (new_dc_item.balance_qty or 0) - new_qty
#                                     new_dc_item.save()
#                         else:
#                             if new_indc_number:
#                                 dc_item = IncomingDC.objects.filter(indc_number=new_indc_number, itemname=itemname).first()
#                                 if dc_item:
#                                     dc_item.bill_qty = (dc_item.bill_qty or 0) + new_qty
#                                     dc_item.balance_qty = (dc_item.balance_qty or 0) - new_qty
#                                     dc_item.save()
# 
#                         item.itemname = itemname
#                         item.description = request.POST.get(f'description_{i}')
#                         item.gst = request.POST.get(f'gst_{i}')
#                         item.qty = new_qty
#                         item.rate = round_float(request.POST.get(f'rate_{i}'))
#                         item.amt = round_float(request.POST.get(f'amt_{i}'))
#                         item.ti = ti_value
#                         item.b_rate = round_float(request.POST.get(f'b_rate_{i}'))
#                         item.igst_percent = round_float(request.POST.get(f'igst_percent_{i}'))
#                         item.sgst_percent = round_float(request.POST.get(f'sgst_percent_{i}'))
#                         item.cgst_percent = round_float(request.POST.get(f'cgst_percent_{i}'))
#                         item.igst_amount = round_float(request.POST.get(f'igst_amount_{i}'))
#                         item.sgst_amount = round_float(request.POST.get(f'sgst_amount_{i}'))
#                         item.cgst_amount = round_float(request.POST.get(f'cgst_amount_{i}'))
#                         item.total_gst = round_float(request.POST.get(f'total_gst_{i}'))
#                         item.st = round_float(request.POST.get(f'st_{i}'))
#                         item.po_number = new_po_number
#                         item.indc_number = new_indc_number
#                         item.save()
# 
#                 else:
#                     itemname = request.POST.get(f'itemname_{i}')
#                     if itemname:
#                         qty = float(request.POST.get(f'qty_{i}') or 0)
#                         ti_value = 'on' if request.POST.get(f'ti_{i}') else 'off'
#                         po_number = request.POST.get(f'po_number_{i}')
#                         indc_number = request.POST.get(f'indc_number_{i}')
# 
#                         new_item = Sale.objects.create(
#                             invoice_number=sales_invoice.invoice_number,
#                             itemname=itemname,
#                             description=request.POST.get(f'description_{i}'),
#                             gst=request.POST.get(f'gst_{i}'),
#                             qty=qty,
#                             rate=round_float(request.POST.get(f'rate_{i}')),
#                             amt=round_float(request.POST.get(f'amt_{i}')),
#                             ti=ti_value,
#                             b_rate=round_float(request.POST.get(f'b_rate_{i}')),
#                             igst_percent=round_float(request.POST.get(f'igst_percent_{i}')),
#                             sgst_percent=round_float(request.POST.get(f'sgst_percent_{i}')),
#                             cgst_percent=round_float(request.POST.get(f'cgst_percent_{i}')),
#                             igst_amount=round_float(request.POST.get(f'igst_amount_{i}')),
#                             sgst_amount=round_float(request.POST.get(f'sgst_amount_{i}')),
#                             cgst_amount=round_float(request.POST.get(f'cgst_amount_{i}')),
#                             total_gst=round_float(request.POST.get(f'total_gst_{i}')),
#                             st=round_float(request.POST.get(f'st_{i}')),
#                             po_number=po_number,
#                             indc_number=indc_number,
#                         )
# 
#                         if po_number:
#                             po_item = SalesPO.objects.filter(po_number=po_number, itemname=itemname).first()
#                             if po_item:
#                                 po_item.bill_qty = (po_item.bill_qty or 0) + qty
#                                 po_item.balance = (po_item.balance or 0) - qty
#                                 po_item.save()
# 
#                         if indc_number:
#                             dc_item = IncomingDC.objects.filter(indc_number=indc_number, itemname=itemname).first()
#                             if dc_item:
#                                 dc_item.bill_qty = (dc_item.bill_qty or 0) + qty
#                                 dc_item.balance_qty = (dc_item.balance_qty or 0) - qty
#                                 dc_item.save()
# 
#             messages.success(request, "Sales invoice updated successfully.")
#             return redirect('edit_sales_invoice', invoice_number=invoice_number)
# 
#         except Exception as e:
#             messages.error(request, f"An unexpected error occurred:\n{str(e)}")
#             return redirect('edit_sales_invoice', invoice_number=invoice_number)
# 
#     return render(request, 'edit_sales_invoice.html', {
#         'invoice': sales_invoice,
#         'items': Sale.objects.filter(invoice_number=invoice_number),
#         'contacts': Contact.objects.all(),
#         'company': Companymaster.objects.first(),
#         'states': State.objects.all(),
#     })


#commented on 06-05-26
# def edit_sales_invoice(request, invoice_number):
#     sales_invoice = Sale.objects.filter(invoice_number=invoice_number).first()
# 
#     if not sales_invoice:
#         messages.error(request, "Sales Invoice not found. Please check the invoice number and try again.")
#         return redirect('edit_sales_invoice')
# 
#     if request.method == 'POST':
#         try:
#             sales_invoice.companygst = request.POST.get('companygst')
#             sales_invoice.last_inv = request.POST.get('last_inv')
#             sales_invoice.payment = request.POST.get('payment')
#             sales_invoice.invoice_no_prefix = request.POST.get('invoice_no_prefix')
#             sales_invoice.invoice_number = request.POST.get('invoice_number')
#             sales_invoice.contact_name = request.POST.get('contact_name')
#             sales_invoice.gst_number = request.POST.get('gst_number')
#             sales_invoice.statename = request.POST.get('statename')
#             sales_invoice.mobile = request.POST.get('mobile')
#             sales_invoice.pan_no = request.POST.get('pan_no')
#             sales_invoice.aadhar_no = request.POST.get('aadhar_no')
#             sales_invoice.e_way_bill_no = request.POST.get('e_way_bill_no')
#             sales_invoice.vehicle_no = request.POST.get('vehicle_no')
#             sales_invoice.order_ref_no = request.POST.get('order_ref_no')
#             sales_invoice.transporter = request.POST.get('transporter')
#             sales_invoice.address = request.POST.get('address')
#             sales_invoice.delivery_address = request.POST.get('delivery_address')
#             sales_invoice.salesterms = request.POST.get('salesterms')
#             sales_invoice.bankdetails = request.POST.get('bankdetails')
#             sales_invoice.round_off_amount = round_float(request.POST.get('round_off_amount'))
#             sales_invoice.bill_total = round_float(request.POST.get('bill_total'))
#             sales_invoice.sub_total = round_float(request.POST.get('sub_total'))
# 
#             bill_date = request.POST.get('bill_date')
#             if bill_date:
#                 try:
#                     sales_invoice.bill_date = datetime.strptime(bill_date, '%Y-%m-%d').date()
#                 except ValueError:
#                     messages.error(request, "Invalid date format.")
#                     return redirect('edit_sales_invoice', invoice_number=invoice_number)
# 
#             sales_invoice.is_active = 'active' if 'is_active' in request.POST else 'cancelled'
# 
#             contact_name = request.POST.get('contact_name')
#             contact = Contact.objects.filter(person=contact_name).first()
#             if contact:
#                 sales_invoice.companyname = contact.companyname
#                 sales_invoice.contact = contact.id
# 
#             sales_invoice.save()
# 
#             Sale.objects.filter(invoice_number=invoice_number).update(
#                 bill_date=sales_invoice.bill_date,
#                 is_active=sales_invoice.is_active
#             )
# 
#             for i in range(20):
#                 item_id = request.POST.get(f'item_id_{i}')
# 
#                 if item_id:
#                     item = Sale.objects.filter(id=item_id).first()
#                     if item:
#                         old_qty = float(item.qty or 0)
#                         new_qty = float(request.POST.get(f'qty_{i}') or 0)
# 
#                         itemname = request.POST.get(f'itemname_{i}')
#                         description = request.POST.get(f'description_{i}')
#                         new_po_number = request.POST.get(f'po_number_{i}')
#                         new_indc_number = request.POST.get(f'indc_number_{i}')
# 
#                         # ================= PO REMOVE OLD =================
#                         if item.po_number:
#                             old_po_item = SalesPO.objects.filter(
#                                 po_number=item.po_number,
#                                 itemname=item.itemname,
#                                 description__iexact=item.description.strip()   # ✅ STRICT MATCH
#                             ).first()
# 
#                             if old_po_item:
#                                 old_po_item.bill_qty -= old_qty
#                                 old_po_item.balance += old_qty
#                                 old_po_item.save()
# 
#                         # ================= PO ADD NEW =================
#                         if new_po_number:
#                             po_item = SalesPO.objects.filter(
#                                 po_number=new_po_number,
#                                 itemname=itemname,
#                                 description__iexact=description.strip()   # ✅ STRICT MATCH
#                             ).first()
# 
#                             if po_item:
#                                 po_item.bill_qty += new_qty
#                                 po_item.balance -= new_qty
#                                 po_item.save()
# 
#                         # ================= DC REMOVE OLD =================
#                         if item.indc_number:
#                             old_dc_item = IncomingDC.objects.filter(
#                                 indc_number=item.indc_number,
#                                 itemname=item.itemname,
#                                 description__iexact=item.description.strip()   # ✅ STRICT MATCH
#                             ).first()
# 
#                             if old_dc_item:
#                                 old_dc_item.bill_qty -= old_qty
#                                 old_dc_item.balance_qty += old_qty
#                                 old_dc_item.save()
# 
#                         # ================= DC ADD NEW =================
#                         if new_indc_number:
#                             dc_item = IncomingDC.objects.filter(
#                                 indc_number=new_indc_number,
#                                 itemname=itemname,
#                                 description__iexact=description.strip()   # ✅ STRICT MATCH
#                             ).first()
# 
#                             if dc_item:
#                                 dc_item.bill_qty += new_qty
#                                 dc_item.balance_qty -= new_qty
#                                 dc_item.save()
# 
#                         # ===== SAVE ITEM =====
#                         item.itemname = itemname
#                         item.description = description
#                         item.qty = new_qty
#                         item.po_number = new_po_number
#                         item.indc_number = new_indc_number
#                         item.save()
# 
#             messages.success(request, "Sales invoice updated successfully.")
#             return redirect('edit_sales_invoice', invoice_number=invoice_number)
# 
#         except Exception as e:
#             messages.error(request, f"Error: {str(e)}")
#             return redirect('edit_sales_invoice', invoice_number=invoice_number)
# 
#     return render(request, 'edit_sales_invoice.html', {
#         'invoice': sales_invoice,
#         'items': Sale.objects.filter(invoice_number=invoice_number),
#         'contacts': Contact.objects.all(),
#         'company': Companymaster.objects.first(),
#         'states': State.objects.all(),
#     })


#06-05-26
from datetime import datetime
from django.shortcuts import render, redirect
from django.contrib import messages

from datetime import datetime
from django.shortcuts import render, redirect
from django.contrib import messages

def edit_sales_invoice(request, invoice_number):

    sales_invoice = Sale.objects.filter(invoice_number=invoice_number).first()

    if not sales_invoice:
        messages.error(request, "Sales Invoice not found.")
        return redirect('edit_sales_invoice')

    if request.method == 'POST':

        try:

            # ================= HEADER UPDATE =================
            sales_invoice.companygst = request.POST.get('companygst')
            sales_invoice.last_inv = request.POST.get('last_inv')
            sales_invoice.payment = request.POST.get('payment')
            sales_invoice.invoice_no_prefix = request.POST.get('invoice_no_prefix')
            sales_invoice.invoice_number = request.POST.get('invoice_number')
            sales_invoice.contact_name = request.POST.get('contact_name')
            sales_invoice.gst_number = request.POST.get('gst_number')
            sales_invoice.statename = request.POST.get('statename')
            sales_invoice.mobile = request.POST.get('mobile')
            sales_invoice.pan_no = request.POST.get('pan_no')
            sales_invoice.aadhar_no = request.POST.get('aadhar_no')
            sales_invoice.e_way_bill_no = request.POST.get('e_way_bill_no')
            sales_invoice.vehicle_no = request.POST.get('vehicle_no')
            sales_invoice.order_ref_no = request.POST.get('order_ref_no')
            sales_invoice.transporter = request.POST.get('transporter')
            sales_invoice.address = request.POST.get('address')
            sales_invoice.delivery_address = request.POST.get('delivery_address')
            sales_invoice.salesterms = request.POST.get('salesterms')
            sales_invoice.bankdetails = request.POST.get('bankdetails')

            sales_invoice.round_off_amount = float(request.POST.get('round_off_amount') or 0)
            sales_invoice.bill_total = float(request.POST.get('bill_total') or 0)
            sales_invoice.sub_total = float(request.POST.get('sub_total') or 0)

            sales_invoice.po_number = request.POST.get('sales_po') or ''
            sales_invoice.indc_number = request.POST.get('sales_dc') or ''

            bill_date = request.POST.get('bill_date')

            if bill_date:
                sales_invoice.bill_date = datetime.strptime(bill_date, '%Y-%m-%d').date()

            sales_invoice.is_active = (
                'active'
                if 'is_active' in request.POST
                else 'cancelled'
            )

            contact_name = request.POST.get('contact_name')

            contact = Contact.objects.filter(person=contact_name).first()

            if contact:
                sales_invoice.companyname = contact.companyname
                sales_invoice.contact = contact.id

            sales_invoice.save()

            # ================= EXISTING ITEMS =================

            existing_items = Sale.objects.filter(invoice_number=invoice_number)

            existing_ids = set(str(x.id) for x in existing_items)
            submitted_ids = set()

            # ================= LOOP =================

            for i in range(20):

                item_id = request.POST.get(f'item_id_{i}')

                itemname = (request.POST.get(f'itemname_{i}') or '').strip()
                description = (request.POST.get(f'description_{i}') or '').strip()
                qty = float(request.POST.get(f'qty_{i}') or 0)

                if not itemname or qty <= 0:
                    continue

                po_number = (
                    request.POST.get(f'po_number_{i}')
                    or request.POST.get('sales_po')
                    or ''
                ).strip()

                indc_number = (
                    request.POST.get(f'indc_number_{i}')
                    or request.POST.get('sales_dc')
                    or ''
                ).strip()

                existing_item = None

                if item_id:
                    existing_item = Sale.objects.filter(id=item_id).first()

                # =====================================================
                # UPDATE EXISTING ITEM
                # =====================================================

                if existing_item:

                    submitted_ids.add(str(existing_item.id))

                    old_qty = float(existing_item.qty or 0)
                    old_itemname = (existing_item.itemname or '').strip()
                    old_description = (existing_item.description or '').strip()
                    old_indc_number = (existing_item.indc_number or '').strip()
                    old_po_number = (existing_item.po_number or '').strip()

                    # =====================================================
                    # RESTORE OLD DC
                    # =====================================================

                    if old_indc_number:

                        old_dc = IncomingDC.objects.filter(
                            indc_number__iexact=old_indc_number
                        ).filter(
                            itemname__iregex=r'^\s*' + old_itemname + r'\s*$'
                        ).filter(
                            description__iregex=r'^\s*' + old_description + r'\s*$'
                        ).first()

                        if old_dc:
                            old_dc.bill_qty = int(old_dc.bill_qty or 0) - int(old_qty)
                            if old_dc.bill_qty < 0:
                                old_dc.bill_qty = 0
                            old_dc.save()

                    # =====================================================
                    # RESTORE OLD PO
                    # =====================================================

                    if old_po_number:

                        old_po = SalesPO.objects.filter(
                            po_number__iexact=old_po_number
                        ).filter(
                            itemname__iregex=r'^\s*' + old_itemname + r'\s*$'
                        ).filter(
                            description__iregex=r'^\s*' + old_description + r'\s*$'
                        ).first()

                        if old_po:
                            old_po.bill_qty = int(old_po.bill_qty or 0) - int(old_qty)
                            if old_po.bill_qty < 0:
                                old_po.bill_qty = 0
                            old_po.save()

                    # =====================================================
                    # ADD NEW DC
                    # =====================================================

                    if indc_number:

                        dc = IncomingDC.objects.filter(
                            indc_number__iexact=indc_number
                        ).filter(
                            itemname__iregex=r'^\s*' + itemname + r'\s*$'
                        ).filter(
                            description__iregex=r'^\s*' + description + r'\s*$'
                        ).first()

                        if dc:
                            dc.bill_qty = int(dc.bill_qty or 0) + int(qty)
                            dc.save()

                    # =====================================================
                    # ADD NEW PO
                    # =====================================================

                    if po_number:

                        po = SalesPO.objects.filter(
                            po_number__iexact=po_number
                        ).filter(
                            itemname__iregex=r'^\s*' + itemname + r'\s*$'
                        ).filter(
                            description__iregex=r'^\s*' + description + r'\s*$'
                        ).first()

                        if po:
                            po.bill_qty = int(po.bill_qty or 0) + int(qty)
                            po.save()

                    # ================= UPDATE SALE ITEM =================

                    existing_item.companygst = sales_invoice.companygst
                    existing_item.last_inv = sales_invoice.last_inv
                    existing_item.payment = sales_invoice.payment
                    existing_item.invoice_no_prefix = sales_invoice.invoice_no_prefix
                    existing_item.bill_date = sales_invoice.bill_date
                    existing_item.invoice_number = sales_invoice.invoice_number

                    existing_item.contact = sales_invoice.contact
                    existing_item.companyname = sales_invoice.companyname
                    existing_item.contact_name = sales_invoice.contact_name

                    existing_item.gst_number = sales_invoice.gst_number
                    existing_item.statename = sales_invoice.statename
                    existing_item.mobile = sales_invoice.mobile

                    existing_item.pan_no = sales_invoice.pan_no
                    existing_item.aadhar_no = sales_invoice.aadhar_no

                    existing_item.e_way_bill_no = sales_invoice.e_way_bill_no
                    existing_item.vehicle_no = sales_invoice.vehicle_no

                    existing_item.order_ref_no = sales_invoice.order_ref_no
                    existing_item.transporter = sales_invoice.transporter

                    existing_item.address = sales_invoice.address
                    existing_item.delivery_address = sales_invoice.delivery_address

                    existing_item.salesterms = sales_invoice.salesterms
                    existing_item.bankdetails = sales_invoice.bankdetails

                    existing_item.itemname = itemname
                    existing_item.description = description

                    existing_item.gst = request.POST.get(f'gst_{i}')
                    existing_item.qty = qty
                    existing_item.rate = request.POST.get(f'rate_{i}')
                    existing_item.amt = request.POST.get(f'amt_{i}')

                    existing_item.ti = request.POST.get(f'ti_{i}')
                    existing_item.b_rate = request.POST.get(f'b_rate_{i}')

                    existing_item.igst_percent = request.POST.get(f'igst_percent_{i}')
                    existing_item.sgst_percent = request.POST.get(f'sgst_percent_{i}')
                    existing_item.cgst_percent = request.POST.get(f'cgst_percent_{i}')

                    existing_item.igst_amount = request.POST.get(f'igst_amount_{i}')
                    existing_item.sgst_amount = request.POST.get(f'sgst_amount_{i}')
                    existing_item.cgst_amount = request.POST.get(f'cgst_amount_{i}')

                    existing_item.total_gst = request.POST.get(f'total_gst_{i}')
                    existing_item.st = request.POST.get(f'st_{i}')

                    existing_item.po_number = po_number
                    existing_item.indc_number = indc_number

                    existing_item.sub_total = sales_invoice.sub_total
                    existing_item.round_off_amount = sales_invoice.round_off_amount
                    existing_item.bill_total = sales_invoice.bill_total

                    existing_item.is_active = sales_invoice.is_active

                    existing_item.save()

                # =====================================================
                # CREATE NEW ITEM
                # =====================================================

                else:

                    new_item = Sale.objects.create(

                        companygst=sales_invoice.companygst,
                        last_inv=sales_invoice.last_inv,
                        payment=sales_invoice.payment,

                        invoice_no_prefix=sales_invoice.invoice_no_prefix,
                        bill_date=sales_invoice.bill_date,
                        invoice_number=sales_invoice.invoice_number,

                        contact=sales_invoice.contact,
                        companyname=sales_invoice.companyname,
                        contact_name=sales_invoice.contact_name,

                        gst_number=sales_invoice.gst_number,
                        statename=sales_invoice.statename,

                        mobile=sales_invoice.mobile,
                        pan_no=sales_invoice.pan_no,

                        aadhar_no=sales_invoice.aadhar_no,
                        e_way_bill_no=sales_invoice.e_way_bill_no,

                        vehicle_no=sales_invoice.vehicle_no,
                        order_ref_no=sales_invoice.order_ref_no,

                        transporter=sales_invoice.transporter,

                        address=sales_invoice.address,
                        delivery_address=sales_invoice.delivery_address,

                        salesterms=sales_invoice.salesterms,
                        bankdetails=sales_invoice.bankdetails,

                        itemname=itemname,
                        description=description,

                        gst=request.POST.get(f'gst_{i}'),
                        qty=qty,
                        rate=request.POST.get(f'rate_{i}'),
                        amt=request.POST.get(f'amt_{i}'),

                        ti=request.POST.get(f'ti_{i}'),
                        b_rate=request.POST.get(f'b_rate_{i}'),

                        igst_percent=request.POST.get(f'igst_percent_{i}'),
                        sgst_percent=request.POST.get(f'sgst_percent_{i}'),
                        cgst_percent=request.POST.get(f'cgst_percent_{i}'),

                        igst_amount=request.POST.get(f'igst_amount_{i}'),
                        sgst_amount=request.POST.get(f'sgst_amount_{i}'),
                        cgst_amount=request.POST.get(f'cgst_amount_{i}'),

                        total_gst=request.POST.get(f'total_gst_{i}'),
                        st=request.POST.get(f'st_{i}'),

                        sub_total=sales_invoice.sub_total,
                        round_off_amount=sales_invoice.round_off_amount,
                        bill_total=sales_invoice.bill_total,

                        po_number=po_number,
                        indc_number=indc_number,

                        is_active=sales_invoice.is_active
                    )

                    # =====================================================
                    # ADD DC QTY
                    # =====================================================

                    if indc_number:

                        dc = IncomingDC.objects.filter(
                            indc_number__iexact=indc_number
                        ).filter(
                            itemname__iregex=r'^\s*' + itemname + r'\s*$'
                        ).filter(
                            description__iregex=r'^\s*' + description + r'\s*$'
                        ).first()

                        if dc:
                            dc.bill_qty = int(dc.bill_qty or 0) + int(qty)
                            dc.save()

                    # =====================================================
                    # ADD PO QTY
                    # =====================================================

                    if po_number:

                        po = SalesPO.objects.filter(
                            po_number__iexact=po_number
                        ).filter(
                            itemname__iregex=r'^\s*' + itemname + r'\s*$'
                        ).filter(
                            description__iregex=r'^\s*' + description + r'\s*$'
                        ).first()

                        if po:
                            po.bill_qty = int(po.bill_qty or 0) + int(qty)
                            po.save()

            # ================= DELETE REMOVED =================

            items_to_delete = existing_ids - submitted_ids

            for del_id in items_to_delete:

                item = Sale.objects.filter(id=del_id).first()

                if item:

                    old_qty = float(item.qty or 0)

                    # DC rollback
                    if item.indc_number:

                        dc = IncomingDC.objects.filter(
                            indc_number__iexact=item.indc_number.strip()
                        ).filter(
                            itemname__iregex=r'^\s*' + item.itemname.strip() + r'\s*$'
                        ).filter(
                            description__iregex=r'^\s*' + item.description.strip() + r'\s*$'
                        ).first()

                        if dc:
                            dc.bill_qty = int(dc.bill_qty or 0) - int(old_qty)
                            if dc.bill_qty < 0:
                                dc.bill_qty = 0
                            dc.save()

                    # PO rollback
                    if item.po_number:

                        po = SalesPO.objects.filter(
                            po_number__iexact=item.po_number.strip()
                        ).filter(
                            itemname__iregex=r'^\s*' + item.itemname.strip() + r'\s*$'
                        ).filter(
                            description__iregex=r'^\s*' + item.description.strip() + r'\s*$'
                        ).first()

                        if po:
                            po.bill_qty = int(po.bill_qty or 0) - int(old_qty)
                            if po.bill_qty < 0:
                                po.bill_qty = 0
                            po.save()

                    item.delete()

            messages.success(request, "Sales invoice updated successfully.")

            return redirect('edit_sales_invoice', invoice_number=invoice_number)

        except Exception as e:
            messages.error(request, f"Error: {str(e)}")
            return redirect('edit_sales_invoice', invoice_number=invoice_number)

    return render(request, 'edit_sales_invoice.html', {

        'invoice': sales_invoice,
        'items': Sale.objects.filter(invoice_number=invoice_number),
        'contacts': Contact.objects.all(),
        'company': Companymaster.objects.first(),
        'states': State.objects.all(),
        'sales_pos': SalesPO.objects.all().order_by('-po_number'),
        'incoming_dcs': IncomingDC.objects.all().order_by('-indc_number')
    })

from django.db.models import Sum, FloatField, Max
from django.db.models.functions import Coalesce

from django.db.models import Sum, FloatField, Max, ExpressionWrapper
from django.db.models.functions import Coalesce

from django.db.models import Sum, FloatField, Max, ExpressionWrapper
from django.db.models.functions import Coalesce

from django.shortcuts import render
from django.db.models import Sum, FloatField, Max, ExpressionWrapper
from django.db.models.functions import Coalesce

from django.shortcuts import render
from django.db.models import Sum, FloatField, Max, ExpressionWrapper
from django.db.models.functions import Coalesce
from django.db.models.functions import Coalesce, Cast
from datetime import date

def list_sales_invoice(request):
    contacts = Sale.objects.values_list('companyname', flat=True).distinct()

    sales_po_contacts = (
        Sale.objects.exclude(po_number="")
        .values('po_number', 'companyname')
        .distinct()
    )

    billed_contacts = Sale.objects.values_list(
        'companyname',
        flat=True
    ).distinct()

    indc_numbers = (
        IncomingDC.objects.exclude(indc_number="")
        .values('indc_number', 'contact_name')
        .distinct()
    )

    dc_numbers = IncomingDC.objects.values_list(
        'indc_number',
        flat=True
    ).distinct()

    # ================= SALES INVOICE LIST =================
    sales_invoices = (
        Sale.objects.values('invoice_number')
        .annotate(
            sub_total=Coalesce(
                Sum(Cast('b_rate', FloatField())),
                0.0,
                output_field=FloatField()
            ),

            total_sgst_amount=Coalesce(
                Sum(Cast('sgst_amount', FloatField())),
                0.0,
                output_field=FloatField()
            ),

            total_cgst_amount=Coalesce(
                Sum(Cast('cgst_amount', FloatField())),
                0.0,
                output_field=FloatField()
            ),

            total_gst=Coalesce(
                ExpressionWrapper(
                    Sum(Cast('sgst_amount', FloatField())) +
                    Sum(Cast('cgst_amount', FloatField())),
                    output_field=FloatField()
                ),
                0.0,
                output_field=FloatField()
            ),

            gst=Max('gst'),
            companyname=Max('companyname'),
            gst_number=Max('gst_number'),
            bill_date=Max('bill_date'),
            statename=Max('statename'),
            round_off_amount=Max('round_off_amount'),
            itemname=Max('itemname'),

            bill_total=Coalesce(
                Max('bill_total'),
                0.0,
                output_field=FloatField()
            ),

            po_number_display=Max('po_number'),
            is_active=Max('is_active'),
            indc_number=Max('indc_number'),
        )
        .order_by('invoice_number')
    )

    # ================= FILTERS =================

    from_date = request.GET.get('from', '').strip()
    to_date = request.GET.get('to', '').strip()
    invoice_number = request.GET.get('invoice_number', '').strip()
    companyname = request.GET.get('contact', '').strip()
    status = request.GET.get('status', 'all').strip()
    po_number = request.GET.get('sales_po', '').strip()
    indc_number_filter = request.GET.get('indc_number', '').strip()

    filter_applied = any([
        from_date,
        to_date,
        invoice_number,
        companyname,
        po_number,
        indc_number_filter,
        status != "all",
    ])

    # Default: show today's invoices
    if not filter_applied:
        sales_invoices = sales_invoices.filter(
            bill_date=date.today()
        )
    else:

        if from_date and to_date:
            sales_invoices = sales_invoices.filter(
                bill_date__range=[from_date, to_date]
            )

        elif from_date:
            sales_invoices = sales_invoices.filter(
                bill_date__gte=from_date
            )

        elif to_date:
            sales_invoices = sales_invoices.filter(
                bill_date__lte=to_date
            )

        if invoice_number:
            sales_invoices = sales_invoices.filter(
                invoice_number__icontains=invoice_number
            )

        if companyname:
            sales_invoices = sales_invoices.filter(
                companyname__icontains=companyname
            )

        if status != "all":
            sales_invoices = sales_invoices.filter(
                is_active=status
            )

        if po_number:
            sales_invoices = sales_invoices.filter(
                po_number_display__icontains=po_number
            )

        if indc_number_filter:
            sales_invoices = sales_invoices.filter(
                indc_number__icontains=indc_number_filter
            )

    # ================= HSN CODE FETCH =================

    sales_invoices = list(sales_invoices)

    for invoice in sales_invoices:
        item = Item.objects.filter(
            itemname=invoice.get('itemname')
        ).first()

        invoice['hsn_code'] = item.hsn if item and item.hsn else ''

    # ================= OVERALL TOTALS =================

    overall_totals = {
        'total_sub_total': round(
            sum(float(invoice.get('sub_total') or 0)
                for invoice in sales_invoices),
            2
        ),

        'total_gst': round(
            sum(float(invoice.get('total_gst') or 0)
                for invoice in sales_invoices),
            2
        ),

        'total_bill': round(
            sum(float(invoice.get('bill_total') or 0)
                for invoice in sales_invoices),
            2
        ),
    }

    context = {
        'sales_invoices': sales_invoices,
        'contacts': billed_contacts,
        'sales_po_contacts': sales_po_contacts,
        'indc_numbers': indc_numbers,
        'dc_numbers': dc_numbers,
        'overall_totals': overall_totals,
        'today': date.today().strftime('%Y-%m-%d'),
    }

    return render(
        request,
        'list_sales_invoice.html',
        context
    )    
    
def get_invoice_items(request, invoice_number):
    try:
        items = Sale.objects.filter(invoice_number=invoice_number)
        items_data = [
            {
                'id': item.id,  # Ensure the ID is sent to the front end
                'itemname': item.itemname,  # Item Name
                'description': item.description,  # Item Description
                'quantity': item.qty,  # Quantity
                'rate': float(item.rate),  # Rate per item
                'total': float(item.amt),  # Total amount
                'gst': float(item.gst) if hasattr(item, 'gst') else 0.0,
                # GST %, with default value 0 if gst is missing
                'sgst_amount': float(item.sgst_amount) if hasattr(item, 'sgst_amount') else 0.0,  # SGST Amount
                'cgst_amount': float(item.cgst_amount) if hasattr(item, 'cgst_amount') else 0.0,  # CGST Amount
                'igst_amount': float(item.igst_amount) if hasattr(item, 'igst_amount') else 0.0  # CGST Amount
            }
            for item in items
        ]
        return JsonResponse({'items': items_data})
    except Exception as e:
        return JsonResponse({'error': str(e)})


@csrf_exempt
def delete_invoice_item(request):
    if request.method == 'POST':
        item_id = request.POST.get('item_id')
        invoice_number = request.POST.get('invoice_number')

        try:
            # Fetch the item to be deleted
            item_to_delete = Sale.objects.get(id=item_id)

            # Store item details in SaleRecovery
            SaleRecovery.objects.create(
                companygst=item_to_delete.companygst,
                last_inv=item_to_delete.last_inv,
                payment=item_to_delete.payment,
                po_number=item_to_delete.po_number,
                indc_number=item_to_delete.indc_number,
                invoice_no_prefix=item_to_delete.invoice_no_prefix,
                bill_date=item_to_delete.bill_date,
                invoice_number=item_to_delete.invoice_number,
                contact=item_to_delete.contact,
                address=item_to_delete.address,
                companyname=item_to_delete.companyname,
                contact_name=item_to_delete.contact_name,
                gst_number=item_to_delete.gst_number,
                statename=item_to_delete.statename,
                mobile=item_to_delete.mobile,
                pan_no=item_to_delete.pan_no,
                aadhar_no=item_to_delete.aadhar_no,
                e_way_bill_no=item_to_delete.e_way_bill_no,
                vehicle_no=item_to_delete.vehicle_no,
                order_ref_no=item_to_delete.order_ref_no,
                transporter=item_to_delete.transporter,
                itemname=item_to_delete.itemname,
                description=item_to_delete.description,
                gst=item_to_delete.gst,
                qty=item_to_delete.qty,
                rate=item_to_delete.rate,
                amt=item_to_delete.amt,
                ti=item_to_delete.ti,
                b_rate=item_to_delete.b_rate,
                sgst_percent=item_to_delete.sgst_percent,
                cgst_percent=item_to_delete.cgst_percent,
                sgst_amount=item_to_delete.sgst_amount,
                cgst_amount=item_to_delete.cgst_amount,
                total_gst=item_to_delete.total_gst,
                st=item_to_delete.st,
                sub_total=item_to_delete.sub_total,
                round_off_amount=item_to_delete.round_off_amount,
                bill_total=item_to_delete.bill_total,
                delivery_address=item_to_delete.delivery_address,
                salesterms=item_to_delete.salesterms,
                bankdetails=item_to_delete.bankdetails,
                is_active='cancelled'  # Mark as cancelled
            )

            # Delete the specific item from Sale
            item_to_delete.delete()

            # Update the remaining items for the invoice
            remaining_items = Sale.objects.filter(invoice_number=invoice_number)
            sub_total = sum(float(item.st) if item.st else 0 for item in remaining_items)
            gst_total = sum(float(item.gst) if item.gst else 0 for item in remaining_items)
            grand_total = sub_total

            remaining_items.update(sub_total=sub_total, bill_total=grand_total)

            return JsonResponse({
                'success': True,
                'sub_total': sub_total,
                'gst_total': gst_total,
                'grand_total': grand_total
            })

        except Sale.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Item not found'})

    return JsonResponse({'success': False, 'error': 'Invalid request'})


@csrf_exempt
def restore_invoice_item(request):
    if request.method == 'POST':
        item_id = request.POST.get('item_id')

        try:
            # Fetch the item from SaleRecovery
            item_to_restore = SaleRecovery.objects.get(id=item_id)

            # Restore the item to the Sale model
            Sale.objects.create(
                companygst=item_to_restore.companygst,
                last_inv=item_to_restore.last_inv,
                payment=item_to_restore.payment,
                po_number=item_to_restore.po_number,
                indc_number=item_to_restore.indc_number,
                invoice_no_prefix=item_to_restore.invoice_no_prefix,
                bill_date=item_to_restore.bill_date,
                invoice_number=item_to_restore.invoice_number,
                contact=item_to_restore.contact,
                address=item_to_restore.address,
                companyname=item_to_restore.companyname,
                contact_name=item_to_restore.contact_name,
                gst_number=item_to_restore.gst_number,
                statename=item_to_restore.statename,
                mobile=item_to_restore.mobile,
                pan_no=item_to_restore.pan_no,
                aadhar_no=item_to_restore.aadhar_no,
                e_way_bill_no=item_to_restore.e_way_bill_no,
                vehicle_no=item_to_restore.vehicle_no,
                order_ref_no=item_to_restore.order_ref_no,
                transporter=item_to_restore.transporter,
                itemname=item_to_restore.itemname,
                description=item_to_restore.description,
                gst=item_to_restore.gst,
                qty=item_to_restore.qty,
                rate=item_to_restore.rate,
                amt=item_to_restore.amt,
                ti=item_to_restore.ti,
                b_rate=item_to_restore.b_rate,
                sgst_percent=item_to_restore.sgst_percent,
                cgst_percent=item_to_restore.cgst_percent,
                sgst_amount=item_to_restore.sgst_amount,
                cgst_amount=item_to_restore.cgst_amount,
                total_gst=item_to_restore.total_gst,
                st=item_to_restore.st,
                sub_total=item_to_restore.sub_total,
                round_off_amount=item_to_restore.round_off_amount,
                bill_total=item_to_restore.bill_total,
                delivery_address=item_to_restore.delivery_address,
                salesterms=item_to_restore.salesterms,
                bankdetails=item_to_restore.bankdetails,
                is_active='active'
            )

            # Delete from SaleRecovery after restoration
            item_to_restore.delete()

            return JsonResponse({'success': True, 'message': 'Item restored successfully'})

        except SaleRecovery.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Item not found in recovery'})

    return JsonResponse({'success': False, 'error': 'Invalid request'})


def sales_po_print(request, po_number):
    try:
        sales_po = SalesPO.objects.filter(po_number=po_number).first()
        if not sales_po:
            return HttpResponse("Sales PO not found.")

        items = SalesPO.objects.filter(po_number=po_number)

        item_details = []
        for item in items:
            # ✅ FIXED HERE (ONLY CHANGE)
            matching_item = None

            if item.item_id and str(item.item_id).strip().isdigit():
                matching_item = Item.objects.filter(id=int(item.item_id)).first()

            if not matching_item:
                matching_item = Item.objects.filter(itemname=item.itemname).first()

            hsncode = matching_item.hsn if matching_item else None
            uom = matching_item.uom if matching_item else None

            item_details.append({
                'item': item,
                'hsn': hsncode,
                'uom': uom,
            })

        total_rows = 15
        blank_rows = max(0, total_rows - len(item_details))

        last_inv = sales_po.last_inv
        show_itemname = last_inv in ['print', 'item_only', 'desc_item']
        show_description = last_inv in ['desc_only', 'desc_item']

        return render(request, 'sales_po_print.html', {
            'sales_po': sales_po,
            'item_details': item_details,
            'blank_rows': blank_rows,
            'show_itemname': show_itemname,
            'show_description': show_description,
        })

    except Exception as e:
        print(f"Unexpected error: {e}")
        return JsonResponse({"error": f"Error fetching PO: {str(e)}"}, status=500)

def add_sales_po(request):
    company = Companymaster.objects.all()
    contacts = Contact.objects.filter(active='Active').order_by('companyname')

    # ❌ REMOVED auto PO number generation

    # ✅ Get last selected last_inv from session
    last_last_inv = request.session.get('last_last_inv', 'print')

    if request.method == 'POST':
        companygst = request.POST.get('companygst')

        # ✅ ONLY manual PO number
        po_number = request.POST.get('po_number')

        if not po_number or po_number.strip() == "":
            return JsonResponse({"error": "PO Number is required."}, status=400)

        po_number = po_number.strip()

        last_inv = request.POST.get('last_inv')

        # ✅ Save last_inv in session
        request.session['last_last_inv'] = last_inv

        p_prefix = request.POST.get('p_prefix')
        po_date = request.POST.get('po_date')
        contact_id = request.POST.get('select_contact')
        gst_number = request.POST.get('gst_number')
        delivery_date = request.POST.get('delivery_date')
        kind = request.POST.get('kind')
        po_text = request.POST.get('po_text')
        delivery_address = request.POST.get('delivery_address')
        salesterms = request.POST.get('salesterms')

        # ✅ FIX: match model (CharField)
        is_active = 'active' if request.POST.get('is_active') == 'on' else 'cancelled'

        # ✅ FIXED CONTACT ERROR (ONLY CHANGE)
        if not contact_id or contact_id.strip() == "":
            return JsonResponse({"error": "Please select a contact."}, status=400)

        contact = Contact.objects.filter(id=int(contact_id)).first()

        if not contact:
            return JsonResponse({"error": "Invalid contact selected."}, status=400)

        companyname = contact.companyname
        contact_name = contact.person

        # Process PO items
        items = []
        for key in request.POST.keys():
            if key.startswith('itemname_'):
                index = key.split('_')[1]
                try:
                    qty = int(request.POST.get(f'qty_{index}', 0))
                    rate = float(request.POST.get(f'rate_{index}') or 0)

                    itemname = request.POST.get(f'itemname_{index}')

                    # ✅ MAIN FIX: SKIP EMPTY ROWS
                    if not itemname or itemname.strip() == "":
                        continue

                    item = {
                        'item_id': request.POST.get(f'item_id_{index}'),
                        'itemname': itemname,
                        'description': request.POST.get(f'description_{index}'),
                        'gst': request.POST.get(f'gst_{index}'),
                        'qty': qty,
                        'rate': rate,
                    }

                    if item['qty'] <= 0:
                        return JsonResponse({"error": "Quantity must be positive."}, status=400)

                    items.append(item)

                except (ValueError, TypeError):
                    continue

        # ✅ OPTIONAL SAFETY (ONLY ADDED, NOTHING REMOVED)
        if not items:
            return JsonResponse({"error": "Please add at least one item."}, status=400)

        # Save PO records
        for item in items:
            balance = item['qty'] if is_active == 'active' else 0
            rate = item['rate'] if is_active == 'active' else 0

            SalesPO.objects.create(
                companygst=companygst,
                po_date=po_date,
                po_number=po_number,
                last_inv=last_inv,
                p_prefix=p_prefix,
                contact_name=contact_name,
                gst_number=gst_number,
                delivery_date=delivery_date,
                kind=kind,
                po_text=po_text,
                item_id=item['item_id'],
                itemname=item['itemname'],
                description=item['description'],
                gst=item['gst'],
                qty=item['qty'],
                rate=rate,
                balance=balance,
                delivery_address=delivery_address,
                salesterms=salesterms,
                is_active=is_active,
                companyname=companyname,
            )

        return redirect(reverse('sales_po_print', kwargs={'po_number': po_number}))

    context = {
        'company': company,
        'contacts': contacts,
        'last_last_inv': last_last_inv,
    }

    return render(request, 'add_sales_po.html', context)


def get_po_numbers(request):
    try:
        po_numbers = SalesPO.objects.values('po_number', 'contact_name').distinct()
        return JsonResponse({'po_number': list(po_numbers)})
    except Exception as e:
        return JsonResponse({'error': str(e)})




def edit_sales_po(request, po_number):

    sales_po = SalesPO.objects.filter(po_number=po_number).first()

    if not sales_po:
        return HttpResponse("Sales PO not found.", status=404)

    original_po_number = sales_po.po_number

    contacts = Contact.objects.filter(active='Active').order_by('companyname')
    companies = Companymaster.objects.all().order_by('companyname')

    contact_id = sales_po.contact if sales_po.contact else None

    # Existing items
    items = list(SalesPO.objects.filter(po_number=original_po_number))

    while len(items) < 20:
        items.append({
            'itemname': '',
            'description': '',
            'gst': '',
            'qty': 1,
            'rate': ''
        })



    if request.method == 'POST':

        contact_id = request.POST.get('select_contact')

        if contact_id:

            contact = Contact.objects.filter(id=contact_id).first()

            if contact:
                sales_po.contact = contact.id
                sales_po.contact_name = contact.person
                sales_po.companyname = contact.companyname
                sales_po.gst_number = contact.gst_number



        sales_po.po_date = request.POST.get('po_date')
        sales_po.delivery_date = request.POST.get('delivery_date')

        new_po_number = request.POST.get('po_number')

        sales_po.po_number = new_po_number

        sales_po.kind = request.POST.get('kind')
        sales_po.po_text = request.POST.get('po_text')

        sales_po.delivery_address = request.POST.get('delivery_address')
        sales_po.salesterms = request.POST.get('salesterms')

        sales_po.is_active = 'active' if 'is_active' in request.POST else 'cancelled'

        # Last Inv
        last_inv = request.POST.get('last_inv')

        if last_inv:
            sales_po.last_inv = last_inv

        sales_po.save()



        # Update common details for existing PO items
        for item in SalesPO.objects.filter(po_number=original_po_number):

            item.po_number = new_po_number

            item.contact_name = sales_po.contact_name
            item.contact = sales_po.contact

            item.gst_number = sales_po.gst_number
            item.companyname = sales_po.companyname

            item.kind = sales_po.kind
            item.po_text = sales_po.po_text

            item.delivery_address = sales_po.delivery_address
            item.salesterms = sales_po.salesterms

            item.is_active = sales_po.is_active

            item.po_date = sales_po.po_date
            item.delivery_date = sales_po.delivery_date

            item.last_inv = sales_po.last_inv
            item.companygst = sales_po.companygst

            item.save()



        # SAVE ITEMS
        item_count = int(request.POST.get('item_count', 0))

        for i in range(1, item_count + 1):

            salespo_id = request.POST.get(f'salespo_id_{i}')
            item_master_id = request.POST.get(f'item_id_{i}')

            item_name = request.POST.get(f'itemname_{i}')
            description = request.POST.get(f'description_{i}')
            gst = request.POST.get(f'gst_{i}')
            qty = request.POST.get(f'qty_{i}')
            rate = request.POST.get(f'rate_{i}')

            if item_name:

                # UPDATE EXISTING ITEM
                if salespo_id:

                    try:

                        existing_item = SalesPO.objects.get(id=salespo_id)

                        existing_item.po_number = new_po_number

                        existing_item.itemname = item_name
                        existing_item.description = description

                        existing_item.gst = gst
                        existing_item.qty = qty
                        existing_item.rate = rate

                        existing_item.po_date = sales_po.po_date
                        existing_item.delivery_date = sales_po.delivery_date

                        existing_item.contact = sales_po.contact
                        existing_item.contact_name = sales_po.contact_name

                        existing_item.gst_number = sales_po.gst_number
                        existing_item.companyname = sales_po.companyname

                        existing_item.kind = sales_po.kind
                        existing_item.po_text = sales_po.po_text

                        existing_item.delivery_address = sales_po.delivery_address
                        existing_item.salesterms = sales_po.salesterms

                        existing_item.companygst = sales_po.companygst
                        existing_item.last_inv = sales_po.last_inv

                        existing_item.is_active = sales_po.is_active

                        existing_item.save()

                    except SalesPO.DoesNotExist:
                        pass

                # CREATE NEW ITEM
                else:

                    SalesPO.objects.create(

                        po_number=new_po_number,

                        itemname=item_name,
                        description=description,

                        gst=gst,
                        qty=qty,
                        rate=rate,

                        po_date=sales_po.po_date,
                        delivery_date=sales_po.delivery_date,

                        companygst=sales_po.companygst,
                        last_inv=sales_po.last_inv,

                        contact=sales_po.contact,
                        contact_name=sales_po.contact_name,

                        gst_number=sales_po.gst_number,
                        companyname=sales_po.companyname,

                        po_text=sales_po.po_text,
                        kind=sales_po.kind,

                        delivery_address=sales_po.delivery_address,
                        salesterms=sales_po.salesterms,

                        is_active=sales_po.is_active,
                    )



        return redirect('edit_sales_po', po_number=new_po_number)



    context = {
        'sales_po': sales_po,
        'contacts': contacts,
        'companies': companies,
        'items': items,
        'contact_id': contact_id,
    }

    return render(request, 'edit_sales_po.html', context)

from django.utils import timezone
def sales_list_po(request):
    sales_pos = SalesPO.objects.all().order_by('po_number', 'itemname')
    contacts = SalesPO.objects.values_list('companyname', flat=True).distinct()

    # ================= DEFAULT TODAY DATE =================
    today = timezone.localdate()

    from_date = request.GET.get('from', '')
    to_date = request.GET.get('to', '')

    po_number = request.GET.get('po_number', '').strip()
    po_id = request.GET.get('id', '').strip()
    companyname = request.GET.get('contact', '').strip()
    status = request.GET.get('status', 'all').strip()

    # Show today's records by default
    if not any([
        from_date,
        to_date,
        po_number,
        po_id,
        companyname,
        status != 'all'
    ]):
        sales_pos = sales_pos.filter(po_date=today)
        from_date = str(today)
        to_date = str(today)

    else:
        # Date Filters
        if from_date and to_date:
            sales_pos = sales_pos.filter(po_date__range=[from_date, to_date])

        elif from_date:
            sales_pos = sales_pos.filter(po_date__gte=from_date)

        elif to_date:
            sales_pos = sales_pos.filter(po_date__lte=to_date)

        # Other Filters
        if po_number:
            sales_pos = sales_pos.filter(po_number__icontains=po_number)

        if po_id:
            sales_pos = sales_pos.filter(id__icontains=po_id)

        if companyname:
            sales_pos = sales_pos.filter(companyname__icontains=companyname)

        if status.lower() != 'all':
            if status.lower() == 'active':
                sales_pos = sales_pos.filter(is_active=True)
            elif status.lower() == 'cancelled':
                sales_pos = sales_pos.filter(is_active=False)

    # ================= GROUPING =================
    grouped_sales_pos = defaultdict(list)

    for po in sales_pos:
        grouped_sales_pos[po.po_number].append(po)

    return render(request, 'sales_list_po.html', {
        'grouped_sales_pos': grouped_sales_pos.items(),
        'contacts': contacts,
        'today': today,
    })
    
def add_incoming_DC(request):
    contacts = Contact.objects.filter(active='Active').order_by('companyname')
    states = State.objects.filter(active='Active').order_by('statename')
    companies = Companymaster.objects.all().order_by('companyname')
    company = Companymaster.objects.first()

    # ✅ Get last selected print_mode from session
    last_print_mode = request.session.get('last_print_mode', 'print')

    if request.method == 'POST':
        contact_id = request.POST.get('select_contact')
        contact = Contact.objects.get(id=contact_id) if contact_id else None

        companyname = contact.companyname if contact else ''
        companygst = request.POST.get('companygst')

        if not contact_id or not companyname or not companygst:
            return JsonResponse({"error": "Invalid contact selection or missing company GST."}, status=400)

        indc_number = request.POST.get('indc_number')

        if not indc_number:
            return JsonResponse({"error": "DC Number is required."}, status=400)

        if IncomingDC.objects.filter(indc_number=indc_number).exists():
            return JsonResponse({"error": "DC Number already exists."}, status=400)

        indc_date = request.POST.get('indc_date')
        contact_name = request.POST.get('contact_name')
        gst_number = request.POST.get('gst_number')
        statename = request.POST.get('statename')
        mobile = request.POST.get('mobile')
        pan_no = request.POST.get('pan_no')
        aadhar_no = request.POST.get('aadhar_no')
        e_way_bill_no = request.POST.get('eway_bill')
        vehicle_no = request.POST.get('vehicle_no')
        order_ref_no = request.POST.get('order_ref')
        transporter = request.POST.get('transporter')
        invoice_address = request.POST.get('invoice_address')
        delivery_address = request.POST.get('delivery_address')
        is_active = request.POST.get('is_active') == 'on'

        print_mode = request.POST.get('print_mode')

        # ✅ SAVE print_mode in session
        request.session['last_print_mode'] = print_mode

        salesterms = request.POST.get('salesterms')

        items = []
        for key in request.POST.keys():
            if key.startswith('itemname_'):
                index = key.split('_')[1]
                itemname = request.POST.get(f'itemname_{index}')
                description = request.POST.get(f'description_{index}')
                qty_str = request.POST.get(f'qty_{index}', '0')
                qty = int(qty_str)
                remark = request.POST.get(f'remark_{index}', '')

                if itemname and qty > 0:
                    items.append({
                        'itemname': itemname,
                        'description': description,
                        'qty': qty,
                        'remark': remark,
                    })

        if not items:
            return JsonResponse({"error": "No valid items submitted."}, status=400)

        for item in items:
            IncomingDC.objects.create(
                companygst=companygst,
                indc_number=indc_number,
                indc_date=indc_date,
                contact_name=contact_name,
                gst_number=gst_number,
                statename=statename,
                mobile=mobile,
                pan_no=pan_no,
                aadhar_no=aadhar_no,
                e_way_bill_no=e_way_bill_no,
                vehicle_no=vehicle_no,
                order_ref_no=order_ref_no,
                transporter=transporter,
                invoice_address=invoice_address,
                delivery_address=delivery_address,
                print_mode=print_mode,
                salesterms=salesterms,
                contact=contact.id if contact else None,
                companyname=companyname,
                itemname=item['itemname'],
                description=item['description'],
                qty=item['qty'],
                remark=item['remark'],
                is_active=is_active,
            )

        return redirect(reverse('incoming_dc_print', kwargs={'indc_number': indc_number}))

    context = {
        'states': states,
        'contacts': contacts,
        'companies': companies,
        'company': company,
        'last_print_mode': last_print_mode,  # ✅ ADDED
    }
    return render(request, 'add_incoming_DC.html', context)

    
def get_dc_numbers(request):
    try:
        dc_numbers = IncomingDC.objects.values('indc_number', 'contact_name').distinct()
        return JsonResponse({'dc_number': list(dc_numbers)})
    except Exception as e:
        print(f"Error: {str(e)}")
        return JsonResponse({'error': str(e)}, status=500)


def incoming_dc_print(request, indc_number):
    try:
        incoming_dc = IncomingDC.objects.filter(indc_number=indc_number).first()
        if not incoming_dc:
            return HttpResponse("Incoming DC not found.")

        items = IncomingDC.objects.filter(indc_number=indc_number)
        company = Companymaster.objects.first()

        item_details = []
        for item in items:
            matching_item = Item.objects.filter(itemname=item.itemname).first()
            hsncode = matching_item.hsn if matching_item else None
            item_details.append({
                'item': item,
                'hsn': hsncode,
            })

        total_rows = 15
        blank_rows = max(0, total_rows - len(item_details))
        print_mode = incoming_dc.print_mode
        show_itemname = print_mode in ['print', 'item_only', 'desc_item']
        show_description = print_mode in ['desc_only', 'desc_item']

        return render(request, 'incoming_dc_print.html', {
            'incoming_dc': incoming_dc,
            'item_details': item_details,
            'blank_rows': blank_rows,
            'company': company,
            'show_itemname': show_itemname,
            'show_description': show_description,
        })

    except Exception as e:
        print(f"Unexpected error: {e}")
        return JsonResponse({"error": f"Error fetching DC: {str(e)}"}, status=500)

from collections import defaultdict
from datetime import date

def list_incoming_DC(request):

    incoming_dcs = IncomingDC.objects.all().order_by('indc_number', 'itemname')

    contacts = IncomingDC.objects.values_list(
        'contact_name',
        flat=True
    ).distinct()

    # ================= FILTERS =================

    from_date = request.GET.get('from', '').strip()
    to_date = request.GET.get('to', '').strip()
    indc_number = request.GET.get('indc_number', '').strip()
    dc_id = request.GET.get('id', '').strip()
    contact_name = request.GET.get('contact', '').strip()
    status = request.GET.get('status', 'all').strip()

    filter_applied = any([
        from_date,
        to_date,
        indc_number,
        dc_id,
        contact_name,
        status != "all",
    ])

    # Default: show today's DCs
    if not filter_applied:
        incoming_dcs = incoming_dcs.filter(
            indc_date=date.today()
        )

    else:

        if from_date and to_date:
            incoming_dcs = incoming_dcs.filter(
                indc_date__range=[from_date, to_date]
            )

        elif from_date:
            incoming_dcs = incoming_dcs.filter(
                indc_date__gte=from_date
            )

        elif to_date:
            incoming_dcs = incoming_dcs.filter(
                indc_date__lte=to_date
            )

        if indc_number:
            incoming_dcs = incoming_dcs.filter(
                indc_number__icontains=indc_number
            )

        if dc_id:
            incoming_dcs = incoming_dcs.filter(
                id__icontains=dc_id
            )

        if contact_name:
            incoming_dcs = incoming_dcs.filter(
                contact_name__icontains=contact_name
            )

        if status.lower() != "all":
            if status.lower() == "active":
                incoming_dcs = incoming_dcs.filter(
                    is_active=True
                )
            elif status.lower() == "cancelled":
                incoming_dcs = incoming_dcs.filter(
                    is_active=False
                )

    # ================= GROUP DATA =================

    grouped_incoming_dcs = defaultdict(list)

    for dc in incoming_dcs:
        grouped_incoming_dcs[dc.indc_number].append(dc)

    context = {
        'grouped_incoming_dcs': grouped_incoming_dcs.items(),
        'contacts': contacts,
        'today': date.today().strftime('%Y-%m-%d'),
    }

    return render(
        request,
        'list_incoming_DC.html',
        context
    )

def edit_incoming_dc(request, indc_number):
    incoming_dc = IncomingDC.objects.filter(indc_number=indc_number).first()

    if not incoming_dc:
        return HttpResponse("Incoming DC not found.", status=404)

    original_indc_number = incoming_dc.indc_number

    contacts = Contact.objects.filter(active='Active').order_by('companyname')
    states = State.objects.filter(active='Active').order_by('statename')
    companies = Companymaster.objects.all().order_by('companyname')
    contact_id = incoming_dc.contact if incoming_dc.contact else None

    items = list(IncomingDC.objects.filter(indc_number=original_indc_number))
    while len(items) < 20:
        items.append({'itemname': '', 'description': '', 'qty': 1, 'remark': ''})

    if request.method == 'POST':
        contact_id = request.POST.get('select_contact')

        if contact_id:
            contact = Contact.objects.filter(id=contact_id).first()
            if contact:
                incoming_dc.contact = contact.id
                incoming_dc.contact_name = contact.person
                incoming_dc.companyname = contact.companyname
                incoming_dc.gst_number = contact.gst_number

        incoming_dc.indc_date = request.POST.get('indc_date')
        new_indc_number = request.POST.get('indc_number')
        incoming_dc.indc_number = new_indc_number

        incoming_dc.companygst = request.POST.get('companygst')
        incoming_dc.print_mode = request.POST.get('print_mode')

        incoming_dc.mobile = request.POST.get('mobile')
        incoming_dc.pan_no = request.POST.get('pan_no')
        incoming_dc.aadhar_no = request.POST.get('aadhar_no')
        incoming_dc.e_way_bill_no = request.POST.get('e_way_bill_no')
        incoming_dc.vehicle_no = request.POST.get('vehicle_no')
        incoming_dc.statename = request.POST.get('statename')
        incoming_dc.order_ref_no = request.POST.get('order_ref_no')
        incoming_dc.transporter = request.POST.get('transporter')
        incoming_dc.invoice_address = request.POST.get('invoice_address')
        incoming_dc.delivery_address = request.POST.get('delivery_address')
        incoming_dc.salesterms = request.POST.get('salesterms')
        incoming_dc.is_active = 'active' if 'is_active' in request.POST else 'cancelled'

        incoming_dc.save()

        if original_indc_number != new_indc_number:
            IncomingDC.objects.filter(indc_number=original_indc_number).update(indc_number=new_indc_number)

        for item in IncomingDC.objects.filter(indc_number=new_indc_number):
            item.contact_name = incoming_dc.contact_name
            item.contact = incoming_dc.contact
            item.mobile = incoming_dc.mobile
            item.gst_number = incoming_dc.gst_number
            item.companyname = incoming_dc.companyname
            item.pan_no = incoming_dc.pan_no
            item.aadhar_no = incoming_dc.aadhar_no
            item.e_way_bill_no = incoming_dc.e_way_bill_no
            item.vehicle_no = incoming_dc.vehicle_no
            item.order_ref_no = incoming_dc.order_ref_no
            item.transporter = incoming_dc.transporter
            item.invoice_address = incoming_dc.invoice_address
            item.delivery_address = incoming_dc.delivery_address
            item.salesterms = incoming_dc.salesterms
            item.is_active = incoming_dc.is_active
            item.companygst = incoming_dc.companygst
            item.print_mode = incoming_dc.print_mode
            item.save()

        # ✅ UPDATED ITEM LOGIC (ONLY THIS PART CHANGED)
        item_count = int(request.POST.get('item_count', 0))

        for i in range(1, item_count + 1):
            item_id = request.POST.get(f'item_id_{i}')
            item_name = request.POST.get(f'itemname_{i}')
            description = request.POST.get(f'description_{i}')
            qty = request.POST.get(f'qty_{i}')
            remark = request.POST.get(f'remark_{i}')

            # Normalize values
            item_name = item_name.strip() if item_name else ''
            description = description.strip() if description else ''
            qty = qty.strip() if qty else ''

            # ✅ DELETE if row cleared
            if item_id and not item_name and not description and not qty:
                try:
                    IncomingDC.objects.get(id=item_id).delete()
                except IncomingDC.DoesNotExist:
                    pass
                continue

            # ✅ UPDATE existing item (even if changed)
            if item_id:
                try:
                    existing_item = IncomingDC.objects.get(id=item_id)
                    existing_item.itemname = item_name
                    existing_item.description = description
                    existing_item.qty = qty if qty else 0
                    existing_item.remark = remark
                    existing_item.save()
                except IncomingDC.DoesNotExist:
                    pass

            # ✅ CREATE new item
            elif item_name:
                IncomingDC.objects.create(
                    indc_number=new_indc_number,
                    itemname=item_name,
                    description=description,
                    qty=qty if qty else 0,
                    remark=remark,
                    indc_date=incoming_dc.indc_date,
                    companygst=incoming_dc.companygst,
                    print_mode=incoming_dc.print_mode,
                    statename=incoming_dc.statename,
                    contact=incoming_dc.contact,
                    contact_name=incoming_dc.contact_name,
                    mobile=incoming_dc.mobile,
                    gst_number=incoming_dc.gst_number,
                    companyname=incoming_dc.companyname,
                    pan_no=incoming_dc.pan_no,
                    aadhar_no=incoming_dc.aadhar_no,
                    e_way_bill_no=incoming_dc.e_way_bill_no,
                    vehicle_no=incoming_dc.vehicle_no,
                    order_ref_no=incoming_dc.order_ref_no,
                    transporter=incoming_dc.transporter,
                    invoice_address=incoming_dc.invoice_address,
                    delivery_address=incoming_dc.delivery_address,
                    salesterms=incoming_dc.salesterms,
                    is_active=incoming_dc.is_active,
                )

        return redirect('edit_incoming_dc', indc_number=new_indc_number)

    context = {
        'incoming_dc': incoming_dc,
        'contacts': contacts,
        'states': states,
        'companies': companies,
        'items': items,
        'contact_id': contact_id,
    }

    return render(request, 'edit_incoming_dc.html', context)

    
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.db.models import Max

from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.db.models import Max

def add_outgoing_DC(request):

    # =========================================
    # FETCH MASTER DATA
    # =========================================

    contacts = Contact.objects.filter(
        active='Active'
    ).order_by('companyname')

    states = State.objects.filter(
        active='Active'
    ).order_by('statename')

    companies = Companymaster.objects.all().order_by('companyname')

    company = Companymaster.objects.first()

    # =========================================
    # LAST PRINT MODE
    # =========================================

    last_print_mode = request.session.get(
        'last_print_mode',
        'print'
    )

    # =========================================
    # AUTO GENERATE NEXT DC NUMBER
    # FORMAT : DC001, DC002, DC003
    # =========================================

    last_dc = OutgoingDC.objects.order_by('-id').first()

    if last_dc and last_dc.outdc_number:

        last_number = str(last_dc.outdc_number)

        numeric_part = last_number.replace('DC', '')

        try:
            next_number = int(numeric_part) + 1
        except:
            next_number = 1

    else:
        next_number = 1

    next_dc_number = f"DC{next_number:03d}"

    # =========================================
    # POST METHOD
    # =========================================

    if request.method == 'POST':

        try:

            # =========================================
            # USER ENTERED DC NUMBER
            # =========================================

            user_dc_number = request.POST.get(
                'outdc_number'
            )

            if user_dc_number:

                entered_dc_number = (
                    user_dc_number.strip()
                )

            else:

                # =========================================
                # AUTO GENERATE AGAIN
                # =========================================

                last_dc = OutgoingDC.objects.order_by(
                    '-id'
                ).first()

                if last_dc and last_dc.outdc_number:

                    last_number = str(
                        last_dc.outdc_number
                    )

                    numeric_part = last_number.replace(
                        'DC',
                        ''
                    )

                    try:
                        next_number = (
                            int(numeric_part) + 1
                        )

                    except:
                        next_number = 1

                else:
                    next_number = 1

                entered_dc_number = (
                    f"DC{next_number:03d}"
                )

            # =========================================
            # DUPLICATE CHECK
            # =========================================

            if OutgoingDC.objects.filter(
                outdc_number=entered_dc_number
            ).exists():

                return JsonResponse({

                    "error":
                    f"DC Number "
                    f"{entered_dc_number} "
                    f"already exists."

                }, status=400)

            # =========================================
            # BASIC FORM DATA
            # =========================================

            contact_id = request.POST.get(
                'select_contact'
            )

            companygst = request.POST.get(
                'companygst'
            )

            if not contact_id:

                return JsonResponse({
                    "error":
                    "Please select contact."
                }, status=400)

            if not companygst:

                return JsonResponse({
                    "error":
                    "Company GST is required."
                }, status=400)

            contact = Contact.objects.filter(
                id=contact_id
            ).first()

            companyname = (
                contact.companyname
                if contact else ''
            )

            outdc_number = entered_dc_number

            outdc_date = request.POST.get(
                'outdc_date'
            )

            contact_name = request.POST.get(
                'contact_name'
            )

            gst_number = request.POST.get(
                'gst_number'
            )

            statename = request.POST.get(
                'statename'
            )

            mobile = request.POST.get(
                'mobile'
            )

            pan_no = request.POST.get(
                'pan_no'
            )

            aadhar_no = request.POST.get(
                'aadhar_no'
            )

            e_way_bill_no = request.POST.get(
                'eway_bill_no'
            )

            vehicle_no = request.POST.get(
                'vehicle_no'
            )

            order_ref_no = request.POST.get(
                'order_ref_no'
            )

            transporter = request.POST.get(
                'transporter'
            )

            invoice_address = request.POST.get(
                'invoice_address'
            )

            delivery_address = request.POST.get(
                'delivery_address'
            )

            print_mode = request.POST.get(
                'print_mode'
            )

            salesterms = request.POST.get(
                'salesterms'
            )

            # =========================================
            # SAVE PRINT MODE
            # =========================================

            request.session[
                'last_print_mode'
            ] = print_mode

            # =========================================
            # STATUS
            # =========================================

            status = (
                'Active'
                if request.POST.get('status') == 'on'
                else 'Cancelled'
            )

            # =========================================
            # ITEMS
            # =========================================

            items = []

            for key in request.POST.keys():

                if key.startswith('itemname_'):

                    index = key.split('_')[1]

                    itemname = request.POST.get(
                        f'itemname_{index}'
                    )

                    description = request.POST.get(
                        f'description_{index}'
                    )

                    qty_str = request.POST.get(
                        f'qty_{index}',
                        '0'
                    )

                    remark = request.POST.get(
                        f'remark_{index}',
                        ''
                    )

                    gst_str = request.POST.get(
                        f'gst_{index}',
                        '0'
                    )

                    try:
                        qty = int(qty_str)

                    except:
                        qty = 0

                    try:
                        gst = float(gst_str)

                    except:
                        gst = 0.0

                    makebill = (
                        'bill'
                        if request.POST.get(
                            f'makebill_{index}'
                        ) == 'on'
                        else 'Cancelled'
                    )

                    if itemname and qty > 0:

                        items.append({

                            'itemname': itemname,

                            'description': description,

                            'qty': qty,

                            'remark': remark,

                            'gst': gst,

                            'makebill': makebill,
                        })

            # =========================================
            # NO ITEMS VALIDATION
            # =========================================

            if not items:

                return JsonResponse({

                    "error":
                    "No valid items submitted."

                }, status=400)

            # =========================================
            # SAVE DATA
            # =========================================

            for item in items:

                if item['makebill'] == 'bill':

                    invoice_number = (
                        f"INV{entered_dc_number}"
                    )

                else:

                    invoice_number = 'N/A'

                OutgoingDC.objects.create(

                    companygst=companygst,

                    outdc_number=outdc_number,

                    outdc_date=outdc_date,

                    contact_name=contact_name,

                    gst_number=gst_number,

                    statename=statename,

                    mobile=mobile,

                    pan_no=pan_no,

                    aadhar_no=aadhar_no,

                    e_way_bill_no=e_way_bill_no,

                    vehicle_no=vehicle_no,

                    order_ref_no=order_ref_no,

                    transporter=transporter,

                    invoice_address=invoice_address,

                    delivery_address=delivery_address,

                    print_mode=print_mode,

                    salesterms=salesterms,

                    contact_id=contact_id,

                    companyname=companyname,

                    itemname=item['itemname'],

                    description=item['description'],

                    qty=item['qty'],

                    remark=item['remark'],

                    status=status,

                    makebill=item['makebill'],

                    gst=item['gst'],

                    invoice_number=invoice_number,
                )

            # =========================================
            # REDIRECT
            # =========================================

            return redirect(
                'outgoing_dc_print',
                outdc_number=outdc_number
            )

        except Exception as e:

            return JsonResponse({

                "error": str(e)

            }, status=500)

    # =========================================
    # CONTEXT
    # =========================================

    context = {

        'states': states,

        'contacts': contacts,

        'companies': companies,

        'next_dc_number': next_dc_number,

        'company': company,

        'last_print_mode': last_print_mode,
    }

    return render(
        request,
        'add_outgoing_DC.html',
        context
    )

from collections import defaultdict

from collections import defaultdict

from datetime import date
from collections import defaultdict

def list_outgoing_DC(request):
    outgoing_dcs = OutgoingDC.objects.all().order_by('outdc_number', 'itemname')

    # Get contact company names from Contact table
    contacts = Contact.objects.values_list(
        'companyname',
        flat=True
    ).distinct()

    # ================= FILTERS =================

    from_date = request.GET.get('from', '').strip()
    to_date = request.GET.get('to', '').strip()
    outdc_number = request.GET.get('outdc_number', '').strip()
    dc_id = request.GET.get('id', '').strip()
    contact_name = request.GET.get('contact', '').strip()
    status = request.GET.get('status', 'all').strip()

    filter_applied = any([
        from_date,
        to_date,
        outdc_number,
        dc_id,
        contact_name,
        status != "all",
    ])

    # Default: Show today's records
    if not filter_applied:
        outgoing_dcs = outgoing_dcs.filter(
            outdc_date=date.today()
        )

    else:

        if from_date and to_date:
            outgoing_dcs = outgoing_dcs.filter(
                outdc_date__range=[from_date, to_date]
            )

        elif from_date:
            outgoing_dcs = outgoing_dcs.filter(
                outdc_date__gte=from_date
            )

        elif to_date:
            outgoing_dcs = outgoing_dcs.filter(
                outdc_date__lte=to_date
            )

        if outdc_number:
            outgoing_dcs = outgoing_dcs.filter(
                outdc_number__icontains=outdc_number
            )

        if dc_id:
            outgoing_dcs = outgoing_dcs.filter(
                id__icontains=dc_id
            )

        if contact_name:
            contact_ids = Contact.objects.filter(
                companyname__icontains=contact_name
            ).values_list(
                'id',
                flat=True
            )

            outgoing_dcs = outgoing_dcs.filter(
                contact_id__in=contact_ids
            )

        if status.lower() != "all":
            if status.lower() == "active":
                outgoing_dcs = outgoing_dcs.filter(
                    status="Active"
                )

            elif status.lower() == "cancelled":
                outgoing_dcs = outgoing_dcs.filter(
                    status="Cancelled"
                )

    # ================= GROUP DATA =================

    grouped_outgoing_dcs = defaultdict(list)

    for dc in outgoing_dcs:
        contact = Contact.objects.filter(id=dc.contact_id).first()
        dc.contact_companyname = contact.companyname if contact else ""

        grouped_outgoing_dcs[dc.outdc_number].append(dc)

    return render(
        request,
        'list_outgoing_DC.html',
        {
            'grouped_outgoing_dcs': grouped_outgoing_dcs.items(),
            'contacts': contacts,
            'today': date.today().strftime('%Y-%m-%d'),
        }
    )


def outgoing_dc_print(request, outdc_number):
    try:
        # Fetch OutgoingDC object by outdc_number
        outgoing_dc = OutgoingDC.objects.filter(outdc_number=outdc_number).first()
        if not outgoing_dc:
            return HttpResponse("Outgoing DC not found.")

        # ✅ NEW: Fetch Contact company name using contact_id
        contact = Contact.objects.filter(id=outgoing_dc.contact_id).first()
        contact_companyname = contact.companyname if contact else ""

        # Fetch related items for the given outdc_number
        items = OutgoingDC.objects.filter(outdc_number=outdc_number)
        company = Companymaster.objects.first()

        # Prepare item details
        item_details = []
        for item in items:
            matching_item = Item.objects.filter(itemname=item.itemname).first()
            hsncode = matching_item.hsn if matching_item else None
            gst_percent = matching_item.gst if matching_item else None

            item_details.append({
                'item': item,
                'hsn': hsncode,
                'gst': gst_percent,
                'qty': item.qty,
                'remark': item.remark,
            })

        total_rows = 15
        blank_rows = max(0, total_rows - len(item_details))

        print_mode = outgoing_dc.print_mode
        show_itemname = print_mode in ['print', 'item_only', 'desc_item']
        show_description = print_mode in ['desc_only', 'desc_item']

        return render(request, 'outgoing_dc_print.html', {
            'outgoing_dc': outgoing_dc,
            'item_details': item_details,
            'blank_rows': blank_rows,
            'company': company,
            'show_itemname': show_itemname,
            'show_description': show_description,
            'contact_companyname': contact_companyname,  # ✅ ADDED
        })

    except Exception as e:
        print(f"Unexpected error: {e}")
        return JsonResponse({"error": f"Error fetching DC: {str(e)}"}, status=500)


def edit_outgoing_dc(request, outdc_number):
    outgoing_dc = OutgoingDC.objects.filter(outdc_number=outdc_number).first()

    if not outgoing_dc:
        return HttpResponse("Outgoing DC not found.", status=404)

    original_outdc_number = outgoing_dc.outdc_number

    contacts = Contact.objects.filter(active='Active').order_by('companyname')
    states = State.objects.filter(active='Active').order_by('statename')
    companies = Companymaster.objects.all().order_by('companyname')
    contact_id = outgoing_dc.contact_id if outgoing_dc.contact_id else None

    items = list(OutgoingDC.objects.filter(outdc_number=original_outdc_number))
    while len(items) < 10:
        items.append({'itemname': '', 'description': '', 'qty': 1, 'remark': ''})

    if request.method == 'POST':
        contact_id = request.POST.get('select_contact')

        if contact_id:
            contact = Contact.objects.filter(id=contact_id).first()
            if contact:
                outgoing_dc.contact_id = str(contact.id)
                outgoing_dc.contact_name = contact.person
                outgoing_dc.companyname = contact.companyname
                outgoing_dc.gst_number = contact.gst_number

        outgoing_dc.outdc_date = request.POST.get('outdc_date')
        new_outdc_number = request.POST.get('outdc_number')

        # ✅ FIX: capture print_mode from form
        outgoing_dc.print_mode = request.POST.get('print_mode')

        outgoing_dc.outdc_number = new_outdc_number
        outgoing_dc.mobile = request.POST.get('mobile')
        outgoing_dc.pan_no = request.POST.get('pan_no')
        outgoing_dc.aadhar_no = request.POST.get('aadhar_no')
        outgoing_dc.e_way_bill_no = request.POST.get('e_way_bill_no')
        outgoing_dc.vehicle_no = request.POST.get('vehicle_no')
        outgoing_dc.statename = request.POST.get('statename')
        outgoing_dc.order_ref_no = request.POST.get('order_ref_no')
        outgoing_dc.transporter = request.POST.get('transporter')
        outgoing_dc.invoice_address = request.POST.get('invoice_address')
        outgoing_dc.delivery_address = request.POST.get('delivery_address')
        outgoing_dc.salesterms = request.POST.get('salesterms')
        outgoing_dc.status = 'Active' if 'status' in request.POST else 'cancelled'

        if not outgoing_dc.invoice_number:
            outgoing_dc.invoice_number = 'PENDING'

        outgoing_dc.save()

        if original_outdc_number != new_outdc_number:
            OutgoingDC.objects.filter(outdc_number=original_outdc_number).update(outdc_number=new_outdc_number)

        for item in OutgoingDC.objects.filter(outdc_number=new_outdc_number):
            item.contact_id = outgoing_dc.contact_id
            item.contact_name = outgoing_dc.contact_name
            item.mobile = outgoing_dc.mobile
            item.gst_number = outgoing_dc.gst_number
            item.companyname = outgoing_dc.companyname
            item.pan_no = outgoing_dc.pan_no
            item.aadhar_no = outgoing_dc.aadhar_no
            item.e_way_bill_no = outgoing_dc.e_way_bill_no
            item.vehicle_no = outgoing_dc.vehicle_no
            item.order_ref_no = outgoing_dc.order_ref_no
            item.transporter = outgoing_dc.transporter
            item.invoice_address = outgoing_dc.invoice_address
            item.delivery_address = outgoing_dc.delivery_address
            item.salesterms = outgoing_dc.salesterms
            item.status = outgoing_dc.status

            # ✅ FIX: update print_mode for all rows
            item.print_mode = outgoing_dc.print_mode

            if not item.invoice_number:
                item.invoice_number = 'PENDING'

            item.save()

        item_count = int(request.POST.get('item_count', 0))
        for i in range(1, item_count + 1):
            item_id = request.POST.get(f'item_id_{i}')
            item_name = request.POST.get(f'itemname_{i}')
            description = request.POST.get(f'description_{i}')
            qty = request.POST.get(f'qty_{i}')
            remark = request.POST.get(f'remark_{i}')

            if item_name:
                if item_id:
                    try:
                        existing_item = OutgoingDC.objects.get(id=item_id)
                        existing_item.itemname = item_name
                        existing_item.description = description
                        existing_item.qty = qty
                        existing_item.remark = remark

                        if not existing_item.invoice_number:
                            existing_item.invoice_number = 'PENDING'

                        existing_item.save()
                    except OutgoingDC.DoesNotExist:
                        pass
                else:
                    OutgoingDC.objects.create(
                        outdc_number=new_outdc_number,
                        itemname=item_name,
                        description=description,
                        qty=qty,
                        remark=remark,
                        companygst=outgoing_dc.companygst,
                        print_mode=outgoing_dc.print_mode,  # ✅ already correct
                        statename=outgoing_dc.statename,
                        contact_id=outgoing_dc.contact_id,
                        contact_name=outgoing_dc.contact_name,
                        mobile=outgoing_dc.mobile,
                        gst_number=outgoing_dc.gst_number,
                        companyname=outgoing_dc.companyname,
                        pan_no=outgoing_dc.pan_no,
                        aadhar_no=outgoing_dc.aadhar_no,
                        e_way_bill_no=outgoing_dc.e_way_bill_no,
                        vehicle_no=outgoing_dc.vehicle_no,
                        order_ref_no=outgoing_dc.order_ref_no,
                        transporter=outgoing_dc.transporter,
                        invoice_address=outgoing_dc.invoice_address,
                        delivery_address=outgoing_dc.delivery_address,
                        salesterms=outgoing_dc.salesterms,
                        status=outgoing_dc.status,
                        invoice_number='PENDING'
                    )

        return redirect('edit_outgoing_dc', outdc_number=new_outdc_number)

    context = {
        'outgoing_dc': outgoing_dc,
        'contacts': contacts,
        'states': states,
        'companies': companies,
        'items': items,
        'contact_id': contact_id,
    }

    return render(request, 'edit_outgoing_dc.html', context)




def add_receipt(request):
    # Fetch contacts, banks, and invoices for dropdowns
    contacts = Contact.objects.all()
    banks = Bank.objects.all()
    invoices = (
        Sale.objects
        .filter(invoice_number__isnull=False)
        .exclude(invoice_number='')
        .values_list('invoice_number', flat=True)
        .order_by('invoice_number')
        .distinct()
    )

    if request.method == "POST":
        r_prefix = request.POST.get('r_prefix', '')
        receipt_date = request.POST.get('receipt_date', None)
        receipt_number = request.POST.get('receipt_number', '')
        credited_date = request.POST.get('credited_date', None)
        contact_id = request.POST.get('contact', None)  # 🛠 Handle empty contact
        bank_id = request.POST.get('bank', None)  # 🛠 Handle empty bank
        mode = request.POST.get('mode', '')
        receipt_amount = request.POST.get('amount', '')
        ref_number = request.POST.get('ref_number', '')
        invoice_number = request.POST.get('invoice_number', '')
        status = request.POST.get('status', 'active')

        # 🛠 Convert to integer or set to None if empty
        contact_id = int(contact_id) if contact_id else None
        bank_id = int(bank_id) if bank_id else None

        # Fetch contact and bank names based on selected IDs
        contact_name = Contact.objects.filter(id=contact_id).first()
        bank_name = Bank.objects.filter(id=bank_id).first()

        # Save to database
        Receipt.objects.create(
            r_prefix=r_prefix,
            receipt_date=receipt_date if receipt_date else now().date(),
            receipt_number=receipt_number,
            credited_date=credited_date if credited_date else now().date(),
            contact_name=contact_name.person if contact_name else '',
            contact=contact_id if contact_id else '',
            bank_name=bank_name.name if bank_name else '',
            mode=mode,
            receipt_amount=receipt_amount,
            ref_number=ref_number,
            invoice_number=invoice_number,
            status=status
        )

        return redirect('list_receipt')  # Redirect to the receipt list page

    return render(request, 'add_receipt.html', {'contacts': contacts, 'banks': banks, 'invoices': invoices})


def list_receipt(request):
    receipts = Receipt.objects.all().order_by('-receipt_date')  # Sort by latest first

    # Filter by receipt number
    receipt_number = request.GET.get('receipt_number')
    if receipt_number:
        receipts = receipts.filter(receipt_number__icontains=receipt_number)

    # Filter by contact name
    contact = request.GET.get('contact')
    if contact:
        receipts = receipts.filter(contact_name__icontains=contact)

    from_date = request.GET.get('from', '')
    to_date = request.GET.get('to', '')
    status = request.GET.get('status', 'all')

    # Apply date range filters
    if from_date and to_date:
        receipts = receipts.filter(receipt_date__range=[from_date, to_date])
    elif from_date:
        receipts = receipts.filter(receipt_date__gte=from_date)
    elif to_date:
        receipts = receipts.filter(receipt_date__lte=to_date)

    # Filter by status (active or cancelled)
    if status.lower() != 'all':
        if status.lower() == 'active':
            receipts = receipts.filter(status='active')  # Filter for active receipts
        elif status.lower() == 'cancelled':
            receipts = receipts.filter(status='cancelled')  # Filter for cancelled receipts

    # Fetch contacts for the search dropdown
    contacts = Receipt.objects.values_list('contact_name', flat=True).distinct()

    # Calculate total sum of receipt_amount
    total_amount = receipts.aggregate(total=Sum('receipt_amount'))['total'] or 0  # Default to 0 if no receipts

    return render(request, 'list_receipt.html', {
        'receipts': receipts,
        'from_date': from_date,
        'to_date': to_date,
        'contacts': contacts,
        'receipt_number': receipt_number,
        'status': status,  # Pass the selected status to the template
        'total_amount': total_amount,  # Pass the total amount to the template
    })


def edit_receipt(request, receipt_number):
    # Fetch the receipt to edit
    receipt = get_object_or_404(Receipt, receipt_number=receipt_number)

    # Fetch contacts, banks, and invoices for dropdowns
    contacts = Contact.objects.all()
    banks = Bank.objects.all()
    invoices = Sale.objects.all()

    if request.method == "POST":
        # Get form data
        r_prefix = request.POST.get('r_prefix', '')
        receipt_date = request.POST.get('receipt_date', None)
        receipt_number = request.POST.get('receipt_number', '')
        credited_date = request.POST.get('credited_date', None)
        contact_id = request.POST.get('contact', None)
        bank_id = request.POST.get('bank', None)
        mode = request.POST.get('mode', '')
        receipt_amount = request.POST.get('amount', '')
        ref_number = request.POST.get('ref_number', '')
        invoice_number = request.POST.get('invoice_number', '')
        status = request.POST.get('status', 'active')

        # Convert contact ID, keeping the existing value if no change
        contact_id = int(contact_id) if contact_id else receipt.contact

        # Convert bank ID, keeping the existing value if no change
        bank_id = int(bank_id) if bank_id else None

        # Fetch contact name only if updated
        if contact_id:
            contact_name = Contact.objects.filter(id=contact_id).values_list('person', flat=True).first()
        else:
            contact_name = receipt.contact_name  # Keep existing contact name

        # Fetch bank name only if updated
        if bank_id:
            bank_name = Bank.objects.filter(id=bank_id).values_list('name', flat=True).first()
        else:
            bank_name = receipt.bank_name  # Keep existing bank name

        # Update the receipt data
        receipt.r_prefix = r_prefix
        receipt.receipt_date = receipt_date if receipt_date else now().date()
        receipt.receipt_number = receipt_number
        receipt.credited_date = credited_date if credited_date else now().date()
        receipt.contact_name = contact_name  # Preserve contact name
        receipt.contact = str(contact_id) if contact_id else receipt.contact  # Preserve ID
        receipt.bank_name = bank_name  # Preserve bank name
        receipt.mode = mode
        receipt.receipt_amount = receipt_amount
        receipt.ref_number = ref_number
        receipt.invoice_number = invoice_number
        receipt.status = status
        receipt.save()  # Save the updated record

        # Redirect to the receipt list page
        return redirect('list_receipt')

    # Render the form with the existing receipt data for editing
    return render(request, 'edit_receipt.html', {
        'receipt': receipt,
        'contacts': contacts,
        'banks': banks,
        'invoices': invoices
    })


def add_purchase_invoice(request):
    if request.method == 'POST':
        # Retrieve common invoice data from the POST request
        bill_date = request.POST.get('bill_date')
        invoice_number = request.POST.get('invoice_number')
        companygst = request.POST.get('companygst')
        contact_id = request.POST.get('select_contact')
        contact_name = Contact.objects.get(id=contact_id).person if contact_id else ''
        gst_number = request.POST.get('contact_gst')
        statename = request.POST.get('statename')
        rcm = 'active' if request.POST.get('rcm') else 'cancelled'
        status = 'active' if request.POST.get('status') else 'cancelled'
        round_off = request.POST.get('round_off')
        total_payable = request.POST.get('total_payable')
        total_tax_value = request.POST.get('total_tax_value')
        total_gst_value = request.POST.get('total_gst_value')

        # Loop through item details and save each as a new row with common invoice data
        for i in range(20):  # Assuming a maximum of 20 rows
            itemname = request.POST.get(f'itemname_{i}')
            description = request.POST.get(f'description_{i}')
            gst = request.POST.get(f'gst_{i}')
            qty = request.POST.get(f'qty_{i}')
            bup = request.POST.get(f'bup_{i}')
            tamt = request.POST.get(f'tamt_{i}')
            ti = request.POST.get(f'ti_{i}')
            damt = request.POST.get(f'damt_{i}')
            tax_value = request.POST.get(f'tax_value_{i}')
            igst_percent = request.POST.get(f'igst_percent_{i}')
            sgst_percent = request.POST.get(f'sgst_percent_{i}')
            cgst_percent = request.POST.get(f'cgst_percent_{i}')
            igst_amount = request.POST.get(f'igst_amount_{i}')
            sgst_amount = request.POST.get(f'sgst_amount_{i}')
            cgst_amount = request.POST.get(f'cgst_amount_{i}')
            total_gst = request.POST.get(f'total_gst_{i}')

            # Save only if `itemname` is present
            if itemname:
                PurchaseInvoice.objects.create(
                    bill_date=bill_date,
                    invoice_number=invoice_number,
                    companygst=companygst,
                    contact_id=contact_id,
                    contact_name=contact_name,
                    gst_number=gst_number,
                    statename=statename,
                    rcm=rcm,
                    status=status,
                    round_off=round_off,
                    total_payable=total_payable,
                    itemname=itemname,
                    description=description,
                    gst=gst,
                    qty=qty,
                    bup=bup,
                    tamt=tamt,
                    ti=ti,
                    damt=damt,
                    tax_value=tax_value,
                    igst_percent=igst_percent,
                    sgst_percent=sgst_percent,
                    cgst_percent=cgst_percent,
                    igst_amount=igst_amount,
                    sgst_amount=sgst_amount,
                    cgst_amount=cgst_amount,
                    total_gst=total_gst,
                    total_tax_value=total_tax_value,
                    total_gst_value=total_gst_value
                )

        # Redirect or render a success message
        return redirect('add_purchase_invoice')  # Replace with the appropriate URL for success

    # GET request: Render the form
    contacts = Contact.objects.all()
    states = State.objects.all()
    company = Companymaster.objects.first()
    items = []
    return render(request, 'add_purchase_invoice.html', {
        'contacts': contacts,
        'states': states,
        'company': company,
        'items': items,
    })

from django.utils import timezone
from django.utils import timezone

def list_purchase_invoice(request):
    invoices = PurchaseInvoice.objects.all().order_by('-id')

    # Today's date
    today = timezone.localdate()

    # GET parameters
    from_date = request.GET.get('from')
    to_date = request.GET.get('to')

    # Default today's date on first page load
    if not from_date and not to_date:
        from_date = today.strftime('%Y-%m-%d')
        to_date = today.strftime('%Y-%m-%d')
        invoices = invoices.filter(bill_date=today)
    else:
        if from_date and to_date:
            invoices = invoices.filter(bill_date__range=[from_date, to_date])
        elif from_date:
            invoices = invoices.filter(bill_date__gte=from_date)
        elif to_date:
            invoices = invoices.filter(bill_date__lte=to_date)

    invoice_number = request.GET.get('invoice_number', '')
    companyname = request.GET.get('contact', '')
    status = request.GET.get('status', 'all')

    if invoice_number:
        invoices = invoices.filter(invoice_number__icontains=invoice_number)

    if companyname:
        contact_ids = Contact.objects.filter(
            companyname__icontains=companyname
        ).values_list('id', flat=True)

        invoices = invoices.filter(contact_id__in=contact_ids)

    if status.lower() != 'all':
        if status.lower() == 'active':
            invoices = invoices.filter(status='active')
        elif status.lower() == 'cancelled':
            invoices = invoices.filter(status='cancelled')

    aggregated_invoices = []
    invoice_dict = {}

    contact_map = {
        str(c.id): c.companyname
        for c in Contact.objects.all()
    }

    for invoice in invoices:
        company = contact_map.get(str(invoice.contact_id), '')

        if invoice.invoice_number not in invoice_dict:
            invoice_dict[invoice.invoice_number] = {
                'invoice_number': invoice.invoice_number,
                'bill_date': invoice.bill_date,
                'companyname': company,
                'total_payable': invoice.total_payable,
                'status': invoice.status,
                'product_names': [],
            }

        invoice_dict[invoice.invoice_number]['product_names'].append(
            invoice.itemname
        )

    for invoice_data in invoice_dict.values():
        invoice_data['product_names'] = ", ".join(invoice_data['product_names'])
        aggregated_invoices.append(invoice_data)

    return render(request, 'list_purchase_invoice.html', {
        'invoices': aggregated_invoices,
        'from_date': from_date,
        'to_date': to_date,
        'today': today,
        'contacts': Contact.objects.values_list(
            'companyname',
            flat=True
        ).distinct(),
        'contact_name': companyname,
        'invoice_number': invoice_number,
        'status': status,
    })
    
    
def edit_purchase_invoice(request, invoice_number):
    purchase_invoice = PurchaseInvoice.objects.filter(invoice_number=invoice_number).first()

    if request.method == 'POST':
        purchase_invoice.bill_date = request.POST.get('bill_date')
        purchase_invoice.invoice_number = request.POST.get('invoice_number')
        purchase_invoice.companygst = request.POST.get('companygst')
        purchase_invoice.contact_id = request.POST.get('select_contact')

        contact = Contact.objects.filter(id=purchase_invoice.contact_id).first()
        purchase_invoice.contact_name = contact.person if contact else ''
        purchase_invoice.gst_number = request.POST.get('contact_gst')
        purchase_invoice.statename = request.POST.get('statename')
        purchase_invoice.rcm = 'active' if request.POST.get('rcm') else 'cancelled'
        purchase_invoice.status = 'active' if request.POST.get('status') else 'cancelled'
        purchase_invoice.round_off = request.POST.get('round_off')
        purchase_invoice.total_payable = request.POST.get('total_payable')
        purchase_invoice.total_tax_value = request.POST.get('total_tax_value')
        purchase_invoice.total_gst_value = request.POST.get('total_gst_value')

        purchase_invoice.save()

        items = PurchaseInvoice.objects.filter(invoice_number=invoice_number)
        for item in items:
            item.contact_id = purchase_invoice.contact_id
            item.contact_name = purchase_invoice.contact_name
            item.gst_number = purchase_invoice.gst_number
            item.statename = purchase_invoice.statename
            item.rcm = purchase_invoice.rcm
            item.status = purchase_invoice.status
            item.round_off = purchase_invoice.round_off
            item.total_payable = purchase_invoice.total_payable
            item.total_tax_value = purchase_invoice.total_tax_value
            item.total_gst_value = purchase_invoice.total_gst_value
            item.save()

        for i in range(20):
            itemname = request.POST.get(f'itemname_{i}')
            if itemname:
                item_id = request.POST.get(f'itemid_{i}')  # Get item ID from hidden field
                if item_id:
                    existing_item = PurchaseInvoice.objects.filter(id=item_id).first()
                else:
                    existing_item = None

                if existing_item:
                    existing_item.description = request.POST.get(f'description_{i}')
                    existing_item.gst = request.POST.get(f'gst_{i}')
                    existing_item.qty = request.POST.get(f'qty_{i}')
                    existing_item.bup = request.POST.get(f'bup_{i}')
                    existing_item.tamt = request.POST.get(f'tamt_{i}')
                    existing_item.ti = request.POST.get(f'ti_{i}') == 'on'
                    existing_item.damt = request.POST.get(f'damt_{i}')
                    existing_item.tax_value = request.POST.get(f'tax_value_{i}')
                    existing_item.igst_percent = request.POST.get(f'igst_percent_{i}')
                    existing_item.sgst_percent = request.POST.get(f'sgst_percent_{i}')
                    existing_item.cgst_percent = request.POST.get(f'cgst_percent_{i}')
                    existing_item.igst_amount = request.POST.get(f'igst_amount_{i}')
                    existing_item.sgst_amount = request.POST.get(f'sgst_amount_{i}')
                    existing_item.cgst_amount = request.POST.get(f'cgst_amount_{i}')
                    existing_item.total_gst = request.POST.get(f'total_gst_{i}')
                    existing_item.save()
                else:
                    new_invoice = PurchaseInvoice(
                        invoice_number=purchase_invoice.invoice_number,
                        bill_date=purchase_invoice.bill_date,
                        companygst=purchase_invoice.companygst,
                        contact_id=purchase_invoice.contact_id,
                        contact_name=purchase_invoice.contact_name,
                        gst_number=purchase_invoice.gst_number,
                        statename=purchase_invoice.statename,
                        rcm=purchase_invoice.rcm,
                        status=purchase_invoice.status,
                        round_off=purchase_invoice.round_off,
                        total_payable=purchase_invoice.total_payable,
                        total_tax_value=purchase_invoice.total_tax_value,
                        total_gst_value=purchase_invoice.total_gst_value,
                        itemname=itemname,
                        description=request.POST.get(f'description_{i}'),
                        gst=request.POST.get(f'gst_{i}'),
                        qty=request.POST.get(f'qty_{i}'),
                        bup=request.POST.get(f'bup_{i}'),
                        tamt=request.POST.get(f'tamt_{i}'),
                        ti=request.POST.get(f'ti_{i}') == 'on',
                        damt=request.POST.get(f'damt_{i}'),
                        tax_value=request.POST.get(f'tax_value_{i}'),
                        igst_percent=request.POST.get(f'igst_percent_{i}'),
                        sgst_percent=request.POST.get(f'sgst_percent_{i}'),
                        cgst_percent=request.POST.get(f'cgst_percent_{i}'),
                        igst_amount=request.POST.get(f'igst_amount_{i}'),
                        sgst_amount=request.POST.get(f'sgst_amount_{i}'),
                        cgst_amount=request.POST.get(f'cgst_amount_{i}'),
                        total_gst=request.POST.get(f'total_gst_{i}')
                    )
                    new_invoice.save()

        messages.success(request, "Purchase Invoice has been updated successfully.")

        return render(request, 'edit_purchase_invoice.html', {
            'purchase_invoice': purchase_invoice,
            'invoice_number': invoice_number,
            'items': PurchaseInvoice.objects.filter(invoice_number=invoice_number),
            'contacts': Contact.objects.all(),
            'states': State.objects.all(),
            'company': Companymaster.objects.first(),
        })

    return render(request, 'edit_purchase_invoice.html', {
        'purchase_invoice': purchase_invoice,
        'invoice_number': invoice_number,
        'items': PurchaseInvoice.objects.filter(invoice_number=invoice_number),
        'contacts': Contact.objects.all(),
        'states': State.objects.all(),
        'company': Companymaster.objects.first(),
    })



def purchase_add_po(request):
    company = Companymaster.objects.all()
    contacts = Contact.objects.filter(active='Active').order_by('companyname')

    last_po = PurchasePO.objects.order_by('-id').first()
    if last_po and last_po.po_number.isdigit():
        next_po_number = int(last_po.po_number) + 1
    else:
        next_po_number = 1

    if request.method == 'POST':
        companygst = request.POST.get('companygst')
        po_number = request.POST.get('po_number', str(next_po_number))
        last_inv = request.POST.get('last_inv')
        p_prefix = request.POST.get('p_prefix')
        po_date = request.POST.get('po_date')
        contact_id = request.POST.get('select_contact')
        gst_number = request.POST.get('gst_number')
        delivery_date = request.POST.get('delivery_date')
        kind = request.POST.get('kind')
        po_text = request.POST.get('po_text')
        po_address = request.POST.get('po_address')
        purchase_terms = request.POST.get('purchase_terms')
        status = request.POST.get('status') == 'on'

        if PurchasePO.objects.filter(po_number=po_number).exists():
            return JsonResponse({"error": "PO number already exists."}, status=400)

        contact = Contact.objects.filter(id=contact_id).first()
        if not contact:
            return JsonResponse({"error": "Invalid contact selected."}, status=400)

        companyname = contact.companyname
        contact_name = contact.person
        contact_value = contact.companyname  # ✅ THIS FIXES THE ERROR

        items = []
        for key in request.POST.keys():
            if key.startswith('itemname_'):
                index = key.split('_')[1]
                try:
                    item = {
                        'itemname': request.POST.get(f'itemname_{index}'),
                        'description': request.POST.get(f'description_{index}'),
                        'gst': request.POST.get(f'gst_{index}'),
                        'qty': int(request.POST.get(f'qty_{index}', 0)),
                        'rate': float(request.POST.get(f'rate_{index}', 0.0)),
                    }
                    if item['qty'] <= 0 or item['rate'] <= 0:
                        return JsonResponse({"error": "Quantity and rate must be positive."}, status=400)
                    items.append(item)
                except:
                    continue

        for item in items:
            PurchasePO.objects.create(
                companygst=companygst,
                po_date=po_date,
                po_number=po_number,
                last_inv=last_inv,
                p_prefix=p_prefix,
                contact=contact_value,  # ✅ REQUIRED FIELD
                contact_name=contact_name,
                gst_number=gst_number,
                delivery_date=delivery_date,
                kind=kind,
                po_text=po_text,
                itemname=item['itemname'],
                description=item['description'],
                gst=item['gst'],
                qty=item['qty'],
                rate=item['rate'],
                po_address=po_address,
                purchase_terms=purchase_terms,
                status='active',
                companyname=companyname,
            )

        return redirect(reverse('purchase_po_print', kwargs={'po_number': po_number}))

    return render(request, 'purchase_add_po.html', {
        'company': company,
        'contacts': contacts,
        'next_po_number': next_po_number,
    })


def purchase_po_print(request, po_number):
    try:
        # Fetch PurchasePO object by po_number
        purchase_po = PurchasePO.objects.filter(po_number=po_number).first()
        if not purchase_po:
            return HttpResponse("Purchase PO not found.")

        # Fetch related items
        items = PurchasePO.objects.filter(po_number=po_number)

        # Prepare item details (HSN + UOM)
        item_details = []
        for item in items:
            # ✅ Match using itemname ONLY
            matching_item = Item.objects.filter(itemname=item.itemname).first()

            hsncode = matching_item.hsn if matching_item else None
            uom = matching_item.uom if matching_item else None  # ✅ FETCH UOM

            item_details.append({
                'item': item,
                'hsn': hsncode,
                'uom': uom,  # ✅ PASS UOM
            })

        total_rows = 15
        blank_rows = max(0, total_rows - len(item_details))

        last_inv = purchase_po.last_inv
        show_itemname = last_inv in ['print', 'item_only', 'desc_item']
        show_description = last_inv in ['desc_only', 'desc_item']

        return render(request, 'purchase_po_print.html', {
            'purchase_po': purchase_po,
            'item_details': item_details,
            'blank_rows': blank_rows,
            'show_itemname': show_itemname,
            'show_description': show_description,
        })

    except Exception as e:
        print(f"Unexpected error: {e}")
        return JsonResponse({"error": f"Error fetching PO: {str(e)}"}, status=500)


from django.utils import timezone
from collections import defaultdict

def purchase_list_po(request):
    purchase_pos = PurchasePO.objects.all().order_by('po_number', 'itemname')
    contacts = PurchasePO.objects.values_list('companyname', flat=True).distinct()

    # Today's date
    today = timezone.localdate()

    # Get filter values
    from_date = request.GET.get('from')
    to_date = request.GET.get('to')

    # Default today's records on first load
    if not from_date and not to_date:
        from_date = today.strftime('%Y-%m-%d')
        to_date = today.strftime('%Y-%m-%d')
        purchase_pos = purchase_pos.filter(po_date=today)
    else:
        if from_date and to_date:
            purchase_pos = purchase_pos.filter(po_date__range=[from_date, to_date])
        elif from_date:
            purchase_pos = purchase_pos.filter(po_date__gte=from_date)
        elif to_date:
            purchase_pos = purchase_pos.filter(po_date__lte=to_date)

    po_number = request.GET.get('po_number', '')
    po_id = request.GET.get('id', '')
    companyname = request.GET.get('contact', '')
    status = request.GET.get('status', 'all')

    # Apply filters
    if po_number:
        purchase_pos = purchase_pos.filter(po_number__icontains=po_number)

    if po_id:
        purchase_pos = purchase_pos.filter(id__icontains=po_id)

    if companyname:
        purchase_pos = purchase_pos.filter(companyname__icontains=companyname)

    if status.lower() != 'all':
        if status.lower() == 'active':
            purchase_pos = purchase_pos.filter(status='active')
        elif status.lower() == 'cancelled':
            purchase_pos = purchase_pos.filter(status='cancelled')

    # Grouping purchase POs
    grouped_purchase_pos = defaultdict(list)

    for po in purchase_pos:
        grouped_purchase_pos[po.po_number].append(po)

    return render(request, 'purchase_list_po.html', {
        'grouped_purchase_pos': grouped_purchase_pos.items(),
        'contacts': contacts,
        'today': today,
        'from_date': from_date,
        'to_date': to_date,
    })
from decimal import Decimal, InvalidOperation


def edit_purchase_po(request, po_number):
    sales_po = PurchasePO.objects.filter(po_number=po_number).first()

    if not sales_po:
        return HttpResponse("Sales PO not found.", status=404)

    original_po_number = sales_po.po_number

    contacts = Contact.objects.filter(active='Active').order_by('companyname')
    companies = Companymaster.objects.all().order_by('companyname')
    contact_id = sales_po.contact if sales_po.contact else None

    # Get all items for the original PO number
    items = list(PurchasePO.objects.filter(po_number=original_po_number))

    while len(items) < 20:
        items.append({
            'itemname': '',
            'description': '',
            'gst': '',
            'qty': 1,
            'rate': ''
        })

    if request.method == 'POST':

        contact_id = request.POST.get('select_contact')

        if contact_id:
            contact = Contact.objects.filter(id=contact_id).first()

            if contact:
                sales_po.contact = contact.id
                sales_po.contact_name = contact.person
                sales_po.companyname = contact.companyname
                sales_po.gst_number = contact.gst_number

        sales_po.po_date = request.POST.get('po_date')
        sales_po.delivery_date = request.POST.get('delivery_date')

        new_po_number = request.POST.get('po_number')
        sales_po.po_number = new_po_number

        sales_po.kind = request.POST.get('kind')
        sales_po.po_text = request.POST.get('po_text')

        # =========================
        # FIXED HERE
        # =========================
        sales_po.po_address = request.POST.get('po_address')
        sales_po.purchase_terms = request.POST.get('purchase_terms')

        sales_po.status = 'active' if 'status' in request.POST else 'cancelled'

        # Handle last_inv
        last_inv = request.POST.get('last_inv')

        if last_inv:
            sales_po.last_inv = last_inv

        # Save main PO
        sales_po.save()

        # =========================
        # UPDATE ALL EXISTING ITEMS
        # =========================
        for item in PurchasePO.objects.filter(po_number=original_po_number):

            item.po_number = new_po_number

            item.contact_name = sales_po.contact_name
            item.contact = sales_po.contact
            item.gst_number = sales_po.gst_number
            item.companyname = sales_po.companyname

            item.po_date = sales_po.po_date
            item.delivery_date = sales_po.delivery_date

            item.kind = sales_po.kind
            item.po_text = sales_po.po_text

            # =========================
            # FIXED HERE
            # =========================
            item.po_address = sales_po.po_address
            item.purchase_terms = sales_po.purchase_terms
            item.status = sales_po.status

            item.last_inv = sales_po.last_inv

            item.save()

        # =========================
        # UPDATE ITEM DETAILS
        # =========================
        item_count = int(request.POST.get('item_count', 0))

        for i in range(1, item_count + 1):

            item_id = request.POST.get(f'item_id_{i}')
            item_name = request.POST.get(f'itemname_{i}')
            description = request.POST.get(f'description_{i}')
            gst = request.POST.get(f'gst_{i}')
            qty = request.POST.get(f'qty_{i}')
            rate = request.POST.get(f'rate_{i}')

            if item_name:

                if item_id:

                    try:
                        existing_item = PurchasePO.objects.get(id=item_id)

                        existing_item.itemname = item_name
                        existing_item.description = description
                        existing_item.gst = gst
                        existing_item.qty = qty
                        existing_item.rate = rate

                        existing_item.po_number = new_po_number

                        existing_item.po_date = sales_po.po_date
                        existing_item.delivery_date = sales_po.delivery_date

                        existing_item.contact = sales_po.contact
                        existing_item.contact_name = sales_po.contact_name
                        existing_item.companyname = sales_po.companyname
                        existing_item.gst_number = sales_po.gst_number

                        existing_item.kind = sales_po.kind
                        existing_item.po_text = sales_po.po_text

                        # =========================
                        # FIXED HERE
                        # =========================
                        existing_item.po_address = sales_po.po_address
                        existing_item.purchase_terms = sales_po.purchase_terms
                        existing_item.status = sales_po.status

                        existing_item.last_inv = sales_po.last_inv

                        existing_item.save()

                    except PurchasePO.DoesNotExist:
                        pass

                else:

                    PurchasePO.objects.create(
                        po_number=new_po_number,

                        itemname=item_name,
                        description=description,
                        gst=gst,
                        qty=qty,
                        rate=rate,

                        po_date=sales_po.po_date,
                        delivery_date=sales_po.delivery_date,

                        companygst=sales_po.companygst,
                        last_inv=sales_po.last_inv,

                        contact=sales_po.contact,
                        contact_name=sales_po.contact_name,
                        gst_number=sales_po.gst_number,
                        companyname=sales_po.companyname,

                        kind=sales_po.kind,
                        po_text=sales_po.po_text,

                        # =========================
                        # FIXED HERE
                        # =========================
                        po_address=sales_po.po_address,
                        purchase_terms=sales_po.purchase_terms,
                        status=sales_po.status,
                    )

        return redirect('edit_purchase_po', po_number=new_po_number)

    context = {
        'sales_po': sales_po,
        'contacts': contacts,
        'companies': companies,
        'items': items,
        'contact_id': contact_id,
    }

    return render(request, 'edit_purchase_po.html', context)


def add_payment(request):
    contacts = Contact.objects.all()
    banks = Bank.objects.all()

    # Fetch distinct purchase invoice numbers
    invoices = (
        PurchaseInvoice.objects
        .filter(invoice_number__isnull=False)
        .exclude(invoice_number='')
        .values_list('invoice_number', flat=True)
        .order_by('invoice_number')
        .distinct()
    )

    if request.method == "POST":
        p_prefix = request.POST.get('p_prefix', '')
        payment_date = request.POST.get('payment_date', None)
        payment_number = request.POST.get('payment_number', '')
        credited_date = request.POST.get('credited_date', None)
        contact_id = request.POST.get('contact', None)
        bank_id = request.POST.get('bank', None)
        mode = request.POST.get('mode', '')
        payment_amount = request.POST.get('payment_amount', '')
        pref_number = request.POST.get('pref_number', '')
        invoice_number = request.POST.get('invoice_number', '')

        status = 'active' if 'active' in request.POST else 'cancelled'

        contact_id = int(contact_id) if contact_id else None
        bank_id = int(bank_id) if bank_id else None

        contact_name = Contact.objects.filter(id=contact_id).first()
        bank_name = Bank.objects.filter(id=bank_id).first()

        Payment.objects.create(
            p_prefix=p_prefix,
            payment_date=payment_date if payment_date else now().date(),
            payment_number=payment_number,
            credited_date=credited_date if credited_date else now().date(),
            contact_name=contact_name.person if contact_name else '',
            contact=contact_id if contact_id else '',
            bank_name=bank_name.name if bank_name else '',
            mode=mode,
            payment_amount=payment_amount,
            pref_number=pref_number,
            invoice_number=invoice_number,
            status=status
        )

        return redirect('list_payment')

    return render(request, 'add_payment.html', {
        'contacts': contacts,
        'banks': banks,
        'invoices': invoices
    })

def list_payment(request):
    payments = Payment.objects.all().order_by('-payment_date')  # Sort by latest first

    # Filter by payment number
    payment_number = request.GET.get('payment_number')
    if payment_number:
        payments = payments.filter(payment_number__icontains=payment_number)

    # Filter by contact name
    contact = request.GET.get('contact')
    if contact:
        payments = payments.filter(contact_name__icontains=contact)

    from_date = request.GET.get('from', '')
    to_date = request.GET.get('to', '')
    status = request.GET.get('status', 'all')

    # Apply date range filters
    if from_date and to_date:
        payments = payments.filter(payment_date__range=[from_date, to_date])
    elif from_date:
        payments = payments.filter(payment_date__gte=from_date)
    elif to_date:
        payments = payments.filter(payment_date__lte=to_date)

    # Filter by status (active or cancelled)
    if status.lower() != 'all':
        if status.lower() == 'active':
            payments = payments.filter(status='active')  # Filter for active payments
        elif status.lower() == 'cancelled':
            payments = payments.filter(status='cancelled')  # Filter for cancelled payments

    # Fetch contacts for the search dropdown
    contacts = Payment.objects.values_list('contact_name', flat=True).distinct()

    # Calculate total sum of payment_amount
    total_amount = payments.aggregate(total=Sum('payment_amount'))['total'] or 0  # Default to 0 if no payments

    return render(request, 'list_payment.html', {
        'payments': payments,
        'from_date': from_date,
        'to_date': to_date,
        'contacts': contacts,
        'payment_number': payment_number,
        'status': status,  # Pass the selected status to the template
        'total_amount': total_amount,  # Pass the total amount to the template
    })


def edit_payment(request, payment_number):
    # Fetch the payment to edit
    payment = get_object_or_404(Payment, payment_number=payment_number)

    # Fetch contacts and banks for dropdowns
    contacts = Contact.objects.all()
    banks = Bank.objects.all()

    # Fetch distinct purchase invoice numbers
    invoices = (
        PurchaseInvoice.objects
        .filter(invoice_number__isnull=False)
        .exclude(invoice_number='')
        .values_list('invoice_number', flat=True)
        .order_by('invoice_number')
        .distinct()
    )

    if request.method == "POST":
        # Get form data
        p_prefix = request.POST.get('p_prefix', '')
        payment_date = request.POST.get('payment_date', None)
        payment_number = request.POST.get('payment_number', '')
        credited_date = request.POST.get('credited_date', None)
        contact_id = request.POST.get('contact', None)
        bank_id = request.POST.get('bank', None)
        mode = request.POST.get('mode', '')
        payment_amount = request.POST.get('payment_amount', '')
        pref_number = request.POST.get('pref_number', '')
        invoice_number = request.POST.get('invoice_number', payment.invoice_number)
        status = request.POST.get('status', 'active')

        # Convert contact ID
        contact_id = int(contact_id) if contact_id else payment.contact

        # Convert bank ID
        bank_id = int(bank_id) if bank_id else None

        # Fetch contact name
        if contact_id:
            contact_name = Contact.objects.filter(
                id=contact_id
            ).values_list('person', flat=True).first()
        else:
            contact_name = payment.contact_name

        # Fetch bank name
        if bank_id:
            bank_name = Bank.objects.filter(
                id=bank_id
            ).values_list('name', flat=True).first()
        else:
            bank_name = payment.bank_name

        # Update payment data
        payment.p_prefix = p_prefix
        payment.payment_date = payment_date if payment_date else now().date()
        payment.payment_number = payment_number
        payment.credited_date = credited_date if credited_date else now().date()
        payment.contact_name = contact_name
        payment.contact = str(contact_id) if contact_id else payment.contact
        payment.bank_name = bank_name
        payment.mode = mode
        payment.payment_amount = payment_amount
        payment.pref_number = pref_number
        payment.invoice_number = invoice_number
        payment.status = status

        payment.save()

        return redirect('list_payment')

    return render(request, 'edit_payment.html', {
        'payment': payment,
        'contacts': contacts,
        'banks': banks,
        'invoices': invoices,
    })

# def add_sales_quotation(request):
#     if request.method == 'POST':
#         # Extract form data from the POST request
#         contact_id = request.POST.get('select_contact')  # Get the selected contact ID
#         contact = Contact.objects.get(id=contact_id) if contact_id else None

#         # Retrieve company name from the Contact model
#         companyname = contact.companyname if contact else ''
#         companygst = request.POST.get('companygst')

#         # Validate required fields
#         if not contact_id or not companyname or not companygst:
#             return JsonResponse({"error": "Invalid contact selection or missing company GST."}, status=400)

#         # Retrieve common quotation data from the POST request
#         q_date = request.POST.get('q_date')
#         q_number = request.POST.get('q_number')
#         q_prefix = request.POST.get('q_prefix')
#         last_inv = request.POST.get('last_inv')
#         gst_number = request.POST.get('gst_number')
#         statename = request.POST.get('statename')
#         ref_no = request.POST.get('ref_no')
#         kind = request.POST.get('kind')
#         q_text = request.POST.get('q_text')
#         salesterms = request.POST.get('salesterms')
#         address = request.POST.get('address')
#         is_active = 'active' if request.POST.get('is_active') else 'cancelled'
#         total_amt = request.POST.get('total_amt')

#         # Print the values for debugging purposes
#         print(f"gst_number: {gst_number}")
#         print(f"ref_no: {ref_no}")
#         print(f"companyname: {companyname}")

#         # Loop through item details and save each as a new row with common quotation data
#         for i in range(20):  # Assuming a maximum of 20 rows
#             itemname = request.POST.get(f'itemname_{i}')
#             description = request.POST.get(f'description_{i}')
#             gst = request.POST.get(f'gst_{i}')
#             qty = request.POST.get(f'qty_{i}')
#             rate = request.POST.get(f'rate_{i}')
#             amt = request.POST.get(f'amt_{i}')
#             tamt = request.POST.get(f'tamt_{i}')

#             # Save only if `itemname` is present
#             if itemname:
#                 SalesQuotation.objects.create(
#                     q_date=q_date,
#                     q_number=q_number,
#                     q_prefix=q_prefix,
#                     last_inv=last_inv,
#                     companygst=companygst,
#                     companyname=companyname,  # Saving company name from Contact model
#                     contact_id=contact_id,
#                     contact_name=contact.person if contact else '',
#                     gst_number=gst_number,
#                     statename=statename,
#                     ref_no=ref_no,
#                     kind=kind,
#                     q_text=q_text,
#                     salesterms=salesterms,
#                     address=address,
#                     is_active=is_active,
#                     total_amt=total_amt,
#                     itemname=itemname,
#                     description=description,
#                     gst=gst,
#                     qty=qty,
#                     rate=rate,
#                     amt=amt,
#                     tamt=tamt,
#                 )

#         # Redirect or render a success message
#         return redirect('print_sales_quotation', q_number=q_number)  # Pass the quotation number

#     # GET request: Render the form
#     contacts = Contact.objects.all()
#     states = State.objects.all()
#     companies = Companymaster.objects.all()
#     company = Companymaster.objects.first()  # Fetch the company master record
#     items = []  # Placeholder for any item data, if necessary
#     return render(request, 'add_sales_quotation.html', {
#         'contacts': contacts,
#         'states': states,
#         'companies': companies,
#         'company': company,  # Pass the company object
#         'items': items,

#     })


from decimal import Decimal
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render


def add_sales_quotation(request):
    if request.method == 'POST':

        # ============================================================
        # CONTACT
        # ============================================================

        contact_id = request.POST.get('select_contact')

        if not contact_id:
            return JsonResponse(
                {
                    "error": "Please select a contact."
                },
                status=400
            )

        contact = get_object_or_404(Contact, id=contact_id)

        companyname = contact.companyname or ''
        companygst = request.POST.get('companygst', '').strip()

        if not companyname:
            return JsonResponse(
                {
                    "error": "Selected contact does not have a company name."
                },
                status=400
            )

        if not companygst:
            return JsonResponse(
                {
                    "error": "Company GST is required."
                },
                status=400
            )

        # ============================================================
        # COMMON QUOTATION DATA
        # ============================================================

        q_date = request.POST.get('q_date') or None
        q_number = request.POST.get('q_number', '').strip()
        q_prefix = request.POST.get('q_prefix', '').strip()
        last_inv = request.POST.get('last_inv', '').strip()

        gst_number = request.POST.get('gst_number', '').strip()
        statename = request.POST.get('statename', '').strip()
        ref_no = request.POST.get('ref_no', '').strip()
        kind = request.POST.get('kind', '').strip()
        q_text = request.POST.get('q_text', '').strip()
        salesterms = request.POST.get('salesterms', '').strip()
        address = request.POST.get('address', '').strip()

        is_active = (
            'active'
            if request.POST.get('is_active')
            else 'cancelled'
        )

        total_amt = request.POST.get('total_amt') or '0'

        # ============================================================
        # BASIC VALIDATION
        # ============================================================

        if not q_number:
            return JsonResponse(
                {
                    "error": "Quotation number is required."
                },
                status=400
            )

        # ============================================================
        # CONTACT NAME
        # ============================================================

        contact_name = getattr(contact, 'person', '') or ''

        # ============================================================
        # COLLECT ITEM ROWS FIRST
        # ============================================================

        quotation_items = []

        for i in range(20):

            itemname = (
                request.POST.get(f'itemname_{i}') or ''
            ).strip()

            # Ignore completely empty rows
            if not itemname:
                continue

            description = (
                request.POST.get(f'description_{i}') or ''
            ).strip()

            gst = (
                request.POST.get(f'gst_{i}') or ''
            ).strip()

            qty = (
                request.POST.get(f'qty_{i}') or '0'
            ).strip()

            rate = (
                request.POST.get(f'rate_{i}') or '0'
            ).strip()

            amt = (
                request.POST.get(f'amt_{i}') or '0'
            ).strip()

            tamt = (
                request.POST.get(f'tamt_{i}') or '0'
            ).strip()

            quotation_items.append({
                'itemname': itemname,
                'description': description,
                'gst': gst,
                'qty': qty,
                'rate': rate,
                'amt': amt,
                'tamt': tamt,
            })

        # ============================================================
        # REQUIRE AT LEAST ONE ITEM
        # ============================================================

        if not quotation_items:
            return JsonResponse(
                {
                    "error": "Please add at least one item to the quotation."
                },
                status=400
            )

        # ============================================================
        # SAVE QUOTATION
        # ============================================================

        try:

            with transaction.atomic():

                for item in quotation_items:

                    SalesQuotation.objects.create(

                        # ------------------------------------------------
                        # COMMON QUOTATION DETAILS
                        # ------------------------------------------------

                        q_date=q_date,
                        q_number=q_number,
                        q_prefix=q_prefix,
                        last_inv=last_inv,

                        # ------------------------------------------------
                        # COMPANY DETAILS
                        # ------------------------------------------------

                        companygst=companygst,
                        companyname=companyname,

                        # ------------------------------------------------
                        # CONTACT DETAILS
                        # ------------------------------------------------

                        contact_id=contact.id,
                        contact_name=contact_name,

                        # ------------------------------------------------
                        # CUSTOMER GST / ADDRESS
                        # ------------------------------------------------

                        gst_number=gst_number,
                        statename=statename,
                        address=address,

                        # ------------------------------------------------
                        # QUOTATION DETAILS
                        # ------------------------------------------------

                        ref_no=ref_no,
                        kind=kind,
                        q_text=q_text,
                        salesterms=salesterms,
                        is_active=is_active,
                        total_amt=total_amt,

                        # ------------------------------------------------
                        # ITEM DETAILS
                        # ------------------------------------------------

                        itemname=item['itemname'],
                        description=item['description'],
                        gst=item['gst'],
                        qty=item['qty'],
                        rate=item['rate'],
                        amt=item['amt'],
                        tamt=item['tamt'],
                    )

        except Exception as e:

            # Do NOT use print() here.
            # Production stdout can cause:
            # OSError: [Errno 5] Input/output error

            return JsonResponse(
                {
                    "error": f"Unable to save sales quotation: {str(e)}"
                },
                status=500
            )

        # ============================================================
        # REDIRECT TO PRINT QUOTATION
        # ============================================================

        return redirect(
            'print_sales_quotation',
            q_number=q_number
        )

    # ================================================================
    # GET REQUEST
    # ================================================================

    contacts = Contact.objects.all()
    states = State.objects.all()
    companies = Companymaster.objects.all()
    company = Companymaster.objects.first()
    items = []

    return render(
        request,
        'add_sales_quotation.html',
        {
            'contacts': contacts,
            'states': states,
            'companies': companies,
            'company': company,
            'items': items,
        }
    )


from decimal import Decimal


from decimal import Decimal
from django.utils import timezone

def list_sales_quotation(request):
    sales_quotations = SalesQuotation.objects.all().order_by('-id')

    # Today's date
    today = timezone.localdate()

    # Filter by quotation number
    q_number = request.GET.get('q_number', '')
    if q_number:
        sales_quotations = sales_quotations.filter(q_number__icontains=q_number)

    # Filter by company name
    companyname = request.GET.get('contact', '')
    if companyname:
        sales_quotations = sales_quotations.filter(companyname__icontains=companyname)

    # Date filters
    from_date = request.GET.get('from')
    to_date = request.GET.get('to')

    # Default today's records
    if not from_date and not to_date:
        from_date = today.strftime('%Y-%m-%d')
        to_date = today.strftime('%Y-%m-%d')
        sales_quotations = sales_quotations.filter(q_date=today)
    else:
        if from_date and to_date:
            sales_quotations = sales_quotations.filter(
                q_date__range=[from_date, to_date]
            )
        elif from_date:
            sales_quotations = sales_quotations.filter(
                q_date__gte=from_date
            )
        elif to_date:
            sales_quotations = sales_quotations.filter(
                q_date__lte=to_date
            )

    # Status filter
    status = request.GET.get('status', 'all')

    if status.lower() != 'all':
        if status.lower() == 'active':
            sales_quotations = sales_quotations.filter(is_active='active')
        elif status.lower() == 'cancelled':
            sales_quotations = sales_quotations.filter(is_active='cancelled')

    aggregated_quotations = []
    quotation_dict = {}

    for quotation in sales_quotations:
        if quotation.q_number not in quotation_dict:
            quotation_dict[quotation.q_number] = {
                'q_date': quotation.q_date,
                'q_number': quotation.q_number,
                'companyname': quotation.companyname,
                'total_amt': Decimal(quotation.total_amt) if quotation.total_amt else Decimal('0'),
                'is_active': quotation.is_active,
                'product_names': [],
            }

        quotation_dict[quotation.q_number]['product_names'].append(
            quotation.itemname
        )

    for quotation_data in quotation_dict.values():
        quotation_data['product_names'] = ", ".join(
            quotation_data['product_names']
        )
        aggregated_quotations.append(quotation_data)

    grand_total = sum(
        quotation['total_amt']
        for quotation in aggregated_quotations
    )

    return render(request, 'list_sales_quotation.html', {
        'sales_quotations': aggregated_quotations,
        'from_date': from_date,
        'to_date': to_date,
        'today': today,
        'contacts': SalesQuotation.objects.values_list(
            'companyname',
            flat=True
        ).distinct(),
        'grand_total': grand_total,
        'q_number': q_number,
        'contact_name': companyname,
        'status': status,
    })
def edit_sales_quotation(request, q_number):

    sales_quotation = SalesQuotation.objects.filter(q_number=q_number).first()

    if not sales_quotation:
        return HttpResponse("Sales Quotation not found.", status=404)

    original_q_number = sales_quotation.q_number

    contacts = Contact.objects.all()
    states = State.objects.all()
    companies = Companymaster.objects.all()

    items = list(SalesQuotation.objects.filter(q_number=original_q_number))

    # Minimum 10 rows for UI
    while len(items) < 10:
        items.append({
            'id': '',
            'itemname': '',
            'description': '',
            'gst': '',
            'qty': '',
            'rate': '',
            'amt': '',
            'tamt': '',
        })

    if request.method == 'POST':

        print("=========== FORM DATA RECEIVED ===========")
        print(request.POST)

        contact_id = request.POST.get('select_contact')
        contact = Contact.objects.filter(id=contact_id).first() if contact_id else None

        companyname = contact.companyname if contact else ''
        contact_name = contact.person if contact else ''

        companygst = request.POST.get('companygst')
        last_inv = request.POST.get('last_inv')
        q_prefix = request.POST.get('q_prefix')
        q_date = request.POST.get('q_date')
        new_q_number = request.POST.get('q_number')

        gst_number = request.POST.get('gst_number')
        statename = request.POST.get('statename')
        ref_no = request.POST.get('ref_no')
        kind = request.POST.get('kind')
        q_text = request.POST.get('q_text')
        salesterms = request.POST.get('salesterms')
        address = request.POST.get('address')
        total_amt = request.POST.get('total_amt')

        is_active = 'active' if request.POST.get('is_active') else 'cancelled'

        # ===============================
        # UPDATE HEADER
        # ===============================
        sales_quotation.companygst = companygst
        sales_quotation.last_inv = last_inv
        sales_quotation.q_prefix = q_prefix
        sales_quotation.q_date = q_date
        sales_quotation.q_number = new_q_number
        sales_quotation.companyname = companyname
        sales_quotation.contact_id = contact_id
        sales_quotation.contact_name = contact_name
        sales_quotation.gst_number = gst_number
        sales_quotation.statename = statename
        sales_quotation.ref_no = ref_no
        sales_quotation.kind = kind
        sales_quotation.q_text = q_text
        sales_quotation.salesterms = salesterms
        sales_quotation.address = address
        sales_quotation.is_active = is_active
        sales_quotation.total_amt = total_amt
        sales_quotation.save()

        print("HEADER UPDATED SUCCESSFULLY")

        # ===============================
        # UPDATE Q NUMBER IN ALL ROWS
        # ===============================
        if original_q_number != new_q_number:
            SalesQuotation.objects.filter(
                q_number=original_q_number
            ).update(q_number=new_q_number)

        # ===============================
        # 🔥 FIX: AUTO DETECT ITEM ROWS
        # ===============================
        item_indices = set()

        for key in request.POST.keys():
            if key.startswith("itemname_"):
                try:
                    idx = int(key.split("_")[1])
                    item_indices.add(idx)
                except:
                    pass

        item_indices = sorted(list(item_indices))

        print("ITEM INDICES FOUND:", item_indices)

        # ===============================
        # ITEM SAVE/UPDATE SECTION
        # ===============================
        for i in item_indices:

            item_id = request.POST.get(f'item_id_{i}')
            itemname = request.POST.get(f'itemname_{i}')
            description = request.POST.get(f'description_{i}')
            gst = request.POST.get(f'gst_{i}')
            qty = request.POST.get(f'qty_{i}')
            rate = request.POST.get(f'rate_{i}')
            amt = request.POST.get(f'amt_{i}')
            tamt = request.POST.get(f'tamt_{i}')

            itemname = (itemname or '').strip()
            description = (description or '').strip()

            print(f"ROW {i} =>", item_id, itemname, qty, rate)

            # DELETE EMPTY ROW
            if item_id and not itemname:
                SalesQuotation.objects.filter(id=item_id).delete()
                print("DELETED ITEM:", item_id)
                continue

            # UPDATE EXISTING
            if item_id:
                try:
                    obj = SalesQuotation.objects.get(id=item_id)

                    obj.q_number = new_q_number
                    obj.companygst = companygst
                    obj.last_inv = last_inv
                    obj.q_prefix = q_prefix
                    obj.q_date = q_date
                    obj.companyname = companyname
                    obj.contact_id = contact_id
                    obj.contact_name = contact_name
                    obj.gst_number = gst_number
                    obj.statename = statename
                    obj.ref_no = ref_no
                    obj.kind = kind
                    obj.q_text = q_text
                    obj.salesterms = salesterms
                    obj.address = address
                    obj.is_active = is_active
                    obj.total_amt = total_amt

                    obj.itemname = itemname
                    obj.description = description
                    obj.gst = gst
                    obj.qty = qty
                    obj.rate = rate
                    obj.amt = amt
                    obj.tamt = tamt

                    obj.save()

                    print("UPDATED ITEM:", obj.id)

                except SalesQuotation.DoesNotExist:
                    pass

            # CREATE NEW
            elif itemname:
                obj = SalesQuotation.objects.create(
                    q_number=new_q_number,
                    companygst=companygst,
                    last_inv=last_inv,
                    q_prefix=q_prefix,
                    q_date=q_date,
                    companyname=companyname,
                    contact_id=contact_id,
                    contact_name=contact_name,
                    gst_number=gst_number,
                    statename=statename,
                    ref_no=ref_no,
                    kind=kind,
                    q_text=q_text,
                    salesterms=salesterms,
                    address=address,
                    is_active=is_active,
                    total_amt=total_amt,

                    itemname=itemname,
                    description=description,
                    gst=gst,
                    qty=qty,
                    rate=rate,
                    amt=amt,
                    tamt=tamt,
                )

                print("CREATED ITEM:", obj.id)

        print("=========== SAVE COMPLETE ===========")

        return redirect('edit_sales_quotation', q_number=new_q_number)

    context = {
        'sales_quotation': sales_quotation,
        'contacts': contacts,
        'states': states,
        'companies': companies,
        'items': items,
    }

    return render(request, 'edit_sales_quotation.html', context)

def print_sales_quotation(request, q_number):
    try:
        # Fetch SalesQuotation object by q_number
        sales_quotation = SalesQuotation.objects.filter(q_number=q_number).first()
        if not sales_quotation:
            return HttpResponse("Sales Quotation not found.")

        # Fetch related item details for the given q_number
        item_details = SalesQuotation.objects.filter(q_number=q_number)

        # Prepare item details, including HSN fetched from the Item table
        detailed_items = []
        for detail in item_details:
            matching_item = Item.objects.filter(itemname=detail.itemname).first()
            hsncode = matching_item.hsn if matching_item else None

            detailed_items.append({
                'item': detail,
                'hsn': hsncode,
                'uom': matching_item.uom if matching_item else None,
            })

        # Fetch the company details
        company = Companymaster.objects.first()

        # Fetch Contact company name using contact_id
        contact_company_name = sales_quotation.contact_name
        if sales_quotation.contact_id:
            contact = Contact.objects.filter(id=sales_quotation.contact_id).first()
            if contact:
                contact_company_name = contact.companyname

        total_rows = 15
        blank_rows = total_rows - len(detailed_items)
        blank_rows_list = [''] * blank_rows

        last_inv = sales_quotation.last_inv
        show_itemname = last_inv in ['print', 'item_only', 'desc_item']
        show_description = last_inv in ['desc_only', 'desc_item']

        return render(request, 'print_sales_quotation.html', {
            'sales_quotation': sales_quotation,
            'item_details': detailed_items,
            'blank_rows_list': blank_rows_list,
            'company': company,
            'show_itemname': show_itemname,
            'show_description': show_description,
            'contact_company_name': contact_company_name,
        })

    except Exception as e:
        print(f"Unexpected error: {e}")
        return JsonResponse(
            {"error": f"Error fetching quotation: {str(e)}"},
            status=500
        )

# Adding details
from django.http import JsonResponse


def add_new_item(request):
    if request.method == "POST":
        itemname = request.POST.get('itemname')
        prefix = request.POST.get('prefix')
        hsn = request.POST.get('hsn')
        uom = request.POST.get('uom')
        good = request.POST.get('good')

        # Convert empty strings to None
        def clean_decimal(value):
            return value if value not in ["", None] else None

        rate = clean_decimal(request.POST.get('rate'))
        gst = clean_decimal(request.POST.get('gst'))
        cgst = clean_decimal(request.POST.get('cgst'))
        sgst = clean_decimal(request.POST.get('sgst'))
        igst = clean_decimal(request.POST.get('igst'))

        ratefrom = request.POST.get('ratefrom')
        description = request.POST.get('description')
        active = request.POST.get('active')

        active_status = 'Active' if active else 'Cancelled'

        new_item = Item.objects.create(
            itemname=itemname,
            prefix=prefix,
            hsn=hsn,
            uom=uom,
            good=good,
            rate=rate,
            ratefrom=ratefrom,
            description=description,
            gst=gst,
            cgst=cgst,
            sgst=sgst,
            igst=igst,
            active=active_status
        )

        return JsonResponse({
            'id': new_item.id,
            'itemname': new_item.itemname,
            'active': new_item.active
        })

    return JsonResponse({'error': 'Invalid request'}, status=400)



def add_new_contact(request):
    if request.method == "POST":
        companyname = request.POST.get('companyname')
        prefix = request.POST.get('prefix')
        person = request.POST.get('person')
        number = request.POST.get('number')
        website = request.POST.get('website')
        email = request.POST.get('email')
        note1 = request.POST.get('note1')
        note2 = request.POST.get('note2')
        gst_number = request.POST.get('gst_number')
        state_name = request.POST.get('state_name')
        address = request.POST.get('address')
        gsttype = request.POST.get('gsttype')
        active = request.POST.get('active')

        active_status = 'Active' if active else 'Cancelled'

        # Create new contact
        new_contact = Contact.objects.create(
            companyname=companyname,
            prefix=prefix,
            person=person,
            number=number,
            website=website,
            email=email,
            note1=note1,
            note2=note2,
            gst_number=gst_number,
            state_name=state_name,
            address=address,
            gsttype=gsttype,
            active=active_status
        )

        return JsonResponse({
            'id': new_contact.id,
            'companyname': new_contact.companyname,
            'active': new_contact.active
        })

    return JsonResponse({'error': 'Invalid request'}, status=400)


def get_uom(request):
    uom_list = UOM.objects.values('id', 'uom')
    return JsonResponse(list(uom_list), safe=False)


# Editing details


# Fetch contact details
def fetch_contact(request, contact_id):
    contact = get_object_or_404(Contact, id=contact_id)
    data = {
        "id": contact.id,
        "companyname": contact.companyname,
        "prefix": contact.prefix,
        "person": contact.person,
        "number": contact.number,
        "website": contact.website,
        "email": contact.email,
        "address": contact.address,
        "gsttype": contact.gsttype,
        "gst_number": contact.gst_number,
        "state_name": contact.state_name,
        "active": contact.active,
    }
    return JsonResponse(data)


# Update contact details
@csrf_exempt  # Only if needed
def edit_contact(request):
    if request.method == "POST":
        contact_id = request.POST.get("contact_id")
        contact = get_object_or_404(Contact, id=contact_id)

        # Update fields if provided
        contact.companyname = request.POST.get("companyname", contact.companyname)
        contact.prefix = request.POST.get("prefix", contact.prefix)
        contact.person = request.POST.get("person", contact.person)
        contact.number = request.POST.get("number", contact.number)
        contact.website = request.POST.get("website", contact.website)
        contact.email = request.POST.get("email", contact.email)
        contact.address = request.POST.get("address", contact.address)
        contact.gsttype = request.POST.get("gsttype", contact.gsttype)
        contact.gst_number = request.POST.get("gst_number", contact.gst_number)
        contact.state_name = request.POST.get("state_name", contact.state_name)
        contact.active = request.POST.get("active") == "true"  # Ensure proper boolean conversion

        contact.save()
        return JsonResponse({"message": "Contact updated successfully!"})

    return JsonResponse({"error": "Invalid request method."}, status=400)

    # REPORTS


# Stock Reports
def stock_adjustment(request):
    if request.method == 'POST':
        itemname = request.POST.get('itemname')
        adjustment_type = request.POST.get('adjustment_type')
        adjustment_date = request.POST.get('adjustment_date')
        qty = int(request.POST.get('qty'))
        note = request.POST.get('note')

        status = 'active' if request.POST.get('status') == 'Active' else 'cancelled'

        # Save the adjustment
        adjustment = StockAdjustment.objects.create(
            itemname=itemname,
            adjustment_type=adjustment_type,
            adjustment_date=adjustment_date,
            qty=qty,
            note=note,
            status=status
        )

        # Adjust the stock
        item, created = Item.objects.get_or_create(itemname=itemname)
        if adjustment_type == 'increase':
            item.qty = F('qty') + qty
        elif adjustment_type == 'decrease':
            item.qty = F('qty') - qty
        item.save()

        return redirect('stock_adjustment')

    adjustments = StockAdjustment.objects.all()
    return render(request, 'stock_adjustment.html', {'adjustments': adjustments})




def update_stock_adjustment(request):
    if request.method == 'POST':
        adjustment_id = request.POST.get('adjustment_id')  # Get the adjustment ID from the form

        # Retrieve the StockAdjustment object to update
        adjustment = get_object_or_404(StockAdjustment, id=adjustment_id)

        # Update the fields from the form data
        adjustment.itemname = request.POST.get('itemname')  # Updated item name
        adjustment.adjustment_type = request.POST.get('adjustment_type')  # Updated adjustment type
        adjustment.adjustment_date = request.POST.get('adjustment_date')  # Updated date
        adjustment.qty = int(request.POST.get('qty'))  # Updated quantity
        adjustment.note = request.POST.get('note')  # Updated note

        # Handle the "active" checkbox and update status
        adjustment.status = 'active' if request.POST.get('status') == 'Active' else 'cancelled'

        # Save the updated adjustment
        adjustment.save()

        # Adjust the stock
        item = Item.objects.get(itemname=adjustment.itemname)  # Get the associated item
        if adjustment.adjustment_type == 'increase':
            item.qty = F('qty') + adjustment.qty
        elif adjustment.adjustment_type == 'decrease':
            item.qty = F('qty') - adjustment.qty
        item.save()

        # Redirect to the stock adjustment page to refresh the list
        return redirect('stock_adjustment')

    # Retrieve all stock adjustments
    adjustments = StockAdjustment.objects.all()
    return render(request, 'stock_adjustment.html', {'adjustments': adjustments})


from decimal import Decimal  # Add this at the top of your views.py


def stock_balance(request):
    item_filter = request.GET.get('contact', '')

    # Fetch items
    all_items = Item.objects.annotate(itemname_lower=Lower('itemname')).values_list('itemname_lower', flat=True)

    # Fetch purchased and sold quantities
    purchased_items = PurchaseInvoice.objects.annotate(itemname_lower=Lower('itemname')).values(
        'itemname_lower').annotate(total_purchased=Sum('qty'))
    sold_items = Sale.objects.annotate(itemname_lower=Lower('itemname')).values('itemname_lower').annotate(
        total_sold=Sum('qty'))

    # Fetch adjustment data
    adjustments_inc = StockAdjustment.objects.filter(adjustment_type='increase').annotate(
        itemname_lower=Lower('itemname')).values('itemname_lower').annotate(total_inc=Sum('qty'))
    adjustments_dec = StockAdjustment.objects.filter(adjustment_type='decrease').annotate(
        itemname_lower=Lower('itemname')).values('itemname_lower').annotate(total_dec=Sum('qty'))

    stock_data = {}

    for itemname in all_items:
        if item_filter and item_filter.lower() != itemname:
            continue
        stock_data[itemname] = {
            'purchased_qty': None,
            'sold_qty': None,
            'adj_inc': None,
            'adj_dec': None,
            'balance_qty': None
        }

    # Add purchased quantities
    for item in purchased_items:
        itemname = item['itemname_lower']
        if item_filter and item_filter.lower() != itemname:
            continue
        if itemname not in stock_data:
            stock_data[itemname] = {'purchased_qty': None, 'sold_qty': None, 'adj_inc': None, 'adj_dec': None,
                                    'balance_qty': None}
        stock_data[itemname]['purchased_qty'] = item['total_purchased']

    # Add sold quantities
    for item in sold_items:
        itemname = item['itemname_lower']
        if item_filter and item_filter.lower() != itemname:
            continue
        if itemname not in stock_data:
            stock_data[itemname] = {'purchased_qty': None, 'sold_qty': None, 'adj_inc': None, 'adj_dec': None,
                                    'balance_qty': None}
        stock_data[itemname]['sold_qty'] = item['total_sold']

    # Add adjustments
    for adj in adjustments_inc:
        itemname = adj['itemname_lower']
        if item_filter and item_filter.lower() != itemname:
            continue
        if itemname not in stock_data:
            stock_data[itemname] = {'purchased_qty': None, 'sold_qty': None, 'adj_inc': None, 'adj_dec': None,
                                    'balance_qty': None}
        stock_data[itemname]['adj_inc'] = adj['total_inc']

    for adj in adjustments_dec:
        itemname = adj['itemname_lower']
        if item_filter and item_filter.lower() != itemname:
            continue
        if itemname not in stock_data:
            stock_data[itemname] = {'purchased_qty': None, 'sold_qty': None, 'adj_inc': None, 'adj_dec': None,
                                    'balance_qty': None}
        stock_data[itemname]['adj_dec'] = adj['total_dec']

    # Calculate balance
    for itemname, data in stock_data.items():
        if any([data['purchased_qty'], data['adj_inc'], data['sold_qty'], data['adj_dec']]):
            data['balance_qty'] = (
                    Decimal(data['purchased_qty'] or 0) + Decimal(data['adj_inc'] or 0)
                    - Decimal(data['sold_qty'] or 0) - Decimal(data['adj_dec'] or 0)
            )

    # Calculate totals (considering None as 0)
    total_purchased = sum(Decimal(data['purchased_qty'] or 0) for data in stock_data.values())
    total_sold = sum(Decimal(data['sold_qty'] or 0) for data in stock_data.values())
    total_adj_inc = sum(Decimal(data['adj_inc'] or 0) for data in stock_data.values())
    total_adj_dec = sum(Decimal(data['adj_dec'] or 0) for data in stock_data.values())
    total_balance = sum(Decimal(data['balance_qty'] or 0) for data in stock_data.values())

    return render(request, 'stock_balance.html', {
        'stock_data': stock_data,
        'selected_item': item_filter,
        'total_purchased': total_purchased,
        'total_sold': total_sold,
        'total_adj_inc': total_adj_inc,
        'total_adj_dec': total_adj_dec,
        'total_balance': total_balance,
    })

def stock_ledger(request):
    # Get filter values from the GET request
    selected_item = request.GET.get('item')
    from_date = request.GET.get('from')
    to_date = request.GET.get('to')

    # Initialize query filters
    sales_filter = Q()
    purchase_filter = Q()

    # Apply item filter if selected
    if selected_item:
        sales_filter &= Q(itemname=selected_item)
        purchase_filter &= Q(itemname=selected_item)

    # Apply date range filters
    if from_date:
        sales_filter &= Q(bill_date__gte=from_date)
        purchase_filter &= Q(bill_date__gte=from_date)
    if to_date:
        sales_filter &= Q(bill_date__lte=to_date)
        purchase_filter &= Q(bill_date__lte=to_date)

    # Fetch Sales Invoices and annotate with 'SALE' mode
    sales_qs = Sale.objects.filter(sales_filter).annotate(
        mode=Value('SALE', output_field=CharField())
    ).values(
        'id', 'itemname', 'contact_name', 'invoice_number', 'mode', 'qty', 'bill_date'
    )

    # Fetch Purchase Invoices and annotate with 'PURCHASE' mode
    purchase_qs = PurchaseInvoice.objects.filter(purchase_filter).annotate(
        mode=Value('PURCHASE', output_field=CharField())
    ).values(
        'id', 'itemname', 'contact_name', 'invoice_number', 'mode', 'qty', 'bill_date'
    )

    # Combine both Sales and Purchase data
    combined_qs = list(sales_qs.union(purchase_qs).order_by('bill_date'))

    # Fetch items for the dropdown
    items = Item.objects.all()

    context = {
        'ledger_entries': combined_qs,
        'items': items,
    }
    return render(request, 'stock_ledger.html', context)


# Customer Reports
def customer_balance_adjustment(request):
    contacts = Contact.objects.all()  # Fetch contacts for dropdown
    invoices = Sale.objects.all()  # Fetch sales invoices

    # Fetch adjustments for display
    adjustments = CustomerBalanceAdjustment.objects.all()

    if request.method == "POST":
        contact_id = request.POST.get("contact")  # This is the selected contact's ID
        adjustment_type = request.POST.get("adjustmenttype")
        adjustment_date = request.POST.get("adjustment_date")
        amount = request.POST.get("amt")
        invoice_number = request.POST.get("invoice_number", "")
        note = request.POST.get("note", "")

        # Keep checkbox checked by default, but update based on user input
        status = "active" if request.POST.get("status") == "Active" else "cancelled"

        if contact_id and adjustment_type and adjustment_date and amount:
            # Fetch the contact name using the ID
            contact_name = Contact.objects.filter(id=contact_id).values_list('person', flat=True).first() or "Unknown"

            # Save adjustment with contact_id and contact_name
            CustomerBalanceAdjustment.objects.create(
                contact_id=int(contact_id),
                contact_name=contact_name,
                adjustment_type=adjustment_type.lower(),  # Ensure lowercase consistency
                adjustment_date=adjustment_date,
                amount=Decimal(amount),
                invoice_number=invoice_number,
                note=note,
                status=status  # Dynamically set status based on checkbox
            )

            return redirect("customer_balance_adjustment")  # Redirect to refresh the list

    return render(request, "customer_balance_adjustment.html", {
        "contacts": contacts,
        "invoices": invoices,
        "adjustments": adjustments  # Pass adjustments to the template
    })


def update_customer_adjustment(request):
    if request.method == 'POST':
        adjustment_id = request.POST.get('adjustment_id')  # Get the adjustment ID from the form

        # Retrieve the CustomerBalanceAdjustment object to update
        adjustment = get_object_or_404(CustomerBalanceAdjustment, id=adjustment_id)

        # Update the adjustment fields
        adjustment.contact_name = request.POST.get('contact')  # Updated contact name
        adjustment.adjustment_type = request.POST.get('adjustmenttype')  # Updated adjustment type
        adjustment.adjustment_date = request.POST.get('adjustment_date')  # Updated date
        adjustment.amount = request.POST.get('amt')  # Updated amount
        adjustment.invoice_number = request.POST.get('invoice_number')  # Updated invoice number
        adjustment.note = request.POST.get('note')  # Updated note

        # Handle the "active" checkbox and update status
        adjustment.status = 'active' if request.POST.get('status') == 'Active' else 'cancelled'

        # Save the updated adjustment
        adjustment.save()

        # Redirect to the customer balance adjustment page to refresh the list
        return redirect('customer_balance_adjustment')


def customer_balance(request):
    contact_name = request.GET.get('contact', None)

    # Sales and Receipts Data
    sales_query = Sale.objects.filter(is_active="active") \
        .values('contact').annotate(sales_amount=Sum('bill_total'))

    receipts_query = Receipt.objects.filter(status="active") \
        .values('contact').annotate(receipt_amount=Sum('receipt_amount'))

    # Balance Adjustments Data (Increase & Decrease)
    adjustments_query = CustomerBalanceAdjustment.objects.filter(status__iexact="active") \
        .values('contact_id', 'contact_name', 'adjustment_type') \
        .annotate(adjustment_total=Sum('amount'))

    # Convert queries to dictionaries for lookup
    sales_dict = {
        str(entry['contact']): Decimal(str(entry['sales_amount'] or 0.0))
        for entry in sales_query
    }
    receipts_dict = {
        str(entry['contact']): Decimal(str(entry['receipt_amount'] or 0.0))
        for entry in receipts_query
    }

    # Dictionary to store Increase and Decrease separately
    adjustments_dict = {}

    for entry in adjustments_query:
        contact_key = str(entry['contact_id'])
        if contact_key not in adjustments_dict:
            adjustments_dict[contact_key] = {
                'incr_balance': Decimal('0.00'),
                'decr_balance': Decimal('0.00'),
                'contact_name': entry['contact_name']
            }

        if entry['adjustment_type'].lower() == "increase":
            adjustments_dict[contact_key]['incr_balance'] += Decimal(str(entry['adjustment_total'] or 0.0))
        elif entry['adjustment_type'].lower() == "decrease":
            adjustments_dict[contact_key]['decr_balance'] += Decimal(str(entry['adjustment_total'] or 0.0))

    # Get only contacts that have sales, receipts, or adjustments
    active_contact_ids = {int(k) for k in sales_dict.keys() | receipts_dict.keys() | adjustments_dict.keys() if
                          k.isdigit()}
    contacts = Contact.objects.filter(id__in=active_contact_ids)

    customer_data = []

    for contact in contacts:
        if contact_name and contact.person != contact_name:
            continue

        sales_amount = sales_dict.get(str(contact.id), Decimal('0.00'))
        receipt_amount = receipts_dict.get(str(contact.id), Decimal('0.00'))
        adjustment_entry = adjustments_dict.get(str(contact.id), {})

        incr_balance = adjustment_entry.get('incr_balance', Decimal('0.00'))
        decr_balance = adjustment_entry.get('decr_balance', Decimal('0.00'))
        contact_display_name = adjustment_entry.get('contact_name', contact.person)

        balance = sales_amount - receipt_amount + incr_balance - decr_balance

        # Exclude contacts where all amounts are zero
        if sales_amount == 0 and receipt_amount == 0 and incr_balance == 0 and decr_balance == 0:
            continue

        customer_data.append({
            'contact_name': contact_display_name,
            'sales_amount': sales_amount if sales_amount > 0 else '',
            'receipt_amount': receipt_amount if receipt_amount > 0 else '',
            'incr_balance': incr_balance if incr_balance > 0 else '',
            'decr_balance': decr_balance if decr_balance > 0 else '',
            'balance': balance if balance != 0 else ''
        })

    return render(request, "customer_balance.html", {
        "contacts": contacts,
        "customer_data": customer_data,
        "selected_contact": contact_name
    })


def customer_ledger(request):
    contact_name = request.GET.get('contact_name', None)
    from_date = request.GET.get('from', None)
    to_date = request.GET.get('to', None)

    # Convert string dates to datetime.date format
    def parse_date(date_str):
        try:
            return datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else None
        except ValueError:
            return None

    from_date = parse_date(from_date)
    to_date = parse_date(to_date)

    contacts = Contact.objects.all()

    # Fetch active records
    sales_query = Sale.objects.filter(is_active="active", contact__isnull=False)
    receipts_query = Receipt.objects.filter(status="active", contact__isnull=False)
    adjustments_query = CustomerBalanceAdjustment.objects.filter(status="active")

    # 🔹 Apply Date Filters Correctly
    if from_date and to_date:
        sales_query = sales_query.filter(bill_date__gte=from_date, bill_date__lte=to_date)
        receipts_query = receipts_query.filter(receipt_date__gte=from_date, receipt_date__lte=to_date)
        adjustments_query = adjustments_query.filter(adjustment_date__gte=from_date, adjustment_date__lte=to_date)

    # 🔹 Filter by Contact Name
    if contact_name:
        sales_query = sales_query.filter(contact_name__icontains=contact_name)
        receipts_query = receipts_query.filter(contact_name__icontains=contact_name)
        adjustments_query = adjustments_query.filter(contact_name__icontains=contact_name)

    ledger_entries = []

    # Add Sales Data
    for sale in sales_query:
        ledger_entries.append({
            "ref": sale.invoice_number,
            "id": sale.id,
            "date": sale.bill_date.strftime("%Y-%m-%d") if isinstance(sale.bill_date, datetime) else str(
                sale.bill_date),
            "contact": sale.contact_name,
            "mode": "Sale",
            "credit": sale.bill_total,
        })

    # Add Receipts Data
    for receipt in receipts_query:
        ledger_entries.append({
            "ref": receipt.invoice_number,
            "id": receipt.id,
            "date": receipt.receipt_date.strftime("%Y-%m-%d") if isinstance(receipt.receipt_date, datetime) else str(
                receipt.receipt_date),
            "contact": receipt.contact_name,
            "mode": "Receipt",
            "credit": receipt.receipt_amount,
        })

    # Add Adjustments Data
    for adjustment in adjustments_query:
        ledger_entries.append({
            "ref": adjustment.id,
            "id": adjustment.id,
            "date": adjustment.adjustment_date.strftime("%Y-%m-%d") if isinstance(adjustment.adjustment_date,
                                                                                  datetime) else str(
                adjustment.adjustment_date),
            "contact": adjustment.contact_name,
            "mode": f"ADJ-{adjustment.adjustment_type.upper()}",
            "credit": adjustment.amount,
        })

    return render(request, 'customer_ledger.html', {
        'contacts': contacts,
        'ledger_entries': ledger_entries,
        'selected_contact_name': contact_name,
        'from_date': from_date.strftime("%Y-%m-%d") if from_date else '',
        'to_date': to_date.strftime("%Y-%m-%d") if to_date else ''
    })


# Vendor Reports
def vendor_balance(request):
    contact_name = request.GET.get('contact', None)

    # Fetch active Purchase Invoices and sum their total payable amounts per contact
    purchases_query = PurchaseInvoice.objects.filter(status="active") \
        .values('contact_name') \
        .annotate(purchase_amount=Sum(F('total_payable'), distinct=True))  # Ensuring correct summation

    # Fetch active Payments and sum their amounts per contact
    payments_query = Payment.objects.filter(status="active") \
        .values('contact_name') \
        .annotate(payment_amount=Sum('payment_amount'))

    # Fetch active Adjustments (Increase and Decrease) per contact
    adjustments_query = VendorBalanceAdjustment.objects.filter(status="active") \
        .values('contact_name', 'adjustment_type') \
        .annotate(adjustment_amount=Sum('amount'))

    # Convert purchases and payments to dictionaries
    purchases_dict = {entry['contact_name']: Decimal(entry['purchase_amount'] or '0.00') for entry in purchases_query}
    payments_dict = {entry['contact_name']: Decimal(entry['payment_amount'] or '0.00') for entry in payments_query}

    # Convert adjustments to a dictionary (contact_name -> {incr_balance, decr_balance})
    adjustments_dict = {}
    for entry in adjustments_query:
        contact = entry['contact_name']
        adjustment_amount = Decimal(entry['adjustment_amount'] or '0.00')

        if contact not in adjustments_dict:
            adjustments_dict[contact] = {'incr_balance': Decimal('0.00'), 'decr_balance': Decimal('0.00')}

        if entry['adjustment_type'].lower() == "increase":
            adjustments_dict[contact]['incr_balance'] += adjustment_amount
        elif entry['adjustment_type'].lower() == "decrease":
            adjustments_dict[contact]['decr_balance'] += adjustment_amount

    # Get all active contacts involved in transactions
    active_contact_names = set(purchases_dict.keys()) | set(payments_dict.keys()) | set(adjustments_dict.keys())
    contacts = Contact.objects.filter(person__in=active_contact_names)

    # Prepare vendor balance data
    vendor_data = []

    for contact in contacts:
        if contact_name and contact.person != contact_name:
            continue

        # Get purchase, payment, and adjustment amounts
        purchase_amount = purchases_dict.get(contact.person, Decimal('0.00'))
        payment_amount = payments_dict.get(contact.person, Decimal('0.00'))
        adjustment_entry = adjustments_dict.get(contact.person,
                                                {'incr_balance': Decimal('0.00'), 'decr_balance': Decimal('0.00')})

        incr_balance = adjustment_entry.get('incr_balance', Decimal('0.00'))
        decr_balance = adjustment_entry.get('decr_balance', Decimal('0.00'))

        # Calculate final balance: (purchase - payments) + increase - decrease
        balance = purchase_amount - payment_amount + incr_balance - decr_balance

        # Round values to two decimal places
        purchase_amount = purchase_amount.quantize(Decimal('0.00'))
        payment_amount = payment_amount.quantize(Decimal('0.00'))
        incr_balance = incr_balance.quantize(Decimal('0.00'))
        decr_balance = decr_balance.quantize(Decimal('0.00'))
        balance = balance.quantize(Decimal('0.00'))

        # Append vendor data to list
        vendor_data.append({
            'contact_name': contact.person,
            'purchase_amount': purchase_amount,
            'payment_amount': payment_amount,
            'incr_balance': incr_balance,
            'decr_balance': decr_balance,
            'balance': balance
        })

    # Debug Output for Verification
    print("Purchases:", purchases_dict)
    print("Payments:", payments_dict)
    print("Adjustments:", adjustments_dict)
    print("Vendor Data:", vendor_data)

    return render(request, "vendor_balance.html", {
        "contacts": contacts,
        "vendor_data": vendor_data,
        "selected_contact": contact_name
    })


def vendor_ledger(request):
    contact_name = request.GET.get('contact_name', None)
    from_date = request.GET.get('from', None)
    to_date = request.GET.get('to', None)

    # Convert string dates to datetime.date format
    def parse_date(date_str):
        try:
            return datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else None
        except ValueError:
            return None

    from_date = parse_date(from_date)
    to_date = parse_date(to_date)

    contacts = Contact.objects.all()

    # Fetch active records
    purchases_query = PurchaseInvoice.objects.filter(status="active", contact_name__isnull=False)
    payments_query = Payment.objects.filter(status="active", contact_name__isnull=False)
    adjustments_query = VendorBalanceAdjustment.objects.filter(status="active")

    # Apply Date Filters
    if from_date and to_date:
        purchases_query = purchases_query.filter(bill_date__gte=from_date, bill_date__lte=to_date)
        payments_query = payments_query.filter(payment_date__gte=from_date, payment_date__lte=to_date)
        adjustments_query = adjustments_query.filter(adjustment_date__gte=from_date, adjustment_date__lte=to_date)

    # Filter by Contact Name
    if contact_name:
        purchases_query = purchases_query.filter(contact_name__icontains=contact_name)
        payments_query = payments_query.filter(contact_name__icontains=contact_name)
        adjustments_query = adjustments_query.filter(contact_name__icontains=contact_name)

    ledger_entries = []

    # Add Purchases Data
    for purchase in purchases_query:
        ledger_entries.append({
            "ref": purchase.invoice_number,
            "id": purchase.id,
            "date": purchase.bill_date.strftime("%Y-%m-%d") if isinstance(purchase.bill_date, datetime) else str(
                purchase.bill_date),
            "contact": purchase.contact_name,
            "mode": "Purchase",
            "debit": purchase.total_payable,
        })

    # Add Payments Data
    for payment in payments_query:
        ledger_entries.append({
            "ref": payment.id,
            "id": payment.id,
            "date": payment.payment_date.strftime("%Y-%m-%d") if isinstance(payment.payment_date, datetime) else str(
                payment.payment_date),
            "contact": payment.contact_name,
            "mode": "Payment",
            "debit": payment.payment_amount,
        })

    # Add Adjustments Data
    for adjustment in adjustments_query:
        ledger_entries.append({
            "ref": adjustment.id,
            "id": adjustment.id,
            "date": adjustment.adjustment_date.strftime("%Y-%m-%d") if isinstance(adjustment.adjustment_date,
                                                                                  datetime) else str(
                adjustment.adjustment_date),
            "contact": adjustment.contact_name,
            "mode": f"ADJ-{adjustment.adjustment_type.upper()}",
            "debit": adjustment.amount,
        })

    return render(request, 'vendor_ledger.html', {
        'contacts': contacts,
        'ledger_entries': ledger_entries,
        'from_date': from_date,
        'to_date': to_date,
        'selected_contact': contact_name
    })


def vendor_balance_adjustment(request):
    contacts = Contact.objects.all()  # Fetch contacts for dropdown
    invoices = Sale.objects.all()  # Fetch sales invoices

    # Fetch adjustments for display
    adjustments = VendorBalanceAdjustment.objects.all()

    if request.method == "POST":
        contact_id = request.POST.get("contact")  # This is the selected contact's ID
        adjustment_type = request.POST.get("adjustmenttype")
        adjustment_date = request.POST.get("adjustment_date")
        amount = request.POST.get("amt")
        invoice_number = request.POST.get("invoice_number", "")
        note = request.POST.get("note", "")

        # Keep checkbox checked by default, but update based on user input
        status = "active" if request.POST.get("status") == "Active" else "cancelled"

        if contact_id and adjustment_type and adjustment_date and amount:
            # Fetch the contact name using the ID
            contact_name = Contact.objects.filter(id=contact_id).values_list('person', flat=True).first() or "Unknown"

            # Save adjustment with contact_id and contact_name
            VendorBalanceAdjustment.objects.create(
                contact_id=int(contact_id),
                contact_name=contact_name,
                adjustment_type=adjustment_type.lower(),  # Ensure lowercase consistency
                adjustment_date=adjustment_date,
                amount=Decimal(amount),
                invoice_number=invoice_number,
                note=note,
                status=status  # Dynamically set status based on checkbox
            )

            return redirect("vendor_balance_adjustment")  # Redirect to refresh the list

    return render(request, "vendor_balance_adjustment.html", {
        "contacts": contacts,
        "invoices": invoices,
        "adjustments": adjustments  # Pass adjustments to the template
    })


def update_vendor_adjustment(request):
    if request.method == 'POST':
        adjustment_id = request.POST.get('adjustment_id')  # Get the adjustment ID from the form

        # Retrieve the correct VendorBalanceAdjustment object
        adjustment = get_object_or_404(VendorBalanceAdjustment, id=adjustment_id)

        # Update the adjustment fields
        adjustment.contact_name = request.POST.get('contact')
        adjustment.adjustment_type = request.POST.get('adjustmenttype')
        adjustment.adjustment_date = request.POST.get('adjustment_date')
        adjustment.amount = request.POST.get('amt')
        adjustment.invoice_number = request.POST.get('invoice_number')
        adjustment.note = request.POST.get('note')

        # Handle status
        adjustment.status = 'active' if request.POST.get('status') == 'Active' else 'cancelled'

        # Save changes
        adjustment.save()

        # Redirect to vendor balance adjustment page
        return redirect('vendor_balance_adjustment')

    return render(request, 'update_vendor_adjustment.html')


from datetime import datetime
from functools import wraps

from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Q
from django.forms.models import model_to_dict
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST, require_safe, require_http_methods

from .models import ExpenseEntry, Login, Expense, Companymaster, Bank


def expense_access(view):
    @wraps(view)
    def checked(request, *args, **kwargs):
        username = request.session.get('username')
        if not username or not Login.objects.filter(username=username, utype='admin').exists():
            return redirect('userlogin')
        return view(request, *args, **kwargs)
    return checked


@expense_access
@require_http_methods(['GET', 'POST'])
def expense_add(request):
    return entry_page(request, ExpenseEntry())


@expense_access
@require_http_methods(['GET', 'POST'])
def expense_edit(request, pk):
    entry = get_object_or_404(ExpenseEntry, pk=pk)
    return entry_page(request, entry)


def valid_id(value):
    return value.isascii() and value.isdigit() and len(value) <= 19 and 0 < int(value) < 2**63


def entry_page(request, entry):
    errors = {}
    if request.method == 'POST':
        data = request.POST
        entry.company_gst_id = data.get('company_gst') or None
        entry.date = data.get('date') or None
        entry.head_id = data.get('head') or None
        entry.expense_name = data.get('expense_name', '').strip()
        entry.inv_number = data.get('inv_number', '').strip()
        entry.inv_date = data.get('inv_date') or None
        entry.bank_id = data.get('bank') or None
        entry.description = data.get('description', '').strip()
        entry.gst_number = data.get('gst_number', '').strip()
        entry.gst_company = data.get('gst_company', '').strip()

        # JavaScript supplies the rates and amounts.
        entry.gst_percentage = data.get('gst_percentage') or 0
        entry.igst_percentage = data.get('igst_percentage') or 0
        entry.cgst_percentage = data.get('cgst_percentage') or 0
        entry.sgst_percentage = data.get('sgst_percentage') or 0
        entry.base_amount = data.get('base_amount') or 0
        entry.igst_amount = data.get('igst_amount') or 0
        entry.cgst_amount = data.get('cgst_amount') or 0
        entry.sgst_amount = data.get('sgst_amount') or 0
        entry.total_amount = data.get('total_amount') or None
        entry.status = 'status' in data

        for field in ('company_gst', 'head', 'bank'):
            if data.get(field) and not valid_id(data[field]):
                errors[field] = ['Select a valid option.']
        try:
            entry.full_clean(exclude=list(errors))
        except ValidationError as exc:
            errors.update(exc.message_dict)

        if not errors:
            entry.save()
            return redirect('expense_list')
    else:
        data = model_to_dict(entry)
        data['date'] = entry.date.isoformat() if entry.pk else timezone.now().date().isoformat()
        data['inv_date'] = entry.inv_date.isoformat() if entry.inv_date else ''

    return render(request, 'expense_add.html', {
        'entry': entry if entry.pk else None,
        'data': data,
        'errors': errors,
        'companies': Companymaster.objects.order_by('GST', 'pk'),
        'expenses': Expense.objects.order_by('expense', 'pk'),
        'banks': Bank.objects.order_by('bankname', 'pk'),
    })


@expense_access
@require_POST
def expense_entry_delete(request, pk):
    entry = get_object_or_404(ExpenseEntry, pk=pk)
    entry.delete()
    return redirect('expense_list')


@expense_access
@require_safe
def expense_list(request):
    rows = ExpenseEntry.objects.select_related('head')
    term = request.GET.get('payment', '').strip()
    head = request.GET.get('contact', '')
    start = request.GET.get('from', '')
    end = request.GET.get('to', '')
    status = request.GET.get('status', 'all')
    error = ''

    if term:
        query = Q(inv_number__icontains=term)
        if valid_id(term):
            query |= Q(pk=int(term))
        rows = rows.filter(query)
    if head:
        if valid_id(head):
            rows = rows.filter(head_id=int(head))
        else:
            error = 'Select a valid expense head.'
    try:
        if start:
            start_date = datetime.strptime(start, '%Y-%m-%d').date()
            rows = rows.filter(date__gte=start_date)
        if end:
            end_date = datetime.strptime(end, '%Y-%m-%d').date()
            rows = rows.filter(date__lte=end_date)
        if start and end and start_date > end_date:
            error = 'Choose an end date on or after the start date.'
    except ValueError:
        error = 'Enter valid dates.'
    if status in ('active', 'cancelled'):
        rows = rows.filter(status=status == 'active')
    elif status not in ('all', ''):
        error = 'Select a valid status.'
    if error:
        rows = rows.none()

    params = request.GET.copy()
    params.pop('page', None)
    return render(request, 'expense_list.html', {
        'expenses': Expense.objects.order_by('expense'),
        'filters': request.GET,
        'error': error,
        'page': Paginator(rows, 50).get_page(request.GET.get('page')),
        'params': params.urlencode(),
    })



def income_add(request):
    return render(request, 'income_add.html')


def bank_transfer_add(request):
    return render(request, 'bank_transfer_add.html')


def gstr1(request):
    return render(request, 'gstr1.html')


def gstr2(request):
    purchases = PurchaseInvoice.objects.all()

    # Get filters
    gst_filter = request.GET.get('gst_number')  # Change to gst_number
    from_date = request.GET.get('from')
    to_date = request.GET.get('to')

    # Apply filters
    if gst_filter:
        purchases = purchases.filter(gst_number=gst_filter)
    if from_date:
        purchases = purchases.filter(bill_date__gte=from_date)
    if to_date:
        purchases = purchases.filter(bill_date__lte=to_date)

    # Categorize data
    registered_no_rcm = purchases.filter(rcm='cancelled')  # Regular from Registered (No RCM)
    registered_rcm = purchases.filter(rcm='active')  # Regular from Registered (RCM)
    unregistered_rcm = purchases.filter(gst_number='')  # Regular from Unregistered Person (RCM)

    # Function to calculate totals for each category
    def calculate_totals(queryset):
        return {
            'total_igst': sum(float(p.igst_amount or 0) for p in queryset),
            'total_sgst': sum(float(p.sgst_amount or 0) for p in queryset),
            'total_cgst': sum(float(p.cgst_amount or 0) for p in queryset),
            'total_tax_value': sum(float(p.tax_value or 0) for p in queryset),
        }

    # Calculate totals for each table separately
    totals_registered_no_rcm = calculate_totals(registered_no_rcm)
    totals_registered_rcm = calculate_totals(registered_rcm)
    totals_unregistered_rcm = calculate_totals(unregistered_rcm)

    return render(request, 'gstr2.html', {
        'purchases': purchases,
        'registered_no_rcm': registered_no_rcm,
        'registered_rcm': registered_rcm,
        'unregistered_rcm': unregistered_rcm,
        'totals_registered_no_rcm': totals_registered_no_rcm,
        'totals_registered_rcm': totals_registered_rcm,
        'totals_unregistered_rcm': totals_unregistered_rcm,
    })


def bank_balance(request):
    return render(request, 'bank_balance.html')


def bank_ledger(request):
    return render(request, 'bank_ledger.html')


def make_bill(request, outdc_number=None):
    # Prefill items from OutgoingDC if outdc_number is provided
    outgoing_dc_items = OutgoingDC.objects.filter(outdc_number=outdc_number) if outdc_number else None

    if request.method == 'POST':
        try:
            with transaction.atomic():
                # Extract non-item fields
                contact_id = request.POST.get('contact')
                contact = Contact.objects.get(id=contact_id) if contact_id else None
                is_active = 'active' if request.POST.get('is_active') else 'cancelled'

                # Base invoice data
                invoice_data = {
                    'companygst': request.POST.get('companygst'),
                    'last_inv': request.POST.get('last_inv'),
                    'payment': request.POST.get('payment'),
                    'invoice_no_prefix': request.POST.get('invoice_no_prefix'),
                    'bill_date': request.POST.get('bill_date'),
                    'invoice_number': str(request.POST.get('invoice_number')).zfill(3),

                    'contact': contact_id,
                    'address': request.POST.get('address'),
                    'companyname': contact.companyname if contact else '',
                    'contact_name': request.POST.get('contact_name'),
                    'gst_number': request.POST.get('gst_number'),
                    'statename': request.POST.get('statename'),
                    'mobile': request.POST.get('mobile'),
                    'pan_no': request.POST.get('pan_no'),
                    'aadhar_no': request.POST.get('aadhar_no'),
                    'e_way_bill_no': request.POST.get('e_way_bill_no'),
                    'vehicle_no': request.POST.get('vehicle_no'),
                    'order_ref_no': request.POST.get('order_ref_no'),
                    'transporter': request.POST.get('transporter'),
                    'sub_total': request.POST.get('sub_total'),
                    'round_off_amount': request.POST.get('round_off_amount'),
                    'bill_total': request.POST.get('bill_total'),
                    'salesterms': request.POST.get('salesterms'),
                    'bankdetails': request.POST.get('bankdetails'),
                    'delivery_address': request.POST.get('delivery_address'),
                    'is_active': is_active,
                }

                # Process items from OutgoingDC or manually entered items
                if outgoing_dc_items:
                    for idx, item in enumerate(outgoing_dc_items):
                        row_data = {
                            'itemname': item.itemname,
                            'description': request.POST.get(f'description_{idx}'),
                            'qty': item.qty,  # Include qty from OutgoingDC
                            'gst': request.POST.get(f'gst_{idx}'),
                            'rate': request.POST.get(f'rate_{idx}'),
                            'amt': request.POST.get(f'amt_{idx}'),
                            'sgst_percent': request.POST.get(f'sgst_percent_{idx}'),
                            'cgst_percent': request.POST.get(f'cgst_percent_{idx}'),
                            'sgst_amount': request.POST.get(f'sgst_amount_{idx}'),
                            'cgst_amount': request.POST.get(f'cgst_amount_{idx}'),
                            'total_gst': request.POST.get(f'total_gst_{idx}'),
                            'st': request.POST.get(f'st_{idx}'),
                            'po_number': request.POST.get(f'po_number_{idx}'),
                            'indc_number': request.POST.get(f'indc_number_{idx}'),
                            'ti': 'on' if request.POST.get(f'ti_{idx}') else 'off',
                            'b_rate': request.POST.get(f'b_rate_{idx}'),
                        }

                        complete_data = {**invoice_data, **row_data}
                        sale_invoice = Sale.objects.create(**complete_data)

                    # Update OutgoingDC status
                    outgoing_dc_items.update(invoice_number=invoice_data['invoice_number'])
                    invoice_number = sale_invoice.invoice_number  # Get the invoice_number from the last created sale invoice

                else:
                    # Process manually entered items
                    rows = len([key for key in request.POST if key.startswith('itemname_')])

                    for i in range(rows):
                        itemname = request.POST.get(f'itemname_{i}')

                        if itemname:
                            ti_value = 'on' if request.POST.get(f'ti_{i}') else 'off'

                            row_data = {
                                'itemname': itemname,
                                'description': request.POST.get(f'description_{i}'),
                                'gst': request.POST.get(f'gst_{i}'),
                                'qty': request.POST.get(f'qty_{i}'),  # Ensure qty is passed
                                'rate': request.POST.get(f'rate_{i}'),
                                'amt': request.POST.get(f'amt_{i}'),
                                'ti': ti_value,
                                'b_rate': request.POST.get(f'b_rate_{i}'),
                                'sgst_percent': request.POST.get(f'sgst_percent_{i}'),
                                'cgst_percent': request.POST.get(f'cgst_percent_{i}'),
                                'sgst_amount': request.POST.get(f'sgst_amount_{i}'),
                                'cgst_amount': request.POST.get(f'cgst_amount_{i}'),
                                'total_gst': request.POST.get(f'total_gst_{i}'),
                                'st': request.POST.get(f'st_{i}'),
                                'po_number': request.POST.get(f'po_number_{i}'),
                                'indc_number': request.POST.get(f'indc_number_{i}'),
                            }

                            complete_data = {**invoice_data, **row_data}
                            sale_invoice = Sale.objects.create(**complete_data)

                            # Process PO and DC as in your previous logic
                            process_po_and_dc(row_data)

                    invoice_number = sale_invoice.invoice_number  # Get the invoice_number from the last created sale invoice

                # Redirect after successful billing
                return redirect('balajiprint', invoice_number=invoice_number)

        except Exception as e:
            return render(request, 'make_bill.html', {
                'error': str(e),
                'outgoing_dc_items': outgoing_dc_items
            })

    # For GET request, prefill the form
    contacts = Contact.objects.filter(active='Active').order_by('companyname')
    states = State.objects.filter(active='Active').order_by('statename')
    company = Companymaster.objects.first()
    sales_pos = SalesPO.objects.values('po_number', 'contact_name').distinct()
    incoming_dcs = IncomingDC.objects.values('indc_number', 'contact_name').distinct()

    last_invoice = Sale.objects.order_by('-id').first()

    next_invoice_number = str(
        (int(last_invoice.invoice_number) + 1)
        if last_invoice and str(last_invoice.invoice_number).isdigit()
        else 1
    ).zfill(3)

    context = {
        'contacts': contacts,
        'states': states,
        'company': company,
        'sales_pos': sales_pos,
        'incoming_dcs': incoming_dcs,
        'next_invoice_number': next_invoice_number,
        'outgoing_dc_items': outgoing_dc_items,
        'outdc_number': outdc_number or None
    }

    return render(request, 'make_bill.html', context)



def sale_invoice(request):
    if request.method == 'POST':
        try:
            # Start a transaction to ensure atomicity
            with transaction.atomic():
                # Extract non-item fields
                contact_id = request.POST.get('contact')
                contact = Contact.objects.get(id=contact_id) if contact_id else None

                # Check if the checkbox is checked
                is_active = 'active' if request.POST.get('is_active') else 'cancelled'

                # Base invoice data
                invoice_data = {
                    'companygst': request.POST.get('companygst'),
                    'last_inv': request.POST.get('last_inv'),
                    'payment': request.POST.get('payment'),
                    'invoice_no_prefix': request.POST.get('invoice_no_prefix'),
                    'bill_date': request.POST.get('bill_date'),
                    'invoice_number': request.POST.get('invoice_number'),
                    'contact': contact_id,
                    'address': request.POST.get('address'),
                    'companyname': contact.companyname if contact else '',  # Save the company name
                    'contact_name': request.POST.get('contact_name'),
                    'gst_number': request.POST.get('gst_number'),
                    'statename': request.POST.get('statename'),
                    'mobile': request.POST.get('mobile'),
                    'pan_no': request.POST.get('pan_no'),
                    'aadhar_no': request.POST.get('aadhar_no'),
                    'e_way_bill_no': request.POST.get('e_way_bill_no'),
                    'vehicle_no': request.POST.get('vehicle_no'),
                    'order_ref_no': request.POST.get('order_ref_no'),
                    'transporter': request.POST.get('transporter'),
                    'sub_total': request.POST.get('sub_total'),
                    'round_off_amount': request.POST.get('round_off_amount'),
                    'bill_total': request.POST.get('bill_total'),
                    'salesterms': request.POST.get('salesterms'),
                    'bankdetails': request.POST.get('bankdetails'),
                    'delivery_address': request.POST.get('delivery_address'),
                    'is_active': is_active,  # Set 'active' or 'cancelled' based on checkbox
                }

                # Process each item row
                rows = len([key for key in request.POST if key.startswith('itemname_')])
                for i in range(rows):
                    itemname = request.POST.get(f'itemname_{i}')
                    if itemname:  # Only process rows that have an item name
                        ti_value = 'on' if request.POST.get(f'ti_{i}') else 'off'

                        row_data = {
                            'itemname': itemname,
                            'description': request.POST.get(f'description_{i}'),
                            'gst': request.POST.get(f'gst_{i}'),
                            'qty': float(request.POST.get(f'qty_{i}', 0)),
                            'rate': request.POST.get(f'rate_{i}'),
                            'amt': request.POST.get(f'amt_{i}'),
                            'ti': ti_value,
                            'b_rate': request.POST.get(f'b_rate_{i}'),
                            'sgst_percent': request.POST.get(f'sgst_percent_{i}'),
                            'cgst_percent': request.POST.get(f'cgst_percent_{i}'),
                            'sgst_amount': request.POST.get(f'sgst_amount_{i}'),
                            'cgst_amount': request.POST.get(f'cgst_amount_{i}'),
                            'total_gst': request.POST.get(f'total_gst_{i}'),
                            'st': request.POST.get(f'st_{i}'),
                            'po_number': request.POST.get(f'po_number_{i}'),
                            'indc_number': request.POST.get(f'indc_number_{i}'),
                        }

                        # Combine row-specific data with general invoice data
                        complete_data = {**invoice_data, **row_data}
                        sale_invoice = Sale(**complete_data)
                        sale_invoice.save()

                        # Process Purchase Order (PO)
                        po_number = row_data['po_number']
                        if po_number:
                            po_item = SalesPO.objects.filter(po_number=po_number, itemname=itemname).first()
                            if po_item:
                                billed_qty = row_data['qty']  # Get billed quantity from form
                                if billed_qty <= po_item.balance:  # Ensure there's enough balance
                                    po_item.bill_qty += billed_qty
                                    po_item.balance -= billed_qty
                                    po_item.save()
                                else:
                                    raise ValueError(
                                        f"Insufficient quantity for item {itemname} in PO {po_number}. Available balance: {po_item.balance}")
                            else:
                                raise ValueError(
                                    f"Item {itemname} does not exist in PO {po_number}.")  # PO doesn't contain this item

                        # Process Delivery Challan (DC)
                        indc_number = row_data['indc_number']
                        if indc_number:
                            dc_item = IncomingDC.objects.filter(indc_number=indc_number, itemname=itemname).first()
                            if dc_item:
                                billed_qty = row_data['qty']  # Get billed quantity from form
                                if billed_qty <= dc_item.balance_qty:  # Ensure there's enough balance
                                    dc_item.bill_qty += billed_qty
                                    dc_item.balance_qty -= billed_qty
                                    dc_item.save()
                                else:
                                    raise ValueError(
                                        f"Insufficient quantity for item {itemname} in DC {indc_number}. Available balance: {dc_item.balance_qty}")
                            else:
                                raise ValueError(
                                    f"Item {itemname} does not exist in DC {indc_number}.")  # DC doesn't contain this item

                # Get the invoice number from the form or from the saved invoice
                invoice_number = request.POST.get('invoice_number')
                if not invoice_number:
                    invoice_number = sale_invoice.invoice_number  # Fallback to the saved invoice's number if needed

                if invoice_number:  # Ensure invoice_number is not None
                    return redirect('salesinvoiceprint', invoice_number=invoice_number)
                else:
                    return JsonResponse({"error": "Invoice number is missing."}, status=400)

        except ValueError as e:
            # Handle the exception and prevent saving
            return JsonResponse({"error": str(e)}, status=400)

    # Fetch active contacts, states, and company for the form rendering
    sales_pos = SalesPO.objects.values('po_number', 'contact_name').distinct()  # Ensure unique P.O. numbers
    incoming_dcs = IncomingDC.objects.values('indc_number', 'contact_name').distinct()  # Ensure unique DC numbers
    contacts = Contact.objects.filter(active='Active').order_by('companyname')
    states = State.objects.filter(active='Active').order_by('statename')
    company = Companymaster.objects.first()

    # Auto-generate the next invoice number
    last_invoice = Sale.objects.order_by('-id').first()
    if last_invoice and last_invoice.invoice_number.isdigit():
        next_invoice_number = int(last_invoice.invoice_number) + 1
    else:
        next_invoice_number = 1

    # Format the invoice number with leading zeros
    formatted_invoice_number = str(next_invoice_number).zfill(2)

    # Render the form to generate a sales invoice
    return render(request, 'sale_invoice.html', {
        'contacts': contacts,
        'states': states,
        'company': company,
        'sales_pos': sales_pos,  # Add sales_pos to the context
        'incoming_dcs': incoming_dcs,  # Add incoming_dcs to the context
        'next_invoice_number': formatted_invoice_number
    })


def userlogin(request):
    if request.method == "POST":
        username = request.POST.get('name')  # Username field name
        password = request.POST.get('password')  # Password field name

        ucount = Login.objects.filter(username=username).count()

        if ucount >= 1:
            udata = Login.objects.get(username=username)
            upass = udata.password
            utype = udata.utype

            if password == upass:
                request.session['username'] = username
                if utype == 'admin':
                    return redirect('index')  # Redirect to index page
                else:
                    return render(request, 'userlogin.html', {'msg': 'Unauthorized User'})
            else:
                return render(request, 'userlogin.html', {'msg': 'Invalid Password'})
        else:
            return render(request, 'userlogin.html', {'msg': 'Invalid Username'})

    return render(request, 'userlogin.html')


def adminlogin(request):
    if request.method == "POST":
        username = request.POST.get('name')  # Admin username field
        password = request.POST.get('password')  # Admin password field

        acount = Admin.objects.filter(username=username).count()

        if acount >= 1:
            adata = Admin.objects.get(username=username)
            apass = adata.password
            atype = adata.utype

            if password == apass:

                if atype == 'admin':
                    return redirect('admin_dashboard')  # Redirect to admin_dashboard page
                else:
                    return render(request, 'adminlogin.html', {'msg': 'Unauthorized User'})
            else:
                return render(request, 'adminlogin.html', {'msg': 'Invalid Password'})
        else:
            return render(request, 'adminlogin.html', {'msg': 'Invalid Username'})

    return render(request, 'adminlogin.html')


def admin_dashboard(request):
    return render(request, 'admin_dashboard.html')


def daniprint(request, invoice_number):
    company = Companymaster.objects.first()
    try:
        invoice_number_str = str(invoice_number).zfill(2).strip()
        invoice = Sale.objects.filter(invoice_number__iexact=invoice_number_str).first()
        if not invoice:
            return JsonResponse({"error": "Sales Invoice not found."}, status=404)

        items = Sale.objects.filter(invoice_number=invoice_number_str)
        total_amt = sum(float(item.amt) if item.amt else 0 for item in items)  # Ensure `amt` is handled properly

        item_details = []
        total_gst = 0  # Reset total_gst calculation

        for item in items:
            matching_item = Item.objects.filter(itemname=item.itemname).first()
            detail = {
                'itemname': item.itemname,
                'description': item.description or (matching_item.description if matching_item else None),
            }

            gst_amount = (
                    float(item.igst_amount if item.igst_amount else 0) +
                    float(item.cgst_amount if item.cgst_amount else 0) +
                    float(item.sgst_amount if item.sgst_amount else 0)
            )

            total_gst += gst_amount  # Accumulate correct total_gst

            item_details.append({
                'item': item,
                'uom': matching_item.uom if matching_item else None,
                'hsncode': matching_item.hsn if matching_item else None,
                'detail': detail,
                'gst_amount': gst_amount  # Add gst_amount per item
            })

        # **Move these calculations OUTSIDE the loop**
        total_igst = sum(float(item.igst_amount) if item.igst_amount else 0 for item in items)
        total_cgst = sum(float(item.cgst_amount) if item.cgst_amount else 0 for item in items)
        total_sgst = sum(float(item.sgst_amount) if item.sgst_amount else 0 for item in items)
        total_Gst = total_cgst + total_sgst + total_igst  # Add IGST to total GST
        total_qty = sum(float(item.qty) if item.qty else 0 for item in items)
        total_taxable_value = sum(
            float(item.amt) if item.amt else 0 for item in items)  # Summing amt for total taxable value

        total_rows = 10
        blank_rows = max(0, total_rows - len(item_details))
        contact = Contact.objects.filter(id=invoice.contact).first()
        last_inv = request.GET.get('last_inv', invoice.last_inv)
        show_itemname = last_inv in ['print', 'item_only', 'desc_item']
        show_description = last_inv in ['desc_only', 'desc_item']
        delivery_address = invoice.delivery_address if invoice.delivery_address else None

        return render(request, 'daniprint.html', {
            'invoice': invoice,
            'items': item_details,
            'contact': contact,
            'company': company,
            'total_gst': total_gst,  # Correct total_gst calculation
            'total_amt': total_amt,
            'total_qty': total_qty,
            'total_igst': total_igst,  # Individual IGST total
            'total_cgst': total_cgst,  # Individual CGST total
            'total_sgst': total_sgst,
            'total_Gst': total_Gst,
            'total_taxable_value': total_taxable_value,
            'show_itemname': show_itemname,
            'show_description': show_description,
            'delivery_address': delivery_address,
            'blank_rows': blank_rows
        })

    except Exception as e:
        print(f"Unexpected error: {e}")
        return JsonResponse({"error": f"Error fetching invoice: {str(e)}"}, status=500)

# def balajiprint(request, invoice_number):
#     company = Companymaster.objects.first()
#     try:
#         invoice_number_str = str(invoice_number).zfill(3).strip()
#         invoice = Sale.objects.filter(invoice_number__iexact=invoice_number_str).first()
#         if not invoice:
#             return JsonResponse({"error": "Sales Invoice not found."}, status=404)
# 
#         items = Sale.objects.filter(invoice_number=invoice_number_str)
# 
#         total_amt = sum(float(item.amt) if item.amt else 0 for item in items)
# 
#         item_details = []
#         total_gst = 0
#         total_cgst = 0
#         total_sgst = 0
#         total_igst = 0
# 
#         for item in items:
#             matching_item = Item.objects.filter(itemname=item.itemname).first()
# 
#             detail = {
#                 'itemname': item.itemname,
#                 'description': item.description or (matching_item.description if matching_item else None),
#             }
# 
#             taxable = float(item.amt) if item.amt else 0
#             gst_rate = float(item.gst) if item.gst else 0
# 
#             # ✅ Use DB values first
#             cgst_amt = float(item.cgst_amount) if item.cgst_amount else 0
#             sgst_amt = float(item.sgst_amount) if item.sgst_amount else 0
#             igst_amt = float(item.igst_amount) if item.igst_amount else 0
# 
#             # ✅ Fallback calculation ONLY if DB values are empty
#             if cgst_amt == 0 and sgst_amt == 0 and igst_amt == 0:
#                 # Default assumption: LOCAL sale → CGST + SGST
#                 cgst_amt = taxable * gst_rate / 200
#                 sgst_amt = taxable * gst_rate / 200
# 
#             gst_amount = cgst_amt + sgst_amt + igst_amt
# 
#             total_cgst += cgst_amt
#             total_sgst += sgst_amt
#             total_igst += igst_amt
#             total_gst += gst_amount
# 
#             item_details.append({
#                 'item': item,
#                 'uom': matching_item.uom if matching_item else None,
#                 'hsncode': matching_item.hsn if matching_item else None,
#                 'detail': detail,
#                 'gst_amount': round(gst_amount, 2),
#                 'cgst_amount': round(cgst_amt, 2),
#                 'sgst_amount': round(sgst_amt, 2),
#                 'igst_amount': round(igst_amt, 2),
#             })
# 
#         total_Gst = total_cgst + total_sgst + total_igst
#         total_qty = sum(float(item.qty) if item.qty else 0 for item in items)
#         total_taxable_value = sum(float(item.amt) if item.amt else 0 for item in items)
# 
#         total_rows = 10
#         blank_rows = max(0, total_rows - len(item_details))
# 
#         contact = Contact.objects.filter(id=invoice.contact).first()
#         last_inv = request.GET.get('last_inv', invoice.last_inv)
# 
#         show_itemname = last_inv in ['print', 'item_only', 'desc_item']
#         show_description = last_inv in ['desc_only', 'desc_item']
# 
#         delivery_address = invoice.delivery_address if invoice.delivery_address else None
# 
#         return render(request, 'balajiprint.html', {
#             'invoice': invoice,
#             'items': item_details,
#             'contact': contact,
#             'company': company,
#             'total_gst': round(total_gst, 2),
#             'total_amt': round(total_amt, 2),
#             'total_qty': total_qty,
#             'total_igst': round(total_igst, 2),
#             'total_cgst': round(total_cgst, 2),
#             'total_sgst': round(total_sgst, 2),
#             'total_Gst': round(total_Gst, 2),
#             'total_taxable_value': round(total_taxable_value, 2),
#             'show_itemname': show_itemname,
#             'show_description': show_description,
#             'delivery_address': delivery_address,
#             'blank_rows': blank_rows
#         })
# 
#     except Exception as e:
#         print(f"Unexpected error: {e}")
#         return JsonResponse({"error": f"Error fetching invoice: {str(e)}"}, status=500)

from collections import defaultdict
from django.shortcuts import render
from django.http import JsonResponse

from collections import defaultdict

from collections import defaultdict
from django.http import JsonResponse
from django.shortcuts import render
from .models import Sale, Item, Contact, Companymaster


def balajiprint(request, invoice_number):
    company = Companymaster.objects.first()
    try:
        invoice_number_str = str(invoice_number).zfill(3).strip()

        invoice = Sale.objects.filter(invoice_number__iexact=invoice_number_str).first()
        if not invoice:
            return JsonResponse({"error": "Sales Invoice not found."}, status=404)

        items = Sale.objects.filter(invoice_number=invoice_number_str)

        total_amt = sum(float(item.amt or 0) for item in items)

        item_details = []
        total_gst = 0

        for item in items:
            matching_item = Item.objects.filter(itemname=item.itemname).first()

            detail = {
                'itemname': item.itemname,
                'description': item.description or (matching_item.description if matching_item else None),
            }

            gst_amount = (
                float(item.igst_amount or 0) +
                float(item.cgst_amount or 0) +
                float(item.sgst_amount or 0)
            )

            total_gst += gst_amount

            item_details.append({
                'item': item,
                'uom': matching_item.uom if matching_item else None,
                'hsncode': matching_item.hsn if matching_item else None,
                'detail': detail,
                'gst_amount': gst_amount
            })

        # ✅ TOTAL CALCULATIONS
        total_igst = sum(float(item.igst_amount or 0) for item in items)
        total_cgst = sum(float(item.cgst_amount or 0) for item in items)
        total_sgst = sum(float(item.sgst_amount or 0) for item in items)
        total_Gst = total_igst + total_cgst + total_sgst
        total_qty = sum(float(item.qty or 0) for item in items)
        total_taxable_value = sum(float(item.amt or 0) for item in items)

        # ✅ GST GROUPING
        gst_summary = defaultdict(lambda: {
            'taxable_amt': 0,
            'igst_amt': 0,
            'cgst_amt': 0,
            'sgst_amt': 0,
            'total_gst_amt': 0,
            'igst_percent': 0,
            'cgst_percent': 0,
            'sgst_percent': 0,
        })

        for item in items:
            gst = float(item.gst or 0)

            gst_summary[gst]['taxable_amt'] += float(item.amt or 0)
            gst_summary[gst]['igst_amt'] += float(item.igst_amount or 0)
            gst_summary[gst]['cgst_amt'] += float(item.cgst_amount or 0)
            gst_summary[gst]['sgst_amt'] += float(item.sgst_amount or 0)

            gst_summary[gst]['total_gst_amt'] += (
                float(item.igst_amount or 0) +
                float(item.cgst_amount or 0) +
                float(item.sgst_amount or 0)
            )

            gst_summary[gst]['igst_percent'] = item.igst_percent
            gst_summary[gst]['cgst_percent'] = item.cgst_percent
            gst_summary[gst]['sgst_percent'] = item.sgst_percent

        gst_summary_list = sorted(
            [{'gst': k, **v} for k, v in gst_summary.items()],
            key=lambda x: x['gst']
        )

        # ✅ FIXED BLANK ROWS (UNCHANGED)
        total_rows = 10
        blank_count = max(0, total_rows - len(item_details))
        blank_rows = range(blank_count)

        contact = Contact.objects.filter(id=invoice.contact).first()

        last_inv = request.GET.get('last_inv', invoice.last_inv)
        show_itemname = last_inv in ['print', 'item_only', 'desc_item']
        show_description = last_inv in ['desc_only', 'desc_item']

        delivery_address = invoice.delivery_address if invoice.delivery_address else None

        # ✅ ✅ ONLY CHANGE: GET SELECTED DC NUMBERS FROM SALES
        dc_numbers = []
        seen = set()

        for item in items:
            dc = (item.indc_number or "").strip()
            if dc and dc not in seen:
                seen.add(dc)
                dc_numbers.append(dc)

        return render(request, 'balajiprint.html', {
            'invoice': invoice,
            'items': item_details,
            'contact': contact,
            'company': company,

            'total_gst': total_gst,
            'total_amt': total_amt,
            'total_qty': total_qty,

            'total_igst': total_igst,
            'total_cgst': total_cgst,
            'total_sgst': total_sgst,
            'total_Gst': total_Gst,
            'total_taxable_value': total_taxable_value,

            'gst_summary': gst_summary_list,

            'show_itemname': show_itemname,
            'show_description': show_description,
            'delivery_address': delivery_address,
            'blank_rows': blank_rows,

            # ✅ PASS DC NUMBERS
            'dc_numbers': dc_numbers
        })

    except Exception as e:
        print(f"Unexpected error: {e}")
        return JsonResponse({"error": f"Error fetching invoice: {str(e)}"}, status=500)
def reset(request):
    username = request.session.get('username')  # Get logged-in user from session

    if not username:
        return redirect('userlogin')  # Redirect if not logged in

    try:
        udata = Login.objects.get(username=username)
    except Login.DoesNotExist:
        return render(request, 'reset.html', {'msg': 'User does not exist'})

    if request.method == "POST":
        new_username = request.POST.get('new_username', '').strip()
        new_password = request.POST.get('new_password', '').strip()
        confirm_password = request.POST.get('confirm_password', '').strip()

        # Update username if changed
        if new_username and new_username != udata.username:
            udata.username = new_username
            request.session['username'] = new_username  # Update session too

        # Update password if changed and valid
        if new_password and confirm_password:
            if new_password != confirm_password:
                return render(request, 'reset.html', {
                    'msg': 'Passwords do not match',
                    'existing_username': udata.username,
                    'existing_password': udata.password
                })
            else:
                udata.password = new_password

        udata.save()
        return render(request, 'reset.html', {
            'success': True,
            'existing_username': udata.username,
            'existing_password': udata.password
        })

    # GET request — fill form with current data
    return render(request, 'reset.html', {
        'existing_username': udata.username,
        'existing_password': udata.password
    })


from django.http import JsonResponse

def get_purchase_items(request, invoice_number):
    items = PurchaseInvoice.objects.filter(invoice_number=invoice_number)

    data = []
    for item in items:
        data.append({
            "itemname": item.itemname,
            "description": item.description,
            "qty": item.qty,
            "bup": item.bup,
            "gst": item.gst,
            "tax_value": item.tax_value,
            "total_gst": item.total_gst,
        })

    return JsonResponse({"items": data})
