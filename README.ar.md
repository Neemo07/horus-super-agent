<div align="center" dir="rtl">

<img src="assets/horus-hero.jpg" alt="Horus Super Agent — OpenCode وAntigravity وDeepSeek Harness" width="100%" />

# Horus Super Agent

**منسّق موجات DAG متعدد المنصات وحزمة هندسية من 49 سكيلز لـ [OpenCode](https://opencode.ai) وGoogle Antigravity وDeepSeek Harness Desktop App (`dsh`).**

مواصفات قبل الكود · وكلاء متوازون بأقفال ملفات · إغلاق مهام مثبت بدليل آلياً · ذاكرة من 4 طبقات بلا تداخل · صفر تضخم في الكتالوج.

[![CI](https://github.com/Neemo07/horus-super-agent/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)
[![Version](https://img.shields.io/github/v/release/Neemo07/horus-super-agent?style=flat-square)](https://github.com/Neemo07/horus-super-agent/releases)
[![License](https://img.shields.io/badge/license-MIT-22c55e?style=flat-square)](LICENSE)

</div>

> هذه ترجمة عربية للـ README الرئيسي. عند أي اختلاف، النص الإنجليزي في [README.md](README.md) هو المرجع.

---

## ليه Horus موجود؟

أغلب إعدادات وكلاء البرمجة بتنهار بنفس الطرق المتوقعة: بتكتب كود قبل ما تقفل المتطلبات، وبتعلّم على «تم» من غير دليل، وبتحرق السياق في إعادة قراءة ملفات خام، وبتكتب فوق بعضها في الشغل المتوازي، أو بتنفخ برومبت النظام بعشرات السكيلز المتداخلة.

Horus بيخلي الأعطال دي صعبة بنيوياً — على **OpenCode (V1/V2)** و**Google Antigravity** و**DeepSeek Harness (`dsh`)**:

| نمط الفشل | إزاي Horus بيمنعه |
| :--- | :--- |
| كود قبل المواصفات | بوابة انطلاق تكيفية + `vibe-grill` / `brainstorming` بتقفل `PRD.md` والشرائح العمودية قبل التحرير |
| «تم» باليد | `plan.py done <id> --run "<cmd>"` بيطلب exit code `0` وبيكتب أدلة SHA-256 وسجلات في `evidence/`؛ أي `[x]` متعدّل باليد بيطلع `UNPROVEN` في `plan.py verify` |
| فحوصات لا تثبت شيئاً | الأوامر الفارغة مرفوضة، و`accept:` بينسخ الأمر، ومهام `[T3]` محتاجة فرضية وفحصين مختلفين ناجحين |
| انحراف وتضخم السياق | مكدس من 4 طبقات: رسم AST بـ `graphify` + صندوق FTS5 بـ `horus-context-mode` + ويكي `horus-memory` + `HANDOFF.md` |
| تصادم تحرير متوازي | كل مهمة في الموجة بتعلن `OWNED_FILES`؛ والتنفيذ المتزامن لمجموعات ملفات منفصلة تماماً فقط |
| تضخم كتالوج السكيلز | سقف آلي صارم بيفرضه `validate_horus.py`: كل وصف سكيلز ≤ 150 حرف (`5,137` حرف إجمالاً عبر 49 سكيلز)، **0** تكرار في الأدلة الفرعية |
| مجاملة في المراجعة الذاتية | مراجع للقراءة فقط بيشغّل لينترات واختبارات حتمية (`mypy`, `ruff`, `bandit`, `semgrep`, `pytest`, `tsc`, `playwright`) وبيرجع `PASS`/`FAIL` بدليل `file:line` |

## المعمارية ومحرك التنفيذ

```text
طلب المستخدم ← horus (المنسّق الأساسي)
  ← بوابة نطاق ومخاطر
    ← مسار أخضر (MVP): vibe-grill ← PRD.md ← vibe-spec-plan ← IMPLEMENTATION_PLAN.md
    ← ميزة مفتوحة: brainstorming
    ← مهمة واضحة على ريبو موجود: تنفيذ مباشر
  ← مجدول موجات DAG (plan.py start + أقفال OWNED_FILES)
    ← architect / c-engineer / web-engineer / ui-gui-engineer / re-analyst (بالتوازي عند الانفصال)
    ← reviewer (للقراءة فقط، محققات حتمية)
      ← FAIL (٣ محاولات تصعيد كحد أقصى) أو PASS ← plan.py done --run (أدلة)
```

| المسار | المحفّز | التسلسل |
| :--- | :--- | :--- |
| `TRIVIAL` | ملف واحد أو أقل | عامل ← تحقق |
| `STANDARD` | ميزة متعددة الملفات | architect ← موجة عمال متوازية ← reviewer |
| `REVERSE-ENGINEERING` | ثنائي / PE / نقل C++ قديم | re-analyst ← c-engineer ← reviewer |
| `WEB` | منتج ويب كامل | architect ← web-engineer (+ ui-gui-engineer) ← Playwright E2E ← reviewer ← vibe-test-gate |
| `CORE + UI` | تطبيق سطح مكتب أصلي | architect يجمّد العقد ← c-engineer + ui-gui-engineer ← بناء تكامل ← reviewer |
| `AUDIT / HARDENING` | تدقيق أمني أو مراجعة كود | security-audit ← اختيار إصلاحات ← موجة عمال ← reviewer |

## التثبيت

**المتطلبات:** Python 3.10+ (مختبر في CI على 3.10–3.15، وبلا أي تبعيات خارجية لسكربتات Horus)، PowerShell 5.1+ أو Bash، وNode.js 22.5+ (فقط لو فعّلت MCP الـ `horus-context-mode` المبني على `node:sqlite`).

```powershell
# ويندوز — تثبيت عالمي مستقل للمنصات الثلاث كلها (الموصى به)
.\install.ps1 -Mode global -Harness all -ApplyDshProfiles
```

```bash
# لينكس / ماك
bash install.sh global --harness all --apply-dsh-profiles
```

التثبيت لكل مشروع على حدة، وتفاصيل التخطيط متعدد المنصات (OpenCode / Antigravity / DSH)، وسلوك الترقية الآمن (نسخ احتياطية قبل الاستبدال، وتخطي الروابط الرمزية) — كلها في الـ README الإنجليزي. ملاحظة ترقية مهمة: عند الترقية العالمية لـ OpenCode لا تستخدم `-ForceConfig` حتى تبقى مداخل MCP في `opencode.json` العام كما هي لو كنت تستخدم `ai-memory`.

## الذاكرة والسياق من 4 طبقات

| الطبقة | المسؤولية | التخزين |
| :--- | :--- | :--- |
| 1. طوبولوجيا الكود (`graphify`) | رسم AST ثابت: رموز ومستدعون وعقد محورية ونصف قطر تأثير | `<repo>/graphify-out/graph.json` |
| 2. ذاكرة عابرة للجلسات (`horus-memory` / `ai-memory`) | ويكي Markdown دائمة عبر الجلسات والمشاريع والوكلاء | `~/.local/share/ai-memory/` |
| 3. صندوق المخرجات (`horus-context-mode`) | فهرسة SQLite FTS5 وتنفيذ معزول لإبقاء السجلات الضخمة خارج السياق | `~/.horus-context-mode/context.db` |
| 4. دليل التنفيذ (`plan.py`) | خطة DAG الحالية وأقفال الملفات وسجلات إثبات SHA-256 والأوامر | `<repo>/task_plan.md` و`evidence/` و`HANDOFF.md` |

## الوكلاء السبعة

| الوكيل | الدور | يكتب؟ |
| :--- | :--- | :--- |
| `horus` | المنسّق الأساسي: تخطيط، موجات متوازية، استطلاعات تفاعلية، بوابات إثبات | ينسق |
| `architect` | معماري أنظمة وويب وسحابة وواجهات (للقراءة فقط) | لا |
| `c-engineer` | هندسة C17/23 وC++20/Win32 بصفر UB | ملفاته المملوكة |
| `ui-gui-engineer` | Win32/Direct2D وImGui وGTK4 وSDL3 وواجهات ويب حديثة | ملفاته المملوكة |
| `web-engineer` | React/Next.js وSupabase/Postgres وتسليم موثّق بـ Playwright | ملفاته المملوكة |
| `re-analyst` | تحليل ثنائيات Ghidra/IDA إلى مواصفات مؤرضة بـ VA/RVA (للقراءة فقط) | لا |
| `reviewer` | تدقيق عدائي: مواصفات وأمن وسلامة ذاكرة وABI وأقفال ملفات ومحققات حتمية (للقراءة فقط) | لا |

## الأوامر (28)

منها: `/horus-init` (معالج الانطلاق)، `/horus-status`، `/horus-resume` (استرداد بعد الانضغاط)، `/horus-review`، `/rigor`، `/vibe`، `/graphify`، `/browser`، `/re` (الهندسة العكسية الموحدة)، `/diagnose`، `/humanize`، `/deslop`، `/figma`، `/diagram`، `/ocr-review`، `/modernize`، `/portfolio`، `/reach`، `/horus-context`، `/horus-memory`، `/horus-foundry`، `/horus-todo`، `/design`، `/hillclimb`، `/enhance`، `/craft`، `/partner`، `/security`. التفاصيل الكاملة بالجدول في الـ README الإنجليزي.

## الـ 49 سكيلز

49 سكيلز عليا بميزانية وصف صارمة (≤ 150 حرفاً لكل وصف، `5,137` حرف إجمالاً — يتحقق منها `validate_horus.py` وتحرسها `scripts/gen_skills_index.py --check` في الـ CI). المجموعات الثقيلة بتستخدم الإفصاح التدريجي فلا يُحمّل إلا المرجع الدقيق المطلوب. المصدر الكامل للمصدر العلوي لكل سكيلز في [SKILLS.md](SKILLS.md).

## الأدوات والتحقق

```bash
# تبعية الاختبار (نفس النسخة المثبتة في CI)
python -m pip install pyyaml==6.0.4

# التحقق من المنصة المثبتة (OpenCode / Antigravity / DSH)
python scripts/validate_horus.py

# حارس انحراف أرقام الكتالوج في README
python scripts/gen_skills_index.py --check

# إعادة توليد قياسات الكتالوج المقاسة فعلياً
python scripts/benchmark_catalog.py

# تشغيل الاختبارات (من غير __pycache__)
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v

# لينت السكربتات الأولى
python -m ruff check scripts tests
```

الأدوات الأساسية: بوابات الدليل `plan.py`، ومنصات العمل الخلفية المتوازية `horus_foundry.py`، وقائمة Todo المتتبعة بـ git مع شريط جانبي حي `horus_todo.py`، وإصلاح OpenCode DB بـ `migrate-opencode-db.py` (والغلاف السريع `finish-db-migration.ps1` في جذر الريبو).

## المساهمة

اتبع `writing-skills` عند إضافة سكيلز: `name:` مساوٍ لاسم المجلد، و`description:` ≤ 150 حرفاً، وصفر تصادم في الأدلة الفرعية، ثم شغّل `validate_horus.py` والاختبارات. التفاصيل في [CONTRIBUTING.md](CONTRIBUTING.md)، وسياسة الإبلاغ الأمني في [SECURITY.md](SECURITY.md).

## الترخيص

[MIT](LICENSE)
