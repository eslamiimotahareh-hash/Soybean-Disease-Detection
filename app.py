
from flask import Flask, render_template, request, session, redirect, url_for
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "soybean-demo-secret-key")

# =====================================================
# 1. ویژگی‌های قابل انتخاب
# =====================================================

FEATURES = [
    {
        "name": "leaf_color",
        "fa": "رنگ برگ",
        "en": "Leaf color",
        "options": [
            ("green", "سبز", "Green"),
            ("yellow", "زرد", "Yellow"),
            ("brown", "قهوه‌ای", "Brown"),
            ("spotted", "لکه‌دار", "Spotted"),
        ],
    },
    {
        "name": "leaf_spots",
        "fa": "وجود لکه روی برگ",
        "en": "Leaf spots",
        "options": [
            ("none", "بدون لکه", "None"),
            ("small", "لکه‌های کوچک", "Small spots"),
            ("large", "لکه‌های بزرگ", "Large spots"),
        ],
    },
    {
        "name": "wilting",
        "fa": "پژمردگی گیاه",
        "en": "Plant wilting",
        "options": [
            ("no", "خیر", "No"),
            ("mild", "خفیف", "Mild"),
            ("severe", "شدید", "Severe"),
        ],
    },
    {
        "name": "stem_condition",
        "fa": "وضعیت ساقه",
        "en": "Stem condition",
        "options": [
            ("healthy", "سالم", "Healthy"),
            ("dark", "تیره‌شدگی", "Darkening"),
            ("lesions", "وجود زخم یا ضایعه", "Lesions"),
        ],
    },
    {
        "name": "root_condition",
        "fa": "وضعیت ریشه",
        "en": "Root condition",
        "options": [
            ("healthy", "سالم", "Healthy"),
            ("brown", "قهوه‌ای‌شدن", "Browning"),
            ("damaged", "آسیب‌دیده", "Damaged"),
        ],
    },
    {
        "name": "leaf_yellowing",
        "fa": "زردی برگ‌ها",
        "en": "Leaf yellowing",
        "options": [
            ("none", "ندارد", "None"),
            ("lower", "بیشتر در برگ‌های پایینی", "Mostly lower leaves"),
            ("all", "در بیشتر برگ‌ها", "Most leaves"),
        ],
    },
    {
        "name": "growth",
        "fa": "وضعیت رشد گیاه",
        "en": "Plant growth",
        "options": [
            ("normal", "طبیعی", "Normal"),
            ("slow", "کند", "Slow"),
            ("stunted", "بسیار کم یا متوقف", "Stunted"),
        ],
    },
    {
        "name": "humidity",
        "fa": "رطوبت خاک",
        "en": "Soil moisture",
        "options": [
            ("low", "کم", "Low"),
            ("normal", "متوسط", "Moderate"),
            ("high", "زیاد", "High"),
        ],
    },
    {
        "name": "insects",
        "fa": "مشاهده آفت یا حشره",
        "en": "Insects observed",
        "options": [
            ("no", "خیر", "No"),
            ("yes", "بله", "Yes"),
            ("unknown", "نامشخص", "Unknown"),
        ],
    },
    {
        "name": "spread",
        "fa": "گسترش علائم در مزرعه",
        "en": "Symptom spread",
        "options": [
            ("single", "فقط یک گیاه", "Single plant"),
            ("few", "چند گیاه", "A few plants"),
            ("many", "بخش زیادی از مزرعه", "Many plants"),
        ],
    },
]


# =====================================================
# 2. اطلاعات بیماری‌ها و روش‌های مدیریت
# =====================================================

