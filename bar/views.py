from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q, F, ExpressionWrapper, DecimalField
from django.db.models.functions import Coalesce
from django.contrib.auth import login, get_user_model
from django.contrib.auth.decorators import user_passes_test
from django.contrib import messages
from django.contrib.sites.shortcuts import get_current_site
from django.db.models import Sum
from django.utils import timezone
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.tokens import default_token_generator
from django.core.cache import cache
from django.core.mail import send_mail
from django.conf import settings
from .forms import UserRegistrationForm, UserLogInForm, OrderCheckoutForm, UserProfileUpdateForm, OrderReviewForm, StaffLoginForm
from .models import Product, Category, Order, OrderItem, Shift, Table

def bartender_required():
    def check_perms(user):
        return user.is_authenticated and (user.is_staff or user.groups.filter(name='Bartenders').exists())
    
    return user_passes_test(check_perms, login_url='staff_login')

def table_entry_view(request, table_uuid):
    table = get_object_or_404(Table, uuid=table_uuid)
    request.session['current_table_id'] = table.id
    if table.is_free:
        table.is_free = False
        table.save()
    return redirect('welcome')

User = get_user_model()
def register_view(request):
    if request.user.is_authenticated:
        return redirect('menu')
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False 
            user.save()
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            current_site = get_current_site(request)
            domain = current_site.domain
            protocol = 'https' if request.is_secure() else 'http'
            activation_link = f"{protocol}://{domain}/activate/{uid}/{token}/"
            subject = 'Подтверждение регистрации | Tambour Jazz Bar'
            message = f'Здравствуйте, {user.first_name}!\n\n' \
                      f'Спасибо за регистрацию в нашем баре. Для активации аккаунта перейдите по ссылке:\n' \
                      f'{activation_link}\n\n' \
                      f'Если это были не вы, просто проигнорируйте письмо.\n\n' \
                      f'С уважением,\nКоманда Tambour'
            try:
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False
                )
                return render(request, 'register.html', {
                    'registration_success': True,
                    'registered_email': user.email
                })
            except Exception as e:
                user.delete()
                print(f"Ошибка отправки письма: {e}")
                messages.error(request, "Ошибка почтового сервера. Пожалуйста, попробуйте еще раз.")
                return redirect('register')
            return redirect('login') 
    else:
        form = UserRegistrationForm()
    return render(request, 'register.html', {'form': form})

