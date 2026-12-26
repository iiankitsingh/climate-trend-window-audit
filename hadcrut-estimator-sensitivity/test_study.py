import unittest
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
import audit
import numpy as np
from fractions import Fraction as F
from study import ols, sen, SCALE, load
class Tests(unittest.TestCase):
    def test_exact_pinned_source_selection(self):
        root=Path(__file__).resolve().parent/'data'
        expected=list(load(root))
        self.assertEqual([(v,x.shape) for v,x in expected],[('analysis',(200,146)),('noninfilled',(200,146))])
        with TemporaryDirectory() as tmp:
            data=Path(tmp)/'data';shutil.copytree(root,data)
            files=sorted(data.glob('*ensemble*.csv'))
            # An ordinary second copy from a download must not become a third ensemble.
            shutil.copy2(files[0],data/(files[0].stem+' (copy).csv'))
            observed=list(load(data))
            self.assertEqual([v for v,_ in observed],[v for v,_ in expected])
            for (_,a),(_,b) in zip(expected,observed):np.testing.assert_array_equal(a,b)
            self.assertEqual([v for v,_ in audit.source_files(data)],['analysis','noninfilled'])
            # The absent second variant must fail before the first is yielded.
            files[1].unlink()
            with self.assertRaises(FileNotFoundError):next(load(data))
            with self.assertRaises(FileNotFoundError):audit.source_files(data)
            shutil.copy2(root/files[1].name,files[1])
            files[1].write_bytes(files[1].read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'SHA-256 differs'):next(load(data))
            with self.assertRaisesRegex(ValueError,'SHA-256 differs'):audit.source_files(data)
    def test_linear(self):
        x=np.arange(5); y=(2*x+1)*SCALE
        self.assertEqual(ols(x,y),20); self.assertEqual(sen(x,y),20)
    def test_gap(self):
        x=np.array([0,1,4,8]); y=3*x*SCALE
        self.assertEqual(ols(x,y),30); self.assertEqual(sen(x,y),30)
    def test_even_median(self):
        x=np.arange(4); y=np.array([0,3,2,4])*SCALE
        self.assertEqual(sen(x,y),F(35,3))
    def test_ties(self):
        x=np.arange(5); y=np.array([0,0,0,1,1])*SCALE
        self.assertEqual(sen(x,y),F(35,12))
    def test_shift(self):
        x=np.arange(5); y=np.array([3,1,4,1,5])*SCALE
        for f in (ols,sen): self.assertEqual(f(x,y),f(x,y+10*SCALE))
    def test_precision(self):
        x=np.arange(4); y=np.array([0,1,2,3],np.int64)
        self.assertEqual(sen(x,y),F(10,SCALE))
    def test_one_outlier(self):
        x=np.arange(9); y=x*SCALE; y[-1]+=100*SCALE
        self.assertEqual(sen(x,y),10); self.assertGreater(ols(x,y),10)
if __name__=='__main__': unittest.main()
