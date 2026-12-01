from datetime import timedelta

import jdatetime
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from .forms import BookForm
from .models import Book, Loan, Reservation

MAX_RENEWALS = 2
RENEWAL_DAYS = 14
DAILY_FINE = 5000


def gregorian_to_jalali(g_date):
    if not g_date:
        return ''
    target = g_date.date() if hasattr(g_date, 'date') else g_date
    return jdatetime.date.fromgregorian(date=target).strftime('%Y/%m/%d')


def home(request):
    if request.user.is_authenticated:
        return redirect('book_list')
    return render(request, 'library/home.html')


def book_list(request):
    q = request.GET.get('q', '').strip()
    books_queryset = Book.objects.select_related('category', 'author').order_by('-id')

    if q:
        books_queryset = books_queryset.filter(
            Q(title__icontains=q)
            | Q(author__first_name__icontains=q)
            | Q(author__last_name__icontains=q)
            | Q(category__name__icontains=q)
        )

    paginator = Paginator(books_queryset, 7)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'library/book_list.html',
        {
            'books': page_obj,
            'page_obj': page_obj,
            'is_paginated': page_obj.has_other_pages(),
            'q': q,
        },
    )


def search_books(request):
    q = request.GET.get('q', '').strip()
    books_qs = Book.objects.select_related('category', 'author').order_by('-id')

    if q:
        books_qs = books_qs.filter(
            Q(title__icontains=q)
            | Q(author__first_name__icontains=q)
            | Q(author__last_name__icontains=q)
            | Q(category__name__icontains=q)
        )

    results = []
    for book in books_qs[:30]:
        results.append({
            'id': book.id,
            'title': book.title,
            'author': str(book.author),
            'publish_year': book.publish_year,
            'category': str(book.category) if book.category else '-',
            'quantity': book.quantity,
            'detail_url': reverse('book_detail', args=[book.id]),
            'borrow_url': reverse('borrow_book', args=[book.id]),
            'reserve_url': reverse('reserve_book', args=[book.id]),
        })

    return JsonResponse({'books': results})