DISEASES = {
    "phytophthora": {
        "fa": {
            "name": "پوسیدگی ریشه و ساقه فیتوفتورایی",
            "scientific": "Phytophthora sojae",
            "cause": "شبه‌قارچ خاکزاد Phytophthora sojae",
            "signs": "قهوه‌ای‌شدن ریشه، تیره‌شدن ساقه، پژمردگی و کاهش رشد.",
            "summary": "ترکیب آسیب ریشه، تیره‌شدن ساقه و رطوبت زیاد خاک می‌تواند با این بیماری سازگار باشد.",
            "treatment": [
                "ریشه و قسمت پایینی ساقه را بررسی کنید.",
                "از ماندابی‌شدن خاک جلوگیری کنید.",
                "زهکشی زمین را بهبود دهید.",
                "برای کشت آینده از ارقام مقاوم یا متحمل مناسب منطقه استفاده کنید.",
                "درباره مدیریت پیشگیرانه بذر با متخصص مشورت کنید.",
                "گیاهان به‌شدت آسیب‌دیده ممکن است به حالت سالم برنگردند.",
                "برای تأیید بیماری نمونه را به آزمایشگاه گیاه‌پزشکی ارسال کنید."
            ],
        },
        "en": {
            "name": "Phytophthora Root and Stem Rot",
            "scientific": "Phytophthora sojae",
            "cause": "The soilborne oomycete Phytophthora sojae",
            "signs": "Brown roots, darkened stems, wilting, and reduced growth.",
            "summary": "Root damage with stem discoloration and wet soil may be compatible with this disease.",
            "treatment": [
                "Inspect roots and lower stems.",
                "Prevent waterlogging.",
                "Improve field drainage.",
                "Use locally suitable resistant varieties.",
                "Discuss preventive seed management with a specialist.",
                "Severely affected plants may not recover.",
                "Submit samples for laboratory confirmation."
            ],
        },
    },

    "sds": {
        "fa": {
            "name": "سندرم مرگ ناگهانی سویا",
            "scientific": "Fusarium virguliforme",
            "cause": "قارچ خاکزاد Fusarium virguliforme",
            "signs": "زردی بین رگبرگ‌ها، قهوه‌ای‌شدن بافت برگ و احتمال پوسیدگی ریشه.",
            "summary": "ترکیب زردی برگ‌ها و مشکلات ریشه ممکن است با سندرم مرگ ناگهانی سویا سازگار باشد.",
            "treatment": [
                "ریشه و قسمت پایینی ساقه را بررسی کنید.",
                "الگوی زردی بین رگبرگ‌ها را بررسی کنید.",
                "نمونه را برای تشخیص آزمایشگاهی ارسال کنید.",
                "برای گیاهان علامت‌دار درمان نجات‌بخش مؤثری وجود ندارد.",
                "قارچ‌کش برگی این بیماری ریشه‌زاد را درمان نمی‌کند.",
                "برای کشت آینده از ارقام مقاوم یا متحمل مناسب استفاده کنید.",
                "زهکشی خاک را بهبود دهید.",
                "نماتد کیستی سویا را نیز بررسی کنید."
            ],
        },
        "en": {
            "name": "Soybean Sudden Death Syndrome",
            "scientific": "Fusarium virguliforme",
            "cause": "The soilborne fungus Fusarium virguliforme",
            "signs": "Interveinal yellowing, browning of leaf tissue, and possible root rot.",
            "summary": "Leaf yellowing combined with root symptoms may be compatible with sudden death syndrome.",
            "treatment": [
                "Inspect roots and lower stems.",
                "Check for interveinal yellowing.",
                "Submit a sample for laboratory diagnosis.",
                "There is no effective rescue treatment for symptomatic plants.",
                "Foliar fungicides do not cure this root disease.",
                "Use locally suitable resistant varieties.",
                "Improve soil drainage.",
                "Check for soybean cyst nematode."
            ],
        },
    },

    "frogeye": {
        "fa": {
            "name": "لکه‌برگی چشم‌قورباغه‌ای سویا",
            "scientific": "Cercospora sojina",
            "cause": "قارچ Cercospora sojina",
            "signs": "لکه‌های گرد یا زاویه‌دار با مرکز روشن و حاشیه تیره.",
            "summary": "لکه‌های متعدد برگ می‌توانند با این بیماری سازگار باشند؛ شکل لکه باید بررسی شود.",
            "treatment": [
                "از برگ‌های دارای لکه عکس واضح تهیه کنید.",
                "مرکز روشن و حاشیه تیره لکه‌ها را بررسی کنید.",
                "از ارقام مقاوم استفاده کنید.",
                "بقایای آلوده گیاهی را مدیریت کنید.",
                "تناوب زراعی مناسب داشته باشید.",
                "گسترش لکه‌ها را بررسی کنید.",
                "برای انتخاب قارچ‌کش با کارشناس محلی مشورت کنید."
            ],
        },
        "en": {
            "name": "Frogeye Leaf Spot",
            "scientific": "Cercospora sojina",
            "cause": "The fungus Cercospora sojina",
            "signs": "Circular or angular spots with pale centers and darker margins.",
            "summary": "Multiple leaf spots may be compatible with frogeye leaf spot.",
            "treatment": [
                "Photograph affected leaves.",
                "Check for pale centers and dark margins.",
                "Use resistant varieties.",
                "Manage infected crop residue.",
                "Use suitable crop rotation.",
                "Monitor symptom spread.",
                "Consult a local specialist before fungicide use."
            ],
        },
    },

    "pest": {
        "fa": {
            "name": "احتمال آسیب آفات سویا",
            "scientific": "Insect or Pest Damage",
            "cause": "احتمال آسیب ناشی از حشرات یا آفات برگ‌خوار",
            "signs": "مشاهده حشره همراه با آثار تغذیه، سوراخ یا آسیب برگ.",
            "summary": "مشاهده حشره همراه با آسیب برگ احتمال خسارت آفات را مطرح می‌کند.",
            "treatment": [
                "سطح زیرین برگ‌ها را بررسی کنید.",
                "از حشره و آثار آسیب عکس تهیه کنید.",
                "نوع آفت و شدت خسارت را مشخص کنید.",
                "از روش‌های مدیریت تلفیقی آفات استفاده کنید.",
                "برای انتخاب روش کنترل با کارشناس گیاه‌پزشکی مشورت کنید."
            ],
        },
        "en": {
            "name": "Possible Insect or Pest Damage",
            "scientific": "Insect or Pest Damage",
            "cause": "Possible damage from insects or leaf-feeding pests",
            "signs": "Observed insects with feeding marks, holes, or leaf damage.",
            "summary": "Observed insects together with leaf damage suggest possible pest injury.",
            "treatment": [
                "Inspect the undersides of leaves.",
                "Photograph insects and damage.",
                "Identify the pest and assess damage.",
                "Use integrated pest management.",
                "Consult a plant specialist."
            ],
        },
    },

    "stress": {
        "fa": {
            "name": "تنش محیطی یا تغذیه‌ای",
            "scientific": "Environmental or Nutritional Stress",
            "cause": "احتمال نامناسب‌بودن آبیاری، خاک یا تغذیه گیاه",
            "signs": "زردی برگ، کاهش رشد و نبود الگوی اختصاصی بیماری.",
            "summary": "علائم ممکن است به تنش محیطی یا تغذیه‌ای مربوط باشند و لزوماً بیماری عفونی نیستند.",
            "treatment": [
                "برنامه آبیاری و زهکشی زمین را بررسی کنید.",
                "برای شناسایی کمبود عناصر غذایی آزمایش خاک انجام دهید.",
                "در صورت نیاز آزمایش بافت گیاهی انجام دهید.",
                "کود را بر اساس نتیجه آزمایش مصرف کنید.",
                "از کم‌آبی طولانی یا آبیاری بیش از حد جلوگیری کنید.",
                "در صورت ادامه علائم، بیماری‌ها و آفات را دوباره بررسی کنید."
            ],
        },
        "en": {
            "name": "Environmental or Nutritional Stress",
            "scientific": "Environmental or Nutritional Stress",
            "cause": "Possible irrigation, soil, or plant nutrition problems",
            "signs": "Leaf yellowing, reduced growth, and no specific disease pattern.",
            "summary": "Symptoms may be related to environmental or nutritional stress rather than an infectious disease.",
            "treatment": [
                "Check irrigation and drainage.",
                "Perform soil testing.",
                "Consider plant tissue testing.",
                "Apply fertilizer according to test results.",
                "Avoid prolonged drought or excessive watering.",
                "Reassess pests and diseases if symptoms continue."
            ],
        },
    },
}


