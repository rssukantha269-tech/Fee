from django import forms
from .models import Fee

class PaymentForm(forms.ModelForm):
    class Meta:
        model = Fee
        fields = ['amount_due']
        widgets = {
            'amount_due': forms.NumberInput(attrs={
                'placeholder': 'Enter amount to pay',
                'step': '0.01'
            })
        }

class VerificationForm(forms.ModelForm):
    class Meta:
        model = Fee
        fields = ['status']