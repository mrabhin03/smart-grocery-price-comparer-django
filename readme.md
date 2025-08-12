# Smart Grocery Price Comparer (Django)

A **smart, Django-powered web app** to help you compare grocery prices across multiple markets and make smarter purchasing decisions.

---

##  Features

- **Compare Prices**: View grocery products from various markets and sort them by cost.
- **Basket Tracking**: Add items to your basket and calculate total costs per market.
- **Coupons & Discounts**: Manage discount codes and apply them to see final pricing.
- **User Authentication**: Secure login for customers and market admins.
- **Responsive UI**: Clean and mobile-friendly interface for a smooth user experience.

---

##  Tech Stack

| Component         | Technology / Purpose             |
|------------------|----------------------------------|
| Backend          | Django (views, models, sessions) |
| Frontend         | Django Templates, HTML, CSS, JS  |
| Database         | SQLite (default for local dev)   |
| Scripting        | Python scripts for data loading  |

---

##  Getting Started

1. **Clone the repository**
   ```bash
   git clone https://github.com/mrabhin03/smart-grocery-price-comparer-django.git
   cd smart-grocery-price-comparer-django 
   ```

2. **Apply migrations**

   ```bash
   python manage.py migrate
   ```

3. **Create a superuser**

   ```bash
   python manage.py createsuperuser
   ```

4. **Run the development server**

   ```bash
   python manage.py runserver
   ```

5. **Visit the app**

   * Open `http://127.0.0.1:8000/` to explore the front-end
   * Use `http://127.0.0.1:8000/admin/` for the admin panel

---

## Folder Structure

```
├── accounts/       # User authentication logic
├── basket/         # Basket and cart management
├── products/       # Product listing & pricing logic
├── scripts/        # Utility scripts (e.g., price loaders)
├── templates/      # HTML templates for UI
└── assets/         # CSS, JS, and static files
```



## License

This project is open-source. Feel free to adapt it for education or extend it with new features.
