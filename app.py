import os, sqlite3, hashlib, hmac, secrets, re
from pathlib import Path
from datetime import date
import streamlit as st

APP_DIR=Path(__file__).resolve().parent
DB=APP_DIR/'wanande.db'; UPLOADS=APP_DIR/'uploads'; ASSETS=APP_DIR/'assets'
UPLOADS.mkdir(exist_ok=True); ASSETS.mkdir(exist_ok=True)
ADMIN_USER=os.getenv('WANANDE_ADMIN_USER','owner')
ADMIN_HASH=os.getenv('WANANDE_ADMIN_PASSWORD_HASH','')
st.set_page_config(page_title="Wanande's Investments", page_icon='🏡', layout='wide')

st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif} h1,h2,h3{font-family:'Playfair Display',serif!important}
[data-testid="stAppViewContainer"]{background:#f7f5f1} [data-testid="stSidebar"]{background:#142b26}
[data-testid="stSidebar"] *{color:#f7f5f1!important} .hero{padding:2.2rem 2.4rem;border-radius:18px;background:linear-gradient(115deg,#142b26,#395b50);color:white;margin-bottom:1rem}
.hero h1{font-size:2.5rem;color:#fff}.hero p{color:#e1e9e3;font-size:1.05rem}.eyebrow{letter-spacing:2px;text-transform:uppercase;font-size:.8rem;color:#c8aa76;font-weight:700}
.card{background:white;padding:1rem 1.1rem;border-radius:14px;border:1px solid #e8e2d9;margin-bottom:.8rem}
.smallnote{color:#777;font-size:.85rem}.stButton>button{border-radius:10px}.stTextInput input,.stTextArea textarea{border-radius:10px}
</style>''',unsafe_allow_html=True)


def conn():
 c=sqlite3.connect(DB,timeout=15); c.row_factory=sqlite3.Row; return c

def init_db():
 with conn() as c:
  c.execute('PRAGMA journal_mode=WAL')
  c.executescript('''CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY,kind TEXT NOT NULL,title TEXT NOT NULL,location TEXT,description TEXT,price TEXT,image TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
  CREATE TABLE IF NOT EXISTS quotes(id INTEGER PRIMARY KEY,name TEXT,email TEXT,phone TEXT,item TEXT,location TEXT,budget TEXT,details TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
  CREATE TABLE IF NOT EXISTS appointments(id INTEGER PRIMARY KEY,name TEXT,email TEXT,phone TEXT,preferred_date TEXT,preferred_time TEXT,topic TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
  CREATE TABLE IF NOT EXISTS enquiries(id INTEGER PRIMARY KEY,name TEXT,email TEXT,phone TEXT,message TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP);''')
  # Seed selected photographs as design portfolio items only once, editable/deletable by owner
  if c.execute('SELECT COUNT(*) FROM items').fetchone()[0]==0:
   photos=sorted(ASSETS.glob('*'))
   for i,p in enumerate(photos[:30]):
    if p.suffix.lower() in ('.jpg','.jpeg','.png','.webp'):
     c.execute('INSERT INTO items(kind,title,location,description,image) VALUES(?,?,?,?,?)',('Design',f'Portfolio design {i+1}','', 'A project photograph from the Wanande’s Investments portfolio.',f'assets/{p.name}'))
init_db()

def verify(password,stored):
 try:
  salt,digest=stored.split('$',1); test=hashlib.pbkdf2_hmac('sha256',password.encode(),salt.encode(),310000).hex()
  return hmac.compare_digest(test,digest)
 except Exception:return False

def img_path(name):
 if not name:return None
 p=(APP_DIR/name).resolve()
 return p if p.is_relative_to(APP_DIR) else None

def listing_cards(kind=None,search=''):
 with conn() as c: rows=c.execute('SELECT * FROM items WHERE (? IS NULL OR kind=?) ORDER BY id DESC',(kind,kind)).fetchall()
 rows=[r for r in rows if not search or search.casefold() in (r['title']+' '+(r['location'] or '')+' '+(r['description'] or '')).casefold()]
 if not rows: st.info('No listings match your search yet.');return
 for start in range(0,len(rows),3):
  cols=st.columns(3)
  for col,r in zip(cols,rows[start:start+3]):
   with col:
    p=img_path(r['image'])
    if p and p.exists():st.image(str(p),use_container_width=True)
    st.markdown(f'**{r["title"]}**')
    if r['location']:st.caption('📍 '+r['location'])
    if r['price']:st.markdown(f'**Indicative price:** {r["price"]}')
    st.write(r['description'] or '')
    if st.button('Request a quotation',key=f'q_{r["id"]}'):
     st.session_state.quote_item=r['title'];st.session_state.page='Request a Quote';st.rerun()

def form_quote():
 st.subheader('Tell us about your project')
 with st.form('quoteform'):
  name=st.text_input('Full name *');email=st.text_input('Email address *');phone=st.text_input('Phone / WhatsApp')
  item=st.text_input('Design or property of interest',value=st.session_state.get('quote_item',''));location=st.text_input('Project location / suburb')
  budget=st.text_input('Estimated budget (optional)');details=st.text_area('Your preferences, dimensions, materials, style or requirements *',height=150)
  submit=st.form_submit_button('Send quotation request')
 if submit:
  if not name.strip() or not valid_email(email) or not details.strip():st.error('Please provide your name, a valid email and project details.')
  else:
   with conn() as c:c.execute('INSERT INTO quotes(name,email,phone,item,location,budget,details) VALUES(?,?,?,?,?,?,?)',(name,email,phone,item,location,budget,details))
   st.success('Your quotation request has been received. We will contact you to discuss the details.');st.session_state.quote_item=''

def valid_email(e):return bool(re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',e.strip()))

st.sidebar.markdown('## WANANDE’S')
st.sidebar.caption('INVESTMENTS  •  FROM CONCEPT TO CREATION')
pages=['Home','Properties','Design Gallery','Catalogues','Developments','Request a Quote','Appointments','Enquiries','Owner Login']
page=st.sidebar.radio('Navigate',pages,index=pages.index(st.session_state.get('page','Home')) if st.session_state.get('page') in pages else 0)
st.session_state.page=page
st.sidebar.divider();st.sidebar.caption('A digital showroom for properties, interiors and bespoke design.')

if page=='Home':
 st.markdown('''<div class="hero"><div class="eyebrow">From concept to creation</div><h1>Wanande’s Investments</h1><p>Thoughtfully designed spaces. Property opportunities. Tailored solutions built around your vision.</p></div>''',unsafe_allow_html=True)
 a,b,c=st.columns(3)
 with a:st.markdown('### Interior design');st.write('Explore kitchens, wardrobes, cabinetry and bespoke spaces.')
 with b:st.markdown('### Property');st.write('Browse property listings and development opportunities.')
 with c:st.markdown('### Consultation');st.write('Share your vision and request a personalised quotation.')
 st.markdown('### Featured portfolio');listing_cards()
 st.markdown('---');st.write('**No online checkout.** This platform is designed to showcase projects and connect clients with our team.')
elif page=='Properties':
 st.markdown('## Properties');st.write('Explore properties and opportunities by location.');search=st.text_input('Search by location, title or description');listing_cards('Property',search)
elif page=='Design Gallery':
 st.markdown('## Design Gallery');search=st.text_input('Search designs');listing_cards('Design',search)
elif page=='Catalogues':
 st.markdown('## Catalogues');search=st.text_input('Search catalogues');listing_cards('Catalogue',search)
elif page=='Developments':
 st.markdown('## Completed developments');search=st.text_input('Search developments by name or location');listing_cards('Development',search)
elif page=='Request a Quote':form_quote()
elif page=='Appointments':
 st.subheader('Request a consultation appointment')
 with st.form('appointment'):
  name=st.text_input('Full name *');email=st.text_input('Email *');phone=st.text_input('Phone / WhatsApp');d=st.date_input('Preferred date',min_value=date.today());t=st.selectbox('Preferred time',['09:00','10:00','11:00','12:00','13:00','14:00','15:00','16:00']);topic=st.text_area('What would you like to discuss? *');submit=st.form_submit_button('Request appointment')
 if submit:
  if not name.strip() or not valid_email(email) or not topic.strip():st.error('Please complete your name, valid email and topic.')
  else:
   with conn() as c:c.execute('INSERT INTO appointments(name,email,phone,preferred_date,preferred_time,topic) VALUES(?,?,?,?,?,?)',(name,email,phone,str(d),t,topic))
   st.success('Appointment request submitted. We will confirm availability with you.')
elif page=='Enquiries':
 st.subheader('Contact Wanande’s Investments')
 with st.form('enquiry'):
  name=st.text_input('Full name *');email=st.text_input('Email *');phone=st.text_input('Phone / WhatsApp');message=st.text_area('Your enquiry *');submit=st.form_submit_button('Send enquiry')
 if submit:
  if not name.strip() or not valid_email(email) or not message.strip():st.error('Please complete the required fields with a valid email.')
  else:
   with conn() as c:c.execute('INSERT INTO enquiries(name,email,phone,message) VALUES(?,?,?,?)',(name,email,phone,message))
   st.success('Thank you. Your enquiry has been received.')
elif page=='Owner Login':
 st.subheader('Private owner workspace')
 if not ADMIN_HASH:st.warning('Administrator credentials are not configured. See README setup instructions.')
 if not st.session_state.get('admin_authenticated',False):
  with st.form('login'):
   user=st.text_input('Owner username');password=st.text_input('Password',type='password');submit=st.form_submit_button('Sign in')
  if submit:
   if ADMIN_HASH and user==ADMIN_USER and verify(password,ADMIN_HASH):st.session_state.admin_authenticated=True;st.session_state.login_failures=0;st.rerun()
   else:st.session_state.login_failures=st.session_state.get('login_failures',0)+1;st.error('Incorrect login.');
 else:
  st.success('Owner access authenticated')
  if st.button('Sign out'):st.session_state.admin_authenticated=False;st.rerun()
  st.markdown('### Publish new listing')
  with st.form('newlisting',clear_on_submit=True):
   kind=st.selectbox('Listing category',['Design','Property','Development','Catalogue']);title=st.text_input('Title *');location=st.text_input('Location / suburb');price=st.text_input('Price or price range (optional)');desc=st.text_area('Description');upload=st.file_uploader('Cover image',type=['jpg','jpeg','png','webp']);publish=st.form_submit_button('Publish')
  if publish:
   if not title.strip():st.error('A listing title is required.')
   else:
    saved=''
    if upload:
     if upload.size>6*1024*1024:st.error('File exceeds 6 MB.');st.stop()
     ext=Path(upload.name).suffix.lower();saved=f'uploads/{secrets.token_hex(16)}{ext}'
     (APP_DIR/saved).write_bytes(upload.getbuffer())
    with conn() as c:c.execute('INSERT INTO items(kind,title,location,description,price,image) VALUES(?,?,?,?,?,?)',(kind,title.strip(),location,desc,price,saved))
    st.success('Listing published.');st.rerun()
  st.markdown('### Manage listings')
  with conn() as c:rows=c.execute('SELECT * FROM items ORDER BY id DESC').fetchall()
  for r in rows:
   with st.expander(f'{r["kind"]} · {r["title"]} · #{r["id"]}'):
    title2=st.text_input('Title',r['title'],key=f't_{r["id"]}');loc2=st.text_input('Location',r['location'] or '',key=f'l_{r["id"]}');price2=st.text_input('Price',r['price'] or '',key=f'p_{r["id"]}');desc2=st.text_area('Description',r['description'] or '',key=f'd_{r["id"]}');newimage=st.file_uploader('Replace image (optional)',type=['jpg','jpeg','png','webp'],key=f'i_{r["id"]}')
    x,y=st.columns(2)
    with x:
     if st.button('Save changes',key=f's_{r["id"]}'):
      im=r['image']
      if newimage:
       if newimage.size>6*1024*1024:st.error('File exceeds 6 MB.')
       else:
        ext=Path(newimage.name).suffix.lower();im=f'uploads/{secrets.token_hex(16)}{ext}';(APP_DIR/im).write_bytes(newimage.getbuffer())
      with conn() as c:c.execute('UPDATE items SET title=?,location=?,price=?,description=?,image=? WHERE id=?',(title2,loc2,price2,desc2,im,r['id']))
      st.success('Listing updated.');st.rerun()
    with y:
     if st.button('Delete listing',key=f'x_{r["id"]}'):
      with conn() as c:c.execute('DELETE FROM items WHERE id=?',(r['id'],))
      p=img_path(r['image'])
      if p and p.is_file() and p.parent==UPLOADS.resolve():p.unlink(missing_ok=True)
      st.success('Listing removed.');st.rerun()
  st.markdown('### Client submissions')
  for table,label in [('quotes','Quotation requests'),('appointments','Appointment requests'),('enquiries','Enquiries')]:
   st.markdown(f'#### {label}')
   with conn() as c:records=c.execute(f'SELECT * FROM {table} ORDER BY id DESC').fetchall()
   if records:
    for r in records:
     with st.expander(f'#{r["id"]} · {r["name"]} · {r["created_at"]}'):
      for key in r.keys():
       if key not in ('id','created_at'):st.write(f'**{key.replace("_"," ").title()}:** {r[key]}')
   else:st.caption('No requests received yet.')

st.markdown('---');st.caption('© Wanande’s Investments | Digital showroom & client enquiries')
