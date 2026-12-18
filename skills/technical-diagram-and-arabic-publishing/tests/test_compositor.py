import unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from compose_figure import compose, audit, LabelError
SVG='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 60"><path d="M0 20 H100" stroke="black"/></svg>'
def label(text='محرك', **kw):
 return dict(id='m',x=5,y=2,w=40,h=12,segments=[{'text':text,'dir':'rtl'}],**kw)
class Tests(unittest.TestCase):
 def test_arabic_is_html_not_svg(self):
  h=compose(SVG,[label()],100)
  self.assertIn('dir="rtl"',h); self.assertIn('محرك',h); self.assertNotIn('محرك',h.split('</svg>')[0])
 def test_isolate_latin(self):
  a=label();a['segments'].append({'text':'M2','dir':'ltr'}); h=compose(SVG,[a],100)
  self.assertIn('dir="ltr">M2</span>',h)
 def test_reject_arabic_svg(self):
  with self.assertRaises(LabelError):compose(SVG.replace('</svg>','<text>محرك</text></svg>'),[],100)
 def test_outside(self):
  a=label();a['x']=90
  with self.assertRaises(LabelError):audit(SVG,[a],100)
 def test_duplicate(self):
  with self.assertRaises(LabelError):audit(SVG,[label(),label()],100)
 def test_collision(self):
  a=label();a['id']='n'
  with self.assertRaises(LabelError):audit(SVG,[label(),a],100)
 def test_invalid_direction(self):
  a=label();a['segments'][0]['dir']='auto'
  with self.assertRaises(LabelError):audit(SVG,[a],100)
 def test_bidi_override(self):
  with self.assertRaises(LabelError):audit(SVG,[label('A\u202e2')],100)
 def test_html_escape(self):
  a=label('أ < ب'); self.assertIn('&lt;',compose(SVG,[a],100))
 def test_bad_size(self):
  with self.assertRaises(LabelError):audit(SVG,[label()],0)
 def test_bad_viewbox(self):
  with self.assertRaises(LabelError):audit(SVG.replace('0 0 100 60','1 0 100 60'),[],100)
 def test_external_resource(self):
  with self.assertRaises(LabelError):audit(SVG.replace('</svg>','<image href="https://example.com/a.png"/></svg>'),[],100)
 def test_bad_font(self):
  a=label();a['font_pt']=3
  with self.assertRaises(LabelError):audit(SVG,[a],100)
 def test_latin_in_rtl_segment(self):
  with self.assertRaises(LabelError):audit(SVG,[label('محرك M2')],100)
if __name__=='__main__': unittest.main()
