(function(){
  const I18N = {
    en: {
      app_name: "Deeniyat Madarasa System",
      tagline: "Madrasa Management System",
      logout: "Logout",
      dashboard: "Dashboard",
      login: "Login",
      register: "Register",
      username: "Username",
      password: "Password",
      save: "Save",
      load: "Load",
      export_csv: "⬇ Export CSV",
      share: "Share",
      edit: "Edit",
      delete: "Delete",
      close: "Close",
      actions: "Actions",
      status: "Status",
      name: "Name",
      class: "Class",
      age: "Age",
      gender: "Gender",
      phone: "Phone",
      address: "Address",
      father: "Father",
      academic_year: "Academic Year",
      remarks: "Remarks",
      month: "Month",
      date: "Date",
      present: "Present",
      absent: "Absent",
      late: "Late",
      total: "Total",
      balance: "Balance",
      paid: "Paid",
      actual: "Actual",
      active: "Active",
      inactive: "Inactive",
      pending: "Pending",
      approved: "Approved",
      rejected: "Rejected",
      created: "Created",
      no_records: "No records found.",
      search: "Search...",
      all_classes: "All Classes",
      male: "Male",
      female: "Female",
      // Landing
      hero_title: "Ek complete madrasa management system",
      hero_desc: "Student records, attendance, fee collection aur parent communication — sab kuch ek hi jagah. Simple, free aur mobile-friendly.",
      feat_students: "📚 Student Records",
      feat_students_desc: "Students ka pura data — naam, father, class, phone, address, age, gender, academic year.",
      feat_attendance: "✅ Attendance",
      feat_attendance_desc: "Daily attendance mark karein — present, absent, late. Summary ek click me.",
      feat_fees: "💰 Fee Collection",
      feat_fees_desc: "Monthly fees set karein, partial payment track karein, balance aur history dekhein.",
      feat_parent: "📱 Parent Communication",
      feat_parent_desc: "WhatsApp share buttons se parents ko updates bhejein.",
      tab_madrasa_login: "Madrasa Login",
      tab_master_login: "Master Login",
      tab_register: "Register",
      madrasa_login_sub: "Apne madrasa account se login karein",
      master_login_sub: "Master admin ke liye",
      register_sub: "Register karein — master admin approval ke baad login milega",
      madrasa_name_ph: "Madrasa ka naam",
      master_username_ph: "Master Username",
      master_password_ph: "Master Password",
      home: "Home",
      footer_text: "Madrasa Management System — free & open for every madrasa",
      created_by: "Created by Afrose",
      err_invalid: "Invalid username or password.",
      err_pending: "Aapka account approval ke liye pending hai.",
      err_rejected: "Aapka account reject ho gaya hai.",
      err_notapproved: "Account approved nahi hai.",
      err_locked: "Bahut zyada attempts. 15 minute baad try karein.",
      ok_registered: "Registration successful! Approval ke baad login karein.",
      // Login
      login_title: "Login — Deeniyat Madarasa System",
      new_madrasa: "Naya madrasa?",
      register_link: "Register karein",
      err_pending_full: "Aapka account approval ke liye pending hai. Master admin approve karega.",
      err_rejected_full: "Aapka account reject ho gaya hai. Master admin se contact karein.",
      err_notapproved_full: "Account approved nahi hai. Master admin se contact karein.",
      ok_registered_full: "Registration successful! Approval ke baad login kar sakte hain.",
      // Register
      register_title: "Register — Deeniyat Madarasa System",
      register_sub: "Apna madrasa account banayein — approval ke baad login",
      madrasa_name_req: "Madrasa Name *",
      username_req: "Username *",
      password_req: "Password * (min 8 chars)",
      have_account: "Pehle se account hai?",
      login_link: "Login karein",
      err_exists: "Username already exists. Dusra username chunein.",
      // Dashboard
      total_students: "Total Students",
      active_students: "Active",
      attendance_today: "Attendance Today",
      total_collected: "Total Collected",
      balance_due: "Balance Due",
      student_records: "Student Records",
      attendance: "Attendance",
      fee_collection: "Fee Collection",
      change_password: "Change Password",
      current_password: "Current Password",
      new_password: "New Password (min 8 chars)",
      confirm_password: "Confirm New Password",
      update_password: "Update Password",
      pass_mismatch: "New password and confirm do not match.",
      pass_updated: "Password updated successfully!",
      pass_old_wrong: "Current password is wrong.",
      pass_weak: "New password must be at least 8 characters.",
      pass_failed: "Failed to update password.",
      // Students
      students_title_prefix: "Student Records —",
      add_student: "Add Student",
      student_name_ph: "Student Name *",
      father_name_ph: "Father Name",
      class_ph: "Class (Nazra/Hifz/Alim)",
      age_ph: "Age",
      gender_ph: "Gender",
      academic_year_ph: "Academic Year (e.g. 2026-27)",
      phone_ph: "Phone",
      address_ph: "Address",
      search_ph: "Search by name / father / class...",
      profile: "Profile",
      deactivate: "Deactivate",
      activate: "Activate",
      student_profile: "Student Profile",
      attendance_history: "Attendance History",
      fee_history: "Fee History",
      no_attendance: "No attendance records.",
      no_fees: "No fee records.",
      student_not_found: "Student not found",
      delete_confirm: "Delete this student?",
      share_student_title: "📋 Student Details",
      prompt_name: "Name:",
      prompt_father: "Father Name:",
      prompt_class: "Class:",
      prompt_age: "Age:",
      prompt_gender: "Gender (Male/Female):",
      prompt_ay: "Academic Year:",
      prompt_phone: "Phone:",
      prompt_address: "Address:",
      // Attendance
      attendance_title_prefix: "Attendance —",
      date_label: "Date:",
      save_attendance: "Save Attendance",
      share_absent: "Share Absent",
      monthly_report: "Monthly Report",
      no_active_students: "No active students found.",
      month_label: "Month:",
      daily_view: "← Daily View",
      saved_records: "Saved {n} records",
      no_absent: "No absent students for this date.",
      absent_students: "🚫 Absent Students - {date}",
      sunday_holiday: "Sunday Holiday — no attendance today",
      holiday: "Holiday",
      present_btn: "Present",
      absent_btn: "Absent",
      late_btn: "Late",
      // Fees
      fees_title_prefix: "Fee Collection —",
      share_pending: "Share Pending",
      total_actual: "Total Actual",
      total_paid: "Total Paid",
      total_balance: "Total Balance",
      set_fee: "Set Fee",
      add_payment: "Add Payment",
      receipt: "Receipt",
      history_btn: "History",
      remove: "Remove",
      fee_amount_prompt: "Total fee amount (₹):",
      payment_amount_prompt: "Payment amount (₹):",
      remarks_prompt: "Remarks (optional):",
      remarks_prompt2: "Remarks:",
      remove_fee_confirm: "Remove this fee record?",
      no_fee_records: "No fee records.",
      fee_history_title: "Fee History:",
      no_pending: "No pending fees for this month.",
      fee_pending: "💰 Fee Pending - {month}",
      balance_due_label: "Balance Due:",
      fee_receipt: "Fee Receipt",
      student_label: "Student",
      total_fee_label: "Total Fee",
      popup_blocked: "Popup blocked. Allow popups to print receipt.",
      // Admin
      admin_title_prefix: "Master Admin —",
      approvals: "Madrasa Approvals",
      approve: "Approve",
      reject: "Reject",
      delete_madrasa_confirm: "Delete this madrasa and all its data?",
      col_hash: "#",
      col_name: "Name",
      col_username: "Username",
      col_status: "Status",
      col_created: "Created",
      col_actions: "Actions"
    },
    ur: {
      app_name: "دینیات مدرسہ سسٹم",
      tagline: "مدرسہ مینجمنٹ سسٹم",
      logout: "لاگ آؤٹ",
      dashboard: "ڈیش بورڈ",
      login: "لاگ ان",
      register: "رجسٹر",
      username: "یوزر نیم",
      password: "پاس ورڈ",
      save: "محفوظ کریں",
      load: "لوڈ کریں",
      export_csv: "⬇ ایکسپورٹ CSV",
      share: "شیئر کریں",
      edit: "ترمیم",
      delete: "حذف کریں",
      close: "بند کریں",
      actions: "ایکشنز",
      status: "حالت",
      name: "نام",
      class: "کلاس",
      age: "عمر",
      gender: "جنس",
      phone: "فون",
      address: "پتہ",
      father: "والد",
      academic_year: "تعلیمی سال",
      remarks: "نوٹس",
      month: "ماہ",
      date: "تاریخ",
      present: "حاضر",
      absent: "غیر حاضر",
      late: "دیر سے",
      total: "کل",
      balance: "بقایا",
      paid: "ادا شدہ",
      actual: "مقررہ",
      active: "فعال",
      inactive: "غیر فعال",
      pending: "زیر التوا",
      approved: "منظور شدہ",
      rejected: "مسترد",
      created: "تخلیق",
      no_records: "کوئی ریکارڈ نہیں ملا۔",
      search: "تلاش کریں...",
      all_classes: "تمام کلاسیں",
      male: "مرد",
      female: "عورت",
      // Landing
      hero_title: "ایک مکمل مدرسہ مینجمنٹ سسٹم",
      hero_desc: "طلبہ کے ریکارڈ، حاضری، فیس وصولی اور والدین سے رابطہ — سب کچھ ایک ہی جگہ۔ سادہ، مفت اور موبائل فرینڈلی۔",
      feat_students: "📚 طلبہ کے ریکارڈ",
      feat_students_desc: "طلبہ کا مکمل ڈیٹا — نام، والد، کلاس، فون، پتہ، عمر، جنس، تعلیمی سال۔",
      feat_attendance: "✅ حاضری",
      feat_attendance_desc: "روزانہ حاضری درج کریں — حاضر، غیر حاضر، دیر سے۔ خلاصہ ایک کلک میں۔",
      feat_fees: "💰 فیس وصولی",
      feat_fees_desc: "ماہانہ فیس مقرر کریں، جزوی ادائیگی ٹریک کریں، بقایا اور تاریخ دیکھیں۔",
      feat_parent: "📱 والدین سے رابطہ",
      feat_parent_desc: "واٹس ایپ شیئر بٹن سے والدین کو اپ ڈیٹس بھیجیں۔",
      tab_madrasa_login: "مدرسہ لاگ ان",
      tab_master_login: "ماسٹر لاگ ان",
      tab_register: "رجسٹر",
      madrasa_login_sub: "اپنے مدرسہ اکاؤنٹ سے لاگ ان کریں",
      master_login_sub: "ماسٹر ایڈمن کے لیے",
      register_sub: "رجسٹر کریں — ماسٹر ایڈمن کی منظوری کے بعد لاگ ان ملے گا",
      madrasa_name_ph: "مدرسہ کا نام",
      master_username_ph: "ماسٹر یوزر نیم",
      master_password_ph: "ماسٹر پاس ورڈ",
      home: "ہوم",
      footer_text: "مدرسہ مینجمنٹ سسٹم — ہر مدرسے کے لیے مفت اور کھلا",
      created_by: "افروز نے بنایا",
      err_invalid: "غلط یوزر نیم یا پاس ورڈ۔",
      err_pending: "آپ کا اکاؤنٹ منظوری کے لیے زیر التوا ہے۔",
      err_rejected: "آپ کا اکاؤنٹ مسترد ہو گیا ہے۔",
      err_notapproved: "اکاؤنٹ منظور نہیں ہے۔",
      err_locked: "بہت زیادہ کوششیں۔ 15 منٹ بعد کوشش کریں۔",
      ok_registered: "رجسٹریشن کامیاب! منظوری کے بعد لاگ ان کریں۔",
      // Login
      login_title: "لاگ ان — دینیات مدرسہ سسٹم",
      new_madrasa: "نیا مدرسہ؟",
      register_link: "رجسٹر کریں",
      err_pending_full: "آپ کا اکاؤنٹ منظوری کے لیے زیر التوا ہے۔ ماسٹر ایڈمن منظور کرے گا۔",
      err_rejected_full: "آپ کا اکاؤنٹ مسترد ہو گیا ہے۔ ماسٹر ایڈمن سے رابطہ کریں۔",
      err_notapproved_full: "اکاؤنٹ منظور نہیں ہے۔ ماسٹر ایڈمن سے رابطہ کریں۔",
      ok_registered_full: "رجسٹریشن کامیاب! منظوری کے بعد لاگ ان کر سکتے ہیں۔",
      // Register
      register_title: "رجسٹر — دینیات مدرسہ سسٹم",
      register_sub: "اپنا مدرسہ اکاؤنٹ بنائیں — منظوری کے بعد لاگ ان",
      madrasa_name_req: "مدرسہ کا نام *",
      username_req: "یوزر نیم *",
      password_req: "پاس ورڈ * (کم از کم 8 حروف)",
      have_account: "پہلے سے اکاؤنٹ ہے؟",
      login_link: "لاگ ان کریں",
      err_exists: "یوزر نیم پہلے سے موجود ہے۔ دوسرا یوزر نیم چنیں۔",
      // Dashboard
      total_students: "کل طلبہ",
      active_students: "فعال",
      attendance_today: "آج کی حاضری",
      total_collected: "کل وصولی",
      balance_due: "بقایا رقم",
      student_records: "طلبہ کے ریکارڈ",
      attendance: "حاضری",
      fee_collection: "فیس وصولی",
      change_password: "پاس ورڈ تبدیل کریں",
      current_password: "موجودہ پاس ورڈ",
      new_password: "نیا پاس ورڈ (کم از کم 8 حروف)",
      confirm_password: "نیا پاس ورڈ تصدیق کریں",
      update_password: "پاس ورڈ اپ ڈیٹ کریں",
      pass_mismatch: "نیا پاس ورڈ اور تصدیق مماثل نہیں ہیں۔",
      pass_updated: "پاس ورڈ کامیابی سے اپ ڈیٹ ہو گیا!",
      pass_old_wrong: "موجودہ پاس ورڈ غلط ہے۔",
      pass_weak: "نیا پاس ورڈ کم از کم 8 حروف کا ہونا چاہیے۔",
      pass_failed: "پاس ورڈ اپ ڈیٹ کرنے میں ناکام۔",
      // Students
      students_title_prefix: "طلبہ کے ریکارڈ —",
      add_student: "طلبہ شامل کریں",
      student_name_ph: "طلبہ کا نام *",
      father_name_ph: "والد کا نام",
      class_ph: "کلاس (ناظرہ/حفظ/عالم)",
      age_ph: "عمر",
      gender_ph: "جنس",
      academic_year_ph: "تعلیمی سال (مثلاً 2026-27)",
      phone_ph: "فون",
      address_ph: "پتہ",
      search_ph: "نام / والد / کلاس سے تلاش کریں...",
      profile: "پروفائل",
      deactivate: "غیر فعال کریں",
      activate: "فعال کریں",
      student_profile: "طلبہ کا پروفائل",
      attendance_history: "حاضری کی تاریخ",
      fee_history: "فیس کی تاریخ",
      no_attendance: "کوئی حاضری ریکارڈ نہیں۔",
      no_fees: "کوئی فیس ریکارڈ نہیں۔",
      student_not_found: "طلبہ نہیں ملا",
      delete_confirm: "کیا یہ طلبہ حذف کریں؟",
      share_student_title: "📋 طلبہ کی تفصیلات",
      prompt_name: "نام:",
      prompt_father: "والد کا نام:",
      prompt_class: "کلاس:",
      prompt_age: "عمر:",
      prompt_gender: "جنس (مرد/عورت):",
      prompt_ay: "تعلیمی سال:",
      prompt_phone: "فون:",
      prompt_address: "پتہ:",
      // Attendance
      attendance_title_prefix: "حاضری —",
      date_label: "تاریخ:",
      save_attendance: "حاضری محفوظ کریں",
      share_absent: "غیر حاضر شیئر کریں",
      monthly_report: "ماہانہ رپورٹ",
      no_active_students: "کوئی فعال طلبہ نہیں ملا۔",
      month_label: "ماہ:",
      daily_view: "← روزانہ منظر",
      saved_records: "{n} ریکارڈ محفوظ ہوئے",
      no_absent: "اس تاریخ کے لیے کوئی غیر حاضر طلبہ نہیں۔",
      absent_students: "🚫 غیر حاضر طلبہ - {date}",
      sunday_holiday: "اتوار کی چھٹی — آج حاضری نہیں",
      holiday: "چھٹی",
      present_btn: "حاضر",
      absent_btn: "غیر حاضر",
      late_btn: "دیر سے",
      // Fees
      fees_title_prefix: "فیس وصولی —",
      share_pending: "بقایا شیئر کریں",
      total_actual: "کل مقررہ",
      total_paid: "کل ادا شدہ",
      total_balance: "کل بقایا",
      set_fee: "فیس مقرر کریں",
      add_payment: "ادائیگی شامل کریں",
      receipt: "رسید",
      history_btn: "تاریخ",
      remove: "حذف کریں",
      fee_amount_prompt: "کل فیس رقم (₹):",
      payment_amount_prompt: "ادائیگی رقم (₹):",
      remarks_prompt: "نوٹس (اختیاری):",
      remarks_prompt2: "نوٹس:",
      remove_fee_confirm: "کیا یہ فیس ریکارڈ حذف کریں؟",
      no_fee_records: "کوئی فیس ریکارڈ نہیں۔",
      fee_history_title: "فیس کی تاریخ:",
      no_pending: "اس ماہ کے لیے کوئی بقایا فیس نہیں۔",
      fee_pending: "💰 بقایا فیس - {month}",
      balance_due_label: "بقایا رقم:",
      fee_receipt: "فیس رسید",
      student_label: "طلبہ",
      total_fee_label: "کل فیس",
      popup_blocked: "پاپ اپ بلاک ہے۔ رسید پرنٹ کرنے کے لیے پاپ اپ کی اجازت دیں۔",
      // Admin
      admin_title_prefix: "ماسٹر ایڈمن —",
      approvals: "مدرسہ منظوریاں",
      approve: "منظور کریں",
      reject: "مسترد کریں",
      delete_madrasa_confirm: "کیا یہ مدرسہ اور اس کا تمام ڈیٹا حذف کریں؟",
      col_hash: "#",
      col_name: "نام",
      col_username: "یوزر نیم",
      col_status: "حالت",
      col_created: "تخلیق",
      col_actions: "ایکشنز"
    }
  };
  const LANG_KEY = 'madrasa_lang';
  function getLang(){ try { return localStorage.getItem(LANG_KEY) || 'en'; } catch(e){ return 'en'; } }
  window.t = function(key){
    const lang = getLang();
    return (I18N[lang] && I18N[lang][key]) || I18N.en[key] || key;
  };
  window.setLang = function(lang){
    try { localStorage.setItem(LANG_KEY, lang); } catch(e){}
    location.reload();
  };
  window.initI18n = function(){
    const lang = getLang();
    document.documentElement.lang = lang;
    if (lang === 'ur') {
      document.documentElement.dir = 'rtl';
      if (!document.getElementById('urdu-font')) {
        const l = document.createElement('link');
        l.id = 'urdu-font';
        l.rel = 'stylesheet';
        l.href = 'https://fonts.googleapis.com/css2?family=Noto+Nastaliq+Urdu:wght@400;600;700&display=swap';
        document.head.appendChild(l);
      }
      const st = document.createElement('style');
      st.id = 'urdu-style';
      st.textContent = 'body, input, select, button, textarea { font-family: "Noto Nastaliq Urdu", system-ui, sans-serif !important; }';
      document.head.appendChild(st);
    }
    document.querySelectorAll('[data-i18n]').forEach(el => {
      el.textContent = t(el.getAttribute('data-i18n'));
    });
    document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
      el.placeholder = t(el.getAttribute('data-i18n-placeholder'));
    });
    const st2 = document.createElement('style');
    st2.textContent = '.lang-toggle{background:#fff;color:#0f766e;border:none;padding:7px 14px;border-radius:20px;font-size:.85rem;cursor:pointer;font-weight:600;white-space:nowrap;}' +
      '.lang-toggle.fixed{position:fixed;top:12px;right:12px;z-index:9999;box-shadow:0 2px 6px rgba(0,0,0,.25);}' +
      '.header-right{display:flex;align-items:center;gap:12px;flex-wrap:wrap;}' +
      'header{flex-wrap:wrap;gap:8px;}';
    document.head.appendChild(st2);
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'lang-toggle';
    btn.textContent = lang === 'ur' ? 'English' : 'اردو';
    btn.setAttribute('aria-label', 'Switch language');
    btn.onclick = function(){ setLang(lang === 'ur' ? 'en' : 'ur'); };
    const header = document.querySelector('header');
    if (header) {
      const wrap = header.querySelector('.wrap');
      if (wrap) {
        wrap.appendChild(btn);
      } else {
        const right = document.createElement('div');
        right.className = 'header-right';
        const title = header.querySelector('h1');
        Array.from(header.children).forEach(function(child){
          if (child !== title) right.appendChild(child);
        });
        right.appendChild(btn);
        header.appendChild(right);
      }
    } else {
      btn.classList.add('fixed');
      document.body.appendChild(btn);
    }
  };
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', function(){
      navigator.serviceWorker.register('/sw.js').catch(function(){});
    });
  }
})();
