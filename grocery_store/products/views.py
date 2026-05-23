from django.shortcuts import render,redirect
from .models import Product
from .forms import ProductForm
from .models import Product, Bill, BillItem,Customer
from django.db.models import Sum
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse
import json
from django.contrib.auth import (
    authenticate,
    login,
    logout
)
from reportlab.pdfgen import canvas
from django.contrib.auth.decorators import login_required
# Create your views here.
@login_required
def product_list(request):

    query = request.GET.get('q')

    if query:
        products = Product.objects.filter(
            name__icontains=query
        )
    else:
        products = Product.objects.all()

    return render(request,
                  'products/product_list.html',
                  {
                      'products': products
                  })
@login_required
def add_product(request):
    if request.method == "POST":
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
    else:
        form = ProductForm()
    return render(request,'products/add_product.html',{
        'form':form
    })
@login_required
def edit_product(request,id):
    product = Product.objects.get(id=id)
    if request.method == "POST":
        form= ProductForm(request.POST,instance=product)
        if form.is_valid():
            form.save()
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
    return render(request,'products/edit_product.html',{
        'form':form
    })
@login_required
def delete_product(request,id):
    product = Product.objects.get(id=id)
    if request.method == "POST":
        product.delete()
        return redirect('product_list')
    return render(request,'products/delete_product.html',{
        'product':product
    })
@login_required
def billing(request):

    products = Product.objects.all()

    total = 0

    message = ""

    bill_items = []

    if request.method == 'POST':

        customer_name = request.POST.get(
            'customer_name'
        )

        customer_phone = request.POST.get(
            'customer_phone'
        )

        customer = Customer.objects.create(
            name=customer_name,
            phone=customer_phone
        )

        product_ids = request.POST.getlist(
            'product'
        )

        quantities = request.POST.getlist(
            'quantity'
        )

        bill = Bill.objects.create(
            customer=customer,
            total_amount=0
        )

        for product_id, qty in zip(
            product_ids,
            quantities
        ):

            quantity = int(qty)

            # Skip zero quantity

            if quantity <= 0:

                continue

            product = Product.objects.get(
                id=product_id
            )

            if quantity <= product.quantity:

                subtotal = (
                    product.price * quantity
                )

                BillItem.objects.create(
                    bill=bill,
                    product=product,
                    quantity=quantity,
                    price=product.price,
                    subtotal=subtotal
                )

                # Reduce stock

                product.quantity -= quantity

                product.save()

                total += subtotal

                bill_items.append({

                    'name': product.name,

                    'quantity': quantity,

                    'price': product.price,

                    'subtotal': subtotal
                })

            else:

                message = (
                    f"Insufficient stock for "
                    f"{product.name}"
                )

        bill.total_amount = total

        bill.save()

        if not message:

            message = (
                "Billing Completed Successfully"
            )

    return render(
        request,
        'products/billing.html',
        {
            'products': products,
            'total': total,
            'message': message,
            'bill_items': bill_items
        }
    )
@login_required
def user_logout(request):

    logout(request)

    return redirect('login')
@login_required
def generate_invoice(request, bill_id):

    bill = Bill.objects.get(id=bill_id)

    items = BillItem.objects.filter(bill=bill)

    response = HttpResponse(
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="invoice_{bill.id}.pdf"'
    )

    pdf = canvas.Canvas(response)

    # Title

    pdf.setFont("Helvetica-Bold", 18)

    pdf.drawString(200, 800, "Grocery Store Invoice")

    # Bill Info

    pdf.setFont("Helvetica", 12)

    pdf.drawString(50, 760, f"Bill ID: {bill.id}")

    pdf.drawString(
        50,
        740,
        f"Date: {bill.created_at.strftime('%Y-%m-%d %H:%M')}"
    )

    # Table Headers

    pdf.drawString(50, 700, "Product")

    pdf.drawString(250, 700, "Qty")

    pdf.drawString(320, 700, "Price")

    pdf.drawString(420, 700, "Subtotal")

    y = 670

    # Bill Items

    for item in items:

        pdf.drawString(50, y, item.product.name)

        pdf.drawString(250, y, str(item.quantity))

        pdf.drawString(320, y, f"₹{item.price}")

        pdf.drawString(420, y, f"₹{item.subtotal}")

        y -= 30

    # Total

    pdf.setFont("Helvetica-Bold", 14)

    pdf.drawString(
        350,
        y - 20,
        f"Total: ₹{bill.total_amount}"
    )

    pdf.save()

    return response
@login_required
def dashboard(request):

    total_products = Product.objects.count()

    total_bills = Bill.objects.count()

    total_sales = Bill.objects.aggregate(
        Sum('total_amount')
    )['total_amount__sum'] or 0

    low_stock = Product.objects.filter(
        quantity__lt=5
    ).count()

    # Chart Data

    products = Product.objects.all()

    product_names = []
    product_quantities = []

    for product in products:

        product_names.append(product.name)

        product_quantities.append(product.quantity)

    return render(request,
                  'products/dashboard.html',
                  {
                      'total_products': total_products,
                      'total_bills': total_bills,
                      'total_sales': total_sales,
                      'low_stock': low_stock,
                     'product_names': json.dumps(product_names),
'product_quantities': json.dumps(product_quantities)
                  })
@login_required
def sales_report(request):

    bills = Bill.objects.all().order_by(
        '-created_at'
    )

    total_sales = Bill.objects.aggregate(
        Sum('total_amount')
    )['total_amount__sum'] or 0

    return render(
        request,
        'products/sales_report.html',
        {
            'bills': bills,
            'total_sales': total_sales
        }
    )
def user_login(request):

    message = ""

    if request.method == 'POST':

        username = request.POST.get(
            'username'
        )

        password = request.POST.get(
            'password'
        )

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect(
                'product_list'
            )

        else:

            message = (
                "Invalid Username or Password"
            )

    return render(
        request,
        'products/login.html',
        {
            'message': message
        }
    )