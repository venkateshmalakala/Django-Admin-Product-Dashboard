from django.contrib.admin.sites import AdminSite
from django.contrib.auth.models import User
from django.test import RequestFactory, TestCase

from inventory.admin import ProductAdmin
from inventory.models import Product, Profile

class ProductAdminPermissionTest(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.site = AdminSite()
        self.product_admin = ProductAdmin(Product, self.site)
        self.superuser = User.objects.create_superuser('superuser', 'super@test.com', 'password')
        self.staff_user = User.objects.create_user('staffuser', 'staff@test.com', 'password', is_staff=True)
        Profile.objects.create(user=self.staff_user, managed_category='Electronics')
        self.product_electronics = Product.objects.create(name='Laptop', sku='ELEC-001', category='Electronics', price=1200, stock=25)
        self.product_books = Product.objects.create(name='Django Book', sku='BOOK-001', category='Books', price=50, stock=30)

    def test_staff_user_can_change_product_in_category(self):
        request = self.factory.get('/')
        request.user = self.staff_user
        self.assertTrue(self.product_admin.has_change_permission(request, self.product_electronics))

    def test_staff_user_cannot_change_product_out_of_category(self):
        request = self.factory.get('/')
        request.user = self.staff_user
        self.assertFalse(self.product_admin.has_change_permission(request, self.product_books))

    def test_superuser_can_change_any_product(self):
        request = self.factory.get('/')
        request.user = self.superuser
        self.assertTrue(self.product_admin.has_change_permission(request, self.product_books))