def activate_account_view(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        login(request, user)
        return redirect('menu')
    else:
        return redirect('login')

def login_view(request):
    if request.user.is_authenticated:
        return redirect('menu')

    if request.method == "POST":
        form = UserLogInForm(request, data=request.POST)
        
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('menu')
            
    else:
        form = UserLogInForm()

    context = {
        'form': form
    }
    return render(request, 'login.html', context)

def welcome_view(request):
    print(f"DEBUG: Текущий пользователь: {request.user}")
    if request.user.is_authenticated:
        return redirect('menu')
    return render(request, 'welcome.html')

def menu_view(request):
    if request.user.is_authenticated and (request.user.is_staff or request.user.groups.filter(name='Bartenders').exists()):
        return redirect('staff_dashboard')
    categories = cache.get('menu_categories')
    
    if not categories:
        categories = Category.objects.all().order_by('id')
        cache.set('menu_categories', categories, 900)

    products = Product.objects.select_related('category').all().order_by('category__id', 'name')
    search_query = request.GET.get('q', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | Q(description__icontains=search_query)
        )

    category_slug = request.GET.get('category', '')
    if category_slug:
        products = products.filter(category__slug=category_slug)

    paginator = Paginator(products, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    cart_count = 0
    order = None
    if request.user.is_authenticated:
        order = Order.objects.filter(customer=request.user, status=Order.Status.OPEN).first()
    else:
        session_key = request.session.session_key
        if session_key:
            order = Order.objects.filter(session_key=session_key, status=Order.Status.OPEN).first()
    if order:
        cart_count = sum(item.quantity for item in order.items.filter(status='in_cart'))
    is_bar_open = Shift.objects.filter(status=Shift.Status.OPEN).exists()
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'current_category': category_slug,
        'search_query': search_query,
        'cart_count': cart_count,
        'is_bar_open': is_bar_open,
    }
    
    return render(request, 'menu.html', context)

@require_POST
def add_to_cart_view(request, product_id):
    if not Shift.objects.filter(status=Shift.Status.OPEN).exists():
        return redirect('menu')

    product = get_object_or_404(Product, id=product_id)
    with transaction.atomic():
        table_id = request.session.get('current_table_id')
        current_table = Table.objects.filter(id=table_id).first() if table_id else None
        if request.user.is_authenticated:
            order, _ = Order.objects.get_or_create(
                customer=request.user,
                status=Order.Status.OPEN,
                defaults={'table': current_table}
            )
        else:
            if not request.session.session_key:
                request.session.create()
            session_key = request.session.session_key
            
            order, _ = Order.objects.get_or_create(
                session_key=session_key,
                status=Order.Status.OPEN,
                defaults={'table': current_table}
            )
        if current_table and not order.table:
            order.table = current_table
            order.save()
        order_item, _ = OrderItem.objects.get_or_create(
            order=order,
            product=product,
            status=OrderItem.Status.IN_CART,
            defaults={
                'price': product.price,
                'quantity': 0
            }
        )

        order_item.quantity += 1
        order_item.save()

        order.total_price += product.price
        order.save()
    next_url = request.POST.get('next', 'menu')
    return redirect(next_url)

def get_current_order(request):
    filters = {'status__in': [Order.Status.OPEN, Order.Status.AWAITING_PAYMENT]}
    if request.user.is_authenticated:
        filters['customer'] = request.user
    else:
        filters['session_key'] = request.session.session_key
    return Order.objects.filter(**filters).order_by('-id').first()

def cart_view(request):
    order = get_current_order(request)
    
    if not order:
        return render(request, 'cart.html', {'draft_items': [], 'active_items': []})

    draft_items = order.items.filter(status=OrderItem.Status.IN_CART).order_by('-id')
    active_items = order.items.exclude(status=OrderItem.Status.IN_CART).exclude(status=OrderItem.Status.CANCELED).order_by('-id')

    draft_total = sum(item.product.price * item.quantity for item in draft_items)

    checkout_form = OrderCheckoutForm(user=request.user, order_total=order.total_price)

    context = {
        'order': order,
        'draft_items': draft_items,
        'active_items': active_items,
        'draft_total': draft_total,
        'checkout_form': checkout_form,
    }
    return render(request, 'cart.html', context)

@require_POST
def update_cart_item_view(request, item_id, action):
    order = get_current_order(request)
    item = get_object_or_404(OrderItem, id=item_id, order=order, status=OrderItem.Status.IN_CART)
    with transaction.atomic():
        if action == 'increase':
            item.quantity += 1
            item.save()
            order.total_price += item.product.price
        elif action == 'decrease':
            if item.quantity > 1:
                item.quantity -= 1
                item.save()
                order.total_price -= item.product.price
            else:
                order.total_price -= item.product.price
                item.delete()
        elif action == 'delete':
            order.total_price -= (item.product.price * item.quantity)
            item.delete()
        order.save()
        if order.items.count() == 0:
            if order.table:
                order.table.is_free = True
                order.table.save()
            order.delete()
    return redirect('cart')

@require_POST
def send_to_bar_view(request):
    order = get_current_order(request)
    if order:
        drafts = order.items.filter(status=OrderItem.Status.IN_CART)
        if drafts.exists():
            drafts.update(status=OrderItem.Status.RECEIVED)
    return redirect('cart')

@require_POST
def request_bill_view(request):
    order = get_current_order(request)
    if not order:
        return redirect('menu')

    form = OrderCheckoutForm(request.POST, user=request.user, order_total=order.total_price)
    
    if form.is_valid():
        with transaction.atomic():
            order.payment_method = form.cleaned_data['payment_method']
            order.bonuses_deducted = form.cleaned_data.get('bonuses_deducted', 0)
            
            order.status = Order.Status.AWAITING_PAYMENT
            order.save()
        return redirect('menu')
        
    draft_items = order.items.filter(status=OrderItem.Status.IN_CART).order_by('-id')
    active_items = order.items.exclude(status=OrderItem.Status.IN_CART).exclude(status=OrderItem.Status.CANCELED).order_by('-id')
    draft_total = sum(item.product.price * item.quantity for item in draft_items)

    context = {
        'order': order,
        'draft_items': draft_items,
        'active_items': active_items,
        'draft_total': draft_total,
        'checkout_form': form,
        'show_modal': True,
    }
    return render(request, 'cart.html', context)

@login_required 
def profile_view(request):
    if request.method == 'POST':
        form = UserProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = UserProfileUpdateForm(instance=request.user)

    orders_history = Order.objects.filter(
        customer=request.user, 
        status=Order.Status.CLOSED
    ).annotate(total_qty=Sum('items__quantity')
    ).order_by('-date_created')
    review_form = OrderReviewForm()

    context = {
        'form': form,
        'orders_history': orders_history,
        'review_form': review_form,
    }
    return render(request, 'profile.html', context)

@require_POST
@login_required
def submit_review_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, customer=request.user, status=Order.Status.CLOSED)
    form = OrderReviewForm(request.POST, instance=order)
    
    if form.is_valid():
        form.save()
    else:
        messages.error(request, 'Ошибка при отправке отзыва.')
        
    return redirect('profile')

