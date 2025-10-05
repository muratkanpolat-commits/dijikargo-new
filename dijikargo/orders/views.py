from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import Http404, JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q
from .forms import OrderCreateForm, OrderSearchForm, PDFGenerateForm
from .models import Order
from .utils import generate_order_pdf, send_order_email
from pricing.pricing import PricingCalculator
from core.models import BranchProfile


@login_required
def order_create(request):
    """Yeni sipariş oluşturma sayfası"""
    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            try:
                # Kullanıcının bayi bilgisini al
                try:
                    branch_profile = BranchProfile.objects.get(user=request.user)
                    branch = branch_profile.branch
                except BranchProfile.DoesNotExist:
                    messages.error(request, 'Kullanıcı profili bulunamadı. Lütfen sistem yöneticisi ile iletişime geçin.')
                    return redirect('orders:order_create')
                
                # Form verilerini al
                length = form.cleaned_data['length']
                width = form.cleaned_data['width']
                height = form.cleaned_data['height']
                actual_weight = form.cleaned_data['actual_weight']
                origin_zone = form.cleaned_data['origin_zone']
                destination_zone = form.cleaned_data['destination_zone']
                
                # Fiyat hesapla
                pricing_result = PricingCalculator.calculate_order_price(
                    origin_zone=origin_zone,
                    destination_zone=destination_zone,
                    length=length,
                    width=width,
                    height=height,
                    actual_weight=actual_weight
                )
                
                if not pricing_result['success']:
                    messages.error(request, pricing_result['error'])
                    return render(request, 'orders/order_create.html', {'form': form})
                
                # Fiyat önizleme sayfasına yönlendir
                return render(request, 'orders/price_preview.html', {
                    'form_data': form.cleaned_data,
                    'pricing_result': pricing_result,
                    'branch': branch
                })
                    
            except Exception as e:
                messages.error(request, f'Sipariş oluşturulurken hata oluştu: {str(e)}')
                return render(request, 'orders/order_create.html', {'form': form})
    else:
        form = OrderCreateForm()
    
    return render(request, 'orders/order_create.html', {'form': form})


@login_required
def confirm_order(request):
    """Fiyat beğenilirse siparişi onayla ve oluştur"""
    if request.method == 'POST':
        try:
            # Kullanıcının bayi bilgisini al
            try:
                branch_profile = BranchProfile.objects.get(user=request.user)
                branch = branch_profile.branch
            except BranchProfile.DoesNotExist:
                messages.error(request, 'Kullanıcı profili bulunamadı. Lütfen sistem yöneticisi ile iletişime geçin.')
                return redirect('orders:order_create')
            
            # Form verilerini al
            form_data = {
                'length': float(request.POST.get('length')),
                'width': float(request.POST.get('width')),
                'height': float(request.POST.get('height')),
                'actual_weight': float(request.POST.get('actual_weight')),
                'origin_zone_id': request.POST.get('origin_zone'),
                'destination_zone_id': request.POST.get('destination_zone'),
            }
            
            # Zone objelerini al
            from core.models import Zone
            origin_zone = Zone.objects.get(id=form_data['origin_zone_id'])
            destination_zone = Zone.objects.get(id=form_data['destination_zone_id'])
            
            # Fiyat hesapla (tekrar)
            pricing_result = PricingCalculator.calculate_order_price(
                origin_zone=origin_zone,
                destination_zone=destination_zone,
                length=form_data['length'],
                width=form_data['width'],
                height=form_data['height'],
                actual_weight=form_data['actual_weight']
            )
            
            if not pricing_result['success']:
                messages.error(request, pricing_result['error'])
                return redirect('orders:order_create')
            
            # Sipariş oluştur
            order = Order.objects.create(
                user=request.user,
                branch=branch,
                length=form_data['length'],
                width=form_data['width'],
                height=form_data['height'],
                actual_weight=form_data['actual_weight'],
                origin_zone=origin_zone,
                destination_zone=destination_zone,
                volumetric_weight=pricing_result['volumetric_weight'],
                charged_weight=pricing_result['charged_weight'],
                price_rule=pricing_result['price_rule'],
                base_price=pricing_result['base_price'],
                price_per_kg=pricing_result['price_per_kg'],
                total_price=pricing_result['total_price'],
                currency=pricing_result['price_rule'].currency,
                status='created'
            )
            
            # PDF oluştur
            from .utils import generate_order_pdf
            pdf_file = generate_order_pdf(order)
            if pdf_file:
                order.pdf_file.save(f"order_{order.id}_invoice.pdf", pdf_file, save=True)
            
            # E-posta gönder
            try:
                from .utils import send_order_email
                if order.pdf_file:
                    send_order_email(order, order.pdf_file)
                    messages.success(request, 'Sipariş başarıyla oluşturuldu ve e-posta gönderildi!')
                else:
                    messages.warning(request, 'Sipariş oluşturuldu ancak PDF oluşturulamadığı için e-posta gönderilemedi.')
            except Exception as e:
                messages.warning(request, f'Sipariş oluşturuldu ancak e-posta gönderilirken hata oluştu: {str(e)}')
            
            return redirect('orders:order_summary', order_id=order.id)
                    
        except Exception as e:
            messages.error(request, f'Sipariş oluşturulurken hata oluştu: {str(e)}')
            return redirect('orders:order_create')
    
    return redirect('orders:order_create')


