from django.urls import path

from . import inventory_views as views

urlpatterns = [
    path("deliveries/", views.delivery_list, name="delivery_list"),
    path("inventory/", views.stock_list, name="stock_list"),
    path("inventory/movements/", views.movement_list, name="movement_list"),
]

for prefix, kind in (("deliveries", "delivery"), ("inventory/movements", "movement")):
    extra = {"kind": kind}
    urlpatterns += [
        path(f"{prefix}/add/", views.record_form, extra, name=f"{kind}_add"),
        path(f"{prefix}/<int:pk>/edit/", views.record_form, extra, name=f"{kind}_edit"),
        path(f"{prefix}/<int:pk>/delete/", views.record_delete, extra, name=f"{kind}_delete"),
    ]
