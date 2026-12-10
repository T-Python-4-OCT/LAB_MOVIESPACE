# تقرير لاب الصلاحيات (Groups & Permissions) — مشروع H&HMDb (MovieSpace)

## المطلوب في اللاب وما تم

| المطلوب | التطبيق |
|---|---|
| مجموعة **Editors**: قراءة وإضافة وتحديث وحذف على **الأفلام والممثلين فقط** | مجموعة `Editors` فيها 8 صلاحيات بالضبط: `movies.view/add/change/delete_movie` و`actors.view/add/change/delete_actor`، ولا شيء غيرها |
| مجموعة **Moderators**: حذف التعليقات **بدون** صلاحية التعديل عليها | مجموعة `Moderators` فيها صلاحية واحدة: `reviews.delete_review`. ما عندها `change_review`، والموقع ما فيه صفحة لتعديل التعليقات أصلًا |
| الباقي كما هو | الـ Admin بكل الصلاحيات ولم تتغير بياناته، ومجموعة `Viewer` (العرض فقط) كما هي، وكل تسجيل جديد يصير Viewer. ولم تُحذف قاعدة البيانات |

كل هذا بنظام Django المدمج فقط، بدون مكتبات خارجية.

## الحسابات بعد اللاب

| نوع الحساب | المجموعة | الأفلام | الممثلين | حذف التعليقات | لوحة الإدارة |
|---|---|---|---|---|---|
| **Admin** | superuser (حسابك) | عرض وإضافة وتعديل وحذف | عرض وإضافة وتعديل وحذف | ✔ | ✔ |
| **Editor** | `Editors` | عرض وإضافة وتعديل وحذف | عرض وإضافة وتعديل وحذف | ✘ (صفحة 403) | ✘ |
| **Moderator** | `Moderators` | عرض فقط (403 على أي تعديل) | عرض فقط | ✔ بدون تعديل | ✘ |
| **Viewer** | `Viewer` | عرض فقط | عرض فقط | ✘ | ✘ |

كل الحسابات المسجلة تقدر تتصفح وتقيّم وتكتب تعليقات، مثل قبل.

---

## 1) الملفات

### ملفات جديدة في هذا اللاب
| الملف | وظيفته |
|---|---|
| `accounts/migrations/0004_editors_moderators_groups.py` | يغيّر اسم مجموعة `Editor` القديمة إلى `Editors` ويعطيها صلاحيات الأفلام والممثلين كاملة، وينشئ `Moderators` بصلاحية `delete_review`. أعضاء Editor القدامى ينتقلون معها تلقائيًا، ولا يلمس المدير ولا البيانات |

### ملفات معدّلة
| الملف | التعديل |
|---|---|
| `core/permissions.py` | أسماء المجموعات (`Editors` و`Moderators` و`Viewer`) وأنواع الحسابات، و`user_role()` صارت تعرف Moderator |
| `accounts/roles.py` | صلاحيات كل مجموعة في مكان واحد بصيغة `"app.codename"` |
| `reviews/views.py` | view جديد `delete_review` يفحص `has_perm("reviews.delete_review")` ويقبل POST فقط |
| `reviews/urls.py` | رابط `reviews/<id>/delete/` |
| `movies/templates/movies/movie_detail.html` | زر «Delete review» جنب كل تعليق، يظهر بـ `{% if perms.reviews.delete_review %}` ويطلب تأكيدًا قبل الحذف |
| `templates/403.html` | رسالة توضح لكل نوع حساب وش يقدر يسوي |
| `accounts/templates/accounts/profile_detail.html` | «Account type» يعرض صلاحيات الأفلام والممثلين والتعليقات |
| `static/css/hhmdb.css` | شارة **MODERATOR** خضراء، ومكان زر حذف التعليق |
| `accounts/management/commands/create_demo_users.py` | صار ينشئ `moderator_demo` أيضًا |
| `accounts/test_permissions.py` | اختبارات المجموعات الجديدة (17 اختبارًا) |
| `core/context_processors.py`، `accounts/admin.py`، `README.md` | تحديث الوصف |

ما احتجنا نعدّل `actors/views.py`، لأنه كان أصلًا يفحص `actors.add_actor` وأخواتها. يكفي إن المجموعة صار عندها الصلاحية، فتظهر الأزرار وتشتغل الروابط.

---

## 2) شرح الكود

### صلاحيات المجموعات — `accounts/roles.py`
```python
GROUP_PERMISSIONS = {
    "Editors": [
        "movies.view_movie", "movies.add_movie", "movies.change_movie", "movies.delete_movie",
        "actors.view_actor", "actors.add_actor", "actors.change_actor", "actors.delete_actor",
    ],
    "Moderators": ["reviews.delete_review"],   # بدون change_review = لا يعدّل التعليقات
    "Viewer": ["movies.view_movie"],
}
```

### حذف التعليق — `reviews/views.py`
```python
def delete_review(request, review_id):
    review = get_object_or_404(Review.objects.select_related("movie"), pk=review_id)
    movie = review.movie
    # Delete Permission on reviews
    if not request.user.is_authenticated:
        return redirect_to_login(...)                     # زائر -> صفحة الدخول
    if not request.user.has_perm("reviews.delete_review"):
        return deny(request)                              # بلا صلاحية -> صفحة 403
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])           # فتح الرابط وحده لا يحذف شيئًا
    review.delete()
    messages.success(request, f"The review by {review.author_name} was deleted.")
    return redirect(f"{movie.get_absolute_url()}#reviews")
```

