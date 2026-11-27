from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, abort
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, os, secrets, string, hashlib
from functools import wraps
from datetime import datetime

BASE=os.path.dirname(os.path.abspath(__file__))
DB_PATH=os.path.join(BASE,'instance','crafttrace.db')
UPLOAD_DIR=os.path.join(BASE,'static','uploads')
os.makedirs(os.path.dirname(DB_PATH),exist_ok=True); os.makedirs(UPLOAD_DIR,exist_ok=True)
app=Flask(__name__,template_folder='templates',static_folder='static')
app.secret_key=os.environ.get('SECRET_KEY','cybernex-crafttrace-change-this-secret')
app.config['MAX_CONTENT_LENGTH']=6*1024*1024
ALLOWED_EXT={'png','jpg','jpeg','webp'}
LANGUAGES={'en':'English','hi':'हिन्दी','te':'తెలుగు','ta':'தமிழ்','ml':'മലയാളം'}
COUNTRIES=['India','United States','United Kingdom','United Arab Emirates','Australia','Canada','Japan','Germany','Other']
CATEGORIES=['Textiles','Pottery','Woodcraft','Jewellery','Metalcraft','Painting','Basketry','Home Decor','Toys','Other']
I18N={
'en':{'shop':'Shop','verify':'Verify','ai':'CraftTrace AI','login':'Login','register':'Create account','logout':'Logout','dashboard':'Dashboard','search':'Search crafts, artisans, countries...','cart':'Cart','verified':'Verified genuine','cod':'Cash on delivery','online':'Online payment','ai_hint':'Ask about crafts, authenticity, origin or what to buy.','no_results':'No crafts matched your search.'},
'hi':{'shop':'दुकान','verify':'सत्यापित करें','ai':'CraftTrace AI','login':'लॉगिन','register':'खाता बनाएं','logout':'लॉगआउट','dashboard':'डैशबोर्ड','search':'हस्तशिल्प, कारीगर या देश खोजें...','cart':'कार्ट','verified':'सत्यापित असली','cod':'कैश ऑन डिलीवरी','online':'ऑनलाइन भुगतान','ai_hint':'हस्तशिल्प, असलीपन, उत्पत्ति या खरीदारी के बारे में पूछें।','no_results':'आपकी खोज से कोई हस्तशिल्प नहीं मिला।'},
'te':{'shop':'షాప్','verify':'ధృవీకరించండి','ai':'CraftTrace AI','login':'లాగిన్','register':'ఖాతా సృష్టించండి','logout':'లాగౌట్','dashboard':'డాష్‌బోర్డ్','search':'క్రాఫ్ట్స్, కళాకారులు, దేశాలు వెతకండి...','cart':'కార్ట్','verified':'నిజమైనదిగా ధృవీకరించబడింది','cod':'క్యాష్ ఆన్ డెలివరీ','online':'ఆన్‌లైన్ చెల్లింపు','ai_hint':'క్రాఫ్ట్స్, నిజత్వం, మూలం లేదా కొనుగోలు గురించి అడగండి.','no_results':'మీ శోధనకు క్రాఫ్ట్స్ లేవు.'},
'ta':{'shop':'கடை','verify':'சரிபார்க்க','ai':'CraftTrace AI','login':'உள்நுழைவு','register':'கணக்கு உருவாக்கு','logout':'வெளியேறு','dashboard':'டாஷ்போர்டு','search':'கைவினை, கைவினைஞர், நாடு தேடுங்கள்...','cart':'கார்ட்','verified':'உண்மையானது என சரிபார்க்கப்பட்டது','cod':'கேஷ் ஆன் டெலிவரி','online':'ஆன்லைன் கட்டணம்','ai_hint':'கைவினை, உண்மை, தோற்றம் அல்லது வாங்குவது பற்றி கேளுங்கள்.','no_results':'உங்கள் தேடலுக்கு கைவினைகள் இல்லை.'},
'ml':{'shop':'ഷോപ്പ്','verify':'പരിശോധിക്കുക','ai':'CraftTrace AI','login':'ലോഗിൻ','register':'അക്കൗണ്ട് സൃഷ്ടിക്കുക','logout':'ലോഗൗട്ട്','dashboard':'ഡാഷ്ബോർഡ്','search':'കരകൗശലം, കരകൗശല വിദഗ്ധർ, രാജ്യങ്ങൾ തിരയുക...','cart':'കാർട്ട്','verified':'യഥാർത്ഥമെന്ന് പരിശോധിച്ചു','cod':'ക്യാഷ് ഓൺ ഡെലിവറി','online':'ഓൺലൈൻ പേയ്‌മെന്റ്','ai_hint':'കരകൗശലം, യഥാർത്ഥത, ഉത്ഭവം അല്ലെങ്കിൽ വാങ്ങൽ സംബന്ധിച്ച് ചോദിക്കൂ.','no_results':'നിങ്ങളുടെ തിരച്ചിലിന് കരകൗശലങ്ങൾ കണ്ടെത്തിയില്ല.'}}

