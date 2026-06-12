from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from inventory.models import Product, Profile, StockAudit

class Command(BaseCommand):
    help = 'Seed initial inventory data, users, and profiles'

    def handle(self, *args, **options):
        products = [
            ('Laptop', 'ELEC-001', 'Electronics', 1499.99, 35),
            ('Headphones', 'ELEC-002', 'Electronics', 199.99, 8),
            ('Monitor', 'ELEC-003', 'Electronics', 299.99, 18),
            ('Keyboard', 'ELEC-004', 'Electronics', 89.99, 6),
            ('Mouse', 'ELEC-005', 'Electronics', 49.99, 55),
            ('Django Book', 'BOOK-001', 'Books', 39.99, 12),
            ('Python Guide', 'BOOK-002', 'Books', 29.99, 4),
            ('Productivity Planner', 'BOOK-003', 'Books', 19.99, 22),
            ('Novel', 'BOOK-004', 'Books', 14.99, 9),
            ('Cookbook', 'BOOK-005', 'Books', 24.99, 16),
            ('T-Shirt', 'APP-001', 'Apparel', 19.99, 48),
            ('Jeans', 'APP-002', 'Apparel', 49.99, 33),
            ('Sneakers', 'APP-003', 'Apparel', 74.99, 11),
            ('Jacket', 'APP-004', 'Apparel', 129.99, 5),
            ('Watch', 'APP-005', 'Apparel', 199.99, 7),
        ]

        for name, sku, category, price, stock in products:
            Product.objects.update_or_create(
                sku=sku,
                defaults={'name': name, 'category': category, 'price': price, 'stock': stock},
            )

        superuser_data = {
            'username': 'admin',
            'email': 'admin@example.com',
            'password': 'AdminPass123!',
        }
        superuser, _ = User.objects.get_or_create(
            username=superuser_data['username'],
            defaults={'email': superuser_data['email'], 'is_staff': True, 'is_superuser': True},
        )
        superuser.email = superuser_data['email']
        superuser.is_staff = True
        superuser.is_superuser = True
        superuser.set_password(superuser_data['password'])
        superuser.save()

        electronics_data = {
            'username': 'electronics_staff',
            'email': 'electronics@example.com',
            'password': 'ElectroPass123!',
        }
        electronics_user, _ = User.objects.get_or_create(
            username=electronics_data['username'],
            defaults={'email': electronics_data['email'], 'is_staff': True},
        )
        electronics_user.email = electronics_data['email']
        electronics_user.is_staff = True
        electronics_user.set_password(electronics_data['password'])
        electronics_user.save()

        books_data = {
            'username': 'books_staff',
            'email': 'books@example.com',
            'password': 'BooksPass123!',
        }
        books_user, _ = User.objects.get_or_create(
            username=books_data['username'],
            defaults={'email': books_data['email'], 'is_staff': True},
        )
        books_user.email = books_data['email']
        books_user.is_staff = True
        books_user.set_password(books_data['password'])
        books_user.save()

        Profile.objects.update_or_create(user=electronics_user, defaults={'managed_category': 'Electronics'})
        Profile.objects.update_or_create(user=books_user, defaults={'managed_category': 'Books'})

        self.stdout.write(self.style.SUCCESS('Seeded inventory products, users, and profiles.'))
