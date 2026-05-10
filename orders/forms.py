from django import forms
from orders.models import Order


class CheckoutForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name in ('delivery_type', 'payment_method'):
                field.widget.attrs['class'] = 'form-select'
            elif name in ('address', 'comment'):
                field.widget.attrs['class'] = 'form-control'
                field.widget.attrs.setdefault('rows', 3)
            else:
                field.widget.attrs['class'] = 'form-control'

    class Meta:
        model = Order

        fields = [
            'name',
            'phone',
            'address',
            'comment',
            'delivery_type',
            'payment_method'
        ]