def db():
    c=sqlite3.connect(DB_PATH); c.row_factory=sqlite3.Row; return c
def now(): return datetime.utcnow().isoformat(timespec='seconds')+'Z'
def init_db():
    c=db(); c.executescript('''
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,full_name TEXT NOT NULL,email TEXT UNIQUE NOT NULL,phone TEXT NOT NULL,password_hash TEXT NOT NULL,role TEXT NOT NULL CHECK(role IN ('seller','buyer')),language TEXT NOT NULL,country TEXT NOT NULL,state TEXT,city TEXT,created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY AUTOINCREMENT,product_code TEXT UNIQUE NOT NULL,title TEXT NOT NULL,description TEXT,category TEXT NOT NULL,price REAL NOT NULL,stock INTEGER NOT NULL,seller_id INTEGER NOT NULL,origin_country TEXT NOT NULL,origin_state TEXT,origin_city TEXT,materials TEXT,image_filename TEXT,authenticity_status TEXT NOT NULL DEFAULT 'Verified Genuine',created_at TEXT NOT NULL,FOREIGN KEY(seller_id) REFERENCES users(id));
    CREATE TABLE IF NOT EXISTS reviews(id INTEGER PRIMARY KEY AUTOINCREMENT,product_id INTEGER NOT NULL,buyer_id INTEGER NOT NULL,rating INTEGER NOT NULL,review_text TEXT NOT NULL,created_at TEXT NOT NULL,UNIQUE(product_id,buyer_id));
    CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY AUTOINCREMENT,buyer_id INTEGER NOT NULL,total REAL NOT NULL,payment_method TEXT NOT NULL,payment_status TEXT NOT NULL,shipping_address TEXT NOT NULL,created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS order_items(id INTEGER PRIMARY KEY AUTOINCREMENT,order_id INTEGER NOT NULL,product_id INTEGER NOT NULL,quantity INTEGER NOT NULL,price REAL NOT NULL);
    CREATE TABLE IF NOT EXISTS verification_logs(id INTEGER PRIMARY KEY AUTOINCREMENT,product_id INTEGER,checked_at TEXT NOT NULL,ip_hash TEXT);
    CREATE TABLE IF NOT EXISTS ai_logs(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER,question TEXT,answer TEXT,created_at TEXT NOT NULL);
    ''')
    def add_user(email,name,phone,role,country,pw):
        r=c.execute('SELECT id FROM users WHERE email=?',(email,)).fetchone()
        if r:return r['id']
        x=c.execute('INSERT INTO users(full_name,email,phone,password_hash,role,language,country,state,city,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)',(name,email,phone,generate_password_hash(pw),role,'en',country,'Andhra Pradesh' if country=='India' else '','Srikakulam' if country=='India' else '',now())); return x.lastrowid
    seller=add_user('seller@cybernex.local','Demo Artisan Seller','+91 90000 11111','seller','India','Seller@1234')
    add_user('buyer@cybernex.local','Demo Buyer','+91 90000 22222','buyer','India','Buyer@1234')
    samples=[('CNX-IND-001','Kalamkari Hand-Painted Saree','Traditional hand-painted textile created by a registered artisan.','Textiles',3499,12,seller,'India','Andhra Pradesh','Srikakulam','Natural dyes and cotton','demo_saree.svg'),('CNX-IND-002','Terracotta Village Pot','Hand-shaped terracotta pottery from a registered craft workshop.','Pottery',899,20,seller,'India','West Bengal','Bishnupur','Terracotta clay','demo_pot.svg'),('CNX-JP-001','Hand-Carved Wooden Figurine','International craft demonstration listing.','Woodcraft',4200,7,seller,'Japan','','','Japanese wood','demo_wood.svg'),('CNX-UK-001','Handwoven Heritage Basket','International traceable craft demonstration listing.','Basketry',2800,9,seller,'United Kingdom','','','Natural reed','demo_basket.svg')]
    for r in samples:
        if not c.execute('SELECT 1 FROM products WHERE product_code=?',(r[0],)).fetchone(): c.execute('INSERT INTO products(product_code,title,description,category,price,stock,seller_id,origin_country,origin_state,origin_city,materials,image_filename,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',r+(now(),))
    c.commit(); c.close()
