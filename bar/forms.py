from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import User, Order

class UserLogInForm(AuthenticationForm):
    username = forms.CharField(label="Email", widget=forms.TextInput(attrs={'autofocus': True}))
    password = forms.CharField(label="Пароль", strip=False, widget=forms.PasswordInput)

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'email', 'phone_number', 'birth_date']

class UserRegistrationForm(UserProfileForm):

    consent = forms.BooleanField(
        label="Я согласен с условиями обработки персональных данных.", 
        required=True, 
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    password = forms.CharField(widget=forms.PasswordInput(), label="Пароль")
    password_confirm = forms.CharField(widget=forms.PasswordInput(), label="Подтвердите пароль")

    class Meta(UserProfileForm.Meta):
        fields = UserProfileForm.Meta.fields + ['password', 'password_confirm']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")
        email = cleaned_data.get("email")
        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError("Пароли не совпадают!")
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError("Пользователь с таким Email уже существует!")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data["email"]
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user

class OrderCheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['payment_method', 'bonuses_deducted']
        widgets = {
            'payment_method': forms.RadioSelect(), 
            'bonuses_deducted': forms.NumberInput(attrs={'min': 0, 'placeholder': '0', 'class': 'bonus-input'}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        self.order_total = kwargs.pop('order_total', 0)
        super().__init__(*args, **kwargs)
        
        if not self.user or not self.user.is_authenticated:
            if 'bonuses_deducted' in self.fields:
                del self.fields['bonuses_deducted']
        else:
            self.fields['bonuses_deducted'].help_text = f"Доступно бонусов: {self.user.bonuses}"

        valid_choices = [c for c in Order.PaymentMethod.choices if c[0] in ['cash', 'card']]
        self.fields['payment_method'].choices = valid_choices


    def clean_bonuses_deducted(self):
        bonuses = self.cleaned_data.get('bonuses_deducted') or 0
        
        if bonuses == 0:
            return bonuses

        if bonuses < 0:
            raise forms.ValidationError("Нельзя вводить отрицательное число.")

        if not self.user or not self.user.is_authenticated:
            raise forms.ValidationError("Гости не могут списывать бонусы.")

        if bonuses > self.user.bonuses:
            raise forms.ValidationError("У вас недостаточно бонусов.")

        if bonuses > self.order_total:
            raise forms.ValidationError("Сумма бонусов не может превышать сумму счета.")

        return bonuses

class UserProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'phone_number', 'birth_date', 'email']
        widgets = {
            'birth_date': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'email': forms.EmailInput(attrs={'readonly': True, 'style': 'background-color: #f5f5f5; color: #888;'}),
        }
    def clean_email(self):
        return self.instance.email

class OrderReviewForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['review']
        widgets = {
            'review': forms.Textarea(attrs={
                'rows': 4, 
                'placeholder': 'Расскажите, что Вам понравилось...',
                'class': 'review-textarea',
            })
        }
        labels = {
            'review': 'Ваш отзыв'
        }

class StaffLoginForm(AuthenticationForm):
    username = forms.CharField(label="Логин сотрудника", widget=forms.TextInput(attrs={'autofocus': True}))
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput)
    def clean(self):
        cleaned_data = super().clean()
        user = self.get_user()
        if user is not None:
            is_bartender = user.groups.filter(name='Bartenders').exists()
            if not (user.is_staff or is_bartender):
                raise forms.ValidationError("Доступ запрещен. Вы не являетесь сотрудником бара.")  
        return cleaned_data