def book_detail(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    return render(request, 'library/book_detail.html', {'book': book})


@login_required
def borrow_book(request, book_id):
    if getattr(request.user, 'is_librarian', False):
        messages.info(request, 'حساب کتابدار فقط برای مدیریت کتابخانه است و امکان ثبت درخواست امانت ندارد.')
        return redirect('book_list')

    book = get_object_or_404(Book, id=book_id)
    if book.quantity <= 0:
        messages.error(request, 'کتاب موجود نیست')
        return redirect('book_list')

    today = timezone.localdate()
    due_date = today + timedelta(days=14)
    today_jalali = gregorian_to_jalali(today)
    due_date_jalali = gregorian_to_jalali(due_date)

    if request.method == 'POST':
        if book.quantity <= 0:
            messages.error(request, 'کتاب موجود نیست')
            return redirect('book_list')

        Loan.objects.create(
            book=book,
            member=request.user,
            due_date=due_date,
        )

        book.quantity = max(0, book.quantity - 1)
        book.save()

        messages.success(request, 'امانت کتاب با موفقیت ثبت شد.')
        return redirect('book_list')

    return render(
        request,
        'library/borrow_form.html',
        {
            'book': book,
            'today': today,
            'due_date': due_date,
            'today_jalali': today_jalali,
            'due_date_jalali': due_date_jalali,
        },
    )


@login_required
def reserve_book(request, book_id):
    if getattr(request.user, 'is_librarian', False):
        messages.info(request, 'حساب کتابدار فقط برای مدیریت کتابخانه است و امکان رزرو کتاب ندارد.')
        return redirect('book_list')

    book = get_object_or_404(Book, id=book_id)
    if request.method == 'POST':
        if book.quantity > 0:
            return redirect('book_list')

        already_reserved = Reservation.objects.filter(
            book=book,
            member=request.user,
            is_active=True,
        ).exists()
        if already_reserved:
            messages.warning(request, 'شما قبلا این کتاب را رزرو کرده اید')
            return redirect('book_list')

        Reservation.objects.create(
            book=book,
            member=request.user,
            is_active=True,
        )
        messages.success(request, 'رزرو کتاب با موفقیت ثبت شد.')
        return redirect('book_list')

    return render(request, 'library/reserve_form.html', {'book': book})


@login_required
def cancel_reservation(request, reservation_id):
    if getattr(request.user, 'is_librarian', False):
        reservation = get_object_or_404(Reservation, id=reservation_id)
        redirect_target = 'librarian_reservations'
    else:
        reservation = get_object_or_404(Reservation, id=reservation_id, member=request.user)
        redirect_target = 'my_reservations'

    if request.method == 'POST':
        reservation.is_active = False
        reservation.save()
        messages.success(request, f'رزرو کتاب «{reservation.book.title}» لغو شد.')

    return redirect(redirect_target)


@login_required
def my_reservations(request):
    reservations = list(
        Reservation.objects.filter(member=request.user, is_active=True)
        .select_related('book')
        .order_by('-id')
    )
    for res in reservations:
        res.created_jalali = gregorian_to_jalali(getattr(res, 'reservation_date', None))

    return render(
        request,
        'library/my_reservations.html',
        {'reservations': reservations},
    )


@login_required
def librarian_reservations(request):
    if not getattr(request.user, 'is_librarian', False):
        messages.error(request, 'شما دسترسی لازم برای مشاهده این بخش را ندارید.')
        return redirect('home')

    reservations = list(
        Reservation.objects.filter(is_active=True)
        .select_related('book', 'member')
        .order_by('-id')
    )
    for res in reservations:
        res.created_jalali = gregorian_to_jalali(getattr(res, 'reservation_date', None))

    return render(
        request,
        'library/librarian_reservations.html',
        {'reservations': reservations},
    )


@login_required
def renew_loan(request, loan_id):
    loan = get_object_or_404(Loan, id=loan_id, member=request.user, is_returned=False)

    if loan.renew_count >= MAX_RENEWALS:
        messages.error(request, 'حداکثر تمدید انجام شده')
        return redirect('my_books')

    if request.method == 'POST':
        base_date = loan.due_date if loan.due_date and loan.due_date > timezone.localdate() else timezone.localdate()
        loan.due_date = base_date + timedelta(days=RENEWAL_DAYS)
        loan.renew_count += 1
        loan.save()
        messages.success(request, 'تمدید امانت کتاب با موفقیت انجام شد.')

    return redirect('my_books')


@login_required
def my_books(request):
    today = timezone.localdate()

    past_fines = (
        Loan.objects.filter(member=request.user, is_returned=True)
        .aggregate(total=Sum('fine_amount'))['total'] or 0
    )

    loans = list(
        Loan.objects.filter(member=request.user, is_returned=False)
        .select_related('book')
        .order_by('-id')
    )

    current_total_fine = 0
    for loan in loans:
        loan.loan_date_jalali = gregorian_to_jalali(loan.loan_date)
        loan.due_date_jalali = gregorian_to_jalali(loan.due_date)
        loan.can_renew = loan.renew_count < MAX_RENEWALS

        if loan.due_date and today > loan.due_date:
            delay = (today - loan.due_date).days
            loan.current_fine = delay * DAILY_FINE
            loan.delay_days = delay
        else:
            loan.current_fine = 0
            loan.delay_days = 0

        current_total_fine += loan.current_fine

    return render(
        request,
        'library/my_books.html',
        {
            'loans': loans,
            'max_renewals': MAX_RENEWALS,
            'past_fines': past_fines,
            'current_total_fine': current_total_fine,
            'total_all_fines': past_fines + current_total_fine,
        },
    )


@login_required
def book_create(request):
    if not getattr(request.user, 'is_librarian', False):
        messages.error(request, 'شما دسترسی لازم برای ثبت کتاب جدید را ندارید.')
        return redirect('home')

    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'کتاب با موفقیت ثبت شد.')
            return redirect('book_list')
    else:
        form = BookForm()

    return render(request, 'library/book_form.html', {'form': form})


@login_required
def librarian_loans(request):
    if not getattr(request.user, 'is_librarian', False):
        messages.error(request, 'شما دسترسی لازم برای مشاهده این بخش را ندارید.')
        return redirect('home')

    loans = list(
        Loan.objects.filter(is_returned=False)
        .select_related('book', 'member')
        .order_by('-id')
    )
    for loan in loans:
        loan.loan_date_jalali = gregorian_to_jalali(loan.loan_date)
        loan.due_date_jalali = gregorian_to_jalali(loan.due_date)

    return render(request, 'library/librarian_loans.html', {'loans': loans})


@login_required
def return_book(request, loan_id):
    loan = get_object_or_404(Loan, id=loan_id)
    today = timezone.localdate()

    delay_days = 0
    fine_amount = 0
    if loan.due_date and today > loan.due_date:
        delay_days = (today - loan.due_date).days
        fine_amount = delay_days * DAILY_FINE

    if request.method == 'POST':
        loan.is_returned = True
        loan.fine_amount = fine_amount
        loan.save()

        book = loan.book
        book.quantity += 1
        book.save()

        if delay_days > 0:
            messages.warning(
                request,
                f'بازگشت کتاب «{book.title}» ثبت شد. تاخیر: {delay_days} روز | جریمه: {fine_amount:,} تومان.'
            )
        else:
            messages.success(
                request,
                f'بازگشت کتاب «{book.title}» با موفقیت ثبت شد و وضعیت کتاب به موجود تغییر کرد.'
            )

        return redirect('librarian_loans')

    return render(
        request,
        'library/return_form.html',
        {
            'loan': loan,
            'today_jalali': gregorian_to_jalali(today),
            'loan_date_jalali': gregorian_to_jalali(loan.loan_date),
            'due_date_jalali': gregorian_to_jalali(loan.due_date),
            'delay_days': delay_days,
            'fine_amount': fine_amount,
            'daily_fine': DAILY_FINE,
        },
    )