def current_user():
    uid=session.get('user_id')
    if not uid:return None
    c=db(); u=c.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone(); c.close(); return u
@app.context_processor
def inject():
    l=session.get('language','en'); return {'t':I18N.get(l,I18N['en']),'languages':LANGUAGES,'countries':COUNTRIES,'categories':CATEGORIES,'current_user':current_user(),'cart_count':len(session.get('cart',{}))}
def login_required(role=None):
    def deco(f):
        @wraps(f)
        def w(*a,**kw):
            u=current_user()
            if not u:return redirect(url_for('login',next=request.path))
            if role and u['role']!=role: flash('This portal is not available for your account type.','danger'); return redirect(url_for('shop'))
            return f(*a,**kw)
        return w
    return deco
def make_code(country):
    prefix={'India':'IND','Japan':'JPN','United Kingdom':'GBR','United States':'USA','United Arab Emirates':'UAE','Australia':'AUS','Canada':'CAN','Germany':'DEU'}.get(country,'GLB'); c=db()
    while True:
        code='CNX-'+prefix+'-'+''.join(secrets.choice(string.digits) for _ in range(5))
        if not c.execute('SELECT 1 FROM products WHERE product_code=?',(code,)).fetchone(): c.close(); return code
def product_rows(q='',country='',category=''):
    c=db(); sql='''SELECT p.*,u.full_name seller_name,u.email seller_email,u.phone seller_phone,COALESCE(AVG(r.rating),0) rating,COUNT(r.id) review_count FROM products p JOIN users u ON u.id=p.seller_id LEFT JOIN reviews r ON r.product_id=p.id WHERE 1=1'''; a=[]
    if q: sql+=' AND (p.title LIKE ? OR p.description LIKE ? OR p.category LIKE ? OR u.full_name LIKE ? OR p.origin_country LIKE ?)'; s='%'+q+'%'; a += [s,s,s,s,s]
    if country: sql+=' AND p.origin_country=?'; a.append(country)
    if category: sql+=' AND p.category=?'; a.append(category)
    sql+=' GROUP BY p.id ORDER BY p.id DESC'; r=c.execute(sql,a).fetchall(); c.close(); return r