# =====================================================
# 3. آماده‌سازی ویژگی‌ها
# =====================================================

def build_features(lang):
    return [
        {
            "name": feature["name"],
            "label": feature["fa"] if lang == "fa" else feature["en"],
            "options": {
                value: fa_label if lang == "fa" else en_label
                for value, fa_label, en_label in feature["options"]
            }
        }
        for feature in FEATURES
    ]


# =====================================================
# 4. موتور تشخیص قاعده‌محور
# =====================================================

def assess_plant(data, lang):

    scores = {
        "phytophthora": 0,
        "sds": 0,
        "frogeye": 0,
        "pest": 0,
        "stress": 0,
    }

    evidence = {key: [] for key in scores}

    def add(key, points, fa_text, en_text):
        scores[key] += points
        evidence[key].append(fa_text if lang == "fa" else en_text)

    # فیتوفتورا: ترکیب ریشه، ساقه و رطوبت
    if (
        data["root_condition"] in ("brown", "damaged")
        and data["stem_condition"] == "dark"
        and data["humidity"] == "high"
    ):
        add("phytophthora", 5,
            "آسیب ریشه همراه با تیره‌شدن ساقه و رطوبت زیاد",
            "Root damage with darkened stem and high moisture")

    if data["root_condition"] == "brown":
        add("phytophthora", 2, "قهوه‌ای‌شدن ریشه", "Brown roots")
        add("sds", 2, "قهوه‌ای‌شدن ریشه", "Brown roots")

    if data["root_condition"] == "damaged":
        add("phytophthora", 2, "آسیب ریشه", "Root damage")
        add("sds", 1, "آسیب ریشه", "Root damage")

    if data["stem_condition"] == "dark":
        add("phytophthora", 3, "تیره‌شدن ساقه", "Darkened stem")

    if data["stem_condition"] == "lesions":
        add("phytophthora", 1, "وجود ضایعه ساقه", "Stem lesions")
        add("pest", 1, "وجود ضایعه ساقه", "Stem lesions")

    if data["humidity"] == "high":
        add("phytophthora", 2, "رطوبت زیاد خاک", "High soil moisture")
        add("sds", 1, "رطوبت زیاد خاک", "High soil moisture")

    elif data["humidity"] == "low":
        add("stress", 3, "رطوبت کم خاک", "Low soil moisture")

    # پژمردگی
    if data["wilting"] == "severe":
        add("phytophthora", 2, "پژمردگی شدید", "Severe wilting")
        add("sds", 1, "پژمردگی شدید", "Severe wilting")
        add("stress", 1, "پژمردگی شدید", "Severe wilting")

    elif data["wilting"] == "mild":
        add("sds", 1, "پژمردگی خفیف", "Mild wilting")
        add("stress", 1, "پژمردگی خفیف", "Mild wilting")

    # رشد
    if data["growth"] == "stunted":
        add("phytophthora", 1, "کاهش شدید رشد", "Severely reduced growth")
        add("sds", 1, "کاهش شدید رشد", "Severely reduced growth")
        add("stress", 2, "کاهش شدید رشد", "Severely reduced growth")

    elif data["growth"] == "slow":
        add("stress", 2, "رشد کند", "Slow growth")
        add("sds", 1, "رشد کند", "Slow growth")

    # زردی برگ
    if data["leaf_yellowing"] == "lower":
        add("sds", 3, "زردی بیشتر برگ‌های پایینی", "Yellowing mainly on lower leaves")
        add("stress", 1, "زردی برگ‌های پایینی", "Lower leaf yellowing")

    elif data["leaf_yellowing"] == "all":
        add("sds", 1, "زردی بیشتر برگ‌ها", "Yellowing on most leaves")
        add("stress", 2, "زردی بیشتر برگ‌ها", "Yellowing on most leaves")

    if data["leaf_color"] == "yellow":
        add("sds", 1, "زردی برگ", "Yellow leaves")
        add("stress", 1, "تغییر رنگ برگ", "Yellow leaf color")

    elif data["leaf_color"] == "brown":
        add("stress", 1, "قهوه‌ای‌شدن برگ", "Brown leaf color")

    # لکه‌های برگ
    if data["leaf_spots"] == "small":
        add("frogeye", 3, "لکه‌های کوچک برگ", "Small leaf spots")
        add("pest", 1, "وجود لکه برگ", "Leaf spots")

    elif data["leaf_spots"] == "large":
        add("frogeye", 2, "لکه‌های بزرگ برگ", "Large leaf spots")
        add("pest", 1, "لکه‌های بزرگ", "Large spots")

    if data["leaf_color"] == "spotted":
        add("frogeye", 2, "برگ لکه‌دار", "Spotted leaves")
        add("pest", 1, "برگ لکه‌دار", "Spotted leaves")

    # حشرات
    if data["insects"] == "yes":
        add("pest", 4, "مشاهده حشره یا آفت", "Insects observed")

    # گسترش علائم
    if data["spread"] == "few":
        add("frogeye", 1, "گسترش در چند گیاه", "Symptoms on several plants")
        add("phytophthora", 1, "گسترش در چند گیاه", "Symptoms on several plants")

    elif data["spread"] == "many":
        add("frogeye", 1, "گسترش در بخش زیادی از مزرعه", "Symptoms across much of field")
        add("sds", 1, "گسترش در بخش زیادی از مزرعه", "Symptoms across much of field")
        add("stress", 1, "گسترش در بخش زیادی از مزرعه", "Symptoms across much of field")

    # بررسی علائم ناسازگار
    if data["root_condition"] == "healthy":
        scores["phytophthora"] -= 2
        scores["sds"] -= 1
        add("stress", 1, "ریشه سالم", "Healthy roots")

    if data["stem_condition"] == "healthy":
        scores["phytophthora"] -= 1
        add("stress", 1, "ساقه سالم", "Healthy stem")

    if data["humidity"] == "low":
        scores["phytophthora"] -= 1

    if data["leaf_spots"] == "none":
        scores["frogeye"] -= 2

    if data["insects"] == "no":
        scores["pest"] -= 2

    if data["growth"] == "normal":
        scores["stress"] -= 1

    scores = {key: max(0, value) for key, value in scores.items()}

    minimum = {
        "phytophthora": 5,
        "sds": 5,
        "frogeye": 4,
        "pest": 4,
        "stress": 4,
    }

    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)

    best_key, best_score = ranked[0]
    second_key, second_score = ranked[1]

    # اصلاح انتخاب نتیجه:
    # حتی اگر امتیازها پایین باشند، نتیجه‌ای برای نمایش انتخاب می‌شود.
    # در صورت نبود هرگونه امتیاز، تنش محیطی به‌عنوان وضعیت احتمالی نمایش داده می‌شود.
    if best_score == 0:
        best_key = "stress"
        best_score = 1

    disease = DISEASES[best_key][lang]

    # نتیجه‌های نزدیک به‌عنوان احتمال‌های دیگر در گزارش نگهداری می‌شوند.
    possible = []

    for key, score in ranked[1:]:
        if score >= minimum[key] and best_score - score <= 3:
            possible.append({
                "name": DISEASES[key][lang]["name"],
                "score": score
            })

    reference_scores = {
        "phytophthora": 15,
        "sds": 12,
        "frogeye": 9,
        "pest": 8,
        "stress": 10,
    }

    match_score = min(
        100,
        max(1, round(best_score / reference_scores[best_key] * 100))
    )

    summary = disease["summary"]

    if evidence[best_key]:
        heading = (
            "\n\nدلایل مؤثر در این نتیجه:\n"
            if lang == "fa"
            else "\n\nEvidence supporting this result:\n"
        )
        summary += heading + "\n".join(
            "• " + item for item in evidence[best_key]
        )

    result = {
        "name": disease["name"],
        "en": DISEASES[best_key]["en"]["name"],
        "scientific": disease["scientific"],
        "cause": disease["cause"],
        "signs": disease["signs"],
        "summary": summary,
        "steps": disease["treatment"],
        "possible": possible,
        "evidence": evidence[best_key],
    }

    return result, match_score