@login_required
def order_summary(request, order_id):
    """Sipariş özet sayfası"""
    try:
        # Kullanıcının bayi bilgisini al
        branch_profile = BranchProfile.objects.get(user=request.user)
        branch = branch_profile.branch
        
        # Siparişi al (kullanıcının bayisine ait olmalı)
        order = get_object_or_404(Order, id=order_id, branch=branch)
        
        context = {
            'order': order,
            'company_name': 'DijiKargo',
        }
        
        return render(request, 'orders/order_summary.html', context)
        
    except BranchProfile.DoesNotExist:
        messages.error(request, 'Kullanıcı profili bulunamadı.')
        return redirect('orders:order_create')
    except Order.DoesNotExist:
        messages.error(request, 'Sipariş bulunamadı.')
        return redirect('orders:order_create')


@login_required
def order_list(request):
    """Sipariş listesi sayfası"""
    try:
        # Kullanıcının bayi bilgisini al
        branch_profile = BranchProfile.objects.get(user=request.user)
        branch = branch_profile.branch
        
        # Siparişleri al
        orders = Order.objects.filter(branch=branch).order_by('-created_at')
        
        # Arama formu
        search_form = OrderSearchForm(request.GET)
        if search_form.is_valid():
            search = search_form.cleaned_data.get('search')
            status = search_form.cleaned_data.get('status')
            date_from = search_form.cleaned_data.get('date_from')
            date_to = search_form.cleaned_data.get('date_to')
            
            if search:
                orders = orders.filter(
                    Q(id__icontains=search) |
                    Q(origin_zone__name__icontains=search) |
                    Q(destination_zone__name__icontains=search)
                )
            
            if status:
                orders = orders.filter(status=status)
            
            if date_from:
                orders = orders.filter(created_at__date__gte=date_from)
            
            if date_to:
                orders = orders.filter(created_at__date__lte=date_to)
        
        # Sayfalama
        paginator = Paginator(orders, 20)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context = {
            'orders': page_obj,
            'search_form': search_form,
            'total_orders': orders.count(),
        }
        
        return render(request, 'orders/order_list.html', context)
        
    except BranchProfile.DoesNotExist:
        messages.error(request, 'Kullanıcı profili bulunamadı.')
        return redirect('orders:order_create')


@login_required
def order_detail(request, order_id):
    """Sipariş detay sayfası"""
    try:
        # Kullanıcının bayi bilgisini al
        branch_profile = BranchProfile.objects.get(user=request.user)
        branch = branch_profile.branch
        
        # Siparişi al
        order = get_object_or_404(Order, id=order_id, branch=branch)
        
        context = {
            'order': order,
            'company_name': 'DijiKargo',
        }
        
        return render(request, 'orders/order_detail.html', context)
        
    except BranchProfile.DoesNotExist:
        messages.error(request, 'Kullanıcı profili bulunamadı.')
        return redirect('orders:order_create')
    except Order.DoesNotExist:
        messages.error(request, 'Sipariş bulunamadı.')
        return redirect('orders:order_list')