def public_product(code):
    c=db(); r=c.execute('''SELECT p.*,u.full_name seller_name,u.email seller_email,u.phone seller_phone,u.country seller_country,u.state seller_state,u.city seller_city,COALESCE(AVG(r.rating),0) rating,COUNT(r.id) review_count FROM products p JOIN users u ON u.id=p.seller_id LEFT JOIN reviews r ON r.product_id=p.id WHERE p.product_code=? GROUP BY p.id''',(code,)).fetchone(); c.close(); return r
def log_verify(pid):
    ip=request.headers.get('X-Forwarded-For',request.remote_addr or ''); h=hashlib.sha256(ip.encode()).hexdigest()[:32]; c=db(); c.execute('INSERT INTO verification_logs(product_id,checked_at,ip_hash) VALUES(?,?,?)',(pid,now(),h)); c.commit(); c.close()
def save_image(f):
    if not f or not f.filename:return None
    ext=f.filename.rsplit('.',1)[-1].lower() if '.' in f.filename else ''
    if ext not in ALLOWED_EXT:return None
    name=secrets.token_hex(10)+'.'+ext; f.save(os.path.join(UPLOAD_DIR,name)); return name

@app.route('/')
def home():return render_template('home.html',products=product_rows()[:8])
@app.route('/set-language',methods=['POST'])
def set_language():
    l=request.form.get('language','en')
    if l in LANGUAGES:session['language']=l
    return redirect(request.form.get('next') or request.referrer or url_for('home'))
@app.route('/register',methods=['GET','POST'])
def register():
    if request.method=='POST':
        d={k:request.form.get(k,'').strip() for k in ['full_name','email','phone','country','state','city','language','role']}; pw=request.form.get('password','')
        if d['role'] not in ('seller','buyer') or not all([d['full_name'],d['email'],d['phone'],d['country'],d['language'],pw]):flash('Complete all required fields and choose Buyer or Seller.','danger'); return render_template('register.html')
        if len(pw)<8:flash('Password must contain at least 8 characters.','danger'); return render_template('register.html')
        c=db()
        try:
            x=c.execute('INSERT INTO users(full_name,email,phone,password_hash,role,language,country,state,city,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)',(d['full_name'],d['email'].lower(),d['phone'],generate_password_hash(pw),d['role'],d['language'],d['country'],d['state'],d['city'],now())); c.commit(); session.clear(); session['user_id']=x.lastrowid; session['language']=d['language']; session['cart']={}; flash('Account created successfully.','success'); return redirect(url_for('dashboard'))
        except sqlite3.IntegrityError:flash('That email is already registered.','warning')
        finally:c.close()
    return render_template('register.html')
@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        email=request.form.get('email','').lower().strip(); pw=request.form.get('password',''); role=request.form.get('role',''); c=db(); u=c.execute('SELECT * FROM users WHERE email=? AND role=?',(email,role)).fetchone(); c.close()
        if u and check_password_hash(u['password_hash'],pw):session.clear();session['user_id']=u['id'];session['language']=u['language'];session['cart']={};return redirect(request.args.get('next') or url_for('dashboard'))
        flash('Email, password or account type is incorrect.','danger')
    return render_template('login.html')
@app.route('/logout')
def logout():session.clear();return redirect(url_for('home'))
@app.route('/dashboard')
@login_required()
def dashboard():
    u=current_user(); c=db()
    if u['role']=='seller':
        products=c.execute('SELECT p.*,COALESCE(AVG(r.rating),0) rating,COUNT(r.id) review_count FROM products p LEFT JOIN reviews r ON r.product_id=p.id WHERE p.seller_id=? GROUP BY p.id ORDER BY p.id DESC',(u['id'],)).fetchall(); reviews=c.execute('SELECT r.*,p.title,u.full_name buyer_name FROM reviews r JOIN products p ON p.id=r.product_id JOIN users u ON u.id=r.buyer_id WHERE p.seller_id=? ORDER BY r.id DESC',(u['id'],)).fetchall(); c.close(); return render_template('seller_dashboard.html',user=u,products=products,reviews=reviews)
    orders=c.execute('SELECT * FROM orders WHERE buyer_id=? ORDER BY id DESC',(u['id'],)).fetchall(); c.close(); return render_template('buyer_dashboard.html',user=u,orders=orders)
