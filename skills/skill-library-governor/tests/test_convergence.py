import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from convergence import classify
H=lambda n: str(n)*64
class Convergence(unittest.TestCase):
 def test_exact(self):self.assertEqual(classify({'SKILL.md':H(1)},{'SKILL.md':H(1)},None)['state'],'EXACT')
 def test_ui_only(self):self.assertEqual(classify({'SKILL.md':H(1),'assets/icon.svg':H(2)},{'SKILL.md':H(1),'assets/icon.svg':H(3)},None)['state'],'ICON_PATH_REVIEW')
 def test_policy_metadata_review(self):self.assertEqual(classify({'SKILL.md':H(1),'agents/openai.yaml':H(2)},{'SKILL.md':H(1),'agents/openai.yaml':H(3)},None)['state'],'METADATA_REVIEW')
 def test_added_icon_with_policy_metadata(self):self.assertEqual(classify({'SKILL.md':H(1),'agents/openai.yaml':H(2),'assets/icon.svg':H(4)},{'SKILL.md':H(1),'agents/openai.yaml':H(3)},None)['state'],'METADATA_REVIEW')
 def test_added_icon_only(self):self.assertEqual(classify({'SKILL.md':H(1),'assets/icon.svg':H(4)},{'SKILL.md':H(1)},None)['state'],'ICON_PATH_REVIEW')
 def test_content_asset_is_not_ui(self):self.assertEqual(classify({'SKILL.md':H(1),'assets/model.json':H(2)},{'SKILL.md':H(1),'assets/model.json':H(3)},None)['state'],'BASE_UNKNOWN')
 def test_update(self):self.assertEqual(classify({'SKILL.md':H(1)},{'SKILL.md':H(2),'scripts/new.py':H(3)},{'SKILL.md':H(1)})['state'],'UPDATE_FROM_EXACT_BASE')
 def test_diverged(self):self.assertEqual(classify({'SKILL.md':H(3)},{'SKILL.md':H(2)},{'SKILL.md':H(1)})['state'],'DIVERGED_REVIEW')
 def test_current_changed_only(self):self.assertEqual(classify({'SKILL.md':H(3)},{'SKILL.md':H(1)},{'SKILL.md':H(1)})['state'],'KEEP_CURRENT_REVIEW')
 def test_removed_file(self):self.assertIn('scripts/old.py',classify({'SKILL.md':H(1),'scripts/old.py':H(3)},{'SKILL.md':H(2)},{'SKILL.md':H(1),'scripts/old.py':H(3)})['removed'])
 def test_bad_path(self):
  with self.assertRaises(ValueError):classify({'SKILL.md':H(1),'../bad':H(2)},{'SKILL.md':H(2)},None)
 def test_missing_entry(self):
  with self.assertRaises(ValueError):classify({}, {'SKILL.md':H(2)},None)
 def test_bad_digest(self):
  with self.assertRaises(ValueError):classify({'SKILL.md':'x'}, {'SKILL.md':H(2)},None)
