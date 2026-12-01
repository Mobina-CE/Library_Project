from django.db import models
from accounts.models import CustomUser

class Author(models.Model):
    first_name = models.CharField(max_length=50 , verbose_name="نام")
    last_name = models.CharField(max_length=50, verbose_name="نام خانوادگی")

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="نام دسته بندی")

    def __str__(self):
     return self.name

class Book(models.Model):
    title = models.CharField(max_length=200, verbose_name="عنوان")
    author = models.ForeignKey(Author, on_delete=models.CASCADE, verbose_name="نویسنده")
    publisher = models.CharField(max_length=100, verbose_name="ناشر")
    publish_year = models.IntegerField(verbose_name="سال انتشار")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="دسته بندی")
    quantity = models.IntegerField(default=1, verbose_name="موجودی")

    def __str__(self):
        return self.title

class Loan(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, verbose_name="کتاب")
    member = models.ForeignKey(CustomUser, on_delete=models.CASCADE, verbose_name="عضو")
    loan_date = models.DateField(auto_now_add=True, verbose_name="تاریخ امانت")
    due_date = models.DateField(verbose_name="تاریخ سررسید")
    renew_count = models.IntegerField(default=0, verbose_name="تعداد تمدید")
    is_returned = models.BooleanField(default=False, verbose_name="بازگشت داده شده؟")
    fine_amount = models.IntegerField(default=0, verbose_name="مبلغ جریمه")

    def __str__(self):
        return f"{self.book.title} - {self.member.username}"

class Reservation(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, verbose_name="کتاب")
    member = models.ForeignKey(CustomUser, on_delete=models.CASCADE, verbose_name="عضو")
    reservation_date = models.DateField(auto_now_add=True, verbose_name="تاریخ رزرو")
    is_active = models.BooleanField(default=True, verbose_name="فعال است؟")

    def __str__(self):
        return f"Reservation: {self.book.title} by {self.member.username}"
