from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render

from . import inventory_permissions as perm
from .inventory_forms import DeliveryFilterForm, DeliveryForm, MovementForm
from .inventory_services import delete_record, save_record
from .models import ZERO, Crop, Delivery, StockMovement

KINDS = {
    "delivery": (Delivery, DeliveryForm, "delivery_list", "delivery"),
    "movement": (StockMovement, MovementForm, "movement_list", "stock movement"),
}


def _page(request, records):
    page = Paginator(records, 25).get_page(request.GET.get("page"))
    for record in page:
        record.editable = perm.can_edit(request.user, record)
    return page


def _flags(user):
    role = perm.role_of(user)
    return {"can_add": role in perm.RECORDERS, "can_delete": role == perm.Role.ADMIN,
            "is_farmer": role == perm.Role.FARMER}


@perm.role_required(*perm.EVERYONE)
def delivery_list(request):
    flags = _flags(request.user)
    deliveries = Delivery.objects.select_related("farmer", "crop")
    if flags["is_farmer"]:
        deliveries = deliveries.filter(farmer__user=request.user)
    form = DeliveryFilterForm(request.GET or None)
    if form.is_valid():
        lookups = {"farmer": "farmer", "crop": "crop",
                   "start": "delivery_date__gte", "end": "delivery_date__lte"}
        deliveries = deliveries.filter(
            **{lookups[k]: v for k, v in form.cleaned_data.items() if v})
    elif form.is_bound:
        deliveries = deliveries.none()
    if flags["is_farmer"]:
        del form.fields["farmer"]
    query = request.GET.copy()
    query.pop("page", None)
    return render(request, "coop/inventory/delivery_list.html",
                  {"form": form, "page": _page(request, deliveries),
                   "query": query.urlencode(), **flags})


@perm.role_required(*perm.OFFICE)
def stock_list(request):
    def total(queryset):
        return queryset.aggregate(t=Sum("quantity"))["t"] or ZERO

    rows = [{
        "crop": crop,
        "delivered": total(crop.deliveries),
        "added": total(crop.stock_movements.filter(movement_type="IN")),
        "removed": total(crop.stock_movements.filter(movement_type="OUT")),
        "sold": total(crop.sales),
        "available": crop.available_stock(),
    } for crop in Crop.objects.all()]
    return render(request, "coop/inventory/stock_list.html", {"rows": rows})


@perm.role_required(*perm.OFFICE)
def movement_list(request):
    movements = StockMovement.objects.select_related("crop")
    return render(request, "coop/inventory/movement_list.html",
                  {"page": _page(request, movements), **_flags(request.user)})


@perm.role_required(*perm.RECORDERS)
def record_form(request, kind, pk=None):
    model, form_class, list_url, label = KINDS[kind]
    instance = get_object_or_404(model, pk=pk) if pk else model(recorded_by=request.user)
    if pk and not perm.can_edit(request.user, instance):
        raise PermissionDenied
    form = form_class(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        try:
            save_record(form.save(commit=False))
        except ValidationError as error:
            form.add_error(None, error)
        else:
            messages.success(request, f"The {label} was saved.")
            return redirect(list_url)
    return render(request, "coop/inventory/record_form.html", {
        "form": form, "title": f"{'Edit' if pk else 'Record'} {label}", "list_url": list_url})


@perm.role_required(perm.Role.ADMIN)
def record_delete(request, kind, pk):
    model, _, list_url, label = KINDS[kind]
    record = get_object_or_404(model, pk=pk)
    error = None
    if request.method == "POST":
        try:
            delete_record(record)
        except ValidationError as exc:
            error = exc.messages[0]
        else:
            messages.success(request, f"The {label} was deleted.")
            return redirect(list_url)
    return render(request, "coop/inventory/confirm_delete.html",
                  {"record": record, "label": label, "list_url": list_url, "error": error})
