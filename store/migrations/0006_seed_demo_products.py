from django.db import migrations


PRODUCTS = [
    {
        'name': 'casual T-shirt',
        'price': '499.00',
        'category': 'fashion',
        'description': 'Comfortable casual t-shirt for everyday wear.',
        'image': 'products/tshirt.jpeg',
        'stock': 0,
    },
    {
        'name': 'Wireless Headphones',
        'price': '999.00',
        'category': 'Electronics',
        'description': 'Wireless headphones with clear sound and comfortable design.',
        'image': 'products/headphone.jpeg',
        'stock': 0,
    },
    {
        'name': 'Smart Watch',
        'price': '1499.00',
        'category': 'Electronics',
        'description': 'Smart watch with modern features and stylish design.',
        'image': 'products/watch.jpeg',
        'stock': 5,
    },
    {
        'name': 'Sports Shoes',
        'price': '1199.00',
        'category': 'Footwear',
        'description': 'Comfortable sports shoes for daily use and exercise.',
        'image': 'products/shoes.jpeg',
        'stock': 0,
    },
    {
        'name': 'Table Lamp',
        'price': '1299.00',
        'category': 'Home',
        'description': 'Stylish table lamp for home and bedroom use.',
        'image': 'products/lamp.jpeg',
        'stock': 5,
    },
    {
        'name': 'Face Cream',
        'price': '299.00',
        'category': 'Beauty',
        'description': 'Moisturizing face cream for soft and healthy-looking skin.',
        'image': 'products/face_cream.jpeg',
        'stock': 5,
    },
]


def seed_products(apps, schema_editor):
    Product = apps.get_model('store', 'Product')

    for data in PRODUCTS:
        Product.objects.using(schema_editor.connection.alias).get_or_create(
            name=data['name'],
            defaults=data,
        )


class Migration(migrations.Migration):
    dependencies = [
        ('store', '0005_order_status_product_is_available_product_stock'),
    ]

    operations = [
        migrations.RunPython(seed_products, migrations.RunPython.noop),
    ]
