"""Views for Farmer and Produce Management (Jon Ramsingh).

Which users can do what (checked on the server side):
  Farmers
    - Admin, Manager, Staff: view the farmer list and details, register farmers
    - Admin, Manager: edit any farmer, deactivate/reactivate, delete
    - Staff: edit, deactivate/reactivate only farmers they registered; cannot delete
    - Farmer: view only their own linked record
  Crops (produce types))
    - Admin, Manager, Staff: view crops
    - Admin, Manager: add, edit, deactivate/reactivate, delete
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import ProtectedError, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .farmer_forms import CropForm, FarmerForm
from .models import ZERO, Crop, Farmer
from .views import has_role, require_role

STAFF_ROLES = ("ADMIN", "MANAGER", "STAFF")   #view farmers and crops, register farmers
MANAGE_ROLES = ("ADMIN", "MANAGER")           # edit any farmer, delete, manage crops


def can_edit_farmer(user, farmer):
    """Business rule: staff can only edit farmers they registered themselves."""
    if has_role(user, *MANAGE_ROLES):
        return True
    return has_role(user, "STAFF") and farmer.registered_by_id == user.id


# ---------- FARMERS ---------- - 

@require_role(*STAFF_ROLES)
def farmer_list(request):
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "active")
    farmers = Farmer.objects.all()
    if status == "active":
        farmers = farmers.filter(is_active=True)
    elif status == "inactive":
        farmers = farmers.filter(is_active=False)
    if query:
        farmers = farmers.filter(
            Q(farmer_id__icontains=query) | Q(name__icontains=query)
            | Q(village__icontains=query) | Q(phone__icontains=query)
        )
    return render(request, "coop/farmer_list.html", {"farmers": farmers, "query": query, "status": status})


@login_required
def farmer_detail(request, pk):
    farmer = get_object_or_404(Farmer.objects.select_related("user", "registered_by"), pk=pk)
    # Farmers only see their own record
    is_own_record = farmer.user_id is not None and farmer.user_id == request.user.id
    if not (has_role(request.user, *STAFF_ROLES) or is_own_record):
        raise PermissionDenied
    deliveries = farmer.deliveries.select_related("crop")
    totals = deliveries.aggregate(value=Sum("total_value"))
    return render(request, "coop/farmer_detail.html", {
        "farmer": farmer,
        "deliveries": deliveries,
        "total_value": totals["value"] or ZERO,
        "can_edit": can_edit_farmer(request.user, farmer),
        "can_delete": has_role(request.user, *MANAGE_ROLES),
        "is_own_record": is_own_record,
    })


@login_required
def my_farmer_record(request):
    """Farmers jump straight to their own record."""
    farmer = Farmer.objects.filter(user=request.user).first()
    if farmer is None:
        messages.info(request, "Your login is not linked to a farmer record yet. "
                               "Please ask the cooperative staff to link it.")
        return redirect("home")
    return redirect("farmer_detail", pk=farmer.pk)


@require_role(*STAFF_ROLES)
def farmer_create(request):
    form = FarmerForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        farmer = form.save(commit=False)
        farmer.registered_by = request.user
        farmer.save()
        messages.success(request, f"Farmer {farmer.name} ({farmer.farmer_id}) registered.")
        return redirect("farmer_detail", pk=farmer.pk)
    return render(request, "coop/farmer_form.html", {"form": form, "title": "Register a farmer"})


@require_role(*STAFF_ROLES)
def farmer_update(request, pk):
    farmer = get_object_or_404(Farmer, pk=pk)
    if not can_edit_farmer(request.user, farmer):
        raise PermissionDenied
    form = FarmerForm(request.POST or None, instance=farmer)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Farmer details updated.")
        return redirect("farmer_detail", pk=farmer.pk)
    return render(request, "coop/farmer_form.html", {"form": form, "title": "Update farmer", "farmer": farmer})


@require_POST
@require_role(*STAFF_ROLES)
def farmer_toggle_active(request, pk):
    farmer = get_object_or_404(Farmer, pk=pk)
    if not can_edit_farmer(request.user, farmer):
        raise PermissionDenied
    farmer.is_active = not farmer.is_active
    farmer.save(update_fields=["is_active"])
    state = "reactivated" if farmer.is_active else "deactivated"
    messages.success(request, f"Farmer {farmer.name} {state}.")
    return redirect("farmer_detail", pk=farmer.pk)


@require_role(*MANAGE_ROLES)
def farmer_delete(request, pk):
    farmer = get_object_or_404(Farmer, pk=pk)
    if request.method == "POST":
        try:
            farmer.delete()
        except ProtectedError:
            # Business rule: a farmer with deliveries cannot be deleted
            messages.error(request, "This farmer has deliveries recorded, so they cannot be deleted. "
                                    "Deactivate the farmer instead.")
            return redirect("farmer_detail", pk=farmer.pk)
        messages.success(request, "Farmer deleted.")
        return redirect("farmer_list")
    # GET shows the "Are you sure?" page
    has_deliveries = farmer.deliveries.exists()
    return render(request, "coop/farmer_confirm_delete.html", {"farmer": farmer, "has_deliveries": has_deliveries})


# ---------- CROPS ((PRODUCE TYPES) ----------

@require_role(*STAFF_ROLES)
def crop_list(request):
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "active")
    crops = Crop.objects.all()
    if status == "active":
        crops = crops.filter(is_active=True)
    elif status == "inactive":
        crops = crops.filter(is_active=False)
    if query:
        crops = crops.filter(Q(name__icontains=query) | Q(category__icontains=query))
    return render(request, "coop/crop_list.html", {
        "crops": crops, "query": query, "status": status,
        "can_manage": has_role(request.user, *MANAGE_ROLES),
    })


@require_role(*STAFF_ROLES)
def crop_detail(request, pk):
    crop = get_object_or_404(Crop, pk=pk)
    return render(request, "coop/crop_detail.html", {
        "crop": crop,
        "available": crop.available_stock(),
        "delivery_count": crop.deliveries.count(),
        "sale_count": crop.sales.count(),
        "can_manage": has_role(request.user, *MANAGE_ROLES),
    })


@require_role(*MANAGE_ROLES)
def crop_create(request):
    form = CropForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        crop = form.save()
        messages.success(request, f"Crop {crop.name} added.")
        return redirect("crop_detail", pk=crop.pk)
    return render(request, "coop/crop_form.html", {"form": form, "title": "Add a crop"})


@require_role(*MANAGE_ROLES)
def crop_update(request, pk):
    crop = get_object_or_404(Crop, pk=pk)
    form = CropForm(request.POST or None, instance=crop)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Crop updated. New deliveries will use the new price.")
        return redirect("crop_detail", pk=crop.pk)
    return render(request, "coop/crop_form.html", {"form": form, "title": "Update crop", "crop": crop})


@require_POST
@require_role(*MANAGE_ROLES)
def crop_toggle_active(request, pk):
    crop = get_object_or_404(Crop, pk=pk)
    crop.is_active = not crop.is_active
    crop.save(update_fields=["is_active"])
    state = "reactivated" if crop.is_active else "deactivated"
    messages.success(request, f"Crop {crop.name} {state}.")
    return redirect("crop_detail", pk=crop.pk)


@require_role(*MANAGE_ROLES)
def crop_delete(request, pk):
    crop = get_object_or_404(Crop, pk=pk)
    if request.method == "POST":
        try:
            crop.delete()
        except ProtectedError:
            # Business rule:  crop used in deliveries, sales or stock records cannot be deleted
            messages.error(request, "This crop is used in deliveries, sales or stock records, "
                                    "so it cannot be deleted. Deactivate it instead.")
            return redirect("crop_detail", pk=crop.pk)
        messages.success(request, "Crop deleted.")
        return redirect("crop_list")
    in_use = crop.deliveries.exists() or crop.sales.exists() or crop.stock_movements.exists()
    return render(request, "coop/crop_confirm_delete.html", {"crop": crop, "in_use": in_use})
