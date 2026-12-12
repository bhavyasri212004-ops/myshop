# MyShop

MyShop is a beginner-friendly Django online shop demo. It includes a product catalogue, product detail pages, session-based shopping cart, demo checkout, and an order history page.

## Features

- Browse products with prices, descriptions, categories, and images.
- Search product names and categories, or filter by category.
- Open a product detail page and choose a quantity to add to the cart.
- Update quantities, remove items, or clear the session-based cart.
- Place a demo order with a name, 10-digit phone number, and delivery address.
- Review saved demo orders in the order history page.
- Manage products and orders through Django Admin.

> Checkout does not process payments. Orders are saved locally as demo records.

## Built with

- Python
- Django 6.1.2
- SQLite
- HTML and CSS

## Project structure

```text
myshop/
├── config/          # Django project settings and top-level URLs
├── store/           # Shop models, views, URLs, templates, and static files
├── media/products/  # Uploaded product images
├── db.sqlite3       # Local SQLite database
├── manage.py        # Django management command entry point
└── README.md
```

## Requirements

- Python installed on your computer
- A terminal opened in the folder containing `manage.py`

The project includes a Windows virtual environment in `venv/`. If you are using that environment, activate it before running Django commands.

## Run the project on Windows

Open PowerShell in the MyShop project folder (the folder containing `manage.py`) and run:

```powershell
.\venv\Scripts\Activate.ps1
python manage.py migrate
python manage.py runserver
```

Then open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

If PowerShell does not allow the activation script, you can run the virtual environment's Python directly instead:

```powershell
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py runserver
```

To leave the virtual environment when you are finished, run:

```powershell
deactivate
```

## Add or manage products

1. Create an administrator account:

   ```powershell
   python manage.py createsuperuser
   ```

2. Start the development server and open [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/).
3. Sign in and use the **Products** section to add products. Product records include a name, price, category, description, and optional image.
4. Open the home page to browse the products.

The `store` app registers both products and orders with Django Admin.

## Main pages

- `/` — product catalogue, search, and category filters
- `/cart/` — current shopping cart
- `/checkout/` — demo checkout
- `/order-history/` — saved demo orders
- `/admin/` — Django administration

## Notes

- The default database is SQLite in `db.sqlite3`.
- Django serves uploaded product media from the local `media/` folder during development.
- The included settings enable Django debug mode for local development. Do not deploy this configuration publicly as-is.
- No dependency lock or requirements file is included in the project root; Django and Pillow are installed in the included `venv/` environment.
