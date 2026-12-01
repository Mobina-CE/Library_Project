from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('books/', views.book_list, name='book_list'),
    path('books/search/', views.search_books, name='search_books'),
    path('books/<int:book_id>/', views.book_detail, name='book_detail'),
    path('books/<int:book_id>/borrow/', views.borrow_book, name='borrow_book'),
    path('books/<int:book_id>/reserve/', views.reserve_book, name='reserve_book'),
    path('reservations/<int:reservation_id>/cancel/', views.cancel_reservation, name='cancel_reservation'),
    path('loans/<int:loan_id>/renew/', views.renew_loan, name='renew_loan'),
    path('books/create/', views.book_create, name='book_create'),
    path('books/add/', views.book_create, name='book_add'),
    path('my-books/', views.my_books, name='my_books'),
    path('my-reservations/', views.my_reservations, name='my_reservations'),
    path('librarian/loans/', views.librarian_loans, name='librarian_loans'),
    path('librarian/reservations/', views.librarian_reservations, name='librarian_reservations'),
    path('librarian/loans/<int:loan_id>/return/', views.return_book, name='return_book'),
]
