from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
import json

from .models import FAQ, Category, FAQAttachment
from .utils import find_faq_match, get_suggested_faqs, normalize_text
from .forms import FAQForm, CategoryForm


def is_staff_or_superuser(user):
    """Check if user is staff or superuser"""
    return user.is_staff or user.is_superuser


@require_http_methods(["GET"])
def faq_list(request):
    """Public FAQ list view"""
    # Get search query
    query = request.GET.get('q', '').strip()
    category_slug = request.GET.get('category')

    faqs = FAQ.objects.filter(is_active=True).select_related('category')

    # Apply filters
    if query:
        faqs = faqs.filter(
            Q(question__icontains=query) |
            Q(answer__icontains=query) |
            Q(keywords__icontains=query)
        )

    if category_slug:
        faqs = faqs.filter(category__slug=category_slug)

    # Order by views and creation date (helpfulness_score is a property, not a field)
    faqs = faqs.order_by('-views_count', '-created_at')

    # Get categories for filter
    categories = Category.objects.filter(is_active=True).order_by('order', 'name')
    
    # Get selected category object if specified
    selected_category = None
    if category_slug:
        selected_category = Category.objects.filter(slug=category_slug).first()

    # Pagination
    paginator = Paginator(faqs, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'faqs': page_obj,
        'categories': categories,
        'query': query,
        'selected_category': selected_category,
        'title': 'Frequently Asked Questions - PCDS'
    }

    return render(request, 'faq/faq_list.html', context)


