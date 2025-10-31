from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login as auth_login

from . import models
from .forms import CategoryForm, UsernameLoginForm, StockOutForm, StockInForm, ProductForm, ProductEditForm
from django.shortcuts import render
from apps.models import Product, StockIn, StockOut, Category
from django.contrib.auth.decorators import login_required

'''

    CATEGORY  ====================================================================================
    
'''
def add_category(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('category_list')  # ro'yxat sahifasiga yo'naltirish
    else:
        form = CategoryForm()
    return render(request, 'inventory/add_category.html', {'form': form})

def category_list(request):
    categories = Category.objects.all().order_by('name')
    return render(request, 'inventory/category_list.html', {'categories': categories})


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Category, Product, StockIn, StockOut


# ==================== KATEGORIYA O'CHIRISH ====================

@login_required
def delete_category(request, pk):
    """
    Kategoriyani o'chirish
    Faqat ichida mahsulot bo'lmasa o'chirish mumkin
    """
    category = get_object_or_404(Category, pk=pk)

    if request.method == 'POST':
        # Kategoriya ichida mahsulotlar borligini tekshirish
        products_count = Product.objects.filter(category=category).count()

        if products_count > 0:
            # Agar mahsulotlar bo'lsa, xato xabari
            messages.error(
                request,
                f'❌ "{category.name}" kategoriyasini o\'chirish mumkin emas! '
                f'Unda {products_count} ta mahsulot mavjud. '
                f'Avval mahsulotlarni o\'chiring yoki boshqa kategoriyaga o\'tkazing.'
            )
            return redirect('category_list')

        # Agar mahsulotlar bo'lmasa, o'chirish
        category_name = category.name
        category.delete()
        messages.success(request, f'✅ "{category_name}" kategoriyasi muvaffaqiyatli o\'chirildi!')
        return redirect('category_list')

    # GET request - tasdiqlash sahifasi
    # Kategoriya ichidagi mahsulotlar sonini hisoblash
    products_count = Product.objects.filter(category=category).count()

    context = {
        'category': category,
        'products_count': products_count,
    }

    return render(request, 'inventory/category_confirm_delete.html', context)


# ==================== MAHSULOT O'CHIRISH ====================


@login_required
def delete_product(request, pk):
    """
    Mahsulotni o'chirish
    Faqat quantity 0 bo'lsa o'chirish mumkin
    """
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        # Mahsulot qoldig'ini tekshirish
        if product.quantity > 0:
            # Agar qoldiq bo'lsa, xato xabari
            messages.error(
                request,
                f'❌ "{product.name}" mahsulotini o\'chirish mumkin emas! '
                f'Qoldiq: {product.quantity} {product.unit}. '
                f'Avval qoldiqni 0 ga yetkazing (chiqim qiling).'
            )
            return redirect('product_list')

        # Agar qoldiq 0 bo'lsa, o'chirish
        product_name = product.name
        product.delete()
        messages.success(request, f'✅ "{product_name}" mahsuloti muvaffaqiyatli o\'chirildi!')
        return redirect('product_list')

    # GET request - tasdiqlash sahifasi
    context = {
        'product': product,
    }

    return render(request, 'inventory/product_confirm_delete.html', context)


# ==================== YORDAMCHI FUNKSIYA ====================

def can_delete_category(category):
    """
    Kategoriyani o'chirish mumkinligini tekshirish
    """
    products_count = Product.objects.filter(category=category).count()
    return products_count == 0


def can_delete_product(product):
    """
    Mahsulotni o'chirish mumkinligini tekshirish
    Faqat quantity 0 bo'lsa o'chirish mumkin
    """
    return product.quantity == 0



@login_required
def edit_category(request, pk):
    category =  get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            return redirect('category_list')
    else:
        form = CategoryForm(instance=category)

    return render(request, 'inventory/edit_category.html', {'form': form, 'category': category})


'''

    LOGIN  ==================================================================================

'''

def login_view(request):
    if request.method == "POST":
        form = UsernameLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)
            return redirect('dashboard')  # logindan keyingi sahifa
    else:
        form = UsernameLoginForm()
    return render(request, 'inventory/login.html', {'form': form})



'''

        STOCK(IN, OUT, HISTORY)  =============================================================

'''

# ==========================
# Stock In
# ==========================

@login_required
def add_stock_in(request):
    if request.method == "POST":
        form = StockInForm(request.POST)
        if form.is_valid():
            stock_in = form.save()

            # Mahsulot quantity yangilash
            product = stock_in.product
            product.quantity += stock_in.quantity
            product.save()

            messages.success(request, f"{product.name} uchun kirim qo'shildi va quantity yangilandi.")
            return redirect('stock_history')
    else:
        form = StockInForm()
    return render(request, 'inventory/add_stock_in.html', {'form': form})


