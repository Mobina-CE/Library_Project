from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import CustomUser

class RegisterForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ['username']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            existing_classes = field.widget.attrs.get('class', '')
            if 'form-control' not in existing_classes:
                field.widget.attrs['class'] = f'{existing_classes} form-control'.strip()
            field.widget.attrs['dir'] = 'rtl'

        self.fields['username'].label = 'نام کاربری'
        self.fields['username'].help_text = (
            'الزامی. حداکثر ۱۵۰ کاراکتر. فقط حروف، اعداد و @/./+/-/_ مجاز است.'
        )

        self.fields['password1'].label = 'رمز عبور'
        self.fields['password1'].help_text = (
            '<ul class="small text-muted mb-0 pe-3">'
            '<li>رمز عبور نباید خیلی شبیه اطلاعات شخصی شما باشد.</li>'
            '<li>رمز عبور باید حداقل ۸ کاراکتر داشته باشد.</li>'
            '<li>رمز عبور نباید از رمزهای رایج و ساده باشد.</li>'
            '<li>رمز عبور نمی‌تواند کاملاً عددی باشد.</li>'
            '</ul>'
        )

        self.fields['password2'].label = 'تکرار رمز عبور'
        self.fields['password2'].help_text = (
            'برای تأیید، همان رمز عبور قبلی را دوباره وارد کنید.'
        )
