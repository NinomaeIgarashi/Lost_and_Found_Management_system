from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import ClaimRequestForm, LoginForm, LostFoundItemForm, RegisterForm
from .models import Category, ClaimRequest, LostFoundItem


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect('dashboard')
        messages.error(request, 'Invalid username or password. Please try again.')
    else:
        form = LoginForm(request)

    return render(
        request,
        'portal/login.html',
        {'form': form, 'next': request.GET.get('next', '')},
    )


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(
                request,
                f'Account created for "{user.username}". You may now sign in.',
            )
            return redirect('login')
        messages.error(request, 'Please correct the errors below to complete registration.')
    else:
        form = RegisterForm()

    return render(request, 'portal/register.html', {'form': form})


def logout_view(request):
    if request.user.is_authenticated:
        logout(request)
        messages.success(request, 'You have been signed out.')
    return redirect('login')


@login_required
def dashboard(request):
    context = {
        'total_items': LostFoundItem.objects.count(),
        'unclaimed_items': LostFoundItem.objects.filter(
            status=LostFoundItem.STATUS_UNCLAIMED
        ).count(),
        'pending_claims': ClaimRequest.objects.filter(
            status=ClaimRequest.STATUS_PENDING
        ).count(),
        'returned_items': LostFoundItem.objects.filter(
            status=LostFoundItem.STATUS_RETURNED
        ).count(),
        'recent_items': LostFoundItem.objects.select_related('category', 'reported_by')[:8],
    }
    return render(request, 'portal/dashboard.html', context)


@login_required
def item_list(request):
    items = LostFoundItem.objects.select_related('category', 'reported_by').all()

    query = (request.GET.get('q') or '').strip()
    selected_category = request.GET.get('category', '').strip()
    selected_report_type = request.GET.get('report_type', '').strip()
    selected_status = request.GET.get('status', '').strip()

    if query:
        items = items.filter(
            Q(title__icontains=query)
            | Q(tracking_code__icontains=query)
            | Q(location__icontains=query)
            | Q(description__icontains=query)
        )
    if selected_category:
        items = items.filter(category_id=selected_category)
    if selected_report_type:
        items = items.filter(report_type=selected_report_type)
    if selected_status:
        items = items.filter(status=selected_status)

    context = {
        'items': items,
        'categories': Category.objects.all(),
        'report_type_choices': LostFoundItem.REPORT_TYPE_CHOICES,
        'status_choices': LostFoundItem.STATUS_CHOICES,
        'query': query,
        'selected_category': selected_category,
        'selected_report_type': selected_report_type,
        'selected_status': selected_status,
        'has_filters': any([query, selected_category, selected_report_type, selected_status]),
    }
    return render(request, 'portal/item_list.html', context)


@login_required
def item_create(request):
    if request.method == 'POST':
        form = LostFoundItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.reported_by = request.user
            item.save()
            messages.success(
                request,
                f'Item "{item.title}" ({item.tracking_code}) has been reported successfully.',
            )
            return redirect('item_detail', pk=item.pk)
        messages.error(request, 'Please correct the errors below before submitting.')
    else:
        form = LostFoundItemForm()

    return render(
        request,
        'portal/item_form.html',
        {
            'form': form,
            'is_edit': False,
        },
    )