@login_required
def search_products_ajax(request):
    """
    AJAX orqali mahsulotlarni qidirish
    """
    search_term = request.GET.get('q', '')

    if len(search_term) < 1:
        return JsonResponse({'results': []})

    # Mahsulotlarni qidirish (model nomi Product deb faraz qilingan)
    products = Product.objects.filter(
        Q(name__icontains=search_term) |
        Q(code__icontains=search_term) |
        Q(category__name__icontains=search_term)
    )[:20]  # Faqat 20 ta natija

    results = [
        {
            'id': product.id,
            'text': f"{product.name} ({product.code})" if product.code else product.name,
            'category': product.category.name if hasattr(product, 'category') and product.category else None
        }
        for product in products
    ]

    return  JsonResponse({'results': results})


# ==========================
# Stock Out
# ==========================
@login_required
def add_stock_out(request):
    if request.method == "POST":
        form = StockOutForm(request.POST)
        if form.is_valid():
            stock_out = form.save(commit=False)
            product = stock_out.product

            if stock_out.quantity > product.quantity:
                messages.error(
                    request,
                    f"❌ Xatolik! {product.name} uchun omborda {product.quantity} {product.unit} bor. "
                    f"Siz {stock_out.quantity} {stock_out.unit} chiqarishga harakat qildingiz."
                )
                # ✅ POST da ham products ni yuboring
                products = Product.objects.all()
                return render(request, 'inventory/add_stock_out.html', {
                    'form': form,
                    'products': products
                })

            stock_out.save()
            product.quantity -= stock_out.quantity
            product.save()

            messages.success(
                request,
                f"✅ {product.name} uchun {stock_out.quantity} {stock_out.unit} chiqim qo'shildi. "
                f"Qoldi: {product.quantity} {product.unit}"
            )
            return redirect('stock_history')
    else:
        form = StockOutForm()

    # ✅ Barcha mahsulotlarni olish
    products = Product.objects.all()

    return render(request, 'inventory/add_stock_out.html', {
        'form': form,
        'products': products
    })




from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from datetime import datetime, timedelta
from .models import StockIn, StockOut


@login_required
def stock_history(request):
    # Filtr parametrlarini olish
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    operation_type = request.GET.get('operation_type', '')

    # Kirimlar va chiqimlarni olish
    stock_in_list = StockIn.objects.all().order_by('-date')
    stock_out_list = StockOut.objects.all().order_by('-date')

    # Sana bo'yicha filtr
    if start_date:
        try:
            start_date_obj = datetime.strptime(start_date, '%Y-%m-%d')
            stock_in_list = stock_in_list.filter(date__gte=start_date_obj)
            stock_out_list = stock_out_list.filter(date__gte=start_date_obj)
        except ValueError:
            pass

    if end_date:
        try:
            end_date_obj = datetime.strptime(end_date, '%Y-%m-%d')
            # Kunning oxirigacha qo'shish (23:59:59)
            end_date_obj = end_date_obj + timedelta(days=1)
            stock_in_list = stock_in_list.filter(date__lt=end_date_obj)
            stock_out_list = stock_out_list.filter(date__lt=end_date_obj)
        except ValueError:
            pass

    # Operatsiya turi bo'yicha filtr
    if operation_type == 'in':
        stock_out_list = StockOut.objects.none()
    elif operation_type == 'out':
        stock_in_list = StockIn.objects.none()

    # Statistika hisoblash
    stock_in_count = stock_in_list.count()
    stock_out_count = stock_out_list.count()
    total_operations = stock_in_count + stock_out_count

    context = {
        'stock_in_list': stock_in_list,
        'stock_out_list': stock_out_list,
        'stock_in_count': stock_in_count,
        'stock_out_count': stock_out_count,
        'total_operations': total_operations,
        'start_date': start_date,
        'end_date': end_date,
        'operation_type': operation_type,
    }

    return render(request, 'inventory/stock_history.html', context)



'''

    PRODUCT  =======================================================================================

'''

@login_required
def add_product(request):
    if request.method == "POST":
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')  # yoki product_list sahifasiga
    else:
        form = ProductForm()
    return render(request, 'inventory/add_product.html', {'form': form})


from django.db.models import Sum, Count


# ========================
# Product List
# ========================
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from .models import Product, Category, StockIn, StockOut