### الزر في القالب — `movie_detail.html`
```django
{% if perms.reviews.delete_review %}
  <form method="post" action="{% url 'reviews:delete_review' review.pk %}" data-confirm="Delete this review by ...?">
    {% csrf_token %}
    <button class="btn btn-danger-outline btn-sm" type="submit">Delete review</button>
  </form>
{% endif %}
```

### أزرار الأفلام والممثلين
كانت أصلًا مربوطة بـ `perms`:
- `{% if perms.movies.delete_movie %}` لزر Delete Movie.
- `{% if perms.actors.add_actor %}` لزر Add an actor.

الحين صارت تظهر للـ Editor تلقائيًا لأن مجموعته عندها الصلاحية.

**إخفاء الزر وحده لا يكفي:** كل رابط محمي في الـ view أيضًا. لو كتب Moderator الرابط `/movies/1/delete/` بنفسه تطلع له صفحة 403.

---

## 3) إدارة المجموعات والصلاحيات من Django Admin

ادخل `http://127.0.0.1:8000/admin/` بحساب المدير:

| المطلوب | الخطوات |
|---|---|
| رؤية صلاحيات مجموعة | **Groups** ← `Editors` أو `Moderators` ← القائمة اليمنى **Chosen permissions** |
| وضع مستخدم في مجموعة | **Users** ← المستخدم ← **Groups** ← انقل `Editors` أو `Moderators` أو `Viewer` ← Save |
| صلاحية فردية لمستخدم واحد | نفس الصفحة ← **User permissions** ← مثلًا `reviews | review | Can delete review` ← Save |
| معرفة من في كل مجموعة | **Users**: عمود «Groups» وفلتر **By groups** |

لا تفعّل **Staff status** ولا **Superuser status** للمجموعات الثلاث.

---

## 4) التشغيل

> الملف المضغوط **لا يحتوي `db.sqlite3`**. انسخه فوق مشروعك واترك قاعدة بياناتك كما هي.

```bash
source venv/Scripts/activate
python manage.py migrate      # يطبّق 0004: Editor -> Editors وينشئ Moderators
python manage.py create_demo_users --password "Demo-pass-2026"
python manage.py runserver
```

| الحساب التجريبي | المجموعة |
|---|---|
| `editor_demo` | Editors |
| `moderator_demo` | Moderators |
| `viewer_demo` | Viewer |

الأمر لا يغيّر حساب المدير، وتشغيله أكثر من مرة آمن. وإذا كان `editor_demo` موجودًا عندك من اللاب السابق، ينتقل إلى `Editors` تلقائيًا.

---

## 5) العرض أمام المدرب

افتح نافذة Incognito لكل حساب.

1. **Editor** (`editor_demo`):
   - شارة **EDITOR**.
   - افتح فيلمًا: يظهر **Edit Movie** و**Delete Movie**، ولا يظهر **Delete review**.
   - احذف فيلمًا تجريبيًا ← ينجح.
   - افتح صفحة ممثل: يظهر Edit وDelete، وأضف ممثلًا من القائمة ← ينجح.
2. **Moderator** (`moderator_demo`):
   - شارة **MODERATOR**.
   - افتح فيلمًا: يظهر زر **Delete review** جنب كل تعليق، ولا تظهر أزرار تعديل أو حذف الفيلم.
   - احذف تعليقًا ← رسالة تأكيد ثم تظهر «The review by … was deleted.».
   - اكتب `/movies/add/` أو `/actors/add/` ← **403**.
   - لا يوجد أي مكان لتعديل تعليق.
3. **Viewer** (`viewer_demo`):
   - لا يرى أي زر إدارة.
   - كل الروابط المحمية ترجع **403**، حتى حذف تعليقه هو.
4. **Admin**:
   - يرى كل الأزرار.
   - في **Admin panel ← Groups** اعرض صلاحيات `Editors` و`Moderators`.
5. **الاختبارات الآلية:** `python manage.py test` ← **90 اختبارًا ناجحًا**.

## 6) ما تغطيه الاختبارات (`accounts/test_permissions.py`)
- **صلاحيات المجموعات بالضبط:** Editors = 8 صلاحيات على الأفلام والممثلين فقط، وModerators = `delete_review` فقط، ومجموعة `Editor` القديمة لم تعد موجودة.
- **Editor:**
  - يضيف ويعدّل ويحذف الأفلام والممثلين.
  - لا يحذف التعليقات (403).
- **Moderator:**
  - يحذف التعليق بـ POST فقط: فتح الرابط يرجع 405، وبدون CSRF يرجع 403.
  - لا يملك `change_review`.
  - كل روابط الأفلام والممثلين ترجع له 403.
- **Viewer:** 403 على كل شيء، حتى حذف تعليقه.
- **الزائر:** يتحول لصفحة الدخول.
- **القوالب:** الأزرار تطابق `perms` لكل حساب، والشارة في الهيدر لكل نوع.
- **مرونة الصلاحيات:** تغيير مجموعة المستخدم وصلاحية فردية وإزالة صلاحية من مجموعة كلها تعمل.
- **سلامة المدير:** الحسابات التجريبية لا تمس المدير، وفقط المدير يدخل لوحة الإدارة.
