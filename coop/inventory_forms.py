from django import forms
from django.core.validators import MinValueValidator
from django.db.models import Q
from django.utils import timezone

from .models import Crop, Delivery, Farmer, StockMovement


class _RecordForm(forms.ModelForm):
    date_field = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Inactive crops and farmers are hidden unless the record already uses them.
        self.fields["crop"].queryset = Crop.objects.filter(
            Q(is_active=True) | Q(pk=self.instance.crop_id))
        self.fields["quantity"].validators.append(
            MinValueValidator(1, "Quantity cannot be less than 1."))
        self.fields["quantity"].widget.attrs["min"] = "1"
        self.fields[self.date_field].widget = forms.DateInput(
            attrs={"type": "date", "max": timezone.localdate().isoformat()}, format="%Y-%m-%d")
        for field in self.fields.values():
            select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if select else "form-control"


class DeliveryForm(_RecordForm):
    date_field = "delivery_date"

    class Meta:
        model = Delivery
        fields = ["farmer", "crop", "quantity", "delivery_date"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["farmer"].queryset = Farmer.objects.filter(
            Q(is_active=True) | Q(pk=self.instance.farmer_id))


class MovementForm(_RecordForm):
    date_field = "movement_date"

    class Meta:
        model = StockMovement
        fields = ["crop", "movement_type", "quantity", "movement_date", "reason"]


class DeliveryFilterForm(forms.Form):
    farmer = forms.ModelChoiceField(Farmer.objects.all(), required=False, empty_label="All farmers")
    crop = forms.ModelChoiceField(Crop.objects.all(), required=False, empty_label="All crops")
    start = forms.DateField(label="From", required=False, widget=forms.DateInput(attrs={"type": "date"}))
    end = forms.DateField(label="To", required=False, widget=forms.DateInput(attrs={"type": "date"}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if select else "form-control"

    def clean(self):
        data = super().clean()
        if data.get("start") and data.get("end") and data["start"] > data["end"]:
            raise forms.ValidationError("The From date must be on or before the To date.")
        return data
