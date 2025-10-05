from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.core.files.base import ContentFile
from .forms import ExcelUploadForm
from .excel_utils import (
    create_excel_template, 
    import_zones_from_excel,
    import_branches_from_excel,
    import_pricerules_from_excel,
    import_orders_from_excel,
    export_orders_to_excel
)
from orders.models import Order
from core.models import BranchProfile


def home(request):
    """Ana sayfa"""
    return render(request, 'core/home.html')


@login_required
def excel_management(request):
    """Excel yönetim sayfası"""
    return render(request, 'core/excel_management.html')


@login_required
def download_excel_template(request, template_type):
    """Excel şablonu indir"""
    if template_type not in ['zone', 'branch', 'pricerule', 'order']:
        messages.error(request, 'Geçersiz şablon türü.')
        return redirect('core:excel_management')
    
    try:
        buffer = create_excel_template(template_type)
        
        template_names = {
            'zone': 'Bölgeler_Şablonu',
            'branch': 'Bayiler_Şablonu', 
            'pricerule': 'Fiyat_Kuralları_Şablonu',
            'order': 'Siparişler_Şablonu'
        }
        
        filename = f"{template_names[template_type]}.xlsx"
        
        response = HttpResponse(
            buffer.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response
        
    except Exception as e:
        messages.error(request, f'Şablon oluşturulurken hata oluştu: {str(e)}')
        return redirect('core:excel_management')


@login_required
def upload_excel_data(request):
    """Excel verilerini yükle"""
    if request.method == 'POST':
        form = ExcelUploadForm(request.POST, request.FILES)
        if form.is_valid():
            template_type = form.cleaned_data['template_type']
            excel_file = form.cleaned_data['excel_file']
            
            try:
                if template_type == 'zone':
                    results = import_zones_from_excel(excel_file)
                elif template_type == 'branch':
                    results = import_branches_from_excel(excel_file)
                elif template_type == 'pricerule':
                    results = import_pricerules_from_excel(excel_file)
                elif template_type == 'order':
                    results = import_orders_from_excel(excel_file, request.user)
                
                # Başarılı işlemler
                for success_msg in results['success']:
                    messages.success(request, success_msg)
                
                # Hatalar
                for error_msg in results['errors']:
                    messages.error(request, error_msg)
                
                if not results['errors']:
                    messages.success(request, 'Tüm veriler başarıyla yüklendi!')
                elif not results['success']:
                    messages.error(request, 'Hiçbir veri yüklenemedi.')
                else:
                    messages.warning(request, f"{len(results['success'])} veri yüklendi, {len(results['errors'])} hata oluştu.")
                
            except Exception as e:
                messages.error(request, f'Dosya işlenirken hata oluştu: {str(e)}')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = ExcelUploadForm()
    
    return render(request, 'core/excel_upload.html', {'form': form})


@login_required
def export_orders_excel(request):
    """Siparişleri Excel'e aktar"""
    try:
        # Kullanıcının bayi bilgisini al
        branch_profile = BranchProfile.objects.get(user=request.user)
        branch = branch_profile.branch
        
        # Siparişleri al
        orders = Order.objects.filter(branch=branch).order_by('-created_at')
        
        if not orders.exists():
            messages.warning(request, 'Aktarılacak sipariş bulunamadı.')
            return redirect('orders:order_list')
        
        # Excel oluştur
        buffer = export_orders_to_excel(orders)
        
        filename = f"Siparişler_{branch.code}_{orders.first().created_at.strftime('%Y%m%d')}.xlsx"
        
        response = HttpResponse(
            buffer.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response
        
    except BranchProfile.DoesNotExist:
        messages.error(request, 'Kullanıcı profili bulunamadı.')
        return redirect('orders:order_list')
    except Exception as e:
        messages.error(request, f'Excel oluşturulurken hata oluştu: {str(e)}')
        return redirect('orders:order_list')