@login_required
# def product_list(request):
#     # Mahsulotlarni qoldiq bo'yicha tartiblab olish
#     products = Product.objects.select_related('category').all()
#
#     # Har bir mahsulot uchun real qoldiqni hisoblash
#     products_with_stock = []
#     for product in products:
#         # Kirim
#         stock_in = StockIn.objects.filter(product=product).aggregate(
#             total=Sum('quantity')
#         )['total'] or 0
#
#         # Chiqim
#         stock_out = StockOut.objects.filter(product=product).aggregate(
#             total=Sum('quantity')
#         )['total'] or 0
#
#         # Hozirgi qoldiq
#         current_stock = stock_in - stock_out
#
#         products_with_stock.append({
#             'product': product,
#             'current_stock': current_stock,
#             'stock_in': stock_in,
#             'stock_out': stock_out,
#         })
#
#     # Qoldiq bo'yicha tartiblash (kamdan ko'pga)
#     products_with_stock.sort(key=lambda x: x['current_stock'])
#
#     # Statistika
#     total_products = len(products_with_stock)
#
#     # Kategoriyalar soni
#     total_categories = Category.objects.count()
#
#     # O'lchov birliklari bo'yicha statistika
#     measurement_units = {}
#     for item in products_with_stock:
#         unit = item['product'].unit or 'dona'
#         if unit in measurement_units:
#             measurement_units[unit] += 1
#         else:
#             measurement_units[unit] = 1
#
#     context = {
#         'products_with_stock': products_with_stock,
#         'total_products': total_products,
#         'total_categories': total_categories,
#         'measurement_units': measurement_units,
#     }
#
#     return render(request, 'inventory/product_list.html', context)

@login_required
def product_list(request):
    # Qidiruv so‘zi
    query = request.GET.get('q', '').strip()

    # Mahsulotlarni qoldiq bo'yicha tartiblab olish
    products = Product.objects.select_related('category').all()

    # Agar qidiruv bo‘lsa, filter qo‘llaymiz
    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(category__name__icontains=query)
        )

    # Har bir mahsulot uchun real qoldiqni hisoblash
    products_with_stock = []
    for product in products:
        # Kirim
        stock_in = StockIn.objects.filter(product=product).aggregate(
            total=Sum('quantity')
        )['total'] or 0

        # Chiqim
        stock_out = StockOut.objects.filter(product=product).aggregate(
            total=Sum('quantity')
        )['total'] or 0

        # Hozirgi qoldiq
        current_stock = stock_in - stock_out

        products_with_stock.append({
            'product': product,
            'current_stock': current_stock,
            'stock_in': stock_in,
            'stock_out': stock_out,
        })

    # Qoldiq bo'yicha tartiblash (kamdan ko‘pga)
    products_with_stock.sort(key=lambda x: x['current_stock'])

    # Statistika
    total_products = len(products_with_stock)
    total_categories = Category.objects.count()

    # O‘lchov birliklari bo‘yicha statistika
    measurement_units = {}
    for item in products_with_stock:
        unit = item['product'].unit or 'dona'
        measurement_units[unit] = measurement_units.get(unit, 0) + 1

    context = {
        'products_with_stock': products_with_stock,
        'total_products': total_products,
        'total_categories': total_categories,
        'measurement_units': measurement_units,
        'query': query,  # search uchun contextga qo‘shdik
    }

    return render(request, 'inventory/product_list.html', context)

# ========================
# Product Edit
# ========================
@login_required
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        form = ProductEditForm(request.POST, instance=product)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'✅ "{product.name}" mahsuloti muvaffaqiyatli tahrirlandi!')
            return redirect('product_list')
    else:
        form = ProductEditForm(instance=product)

    context = {
        'form': form,
        'product': product,
    }
    return render(request, 'inventory/edit_product.html', context)


# ========================
# Product Delete
# ========================



from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from datetime import datetime, date
from .models import Category, Product, StockIn, StockOut


