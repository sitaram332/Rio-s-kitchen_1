# Rio's Kitchen — Online Restaurant Website

A responsive Flask restaurant site with separate customer/admin roles, a full sample Andhra and multi-cuisine menu, cart and checkout, order tracking, and table reservations.

## Run locally
1. Install Python 3.10+.
2. In this folder run `python -m venv .venv` and activate it.
3. Run `pip install -r requirements.txt`.
4. Run `python app.py` and open http://127.0.0.1:5000.
5. Local data is stored in `rios_kitchen.db` (created automatically).

## Demo admin login
- Email: `admin@rioskitchen.com`
- Password: `RioAdmin@123`

Customers can create their own accounts from **Sign up**. Set `ADMIN_PASSWORD` before first database initialization to choose a different initial admin password. Change the demo password before public launch.

## Features
- Separate admin and customer login; customer self-registration and hashed passwords.
- 34 sample menu items across starters, biryani, meals, curries, rice/noodles, breads, sides, desserts and drinks.
- Shopping cart, delivery checkout and customer order history.
- Order status tracking: Received → Confirmed → Preparing → Ready for Pickup → Out for Delivery → Delivered (admin can also cancel).
- Table booking with date, time, guest count, phone and special requests.
- Customer reservation history and admin confirmation/rejection/completion controls.
- Admin overview with customer count, order count, reservation count and sales total.

## Deploy to Vercel
This project includes `vercel.json` and `api/index.py`. Configure a hosted PostgreSQL database (Supabase is one option), then add these Vercel environment variables:
- `DATABASE_URL`: PostgreSQL connection string (keep private).
- `SECRET_KEY`: long random secret value.
- `ADMIN_PASSWORD`: secure admin password (only applies when the admin account is first created).

Set the Vercel project Root Directory to `rios_kitchen` if deploying from a parent folder. Redeploy after setting environment variables. Vercel's filesystem is ephemeral; do not use SQLite for production. The included sample menu is defined in `app.py`; photos load from Unsplash and require internet access.

## Notes
- Checkout currently records cash/manual delivery orders; no payment gateway is connected.
- Table reservations are requests until an admin confirms them.
- This is a starter menu and sample prices; update items/prices, delivery policies, contact details and business address before launch.
