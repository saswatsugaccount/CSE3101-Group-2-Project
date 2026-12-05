from django.urls import include, path

from . import farmer_views, views

urlpatterns = [
    path("", views.home, name="home"),

    # Sales
    path("sales/", views.sale_list, name="sale_list"),
    path("sales/new/", views.sale_create, name="sale_create"),
    path("sales/<int:pk>/", views.sale_detail, name="sale_detail"),
    path("sales/<int:pk>/edit/", views.sale_update, name="sale_update"),
    path("sales/<int:pk>/delete/", views.sale_delete, name="sale_delete"),

    # Farmers
    path("farmers/", farmer_views.farmer_list, name="farmer_list"),
    path("farmers/new/", farmer_views.farmer_create, name="farmer_create"),
    path("farmers/me/", farmer_views.my_farmer_record, name="my_farmer_record"),
    path("farmers/<int:pk>/", farmer_views.farmer_detail, name="farmer_detail"),
    path("farmers/<int:pk>/edit/", farmer_views.farmer_update, name="farmer_update"),
    path("farmers/<int:pk>/status/", farmer_views.farmer_toggle_active, name="farmer_toggle_active"),
    path("farmers/<int:pk>/delete/", farmer_views.farmer_delete, name="farmer_delete"),

    # Crops
    path("crops/", farmer_views.crop_list, name="crop_list"),
    path("crops/new/", farmer_views.crop_create, name="crop_create"),
    path("crops/<int:pk>/", farmer_views.crop_detail, name="crop_detail"),
    path("crops/<int:pk>/edit/", farmer_views.crop_update, name="crop_update"),
    path("crops/<int:pk>/status/", farmer_views.crop_toggle_active, name="crop_toggle_active"),
    path("crops/<int:pk>/delete/", farmer_views.crop_delete, name="crop_delete"),

    # Reports
    path("reports/monthly/", views.report_monthly, name="report_monthly"),
    path("reports/farmers/", views.report_farmer, name="report_farmer"),
    path("reports/stock/", views.report_stock, name="report_stock"),

    # Deliveries and inventory
    path("", include("coop.inventory_urls")),
]