# =====================================================
# 5. نتیجه نامشخص
# =====================================================

def unknown_result(lang, ambiguous=False, alternatives=None):

    alternatives = alternatives or []

    if lang == "fa":
        summary = (
            "دو یا چند وضعیت امتیاز نزدیکی دارند و انتخاب یک نتیجه اصلی قابل اتکا نیست."
            if ambiguous
            else "اطلاعات ثبت‌شده برای شناسایی یک بیماری مشخص کافی نیست."
        )

        return {
            "name": "تشخیص نامشخص",
            "en": "Undetermined Diagnosis",
            "scientific": "Undetermined",
            "cause": "علت هنوز مشخص نیست.",
            "signs": "اطلاعات موجود برای تشخیص کافی نیست.",
            "summary": summary,
            "steps": [
                "از برگ‌های سالم و آسیب‌دیده عکس تهیه کنید.",
                "ریشه و قسمت پایینی ساقه را بررسی کنید.",
                "رطوبت و زهکشی خاک را بررسی کنید.",
                "شکل و محل قرارگیری لکه‌های برگ را بررسی کنید.",
                "در صورت ادامه علائم، نمونه را به آزمایشگاه گیاه‌پزشکی ارسال کنید."
            ],
            "possible": [{"name": name, "score": None} for name in alternatives],
            "evidence": []
        }

    return {
        "name": "Undetermined Diagnosis",
        "en": "Undetermined Diagnosis",
        "scientific": "Undetermined",
        "cause": "The cause has not been identified.",
        "signs": "Available information is insufficient.",
        "summary": (
            "Two or more conditions have similar scores."
            if ambiguous
            else "The submitted information is insufficient to identify one condition."
        ),
        "steps": [
            "Photograph healthy and affected leaves.",
            "Inspect roots and lower stems.",
            "Check soil moisture and drainage.",
            "Examine leaf spot patterns.",
            "Submit a sample for laboratory diagnosis if symptoms continue."
        ],
        "possible": [{"name": name, "score": None} for name in alternatives],
        "evidence": []
    }


