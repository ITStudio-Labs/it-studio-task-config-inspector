import unittest, tempfile, json, hashlib
from pathlib import Path
from core import *
class Test(unittest.TestCase):
 def test_missing(self):
  with tempfile.TemporaryDirectory() as d:
   t=Path(d)/'t';l=Path(d)/'l'
   t.write_text(json.dumps({'tasks':[{'label':'x','command':'${input:no}','dependsOn':'missing'},{'label':'x'}]}))
   l.write_text(json.dumps({'configurations':[{'preLaunchTask':'no'}]}))
   types={x['type'] for x in run(t,l)['findings']}
   self.assertEqual(types,{'duplicate_task','undefined_input','unknown_dependency','unknown_preLaunchTask'})
 def test_valid(self):
  with tempfile.TemporaryDirectory() as d:
   t=Path(d)/'t';t.write_text('{"tasks":[{"label":"x","command":"${input:a}"}],"inputs":[{"id":"a","type":"promptString"}]}')
   self.assertTrue(run(t)['ok'])