@require_http_methods(["GET"])
def faq_detail(request, faq_id):
    """FAQ detail view"""
    faq = get_object_or_404(FAQ, id=faq_id, is_active=True)

    # Increment view count
    faq.increment_views()

    # Get related FAQs
    related_faqs = get_suggested_faqs(faq.question, limit=5, exclude_ids=[faq.id])

    context = {
        'faq': faq,
        'related_faqs': related_faqs,
        'title': f'{faq.question} - PCDS FAQ'
    }

    return render(request, 'faq/faq_detail.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
@require_http_methods(["GET", "POST"])
def faq_create(request):
    """Create new FAQ (staff only)"""
    if request.method == 'POST':
        form = FAQForm(request.POST, request.FILES)
        if form.is_valid():
            faq = form.save(commit=False)
            faq.created_by = request.user
            faq.save()
            form.save_m2m()  # Save many-to-many relationships

            messages.success(request, 'FAQ created successfully.')
            return redirect('faq:faq_detail', faq_id=faq.id)
    else:
        form = FAQForm()

    context = {
        'form': form,
        'title': 'Create FAQ - PCDS Admin'
    }

    return render(request, 'faq/faq_form.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
@require_http_methods(["GET", "POST"])
def faq_edit(request, faq_id):
    """Edit FAQ (staff only)"""
    faq = get_object_or_404(FAQ, id=faq_id)

    if request.method == 'POST':
        form = FAQForm(request.POST, request.FILES, instance=faq)
        if form.is_valid():
            faq = form.save(commit=False)
            faq.updated_by = request.user
            faq.save()
            form.save_m2m()

            messages.success(request, 'FAQ updated successfully.')
            return redirect('faq:faq_detail', faq_id=faq.id)
    else:
        form = FAQForm(instance=faq)

    context = {
        'form': form,
        'faq': faq,
        'title': f'Edit FAQ - PCDS Admin'
    }

    return render(request, 'faq/faq_form.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
@require_http_methods(["POST"])
def faq_delete(request, faq_id):
    """Delete FAQ (staff only)"""
    faq = get_object_or_404(FAQ, id=faq_id)
    faq.delete()

    messages.success(request, 'FAQ deleted successfully.')
    return redirect('faq:faq_list')


@login_required
@user_passes_test(is_staff_or_superuser)
@require_http_methods(["GET"])
def faq_admin_list(request):
    """Admin FAQ list (staff only)"""
    faqs = FAQ.objects.all().select_related('category', 'created_by', 'updated_by')

    # Filters
    status = request.GET.get('status')
    category_id = request.GET.get('category')
    query = request.GET.get('q', '').strip()

    if status == 'active':
        faqs = faqs.filter(is_active=True)
    elif status == 'inactive':
        faqs = faqs.filter(is_active=False)

    if category_id:
        faqs = faqs.filter(category_id=category_id)

    if query:
        faqs = faqs.filter(
            Q(question__icontains=query) |
            Q(answer__icontains=query) |
            Q(keywords__icontains=query)
        )

    # Order by creation date
    faqs = faqs.order_by('-created_at')

    # Get categories for filter
    categories = Category.objects.all().order_by('order', 'name')

    # Pagination
    paginator = Paginator(faqs, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'query': query,
        'selected_category': category_id,
        'selected_status': status,
        'title': 'FAQ Management - PCDS Admin'
    }

    return render(request, 'faq/faq_admin_list.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
@require_http_methods(["GET", "POST"])
def category_create(request):
    """Create new category (staff only)"""
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category created successfully.')
            return redirect('faq:category_list')
    else:
        form = CategoryForm()

    context = {
        'form': form,
        'title': 'Create Category - PCDS Admin'
    }

    return render(request, 'faq/category_form.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
@require_http_methods(["GET"])
def category_list(request):
    """Category list (staff only)"""
    categories = Category.objects.all().order_by('order', 'name')

    # Get FAQ counts for each category
    category_stats = []
    for category in categories:
        faq_count = FAQ.objects.filter(category=category, is_active=True).count()
        category_stats.append({
            'category': category,
            'faq_count': faq_count
        })

    context = {
        'category_stats': category_stats,
        'title': 'Category Management - PCDS Admin'
    }

    return render(request, 'faq/category_list.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
@require_http_methods(["GET", "POST"])
def category_edit(request, category_id):
    """Edit category (staff only)"""
    category = get_object_or_404(Category, id=category_id)

    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated successfully.')
            return redirect('faq:category_list')
    else:
        form = CategoryForm(instance=category)

    context = {
        'form': form,
        'category': category,
        'title': f'Edit Category - PCDS Admin'
    }

    return render(request, 'faq/category_form.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
@require_http_methods(["POST"])
def category_delete(request, category_id):
    """Delete category (staff only)"""
    category = get_object_or_404(Category, id=category_id)

    # Check if category has FAQs
    if FAQ.objects.filter(category=category).exists():
        messages.error(request, 'Cannot delete category that contains FAQs. Please reassign or delete the FAQs first.')
        return redirect('faq:category_list')

    category.delete()
    messages.success(request, 'Category deleted successfully.')
    return redirect('faq:category_list')


@require_http_methods(["GET"])
def faq_search_api(request):
    """API endpoint for FAQ search"""
    query = request.GET.get('q', '').strip()

    if not query:
        return JsonResponse({'results': []})

    # Search FAQs
    faqs = FAQ.objects.filter(
        Q(is_active=True) &
        (Q(question__icontains=query) |
         Q(answer__icontains=query) |
         Q(keywords__icontains=query))
    ).select_related('category')

    faqs = faqs[:10]  # Limit results

    results = []
    for faq in faqs:
        results.append({
            'id': faq.id,
            'question': faq.question,
            'answer': faq.answer[:200] + '...' if len(faq.answer) > 200 else faq.answer,
            'category': faq.category.name if faq.category else 'General',
            'difficulty': faq.get_difficulty_display(),
            'url': f'/faq/{faq.id}/'
        })

    return JsonResponse({'results': results})


@login_required
@require_http_methods(["POST"])
def faq_feedback_api(request, faq_id):
    """API endpoint for FAQ feedback"""
    faq = get_object_or_404(FAQ, id=faq_id, is_active=True)

    try:
        data = json.loads(request.body)
        is_helpful = data.get('is_helpful')

        if is_helpful is not None:
            faq.update_helpfulness(bool(is_helpful))
            return JsonResponse({'success': True})

    except (json.JSONDecodeError, KeyError):
        pass

    return JsonResponse({'success': False}, status=400)


@login_required
@user_passes_test(is_staff_or_superuser)
@require_http_methods(["GET"])
def faq_analytics(request):
    """FAQ analytics dashboard (staff only)"""
    # Overall statistics
    total_faqs = FAQ.objects.filter(is_active=True).count()
    total_views = FAQ.objects.filter(is_active=True).aggregate(total=Count('views_count'))['total'] or 0
    
    # Calculate average helpfulness manually since it's a property
    faqs = FAQ.objects.filter(is_active=True)
    avg_helpfulness = 0
    if faqs.exists():
        total_helpfulness = sum(faq.helpfulness_score for faq in faqs)
        avg_helpfulness = total_helpfulness / faqs.count()

    # Top viewed FAQs
    top_viewed = FAQ.objects.filter(is_active=True).order_by('-views_count')[:10]

    # Most helpful FAQs (sort by helpfulness_score manually)
    most_helpful = sorted(faqs, key=lambda x: x.helpfulness_score, reverse=True)[:10]

    # Category breakdown
    category_breakdown = []
    categories = Category.objects.filter(is_active=True)
    for category in categories:
        faq_count = FAQ.objects.filter(category=category, is_active=True).count()
        views = FAQ.objects.filter(category=category, is_active=True).aggregate(total=Count('views_count'))['total'] or 0
        category_breakdown.append({
            'category': category,
            'faq_count': faq_count,
            'views': views
        })

    context = {
        'total_faqs': total_faqs,
        'total_views': total_views,
        'avg_helpfulness': avg_helpfulness,
        'top_viewed': top_viewed,
        'most_helpful': most_helpful,
        'category_breakdown': category_breakdown,
        'title': 'FAQ Analytics - PCDS Admin'
    }

    return render(request, 'faq/faq_analytics.html', context)