# CivilKit 🏗️

مكتبة بايثون صغيرة ومختبَرة لحسابات الهندسة المدنية — مصممة للطلاب
والمهندسين الذين يحتاجون أرقامًا سريعة وموثوقة للكمرات والمقاطع
وخلطات الخرسانة وحديد التسليح وضغط التربة.

> ⚠️ للتعليم والتقديرات الأولية فقط. تحقق دائمًا من التصميم وفق
> الكود المعمول به (ACI 318 / كود البناء السعودي SBC) ومهندس مرخص.

## التثبيت

```bash
pip install civilkit
```

## أمثلة سريعة

```python
from civilkit import beams, design, footings

# كمرة بسيطة الارتكاز: حمل موزع 10 كيلونيوتن/م على بحر 6 م
r = beams.simply_supported_udl(w=10, length=6)
print(r.max_moment)  # 45.0 kN*m

# حديد التسليح المطلوب لعزم 200 kN*m (ACI 318)
req = design.required_steel(mu_knm=200, b_mm=300, d_mm=540, fc_mpa=28, fy_mpa=420)
print(req.as_required_mm2)

# مقاس قاعدة منفصلة مربعة
f = footings.size_square_footing(service_load_kn=1000, allowable_kpa=200)
print(f.side_m)
```

## الوحدات

| الوحدة | الوظيفة |
|---|---|
| `civilkit.beams` | ردود الأفعال والقص والعزم والترخيم |
| `civilkit.sections` | خصائص المقاطع (مساحة، عزم قصور، معامل مقطع) |
| `civilkit.concrete` | خلطات خرسانية اسمية وكميات المواد |
| `civilkit.rebar` | مساحة ووزن وتباعد حديد التسليح |
| `civilkit.soil` | ضغط التربة الجانبي (Rankine) |
| `civilkit.design` | تصميم ACI 318: انحناء (مفرد/مزدوج التسليح)، قص، أعمدة + مخطط P-M |
| `civilkit.footings` | مقاسات القواعد المنفصلة |
| `civilkit.diagrams` | بيانات مخططات القص والعزم |
| `civilkit.hydraulics` | جريان القنوات المفتوحة (Manning) وفقد الضغط في الأنابيب |
| `civilkit.loads` | تراكيب الأحمال ASCE 7 (LRFD) |
| `civilkit.surveying` | الاتجاهات والزوايا وإحداثيات المضلع |
| `civilkit.geotech` | قدرة تحمل التربة (Terzaghi) |
| `civilkit.transportation` | المنحنيات الأفقية ومسافة الرؤية للتوقف |
| `civilkit.estimating` | كميات الحفر والطوب |
| `civilkit.units` | تحويل الوحدات إلى النظام الدولي |

المساهمات مرحب بها — راجع [CONTRIBUTING.md](CONTRIBUTING.md).
الرخصة: MIT.