@login_required
def send_order_email_view(request, order_id):
    """Sipariş e-postasını manuel olarak gönder"""
    if request.method == 'POST':
        try:
            # Kullanıcının bayi bilgisini al
            branch_profile = BranchProfile.objects.get(user=request.user)
            branch = branch_profile.branch
            
            # Siparişi al
            order = get_object_or_404(Order, id=order_id, branch=branch)
            
            # Sipariş onaylanmış mı kontrol et
            if order.status not in ['processing', 'shipped', 'delivered']:
                return JsonResponse({
                    'success': False, 
                    'message': 'Sipariş onaylanmadan e-posta gönderilemez.'
                })
            
            # PDF dosyası var mı kontrol et
            if not order.pdf_file:
                # PDF oluştur
                pdf_file = generate_order_pdf(order)
                if pdf_file:
                    order.pdf_file.save(f"order_{order.id}_invoice.pdf", pdf_file, save=True)
                else:
                    return JsonResponse({
                        'success': False, 
                        'message': 'PDF oluşturulamadı.'
                    })
            
            # E-posta gönder
            try:
                send_order_email(order, order.pdf_file)
                return JsonResponse({
                    'success': True, 
                    'message': 'E-posta başarıyla gönderildi.'
                })
            except Exception as e:
                return JsonResponse({
                    'success': False, 
                    'message': f'E-posta gönderilirken hata oluştu: {str(e)}'
                })
                
        except BranchProfile.DoesNotExist:
            return JsonResponse({
                'success': False, 
                'message': 'Kullanıcı profili bulunamadı.'
            })
        except Order.DoesNotExist:
            return JsonResponse({
                'success': False, 
                'message': 'Sipariş bulunamadı.'
            })
        except Exception as e:
            return JsonResponse({
                'success': False, 
                'message': f'Hata oluştu: {str(e)}'
            })
    
    return JsonResponse({'success': False, 'message': 'Geçersiz istek.'})


@login_required
def generate_pdf_view(request, order_id):
    """PDF oluşturma sayfası"""
    try:
        # Kullanıcının bayi bilgisini al
        branch_profile = BranchProfile.objects.get(user=request.user)
        branch = branch_profile.branch
        
        # Siparişi al
        order = get_object_or_404(Order, id=order_id, branch=branch)
        
        if request.method == 'POST':
            form = PDFGenerateForm(request.POST)
            if form.is_valid():
                currency = form.cleaned_data['currency']
                
                # PDF oluştur
                pdf_file = generate_order_pdf(order, currency)
                if pdf_file:
                    # Dosya adını para birimi ile güncelle
                    filename = f"order_{order.id}_invoice_{currency}.pdf"
                    order.pdf_file.save(filename, pdf_file, save=True)
                    messages.success(request, f'PDF {currency} para birimi ile başarıyla oluşturuldu!')
                    return redirect('orders:order_detail', order_id=order.id)
                else:
                    messages.error(request, 'PDF oluşturulamadı.')
            else:
                messages.error(request, 'Form geçersiz.')
        else:
            # Varsayılan para birimi olarak order.currency kullan
            form = PDFGenerateForm(initial={'currency': order.currency})
        
        return render(request, 'orders/generate_pdf.html', {
            'form': form,
            'order': order
        })
        
    except BranchProfile.DoesNotExist:
        messages.error(request, 'Kullanıcı profili bulunamadı.')
        return redirect('orders:order_list')
    except Order.DoesNotExist:
        messages.error(request, 'Sipariş bulunamadı.')
        return redirect('orders:order_list')


def home(request):
    """Ana sayfa - sipariş oluşturma formu"""
    if request.user.is_authenticated:
        return redirect('orders:order_create')
    else:
        return render(request, 'core/home.html')