@login_required
def dashboard(request):
    """Dashboard sahifasi - umumiy statistikalar va kategoriya bo'yicha ma'lumotlar (filtrlash bilan)"""

    # Filtrlash uchun oy va yil olish
    selected_month = request.GET.get('month', '')
    selected_year = request.GET.get('year', '')

    # Hozirgi sana
    today = date.today()
    current_year = today.year
    current_month = today.month

    # Yillar ro'yxati (oxirgi 5 yil)
    years = list(range(current_year, current_year - 5, -1))

    # Oylar ro'yxati
    months = [
        {'value': 1, 'name': 'Yanvar'},
        {'value': 2, 'name': 'Fevral'},
        {'value': 3, 'name': 'Mart'},
        {'value': 4, 'name': 'Aprel'},
        {'value': 5, 'name': 'May'},
        {'value': 6, 'name': 'Iyun'},
        {'value': 7, 'name': 'Iyul'},
        {'value': 8, 'name': 'Avgust'},
        {'value': 9, 'name': 'Sentabr'},
        {'value': 10, 'name': 'Oktabr'},
        {'value': 11, 'name': 'Noyabr'},
        {'value': 12, 'name': 'Dekabr'},
    ]

    # Filtrlash querysi
    stock_in_filter = Q()
    stock_out_filter = Q()

    # Yil bo'yicha filtrlash
    if selected_year:
        stock_in_filter &= Q(date__year=selected_year)
        stock_out_filter &= Q(date__year=selected_year)

    # Oy bo'yicha filtrlash
    if selected_month:
        stock_in_filter &= Q(date__month=selected_month)
        stock_out_filter &= Q(date__month=selected_month)

    # ================== UMUMIY STATISTIKALAR ==================

    # Jami mahsulotlar soni (filtrlanmaydi)
    total_products = Product.objects.count()

    # Jami kirim statistikasi (filtrlangan)
    stock_in_stats = StockIn.objects.filter(stock_in_filter).aggregate(
        total=Sum('quantity'),
        unique=Count('product', distinct=True)
    )
    total_stock_in = stock_in_stats['total'] or 0
    unique_products_in = stock_in_stats['unique'] or 0

    # Jami chiqim statistikasi (filtrlangan)
    stock_out_stats = StockOut.objects.filter(stock_out_filter).aggregate(
        total=Sum('quantity'),
        unique=Count('product', distinct=True)
    )
    total_stock_out = stock_out_stats['total'] or 0
    unique_products_out = stock_out_stats['unique'] or 0

    # Hozirgi umumiy qoldiq (kirim - chiqim)
    total_current_stock = total_stock_in - total_stock_out

    # ================== KATEGORIYA BO'YICHA STATISTIKALAR ==================

    categories = Category.objects.all()
    category_data = []

    for category in categories:
        # Kategoriya bo'yicha mahsulotlar
        products = Product.objects.filter(category=category)
        products_count = products.count()

        # Kategoriya bo'yicha kirim statistikasi (filtrlangan)
        stock_in_data = StockIn.objects.filter(
            product__category=category
        ).filter(stock_in_filter).aggregate(
            total=Sum('quantity'),
            unique=Count('product', distinct=True)
        )
        stock_in = stock_in_data['total'] or 0
        stock_in_unique = stock_in_data['unique'] or 0

        # Kategoriya bo'yicha chiqim statistikasi (filtrlangan)
        stock_out_data = StockOut.objects.filter(
            product__category=category
        ).filter(stock_out_filter).aggregate(
            total=Sum('quantity'),
            unique=Count('product', distinct=True)
        )
        stock_out = stock_out_data['total'] or 0
        stock_out_unique = stock_out_data['unique'] or 0

        # Kategoriya bo'yicha qoldiq (kirim - chiqim)
        current_stock = stock_in - stock_out

        # Ma'lumotlarni ro'yxatga qo'shish
        category_data.append({
            'category': category,
            'products_count': products_count,
            'stock_in': stock_in,
            'stock_in_unique': stock_in_unique,
            'stock_out': stock_out,
            'stock_out_unique': stock_out_unique,
            'current_stock': current_stock,
        })

    # Filter sarlavhasini yaratish
    filter_title = ""
    if selected_month and selected_year:
        month_name = months[int(selected_month) - 1]['name']
        filter_title = f"{month_name} {selected_year}"
    elif selected_year:
        filter_title = f"{selected_year}"
    elif selected_month:
        month_name = months[int(selected_month) - 1]['name']
        filter_title = f"{month_name}"

    # Template uchun context
    context = {
        'total_products': total_products,
        'total_stock_in': total_stock_in,
        'unique_products_in': unique_products_in,
        'total_stock_out': total_stock_out,
        'unique_products_out': unique_products_out,
        'total_current_stock': total_current_stock,
        'category_data': category_data,

        # Filtrlash uchun
        'months': months,
        'years': years,
        'selected_month': selected_month,
        'selected_year': selected_year,
        'filter_title': filter_title,
    }

    return render(request, 'inventory/dashboard.html', context)


from django.shortcuts import render
from datetime import datetime

def reports_view(request):
    # 1️⃣ Barcha mavjud yillarni (masalan, ma'lumotlar bazasidan yoki range orqali) olish
    available_years = [2021, 2022, 2023, 2024, 2025]

    # 2️⃣ Foydalanuvchi tanlagan yilni olish (GET parametrlardan)
    selected_year = request.GET.get('year', '')  # "" bo‘lsa — 'Barcha yillar'

    # 3️⃣ Agar kerak bo‘lsa, shu yilga qarab ma'lumotlarni filtr qilish
    reports = []
    if selected_year:
        # Masalan: Model.objects.filter(date__year=selected_year)
        # Hozircha faqat misol uchun:
        reports = [f"{selected_year}-yil uchun hisobot"]
    else:
        reports = ["Barcha yillar uchun umumiy hisobot"]

    # 4️⃣ Template'ga yuborish
    context = {
        'available_years': available_years,
        'selected_year': selected_year,
        'reports': reports,
    }

    return render(request, 'reports.html', context)
