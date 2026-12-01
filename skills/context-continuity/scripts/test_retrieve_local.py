import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import warnings
import zipfile
from retrieve_local import search, normalize


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def row(self, id, access="LOCAL_TEXT", **kw):
        return dict(id=id, project_id="P", title=id, surface="test", locator="fixture:"+id, access=access, **kw)

    def write(self, path, text):
        (self.root/path).write_text(text, encoding="utf-8")

    def runq(self, rows, groups, **kw):
        return search(dict(schema_version=1, project_id="P", records=rows), self.root, groups, **kw)

    def test_normalization(self):
        self.assertEqual(normalize("PR\u00c9SSION"), "pression")
        self.assertEqual(normalize("\u0625\u0650\u062f\u0627\u0631\u0629"), "\u0627\u062f\u0627\u0631\u0629")
        self.assertEqual(normalize("\u0645\u062c\u0631\u0649"), "\u0645\u062c\u0631\u064a")

    def test_multilingual_aliases_and_groups(self):
        self.write("a.md", "Pression et fuite")
        self.write("b.md", "pressure and leak")
        self.write("c.md", "\u0636\u063a\u0637 \u0648\u062a\u0633\u0631\u0628")
        self.write("d.md", "pressure alone")
        rows=[self.row(x,path=x+".md") for x in "abcd"]
        res=self.runq(rows,[["pressure","pression","\u0636\u063a\u0637"],["leak","fuite","\u062a\u0633\u0631\u0628"]],partial=True)
        self.assertEqual((res["full_hit_count"],res["partial_hit_count"]),(3,1))
        self.assertEqual([r["id"] for r in res["hits"]],list("abcd"))
        self.assertEqual(res["hits"][0]["snippets"][0]["text"],"Pression et fuite")

    def test_metadata_and_denied_no_read(self):
        rows=[self.row("target","DENIED",path="never-read.md",text="secret"),self.row("other","METADATA_ONLY")]
        with patch("retrieve_local.local_path",side_effect=AssertionError("must not read")):
            res=self.runq(rows,[["target"]])
        self.assertEqual(res["hits"][0]["observed_access"],"DENIED")
        self.assertEqual(res["hits"][0]["content_groups"],[])
        self.assertEqual(res["hits"][0]["snippets"],[])
        self.assertIsNone(res["hits"][0]["observed_local_sha256"])
        self.assertEqual(res["read_bytes_reserved"],0)

    def test_excerpt_no_raw_hash(self):
        res=self.runq([self.row("e","EXCERPT",text="first\nknown result")],[["result"]])
        h=res["hits"][0]
        self.assertEqual(h["observed_access"],"EXCERPT_ONLY")
        self.assertIsNone(h["observed_local_sha256"])
        self.assertEqual(h["snippets"][0]["line_in_supplied_text"],2)

    def test_duplicate_bytes_keep_identities_and_versions(self):
        self.write("a.txt","same result")
        self.write("b.txt","same result")
        res=self.runq([self.row("a",path="a.txt",revision="1"),self.row("b",path="b.txt",revision="2")],[["same"]])
        self.assertEqual(res["full_hit_count"],2)
        self.assertEqual(res["duplicate_local_byte_groups"][0]["source_ids"],["a","b"])
        self.assertEqual([h["revision"] for h in res["hits"]],["1","2"])

    def test_version_hash_conflict(self):
        self.write("a.md","new conclusion")
        res=self.runq([self.row("a",path="a.md",expected_sha256="0"*64)],[["conclusion"]])
        self.assertEqual(res["full_hit_count"],0)
        self.assertEqual(res["observations"][0]["observed_access"],"IDENTITY_MISMATCH")

    def test_zip_exact_member(self):
        with zipfile.ZipFile(self.root/"bundle.zip","w") as z:
            z.writestr("notes/report.md","a recovered lemma")
            z.writestr("notes/other.md","unselected secret")
        r=self.row("z","LOCAL_ZIP_MEMBER",path="bundle.zip",member="notes/report.md",expected_sha256=hashlib.sha256(b"a recovered lemma").hexdigest())
        res=self.runq([r],[["lemma"]])
        self.assertEqual(res["full_hit_count"],1)
        self.assertEqual(res["hits"][0]["observed_access"],"LOCAL_BYTES_OBSERVED")
        self.assertEqual(self.runq([r],[["secret"]])["full_hit_count"],0)
        self.assertFalse((self.root/"notes").exists())

    def test_duplicate_zip_member_rejected(self):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            with zipfile.ZipFile(self.root/"bundle.zip","w") as z:
                z.writestr("r.md","x");z.writestr("r.md","y")
        res=self.runq([self.row("z","LOCAL_ZIP_MEMBER",path="bundle.zip",member="r.md")],[["x"]])
        self.assertEqual(res["observations"][0]["observed_access"],"AMBIGUOUS_MEMBER")

    def test_path_escape(self):
        rows=[self.row("a",path="../outside.md"),self.row("b",path="/outside.md")]
        res=self.runq(rows,[["x"]])
        self.assertEqual(res["access_counts"],{"REJECTED_PATH":2})

    def test_symlink_escape(self):
        with tempfile.TemporaryDirectory() as t:
            outside=Path(t)/"outside.md";outside.write_text("secret")
            (self.root/"link.md").symlink_to(outside)
            res=self.runq([self.row("a",path="link.md")],[["secret"]])
            self.assertEqual(res["observations"][0]["observed_access"],"REJECTED_PATH")

    def test_mixed_scope_rejected_before_read(self):
        r=self.row("a",path="a.md");r["project_id"]="Q"
        with patch("retrieve_local.open_source",side_effect=AssertionError("must not read")):
            with self.assertRaisesRegex(ValueError,"mixed project"):
                self.runq([r],[["x"]])

    def test_duplicate_id_and_unknown_link_rejected(self):
        r=self.row("a",path="a.md")
        with self.assertRaisesRegex(ValueError,"duplicate"):
            self.runq([r,r],[["x"]])
        r["related_ids"]=["not-present"]
        with self.assertRaisesRegex(ValueError,"unknown related"):
            self.runq([r],[["x"]])

    def test_limits_and_unsupported_format(self):
        self.write("a.txt","12345")
        self.write("b.txt","12345")
        self.write("c.pdf","not really a PDF")
        res=self.runq([self.row("a",path="a.txt"),self.row("b",path="b.txt"),self.row("c",path="c.pdf")],[["123"]],max_bytes=5,total_bytes=6)
        self.assertEqual(res["access_counts"],{"LOCAL_BYTES_OBSERVED":1,"SKIPPED_LIMIT":1,"UNSUPPORTED_FORMAT":1})
        self.assertEqual(res["read_bytes_reserved"],6)

    def test_missing_local_file_is_unavailable(self):
        res=self.runq([self.row("a",path="missing.md")],[["missing"]])
        self.assertEqual(res["observations"][0]["observed_access"],"UNAVAILABLE")
        self.assertEqual(res["read_bytes_reserved"],0)

    def test_zip_traversal_member_rejected(self):
        with zipfile.ZipFile(self.root/"bundle.zip","w") as z:
            z.writestr("../r.md","forbidden")
        res=self.runq([self.row("z","LOCAL_ZIP_MEMBER",path="bundle.zip",member="../r.md")],[["forbidden"]])
        self.assertEqual(res["observations"][0]["observed_access"],"REJECTED_PATH")
        self.assertEqual(res["read_bytes_reserved"],0)

    def test_invalid_utf8_not_treated_as_text(self):
        (self.root/"a.txt").write_bytes(bytes([255,0,128]))
        res=self.runq([self.row("a",path="a.txt")],[["anything"]])
        self.assertEqual(res["observations"][0]["observed_access"],"UNSUPPORTED_FORMAT")
        self.assertEqual(res["full_hit_count"],0)

    def test_empty_hits_and_pagination(self):
        rows=[self.row(str(i),"EXCERPT",text="word") for i in range(3)]
        res=self.runq(rows,[["word"]],limit=2)
        self.assertEqual(res["full_hit_count"],3)
        self.assertEqual(res["next_offset"],2)
        self.assertEqual(len(self.runq(rows,[["word"]],offset=2,limit=2)["hits"]),1)
        empty=self.runq(rows,[["unknown"]])
        self.assertEqual(empty["full_hit_count"],0)
        self.assertIn("wider corpus coverage not established",empty["coverage_scope"])

    def test_related_ids_not_followed_automatically(self):
        r=self.row("a","EXCERPT",text="lemma",related_ids=["b"])
        b=self.row("b","UNAVAILABLE",path="never-read.md")
        res=self.runq([r,b],[["lemma"]])
        self.assertEqual(res["hits"][0]["related_ids"],["b"])
        self.assertEqual(res["observations"][1]["observed_access"],"UNAVAILABLE")


if __name__ == "__main__":
    unittest.main()
