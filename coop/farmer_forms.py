"""Forms for Farmer and Produce Management (Jon Ramsingh).

All checks here run on the server, so they cannot be skipped from the browser.
"""
import re

from django import forms
from django.contrib.auth import get_user_model
from django.db.models import Q

from .models import Crop, Farmer

User = get_user_model()


def add_bootstrap(form):
    """Give every box the same Bootstrap look as the rest of the app."""
    for field in form.fields.values():
        css = "form-select" if isinstance(field.widget, forms.Select) else "form-control"
        field.widget.attrs["class"] = css


class FarmerForm(forms.ModelForm):
    """Register a new farmer or update an existing farmer's details."""

    class Meta:
        model = Farmer
        fields = ["farmer_id", "name", "phone", "village", "date_joined", "user"]
        labels = {
            "name": "Full name",
            "phone": "Phone number",
            "user": "Login account (optional)",
        }
        help_texts = {
            "farmer_id": "A unique ID for this farmer, e.g. F001.",
            "user": "Link the farmer's own login account so they can view their records. "
                    "Leave blank if the farmer has not signed up yet.",
        }
        widgets = {
            "date_joined": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only offer Farmer accounts that are not already linked to another farmer
        free_accounts = Q(farmer_profile__isnull=True)
        if self.instance.pk:
            free_accounts |= Q(farmer_profile=self.instance)
        self.fields["user"].queryset = (
            User.objects.filter(role=User.Role.FARMER).filter(free_accounts).order_by("username")
        )
        self.fields["user"].label_from_instance = (
            lambda u: f"{u.username} ({u.get_full_name()})" if u.get_full_name() else u.username
        )
        # State if there is nothing to link yet.
        if self.fields["user"].queryset.exists():
            self.fields["user"].empty_label = "Not linked"
        else:
            self.fields["user"].empty_label = "No farmer sign-up accounts available to link"
        add_bootstrap(self)

    def clean_farmer_id(self):
        farmer_id = self.cleaned_data["farmer_id"].strip().upper()
        if not re.fullmatch(r"[A-Z0-9-]+", farmer_id):
            raise forms.ValidationError("Use only letters, numbers and dashes, e.g. F001.")
        return farmer_id

    def clean_name(self):
        # Business rule: names contain letters only (spaces, hyphens and apostrophes
        # are allowed between words, e.g. "Mary-Ann O'Neil"), never accepting numbers or symbols
        name = " ".join(self.cleaned_data["name"].split())
        if not re.fullmatch(r"[^\W\d_]+(?:[ '-][^\W\d_]+)*", name):
            raise forms.ValidationError("The name can only contain letters (and spaces, hyphens or apostrophes between words).")
        if len(name) < 2:
            raise forms.ValidationError("Please enter the farmer's full name.")
        return name

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        digits = re.sub(r"\D", "", phone)
        if not re.fullmatch(r"[0-9+\-\s()]+", phone) or len(digits) < 7:
            raise forms.ValidationError("Enter a valid phone number with at least 7 digits.")
        return phone

    def clean_village(self):
        return self.cleaned_data["village"].strip()


class CropForm(forms.ModelForm):
    """Add a new produce type / update its unit and price."""

    class Meta:
        model = Crop
        fields = ["name", "category", "unit", "price_per_unit"]
        labels = {
            "name": "Crop name",
            "unit": "Unit of measurement",
        }
        help_texts = {
            "category": "Optional, e.g. Vegetable, Fruit, Ground provision.",
            "price_per_unit": "What the cooperative pays the farmer for one unit, e.g. 250 or 250.50.",
        }
        widgets = {
            # A plain text box (no up/down arrows); the server still checks it is a valid price
            "price_per_unit": forms.TextInput(attrs={"inputmode": "decimal"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_bootstrap(self)

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        # Business rule: no two crops with the same name, even with different capitals
        clash = Crop.objects.filter(name__iexact=name).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("A crop with this name already exists.")
        return name

    def clean_category(self):
        return self.cleaned_data["category"].strip()
