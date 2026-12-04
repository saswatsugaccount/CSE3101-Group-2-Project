"""Safe saving and deleting for deliveries and stock movements."""
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Crop


def _lock(crop_ids):
    # Stops two users changing the same crop's stock at the same moment.
    list(Crop.objects.select_for_update().filter(pk__in=crop_ids).order_by("pk"))


def _stock(crop_ids):
    return {crop: crop.available_stock() for crop in Crop.objects.filter(pk__in=crop_ids)}


def _check_stock(before):
    """Raising here cancels the whole change."""
    for crop, available in _stock([c.pk for c in before]).items():
        # Changes that improve an already negative balance are still allowed.
        if available < 0 and available < before[crop]:
            raise ValidationError(
                f"Not enough stock: this change would leave {crop.name} "
                f"short by {-available} {crop.get_unit_display()}.")


@transaction.atomic
def save_record(record):
    old = type(record).objects.filter(pk=record.pk).first() if record.pk else None
    crop_ids = {r.crop_id for r in (record, old) if r}
    _lock(crop_ids)
    before = _stock(crop_ids)
    # A delivery moved to another crop must take that crop's price.
    if old and old.crop_id != record.crop_id and hasattr(record, "unit_price"):
        record.unit_price = 0
    record.save()
    _check_stock(before)


@transaction.atomic
def delete_record(record):
    crop_ids = {record.crop_id}
    _lock(crop_ids)
    before = _stock(crop_ids)
    type(record).objects.get(pk=record.pk).delete()
    _check_stock(before)
