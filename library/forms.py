from django import forms
from .models import Book

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author', 'publisher', 'publish_year', 'category', 'quantity']
        labels = {
            'title': 'عنوان کتاب',
            'author': 'نویسنده',
            'publisher': 'ناشر',
            'publish_year': 'سال انتشار',
            'category': 'دسته‌بندی',
            'quantity': 'تعداد موجودی',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name, field in self.fields.items():
            if hasattr(field, 'empty_label'):
                field.empty_label = 'یک گزینه را انتخاب کنید'

            css_class = 'form-select' if isinstance(field.widget, forms.Select) else 'form-control'
            existing_classes = field.widget.attrs.get('class', '')
            if css_class not in existing_classes:
                field.widget.attrs['class'] = f'{existing_classes} {css_class}'.strip()
            field.widget.attrs['dir'] = 'rtl'

    def clean_quantity(self):
        quantity = self.cleaned_data.get('quantity')
        if quantity is not None and quantity < 0:
            raise forms.ValidationError('تعداد موجودی نمی‌تواند منفی باشد.')
        return quantity