@login_required
def item_detail(request, pk):
    item = get_object_or_404(
        LostFoundItem.objects.select_related('category', 'reported_by'),
        pk=pk,
    )
    can_manage = request.user.is_staff or item.reported_by_id == request.user.id

    if request.method == 'POST':
        if item.status == LostFoundItem.STATUS_RETURNED:
            messages.warning(
                request,
                'This item has already been returned and is closed for new claims.',
            )
            return redirect('item_detail', pk=item.pk)

        if item.claims.filter(
            claimant=request.user,
            status=ClaimRequest.STATUS_PENDING,
        ).exists():
            messages.warning(
                request,
                'You already have a pending claim request for this item.',
            )
            return redirect('item_detail', pk=item.pk)

        claim_form = ClaimRequestForm(request.POST)
        if claim_form.is_valid():
            claim = claim_form.save(commit=False)
            claim.item = item
            claim.claimant = request.user
            claim.save()
            if item.status == LostFoundItem.STATUS_UNCLAIMED:
                item.status = LostFoundItem.STATUS_PENDING
                item.save(update_fields=['status', 'updated_at'])
            messages.success(
                request,
                f'Claim request {claim.claim_code} submitted and is now pending review.',
            )
            return redirect('item_detail', pk=item.pk)
        messages.error(request, 'Please provide valid ownership proof details.')
    else:
        claim_form = ClaimRequestForm()

    if can_manage:
        claims = item.claims.select_related('claimant').all()
        approved_claim = claims.filter(status=ClaimRequest.STATUS_APPROVED).first()
    else:
        claims = item.claims.filter(claimant=request.user).select_related('claimant')
        approved_claim = claims.filter(status=ClaimRequest.STATUS_APPROVED).first()

    has_pending_claim = item.claims.filter(
        claimant=request.user,
        status=ClaimRequest.STATUS_PENDING,
    ).exists()

    item_qr_payload = (
        f'{item.tracking_code} | {item.title} | {item.location} | '
        f'{request.build_absolute_uri(request.path)}'
    )

    context = {
        'item': item,
        'can_manage': can_manage,
        'claims': claims,
        'approved_claim': approved_claim,
        'claim_form': claim_form,
        'has_pending_claim': has_pending_claim,
        'item_qr_payload': item_qr_payload,
    }
    return render(request, 'portal/item_detail.html', context)


@login_required
def item_update(request, pk):
    item = get_object_or_404(LostFoundItem, pk=pk)
    if not (request.user.is_staff or item.reported_by_id == request.user.id):
        messages.warning(request, 'You do not have permission to edit this item.')
        return redirect('item_detail', pk=item.pk)

    if request.method == 'POST':
        form = LostFoundItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            updated_item = form.save()
            messages.success(
                request,
                f'Item "{updated_item.title}" ({updated_item.tracking_code}) has been updated.',
            )
            return redirect('item_detail', pk=updated_item.pk)
        messages.error(request, 'Please correct the errors below before saving changes.')
    else:
        form = LostFoundItemForm(instance=item)

    return render(
        request,
        'portal/item_form.html',
        {
            'form': form,
            'item': item,
            'is_edit': True,
        },
    )


@login_required
def item_delete(request, pk):
    item = get_object_or_404(
        LostFoundItem.objects.select_related('category', 'reported_by'),
        pk=pk,
    )
    if not (request.user.is_staff or item.reported_by_id == request.user.id):
        messages.warning(request, 'You do not have permission to delete this item.')
        return redirect('item_detail', pk=item.pk)

    if request.method == 'POST':
        tracking_code = item.tracking_code
        title = item.title
        item.delete()
        messages.success(
            request,
            f'Item "{title}" ({tracking_code}) has been permanently deleted.',
        )
        return redirect('item_list')

    return render(request, 'portal/item_confirm_delete.html', {'item': item})


@login_required
@require_POST
def claim_update_status(request, pk):
    claim = get_object_or_404(
        ClaimRequest.objects.select_related('item', 'claimant'),
        pk=pk,
    )
    item = claim.item

    if not (request.user.is_staff or item.reported_by_id == request.user.id):
        messages.warning(request, 'You do not have permission to update this claim.')
        return redirect('item_detail', pk=item.pk)

    new_status = (request.POST.get('status') or request.POST.get('action') or '').upper()

    if new_status == ClaimRequest.STATUS_APPROVED:
        claim.status = ClaimRequest.STATUS_APPROVED
        claim.save(update_fields=['status'])
        item.status = LostFoundItem.STATUS_RETURNED
        item.save(update_fields=['status', 'updated_at'])
        messages.success(
            request,
            f'Claim {claim.claim_code} approved for pickup. Item {item.tracking_code} is now marked as Returned.',
        )
    elif new_status == ClaimRequest.STATUS_REJECTED:
        claim.status = ClaimRequest.STATUS_REJECTED
        claim.save(update_fields=['status'])
        has_active_claims = item.claims.filter(
            status__in=[ClaimRequest.STATUS_PENDING, ClaimRequest.STATUS_APPROVED]
        ).exists()
        if not has_active_claims and item.status == LostFoundItem.STATUS_PENDING:
            item.status = LostFoundItem.STATUS_UNCLAIMED
            item.save(update_fields=['status', 'updated_at'])
        messages.info(request, f'Claim {claim.claim_code} has been rejected.')
    else:
        messages.error(request, 'Invalid claim status action.')

    return redirect('item_detail', pk=item.pk)
