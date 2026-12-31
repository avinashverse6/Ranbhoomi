import unittest
import numpy as np
from PIL import Image
from finish_mips import levels

class MaterialFilter(unittest.TestCase):
    def chain(self, x, rough):
        channels = [Image.fromarray(np.broadcast_to(v,(16,16)).astype('uint8'))
                    for v in (x,128,193,rough)]
        chain = list(levels(channels))
        self.assertEqual(chain[0], Image.merge('RGBA',channels).tobytes())
        self.assertEqual(list(map(len,chain)),[1024,256,64,16,4])
        for i, data in enumerate(chain):
            size = 16 >> i
            for j in range(3):
                self.assertEqual(data[j::4],channels[j].resize((size,size), Image.Resampling.BILINEAR).tobytes())
        return chain[-1][3]

    def test_flat(self):
        self.assertEqual(self.chain(186,130),130)

    def test_variance(self):
        self.assertGreater(self.chain([55,201]*8,130),130)
        self.assertGreater(self.chain(128,[70,190]*8),130)
        self.assertEqual(self.chain([0,255]*8,255),255)

if __name__ == '__main__':
    unittest.main()
