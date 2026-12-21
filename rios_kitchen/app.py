from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime
import os, sqlite3

app=Flask(__name__)
app.secret_key=os.environ.get('SECRET_KEY','change-this-secret-before-deployment')
DATABASE_URL=os.environ.get('DATABASE_URL') or os.environ.get('POSTGRES_URL')
if os.environ.get('VERCEL') and not DATABASE_URL: raise RuntimeError('Set DATABASE_URL to a hosted PostgreSQL connection string in Vercel.')
DB=os.path.join(os.path.dirname(__file__),'rios_kitchen.db'); _ready=False
class SQLiteConnection:
 def __init__(self,p): self.c=sqlite3.connect(p,timeout=20); self.c.row_factory=sqlite3.Row
 def execute(self,q,p=()): return self.c.execute(q.replace('%s','?'),p)
 def __enter__(self): return self
 def __exit__(self,*a): self.c.commit() if a[0] is None else None; self.c.close()
def db():
 if DATABASE_URL:
  import psycopg
  from psycopg.rows import dict_row
  return psycopg.connect(DATABASE_URL,row_factory=dict_row,sslmode='require')
 return SQLiteConnection(DB)
MENU=[
(1,'Andhra Chicken Fry','Starters',249,'Spicy country-style chicken tossed with roasted masala.','https://images.unsplash.com/photo-1604908176997-125f25cc6f3d?w=900'),
(2,'Chicken 65','Starters',229,'Crispy, fiery chicken bites with curry leaves.','https://images.unsplash.com/photo-1606755962773-d324e0a13086?w=900'),
(3,'Apollo Fish','Starters',279,'Crisp fish tossed in a tangy Andhra seasoning.','https://images.unsplash.com/photo-1510130387422-82bed34b37e1?w=900'),
(4,'Paneer 65','Starters',199,'Golden paneer bites with chilli and herbs.','https://images.unsplash.com/photo-1567188040759-fb8a883dc6d8?w=900'),
(5,'Gobi Manchurian','Starters',179,'Crispy cauliflower in a spicy Indo-Chinese glaze.','https://images.unsplash.com/photo-1626132647523-66f5bf380027?w=900'),
(6,'Veg Spring Rolls','Starters',169,'Crunchy rolls filled with seasoned vegetables.','https://images.unsplash.com/photo-1544025162-d76694265947?w=900'),
(7,'Chicken Biryani','Biryani',269,'Aromatic dum biryani with tender chicken.','https://images.unsplash.com/photo-1563379091339-03246963d96c?w=900'),
(8,'Chicken Fry Piece Biryani','Biryani',299,'Andhra-style biryani topped with spicy fried chicken.','https://images.unsplash.com/photo-1589302168068-964664d93dc0?w=900'),
(9,'Mutton Biryani','Biryani',349,'Slow-cooked mutton layered with fragrant rice.','https://images.unsplash.com/photo-1633945274405-b6c8069047b0?w=900'),
(10,'Veg Biryani','Biryani',219,'Basmati rice cooked with vegetables and whole spices.','https://images.unsplash.com/photo-1596797038530-2c107229654b?w=900'),
(11,'Egg Biryani','Biryani',229,'Spiced rice served with masala eggs.','https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=900'),
(12,'Prawns Biryani','Biryani',369,'Coastal-style prawns and fragrant masala rice.','https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=900'),
(13,'Andhra Veg Meals','Meals',179,'Rice, pappu, sambar, curry, rasam and sides.','https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=900'),
(14,'Andhra Chicken Meals','Meals',299,'Traditional meal with chicken curry and accompaniments.','https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=900'),
(15,'Special Mutton Meals','Meals',349,'A hearty Andhra meal with mutton curry.','https://images.unsplash.com/photo-1545247181-516773cae754?w=900'),
(16,'Country Chicken Curry','Curries',329,'Country chicken simmered in a bold house masala.','https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=900'),
(17,'Gongura Mutton','Curries',379,'Tender mutton cooked with tangy gongura leaves.','https://images.unsplash.com/photo-1545247181-516773cae754?w=900'),
(18,'Natukodi Pulusu','Curries',359,'Traditional country chicken curry with tamarind.','https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=900'),
(19,'Dal Tadka','Curries',159,'Comforting yellow lentils tempered with spices.','https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=900'),
(20,'Butter Chicken','Curries',289,'Chicken in a creamy tomato and butter gravy.','https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=900'),
(21,'Chicken Fried Rice','Rice & Noodles',219,'Wok-tossed rice with chicken and vegetables.','https://images.unsplash.com/photo-1603133872878-684f208fb84b?w=900'),
(22,'Veg Fried Rice','Rice & Noodles',179,'Wok-tossed rice with fresh vegetables.','https://images.unsplash.com/photo-1603133872878-684f208fb84b?w=900'),
(23,'Chicken Noodles','Rice & Noodles',219,'Street-style noodles tossed with chicken.','https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=900'),
(24,'Veg Noodles','Rice & Noodles',179,'Noodles tossed with vegetables and sauces.','https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=900'),
(25,'Tandoori Roti','Breads',35,'Whole-wheat flatbread from the tandoor.','https://images.unsplash.com/photo-1601050690597-df0568f70950?w=900'),
(26,'Butter Naan','Breads',55,'Soft leavened bread brushed with butter.','https://images.unsplash.com/photo-1601050690597-df0568f70950?w=900'),
(27,'Plain Rice','Sides',99,'Steamed fluffy rice.','https://images.unsplash.com/photo-1516684732162-798a0062be99?w=900'),
(28,'Curd Rice','Sides',119,'Cooling rice mixed with creamy curd and tempering.','https://images.unsplash.com/photo-1516684732162-798a0062be99?w=900'),
(29,'Gulab Jamun','Desserts',99,'Soft milk-solid dumplings in rose syrup.','https://images.unsplash.com/photo-1666190092159-3a9c8f2b0b15?w=900'),
(30,'Double Ka Meetha','Desserts',129,'Hyderabadi bread pudding with nuts.','https://images.unsplash.com/photo-1605197161470-5d6c7c6a1f5b?w=900'),
(31,'Mango Lassi','Drinks',99,'Chilled yogurt blended with mango.','https://images.unsplash.com/photo-1570197788417-0e82375c9371?w=900'),
(32,'Sweet Lassi','Drinks',79,'Classic chilled sweet yogurt drink.','https://images.unsplash.com/photo-1570197788417-0e82375c9371?w=900'),
(33,'Fresh Lime Soda','Drinks',69,'Refreshing lime soda, sweet or salted.','https://images.unsplash.com/photo-1513558161293-cdaf765edfd47?w=900'),
(34,'Soft Drink','Drinks',49,'Chilled bottled soft drink.','https://images.unsplash.com/photo-1544145945-f90425340c7e?w=900')]
MENU=[dict(id=i,name=n,category=c,price=p,desc=d,image=im) for i,n,c,p,d,im in MENU]
STATUSES=['Received','Confirmed','Preparing','Ready for Pickup','Out for Delivery','Delivered','Cancelled']
def init_db():
 global _ready
 if _ready:return
 pg=bool(DATABASE_URL)
 with db() as c:
  if pg:
   c.execute("CREATE TABLE IF NOT EXISTS users(id BIGSERIAL PRIMARY KEY,name TEXT NOT NULL,email TEXT UNIQUE NOT NULL,password TEXT NOT NULL,role TEXT NOT NULL DEFAULT 'customer')")
   c.execute("CREATE TABLE IF NOT EXISTS orders(id BIGSERIAL PRIMARY KEY,user_id BIGINT NOT NULL,customer_name TEXT NOT NULL,items TEXT NOT NULL,total INTEGER NOT NULL,address TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'Received',created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
   c.execute("CREATE TABLE IF NOT EXISTS bookings(id BIGSERIAL PRIMARY KEY,user_id BIGINT NOT NULL,customer_name TEXT NOT NULL,phone TEXT NOT NULL,booking_date TEXT NOT NULL,booking_time TEXT NOT NULL,guests INTEGER NOT NULL,notes TEXT DEFAULT '',status TEXT NOT NULL DEFAULT 'Pending',created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
  else:
   c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,email TEXT UNIQUE NOT NULL,password TEXT NOT NULL,role TEXT NOT NULL DEFAULT 'customer')")
   c.execute("CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL,customer_name TEXT NOT NULL,items TEXT NOT NULL,total INTEGER NOT NULL,address TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'Received',created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
   c.execute("CREATE TABLE IF NOT EXISTS bookings(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL,customer_name TEXT NOT NULL,phone TEXT NOT NULL,booking_date TEXT NOT NULL,booking_time TEXT NOT NULL,guests INTEGER NOT NULL,notes TEXT DEFAULT '',status TEXT NOT NULL DEFAULT 'Pending',created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
  if not c.execute('SELECT id FROM users WHERE email=%s',('admin@rioskitchen.com',)).fetchone(): c.execute('INSERT INTO users(name,email,password,role) VALUES(%s,%s,%s,%s)',("Rio's Kitchen Admin",'admin@rioskitchen.com',generate_password_hash(os.environ.get('ADMIN_PASSWORD','RioAdmin@123')),'admin'))
 _ready=True
@app.before_request
def ready():init_db()
def login_required(role=None):
 def deco(fn):
  @wraps(fn)
  def inner(*a,**k):
   if not session.get('user_id'):flash('Please log in first.','error');return redirect(url_for('login'))
   if role and session.get('role')!=role:flash('You do not have access to that page.','error');return redirect(url_for('home'))
   return fn(*a,**k)
  return inner
 return deco
@app.context_processor
def common():return {'cart_count':sum(session.get('cart',{}).values()),'current_user':session.get('name'),'role':session.get('role')}
@app.route('/')
def home():return render_template('index.html',menu=MENU[:6])
@app.route('/menu')
def menu():return render_template('menu.html',menu=MENU,categories=['All']+list(dict.fromkeys(x['category'] for x in MENU)))
@app.route('/register',methods=['GET','POST'])
def register():
 if request.method=='POST':
  name=request.form.get('name','').strip();email=request.form.get('email','').lower().strip();pw=request.form.get('password','')
  if not name or not email or len(pw)<8:flash('Enter your name, email and a password of at least 8 characters.','error')
  else:
   try:
    with db() as c:c.execute("INSERT INTO users(name,email,password,role) VALUES(%s,%s,%s,'customer')",(name,email,generate_password_hash(pw)))
    flash('Account created. Please sign in.','success');return redirect(url_for('login'))
   except Exception:flash('That email may already be registered.','error')
 return render_template('auth.html',mode='register')
@app.route('/login',methods=['GET','POST'])
def login():
 if request.method=='POST':
  with db() as c:u=c.execute('SELECT * FROM users WHERE email=%s',(request.form.get('email','').lower().strip(),)).fetchone()
  if u and check_password_hash(u['password'],request.form.get('password','')):
   session.clear();session.update(user_id=u['id'],name=u['name'],role=u['role'],cart={});return redirect(url_for('admin') if u['role']=='admin' else url_for('home'))
  flash('Incorrect email or password.','error')
 return render_template('auth.html',mode='login')
@app.route('/logout')
def logout():session.clear();return redirect(url_for('home'))
@app.route('/add/<int:item_id>',methods=['POST'])
def add(item_id):
 if any(x['id']==item_id for x in MENU):
  cart=session.get('cart',{});cart[str(item_id)]=cart.get(str(item_id),0)+1;session['cart']=cart;flash('Added to your cart.','success')
 return redirect(request.referrer or url_for('menu'))
@app.route('/cart')
def cart():
 items=[];total=0
 for x in MENU:
  q=session.get('cart',{}).get(str(x['id']),0)
  if q:items.append({**x,'qty':q,'subtotal':q*x['price']});total+=q*x['price']
 return render_template('cart.html',items=items,total=total)
@app.route('/update-cart',methods=['POST'])
def update_cart():
 cart={}
 for k,v in request.form.items():
  try:q=max(0,min(20,int(v)));cart[k]=q if q else 0
  except ValueError:pass
 session['cart']={k:v for k,v in cart.items() if v};return redirect(url_for('cart'))
@app.route('/checkout',methods=['GET','POST'])
@login_required('customer')
def checkout():
 items=[];total=0
 for x in MENU:
  q=session.get('cart',{}).get(str(x['id']),0)
  if q:items.append(f"{x['name']} x {q}");total+=q*x['price']
 if not items:flash('Your cart is empty.','error');return redirect(url_for('menu'))
 if request.method=='POST':
  addr=request.form.get('address','').strip()
  if addr:
   with db() as c:c.execute('INSERT INTO orders(user_id,customer_name,items,total,address) VALUES(%s,%s,%s,%s,%s)',(session['user_id'],session['name'],', '.join(items),total,addr))
   session['cart']={};flash('Order placed! Track its progress in My Orders.','success');return redirect(url_for('my_orders'))
  flash('Please enter a delivery address.','error')
 return render_template('checkout.html',items=items,total=total)
@app.route('/my-orders')
@login_required('customer')
def my_orders():
 with db() as c:orders=c.execute('SELECT * FROM orders WHERE user_id=%s ORDER BY id DESC',(session['user_id'],)).fetchall()
 return render_template('orders.html',orders=orders)
@app.route('/book-table',methods=['GET','POST'])
@login_required('customer')
def book_table():
 if request.method=='POST':
  date=request.form.get('date','');time=request.form.get('time','');phone=request.form.get('phone','').strip();guests=request.form.get('guests','2')
  try:g=max(1,min(20,int(guests)))
  except ValueError:g=0
  if not date or not time or not phone or not g:flash('Please complete all required booking details.','error')
  elif date<datetime.now().strftime('%Y-%m-%d'):flash('Please choose a future date.','error')
  else:
   with db() as c:c.execute('INSERT INTO bookings(user_id,customer_name,phone,booking_date,booking_time,guests,notes) VALUES(%s,%s,%s,%s,%s,%s,%s)',(session['user_id'],session['name'],phone,date,time,g,request.form.get('notes','').strip()))
   flash('Table request submitted. The restaurant will confirm it shortly.','success');return redirect(url_for('my_bookings'))
 return render_template('booking.html')
@app.route('/my-bookings')
@login_required('customer')
def my_bookings():
 with db() as c:bookings=c.execute('SELECT * FROM bookings WHERE user_id=%s ORDER BY id DESC',(session['user_id'],)).fetchall()
 return render_template('bookings.html',bookings=bookings)
@app.route('/admin')
@login_required('admin')
def admin():
 with db() as c:
  orders=c.execute('SELECT * FROM orders ORDER BY id DESC').fetchall();bookings=c.execute('SELECT * FROM bookings ORDER BY id DESC').fetchall();customers=c.execute("SELECT COUNT(*) n FROM users WHERE role='customer'").fetchone()['n']
 return render_template('admin.html',orders=orders,bookings=bookings,customers=customers,revenue=sum(o['total'] for o in orders if o['status']!='Cancelled'),statuses=STATUSES)
@app.route('/admin/order/<int:oid>',methods=['POST'])
@login_required('admin')
def order_status(oid):
 s=request.form.get('status')
 if s in STATUSES:
  with db() as c:c.execute('UPDATE orders SET status=%s WHERE id=%s',(s,oid))
 return redirect(url_for('admin')+'#orders')
@app.route('/admin/booking/<int:bid>',methods=['POST'])
@login_required('admin')
def booking_status(bid):
 s=request.form.get('status')
 if s in ['Pending','Confirmed','Rejected','Completed']:
  with db() as c:c.execute('UPDATE bookings SET status=%s WHERE id=%s',(s,bid))
 return redirect(url_for('admin')+'#bookings')
if __name__=='__main__':app.run(debug=True)
