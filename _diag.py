import os, tempfile
_tmp = tempfile.mkdtemp(prefix='madrasa_diag_')
os.environ['DB_PATH'] = os.path.join(_tmp, 'test.db')
os.environ['SECRET_KEY'] = 'test'
os.environ['MASTER_USERNAME'] = 'master'
os.environ['MASTER_PASSWORD'] = 'master123'
os.environ['COOKIE_SECURE'] = '0'
from app.db import db, init_db
init_db()
with db() as conn:
    conn.execute("INSERT INTO students (id, madrasa_id, name, class_name, status) VALUES (1,1,'A','1st','active')")
    try:
        conn.execute("INSERT INTO students (id, madrasa_id, name, class_name, status) VALUES (1,2,'B','1st','active')")
        print('madrasa2 id=1 insert: OK (no conflict)')
    except Exception as e:
        print('madrasa2 id=1 insert FAILED:', e)
    print('students cols:', [r[1] for r in conn.execute('PRAGMA table_info(students)').fetchall()])
