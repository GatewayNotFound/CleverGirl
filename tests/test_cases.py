import io
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from clevergirl.__main__ import connect, one, run
from clevergirl.files import local


class CaseTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.page = self.home/'page.html'
        self.page.write_text('<title>Hi &amp; Bye</title><meta name="description" content="&lt;script&gt;">')
        self.db = connect(self.home)
        self.addCleanup(self.db.close)
        self.execute('file',str(self.page))

    def execute(self, action, arg=''):
        out = io.StringIO()
        with redirect_stdout(out): run(self.db,'test',action,arg)
        return out.getvalue()

    def test_migration(self):
        home = self.home/'legacy'
        home.mkdir()
        db = sqlite3.connect(home/'records.db')
        db.execute('create table history(payload text)')
        db.execute("insert into history values ('{}')")
        db.commit()
        db.close()
        db = connect(home)
        self.assertEqual(one(db,'default')['id'],1)
        db.close()

    def test_case_isolation(self):
        with self.assertRaises(ValueError): one(self.db,'other','1')

    def test_metadata(self):
        self.assertEqual(local(self.page)[1][0]['title'],'Hi & Bye')

    def test_links_and_compare(self):
        self.execute('file',str(self.page))
        self.assertIn('sha256',self.execute('links'))
        self.assertIn('Identical',self.execute('compare','1 2'))

    def test_notes_and_delete(self):
        self.execute('note','1 verified')
        self.assertIn('verified',self.execute('search','VERIFIED'))
        with self.assertRaises(ValueError): self.execute('delete','1 no')
        self.execute('delete','1 DELETE')
        with self.assertRaises(ValueError): one(self.db,'test')

    def test_escaping(self):
        path = self.home/'case.html'
        self.execute('report',str(path))
        self.assertNotIn('<script>',path.read_text())