@app.route('/shop')
def shop():
    q=request.args.get('q','').strip(); country=request.args.get('country',''); category=request.args.get('category',''); return render_template('shop.html',products=product_rows(q,country,category),q=q,country=country,category=category)
@app.route('/product/<code>')
def product(code):
    p=public_product(code.upper())
    if not p:abort(404)
    c=db(); reviews=c.execute('SELECT r.*,u.full_name buyer_name FROM reviews r JOIN users u ON u.id=r.buyer_id WHERE r.product_id=? ORDER BY r.id DESC',(p['id'],)).fetchall(); c.close(); return render_template('product.html',product=p,reviews=reviews)
@app.route('/verify',methods=['GET','POST'])
def verify():
    code=request.values.get('code','').strip().upper(); p=public_product(code) if code else None
    if p:log_verify(p['id'])
    return render_template('verify.html',product=p,code=code)
@app.route('/product/new',methods=['GET','POST'])
@login_required('seller')
def new_product():
    if request.method=='POST':
        f=request.files.get('image'); title=request.form.get('title','').strip(); desc=request.form.get('description','').strip(); cat=request.form.get('category','Other'); country=request.form.get('origin_country',''); state=request.form.get('origin_state','').strip(); city=request.form.get('origin_city','').strip(); mat=request.form.get('materials','').strip(); price=float(request.form.get('price','0') or 0); stock=int(request.form.get('stock','1') or 1)
        if not title or cat not in CATEGORIES or country not in COUNTRIES or price<=0 or stock<1:flash('Enter valid craft details.','danger');return render_template('new_product.html')
        image=save_image(f); code=make_code(country); u=current_user(); c=db(); c.execute('INSERT INTO products(product_code,title,description,category,price,stock,seller_id,origin_country,origin_state,origin_city,materials,image_filename,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(code,title,desc,cat,price,stock,u['id'],country,state,city,mat,image,now())); c.commit(); c.close(); flash('Craft published with traceability ID '+code+'.','success'); return redirect(url_for('product',code=code))
    return render_template('new_product.html')
@app.route('/product/<code>/review',methods=['POST'])
@login_required('buyer')
def review(code):
    p=public_product(code.upper());
    if not p:abort(404)
    rating=int(request.form.get('rating','5')); txt=request.form.get('review_text','').strip()
    if rating not in range(1,6) or not txt:return redirect(url_for('product',code=code))
    c=db()
    try:c.execute('INSERT INTO reviews(product_id,buyer_id,rating,review_text,created_at) VALUES(?,?,?,?,?)',(p['id'],current_user()['id'],rating,txt,now()));c.commit();flash('Review submitted.','success')
    except sqlite3.IntegrityError:flash('You have already reviewed this product.','warning')
    finally:c.close()
    return redirect(url_for('product',code=code))
@app.route('/cart/add/<code>',methods=['POST'])
@login_required('buyer')
def cart_add(code):
    p=public_product(code.upper());
    if not p:abort(404)
    cart=session.get('cart',{}); cart[code.upper()]=min(int(cart.get(code.upper(),0))+1,p['stock']); session['cart']=cart; flash('Added to cart.','success'); return redirect(request.referrer or url_for('shop'))
@app.route('/cart')
@login_required('buyer')
def cart():
    items=[];total=0
    for code,q in session.get('cart',{}).items():
        p=public_product(code)
        if p:items.append((p,q));total+=p['price']*q
    return render_template('cart.html',items=items,total=total)
@app.route('/checkout',methods=['GET','POST'])
@login_required('buyer')
def checkout():
    items=[];total=0
    for code,q in session.get('cart',{}).items():
        p=public_product(code)
        if p:items.append((p,q));total+=p['price']*q
    if not items:return redirect(url_for('shop'))
    if request.method=='POST':
        address=request.form.get('address','').strip(); method=request.form.get('payment_method','cod')
        if not address:flash('Shipping address is required.','danger');return render_template('checkout.html',items=items,total=total)
        status='Pay at delivery' if method=='cod' else 'Demo payment successful';c=db();x=c.execute('INSERT INTO orders(buyer_id,total,payment_method,payment_status,shipping_address,created_at) VALUES(?,?,?,?,?,?)',(current_user()['id'],total,method,status,address,now()));oid=x.lastrowid
        for p,q in items:c.execute('INSERT INTO order_items(order_id,product_id,quantity,price) VALUES(?,?,?,?)',(oid,p['id'],q,p['price']));c.execute('UPDATE products SET stock=MAX(0,stock-?) WHERE id=?',(q,p['id']))
        c.commit();c.close();session['cart']={};flash('Order #'+str(oid)+' placed. '+status+'.','success');return redirect(url_for('dashboard'))
    return render_template('checkout.html',items=items,total=total)
@app.route('/members')
@login_required()
def members():
    c=db();rows=c.execute('SELECT id,full_name,email,phone,role,country,state,city FROM users ORDER BY full_name').fetchall();c.close();return render_template('members.html',members=rows)
@app.route('/ai',methods=['GET','POST'])
def ai():
    q=request.form.get('question','').strip() if request.method=='POST' else request.args.get('q','').strip();a=''
    if q:
        l=q.lower();c=db()
        if any(k in l for k in ['authentic','genuine','original','verify','fake']):a='CraftTrace AI: Use the product ID to check the registered artisan, origin, product record and authenticity status. The ID/QR is the entry point; the verified record is the trust layer.'
        elif any(k in l for k in ['india','indian']):
            rows=c.execute('SELECT title,category FROM products WHERE origin_country=? ORDER BY id DESC LIMIT 6',('India',)).fetchall();a='CraftTrace AI: India-origin crafts available now: '+', '.join(r['title']+' ('+r['category']+')' for r in rows)
        elif any(k in l for k in ['gift','buy','recommend','suggest']):a='CraftTrace AI: Choose a category, then compare origin, materials, reviews and verification status. The marketplace search and country filters can narrow your choices.'
        elif any(k in l for k in ['origin','where','made']):a='CraftTrace AI: A registered craft stores its origin country and, when supplied, state and city. Open the product page for its traceability record.'
        else:a='CraftTrace AI: I can help with craft discovery, authenticity, origin, traceability and buying. Try “Show Indian crafts” or “How do I verify a product?”'
        u=current_user()
        if u:c.execute('INSERT INTO ai_logs(user_id,question,answer,created_at) VALUES(?,?,?,?)',(u['id'],q,a,now()));c.commit()
        c.close()
    return render_template('ai.html',question=q,answer=a)
@app.route('/api/search')
def api_search():return jsonify([dict(x) for x in product_rows(request.args.get('q',''))[:20]])
@app.route('/api/verify/<code>')
def api_verify(code):
    p=public_product(code.upper())
    if not p:return jsonify({'verified':False,'message':'Product not found'}),404
    log_verify(p['id']);return jsonify({'verified':True,'product_id':p['product_code'],'product_name':p['title'],'status':p['authenticity_status'],'artisan':p['seller_name'],'origin':{'country':p['origin_country'],'state':p['origin_state'],'city':p['origin_city']},'rating':round(p['rating'],1),'review_count':p['review_count']})
@app.errorhandler(413)
def too_large(e):flash('Image is too large. Maximum size is 6 MB.','danger');return redirect(request.referrer or url_for('dashboard'))
@app.errorhandler(404)
def not_found(e):return render_template('404.html'),404
init_db()
if __name__=='__main__':app.run(host='0.0.0.0',port=int(os.environ.get('PORT',5000)),debug=True)
