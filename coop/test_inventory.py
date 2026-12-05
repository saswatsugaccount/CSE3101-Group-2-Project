from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User

from .models import Crop, Delivery, Farmer, Sale, StockMovement


class InventoryTests(TestCase):
    def setUp(self):
        make = lambda name, role: User.objects.create_user(name, password="x", role=role)
        self.admin = make("admin1", "ADMIN")
        self.manager = make("manager1", "MANAGER")
        self.staff = make("staff1", "STAFF")
        self.staff2 = make("staff2", "STAFF")
        self.farmer_user = make("farmer1", "FARMER")
        self.mine = Farmer.objects.create(farmer_id="F1", name="Mine", phone="1", village="v",
                                          user=self.farmer_user)
        self.other = Farmer.objects.create(farmer_id="F2", name="Other", phone="2", village="v")
        self.rice = Crop.objects.create(name="Rice", price_per_unit=Decimal("10"))
        self.corn = Crop.objects.create(name="Corn", price_per_unit=Decimal("20"))
        self.delivery = Delivery.objects.create(farmer=self.mine, crop=self.rice, quantity=Decimal("100"),
                                                recorded_by=self.staff)
        self.client.force_login(self.staff)

    def delivery_post(self, pk=None, **changes):
        data = {"farmer": self.mine.pk, "crop": self.rice.pk, "quantity": "100",
                "delivery_date": timezone.localdate().isoformat(), **changes}
        url = reverse("delivery_edit", args=[pk]) if pk else reverse("delivery_add")
        return self.client.post(url, data)

    def movement_post(self, kind, qty, pk=None):
        data = {"crop": self.rice.pk, "movement_type": kind, "quantity": qty, "reason": "r",
                "movement_date": timezone.localdate().isoformat()}
        url = reverse("movement_edit", args=[pk]) if pk else reverse("movement_add")
        return self.client.post(url, data)

    def stock(self, crop=None):
        return (crop or self.rice).available_stock()

    def sell(self, qty):
        Sale.objects.create(crop=self.rice, quantity=Decimal(qty), unit_price=Decimal("15"))

    def test_record_delivery_linked_to_farmer(self):
        self.assertEqual(self.delivery_post(farmer=self.other.pk, quantity="5").status_code, 302)
        d = Delivery.objects.get(farmer=self.other)
        self.assertEqual((d.total_value, d.recorded_by), (Decimal("50.00"), self.staff))
        self.assertEqual(self.stock(), 105)

    def test_validation(self):
        tomorrow = (timezone.localdate() + timedelta(days=1)).isoformat()
        for bad in ({"quantity": "0.5"}, {"quantity": "-1"}, {"farmer": ""},
                    {"delivery_date": tomorrow}):
            self.assertEqual(self.delivery_post(**bad).status_code, 200, bad)
        self.assertEqual(Delivery.objects.count(), 1)

    def test_stock_calculation_and_limits(self):
        self.assertEqual(self.movement_post("OUT", "10").status_code, 302)
        self.assertEqual(self.movement_post("IN", "5").status_code, 302)
        self.sell(20)
        self.assertEqual(self.stock(), 75)
        self.assertContains(self.movement_post("OUT", "76"), "is in stock")
        self.assertEqual(self.stock(), 75)
        self.assertContains(self.client.get(reverse("stock_list")), "75.00")

    def test_reducing_or_deleting_sold_delivery_is_blocked(self):
        self.sell(80)
        self.assertContains(self.delivery_post(self.delivery.pk, quantity="50"), "Not enough stock")
        self.client.force_login(self.admin)
        response = self.client.post(reverse("delivery_delete", args=[self.delivery.pk]))
        self.assertContains(response, "Not enough stock")
        self.assertEqual(self.stock(), 20)

    def test_changing_in_to_out_cannot_go_negative(self):
        self.delivery.delete()
        self.movement_post("IN", "10")
        move = StockMovement.objects.get()
        self.assertContains(self.movement_post("OUT", "10", move.pk), "Not enough stock")
        self.assertEqual(self.stock(), 10)

    def test_changing_crop_updates_price(self):
        self.assertEqual(self.delivery_post(self.delivery.pk, crop=self.corn.pk).status_code, 302)
        self.delivery.refresh_from_db()
        self.assertEqual(self.delivery.total_value, Decimal("2000.00"))
        self.assertEqual((self.stock(), self.stock(self.corn)), (0, 100))

    def test_permissions(self):
        delete = reverse("delivery_delete", args=[self.delivery.pk])
        self.assertEqual(self.client.post(delete).status_code, 403)
        for user in (self.staff2, self.manager, self.farmer_user):
            self.client.force_login(user)
            self.assertEqual(self.delivery_post(self.delivery.pk).status_code, 403)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(delete).status_code, 200)
        self.assertTrue(Delivery.objects.exists())
        self.assertEqual(self.client.post(delete).status_code, 302)
        self.assertFalse(Delivery.objects.exists())

    def test_farmer_sees_only_own_deliveries(self):
        Delivery.objects.create(farmer=self.other, crop=self.corn, quantity=Decimal("77"))
        self.client.force_login(self.farmer_user)
        for query in ("", f"?farmer={self.other.pk}"):
            self.assertNotContains(self.client.get(reverse("delivery_list") + query), "77.00")
        self.assertEqual(self.client.get(reverse("stock_list")).status_code, 403)
        self.assertEqual(self.client.get(reverse("movement_list")).status_code, 403)

    def test_pages_load(self):
        self.client.force_login(self.admin)
        self.movement_post("IN", "2")
        move = StockMovement.objects.get()
        for name in ("home", "delivery_list", "delivery_add", "stock_list", "movement_list",
                     "movement_add"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)
        for name in ("movement_edit", "movement_delete"):
            self.assertEqual(self.client.get(reverse(name, args=[move.pk])).status_code, 200)
        self.client.logout()
        self.assertEqual(self.client.get(reverse("delivery_list")).status_code, 302)