# =====================================================
# 6. صفحه اصلی
# =====================================================

@app.route("/", methods=["GET", "POST"])
def index():

    lang = request.args.get("lang") or session.get("lang", "fa")

    if lang not in ("fa", "en"):
        lang = "fa"

    session["lang"] = lang

    result = None
    confidence = None
    error = None
    description = ""
    selected = {}

    if request.method == "POST":

        submitted_lang = request.form.get("lang", lang)

        if submitted_lang in ("fa", "en"):
            lang = submitted_lang

        session["lang"] = lang

        selected = {
            feature["name"]: request.form.get(feature["name"], "")
            for feature in FEATURES
        }

        description = request.form.get("customer_description", "").strip()[:2000]

        valid_options = {
            feature["name"]: {option[0] for option in feature["options"]}
            for feature in FEATURES
        }

        invalid = [
            key for key, value in selected.items()
            if value not in valid_options[key]
        ]

        if invalid:
            error = (
                f"لطفاً همه {len(FEATURES)} گزینه را به‌درستی انتخاب کنید."
                if lang == "fa"
                else f"Please select valid options for all {len(FEATURES)} fields."
            )
        else:
            result, confidence = assess_plant(selected, lang)

    return render_template(
        "index.html",
        lang=lang,
        features=build_features(lang),
        result=result,
        confidence=confidence,
        error=error,
        description=description,
        selected=selected,
    )


# =====================================================
# 7. تغییر زبان
# =====================================================

@app.route("/language/<lang>")
def change_language(lang):

    if lang in ("fa", "en"):
        session["lang"] = lang

    return redirect(
        url_for(
            "index",
            lang=lang if lang in ("fa", "en") else "fa"
        )
    )


# =====================================================
# 8. اجرای برنامه
# =====================================================

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
