"""Render a separate illustrative preview, not a full exam or assessment key."""
from pathlib import Path
import sys
from weasyprint import HTML
from seed_station import svg,labels
from compose_figure import compose
from functional_diagrams import global_diagram
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
probe='<p dir="rtl">محرك النقل <span dir="ltr" style="display:inline-block;unicode-bidi:isolate">M2</span> — التوتر <span dir="ltr" style="display:inline-block;unicode-bidi:isolate">24 V</span> — النشاط <span dir="ltr" style="display:inline-block;unicode-bidi:isolate">A-0</span></p>'
h='<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8"><style>@page{size:A4;margin:14mm}body{font-family:Noto Naskh Arabic,Amiri,serif;font-size:12pt;line-height:1.5}h1{font-size:19pt}h2{font-size:15pt;border-bottom:1px solid #333}p{margin:4px 0} .technical-figure > svg{position:absolute!important;max-width:none!important;margin:0!important}</style><h1>الرسم التقني والإخراج العربي الاحترافي</h1><p>مثال توضيحي غير مقياسي لمحطة فحص الأكياس وفرزها.</p><h2>المناولة الهيكلية</h2>'+compose(svg,labels,178)+'<h2>التحليل الوظيفي</h2>'+global_diagram()+'<h2>مسبار اتجاه الرموز</h2>'+probe+'</html>'
(out/'example.html').write_text(h,encoding='utf-8');HTML(string=h).write_pdf(out/'example.pdf')
