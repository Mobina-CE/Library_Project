from django.contrib import admin
from .models import Book, Author, Category, Loan, Reservation

class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'publisher', 'publish_year', 'category', 'quantity')
    list_filter = ('category', 'author')
    search_fields = ('title', 'author__first_name', 'author__last_name')

class LoanAdmin(admin.ModelAdmin):
    list_display = ('book', 'member', 'loan_date', 'due_date', 'is_returned', 'fine_amount')
    list_filter = ('is_returned',)

class ReservationAdmin(admin.ModelAdmin):
    list_display = ('book', 'member', 'reservation_date', 'is_active')
    list_filter = ('is_active',)

admin.site.register(Book, BookAdmin)
admin.site.register(Author)
admin.site.register(Category)
admin.site.register(Loan, LoanAdmin)
admin.site.register(Reservation, ReservationAdmin)