def staff_login_view(request):
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.groups.filter(name='Bartenders').exists():
            return redirect('staff_dashboard')
        else:
            return redirect('menu')

    if request.method == "POST":
        form = StaffLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('staff_dashboard')
    else:
        form = StaffLoginForm()
    context = {
        'form': form
    }
    return render(request, 'staff/login.html', context)

@bartender_required()
def staff_dashboard_view(request):
    active_shift = Shift.objects.filter(bartender=request.user, status=Shift.Status.OPEN).first()
    orders_open = []
    orders_payment = []
    unserved_items = False
    if active_shift:
        base_qs = Order.objects.exclude(items__isnull=True).prefetch_related('items__product').annotate(
                final_price=ExpressionWrapper(
                    F('total_price') - Coalesce(F('bonuses_deducted'), 0),
                    output_field=DecimalField(max_digits=10, decimal_places=2)
                )
            ).distinct()
        orders_open = base_qs.filter(
            status__in=[Order.Status.OPEN, Order.Status.AWAITING_PAYMENT],
            items__status__in=[OrderItem.Status.RECEIVED, OrderItem.Status.PREPARING]
        ).order_by('date_created').distinct()
        orders_payment = base_qs.filter(status=Order.Status.AWAITING_PAYMENT).order_by('updated_at')
        unserved_items = orders_open.exists()
    context = {
        'active_shift': active_shift,
        'orders_open': orders_open,
        'orders_payment': orders_payment,
        'server_time': timezone.now().isoformat(),
        'unserved_items': unserved_items,
    }
    return render(request, 'staff/dashboard.html', context)

@require_POST
@bartender_required()
def start_shift_view(request):
    Shift.objects.get_or_create(bartender=request.user, status=Shift.Status.OPEN)
    return redirect('staff_dashboard')

@require_POST
@bartender_required()
def close_shift_view(request):
    has_active_orders = Order.objects.filter(status__in=[Order.Status.OPEN, Order.Status.AWAITING_PAYMENT]).exists()
    if has_active_orders:
        messages.error(request, "Смену нельзя закрыть.")
        return redirect('staff_dashboard')
    active_shift = Shift.objects.filter(bartender=request.user, status=Shift.Status.OPEN).first()
    if active_shift:
        active_shift.status = Shift.Status.CLOSED
        active_shift.end_time = timezone.now()
        active_shift.save()
    return redirect('staff_dashboard')

@require_POST
@bartender_required()
def update_item_status_view(request, item_id, new_status):
    item = get_object_or_404(OrderItem, id=item_id)
    if new_status in dict(OrderItem.Status.choices):
        item.status = new_status
        item.save()
    return redirect('staff_dashboard')

@require_POST
@bartender_required()
def close_order_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, status=Order.Status.AWAITING_PAYMENT)
    has_unserved_items = order.items.filter(status__in=[OrderItem.Status.RECEIVED, OrderItem.Status.PREPARING]).exists()
    if has_unserved_items:
        messages.error(request, f"Ошибка: Чек #{order.id} нельзя закрыть. Не все позиции выданы гостю!")
        return redirect('staff_dashboard')
    active_shift = Shift.objects.filter(bartender=request.user, status=Shift.Status.OPEN).first()
    with transaction.atomic():
        order.status = Order.Status.CLOSED
        order.shift = active_shift
        order.processed_by = request.user
        if order.table:
            order.table.is_free = True
            order.table.save()
        if order.customer:
            if order.bonuses_deducted > 0:
                order.customer.bonuses -= order.bonuses_deducted
            actual_paid = order.total_price - order.bonuses_deducted
            order.total_price = actual_paid
            cashback = int(float(actual_paid) * 0.02)
            order.bonuses_accrued = cashback
            order.customer.bonuses += cashback
            order.customer.save()
        order.save()
    return redirect('staff_dashboard')
