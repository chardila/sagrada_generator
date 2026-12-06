
import unittest
import os
import shutil
from PIL import Image, ImageDraw
from sagrada_generator import CardGenerator, DEFAULT_FONT

class TestSmoke(unittest.TestCase):
    def setUp(self):
        self.test_dir = 'test_env'
        os.makedirs(self.test_dir, exist_ok=True)
        
        self.created_files = []

        # Create card.txt
        self.card_file = 'smoke_card.txt'
        with open(self.card_file, 'w') as f:
            f.write("Smoke Test\n")
            f.write("1\n") # 1 ball
            f.write("RGBRY\n")
            f.write("RGBRY\n")
            f.write("RGBRY\n")
            f.write("RGBRY\n")
            f.write("smoke_output\n")
            f.write("") # Next label empty

        self.output_path = 'smoke_output'

    def tearDown(self):
        for f in self.created_files:
            if os.path.exists(f):
                os.remove(f)
        if os.path.exists(self.card_file):
            os.remove(self.card_file)
        if os.path.exists(self.output_path):
            shutil.rmtree(self.output_path)

    def test_end_to_end(self):
        # This runs the REAL generator with REAL Pillow
        # It requires UncialAntiqua-Regular.ttf to be present in CWD (which it is in the project)
        
        generator = CardGenerator(
            font_path=DEFAULT_FONT,
            output_path=self.output_path,
            card_file=self.card_file
        )
        
        generator.generate_cards()
        
        # Verify output exists
        expected_file = os.path.join(self.output_path, 'smoke_output.png')
        self.assertTrue(os.path.exists(expected_file))
        
        # Verify it's an image
        with Image.open(expected_file) as img:
            self.assertIsNotNone(img)
            self.assertGreater(img.width, 0)
            self.assertGreater(img.height, 0)

if __name__ == '__main__':
    unittest.main()
