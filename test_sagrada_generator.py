
import unittest
from unittest.mock import MagicMock, patch, mock_open
import os
from sagrada_generator import CardGenerator, DEFAULT_FONT, main

class TestCardGenerator(unittest.TestCase):
    def setUp(self):
        self.font_path = DEFAULT_FONT
        self.output_path = 'sagrada_output'
        self.card_file = 'card.txt'
        self.generator = CardGenerator(self.font_path, self.output_path, self.card_file)

    @patch('sagrada_generator.Image')
    @patch('sagrada_generator.ImageDraw')
    @patch('sagrada_generator.ImageFont')
    @patch('builtins.open', new_callable=mock_open, read_data="Card Label\n5\nRGBRY\nRGBRY\nRGBRY\nRGBRY\noutput_filename\n")
    @patch('os.makedirs')
    @patch('os.path.join')
    def test_create_card(self, mock_path_join, mock_makedirs, mock_file, mock_font, mock_draw, mock_image):
        # Setup mocks
        mock_image.new.return_value = MagicMock()
        mock_image.open.return_value.__enter__.return_value = MagicMock()
        mock_image.open.return_value.__enter__.return_value.size = (100, 100)
        
        mock_font.truetype.return_value = MagicMock()
        mock_draw_instance = mock_draw.Draw.return_value
        mock_draw_instance.textbbox.return_value = (0, 0, 100, 50) # left, top, right, bottom

        # Run the method
        mock_file.return_value.readline.side_effect = [
            "Card Label\n", # For generate_cards
            "1\n",          # total_balls
            "RGBRY\n",      # row 1
            "RGBRY\n",      # row 2
            "RGBRY\n",      # row 3
            "RGBRY\n",      # row 4
            "output_filename\n", # file_card_name
            ""              # next_label (empty to stop)
        ]

        self.generator.generate_cards()

        # Assertions
        mock_makedirs.assert_called_with(self.output_path, exist_ok=True)
        # Verify image creation and saving
        self.assertTrue(mock_image.new.called)
        self.assertTrue(mock_image.open.called)
        
        mock_image.new.return_value.save.assert_called()

    @patch('sagrada_generator.Image')
    @patch('sagrada_generator.ImageDraw')
    @patch('sagrada_generator.ImageFont')
    @patch('builtins.open', new_callable=mock_open)
    @patch('os.makedirs')
    def test_generate_cards_minimal(self, mock_makedirs, mock_file, mock_font, mock_draw, mock_image):
        # Test with minimal valid file content
        mock_file.return_value.readline.side_effect = [
            "Card Label\n", # For generate_cards
            "0\n",          # total_balls (0 to minimize loop)
            "RGBRY\n",      # row 1
            "RGBRY\n",      # row 2
            "RGBRY\n",      # row 3
            "RGBRY\n",      # row 4
            "output_filename\n", # file_card_name
            ""              # next_label (empty to stop)
        ]
        
        # Mock textbbox for this test too
        mock_draw_instance = mock_draw.Draw.return_value
        mock_draw_instance.textbbox.return_value = (0, 0, 100, 50)
        
        mock_image.new.return_value.resize.return_value = MagicMock()
        mock_image.open.return_value.__enter__.return_value.size = (100, 100)

        self.generator.generate_cards()
        mock_makedirs.assert_called()

if __name__ == '__main__':
    unittest.main()


class TestValidation(unittest.TestCase):
    def run_card(self, content, tmp):
        card_file = os.path.join(tmp, 'cards.txt')
        with open(card_file, 'w') as f:
            f.write(content)
        gen = CardGenerator(DEFAULT_FONT, os.path.join(tmp, 'out'), card_file)
        gen.generate_cards()
        return os.path.join(tmp, 'out')

    def test_many_cards_no_recursion_error(self):
        import tempfile
        card = "C\n1\nRGBRY\nRGBRY\nRGBRY\nRGBRY\nn{}\n"
        import sys
        old = sys.getrecursionlimit()
        sys.setrecursionlimit(len(__import__('inspect').stack()) + 80)
        try:
            with tempfile.TemporaryDirectory() as tmp, patch('builtins.print'):
                out = self.run_card(''.join(card.format(i) for i in range(150)), tmp)
                self.assertEqual(len(os.listdir(out)), 150)
        finally:
            sys.setrecursionlimit(old)

    def test_invalid_row_reports_card(self):
        import tempfile
        from sagrada_generator import CardGenerationError
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(CardGenerationError, "Card 'Bad'.*invalid row"):
                self.run_card("Bad\n1\nRGBRX\nRGBRY\nRGBRY\nRGBRY\nbad\n", tmp)

    def test_duplicate_filename(self):
        import tempfile
        from sagrada_generator import CardGenerationError
        card = "C\n1\nRGBRY\nRGBRY\nRGBRY\nRGBRY\nsame\n"
        with tempfile.TemporaryDirectory() as tmp, patch('builtins.print'):
            with self.assertRaisesRegex(CardGenerationError, "duplicate"):
                self.run_card(card * 2, tmp)


class TestCli(unittest.TestCase):
    def test_cli_generates_and_reports_errors(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp, patch('builtins.print'):
            good = os.path.join(tmp, 'good.txt')
            with open(good, 'w') as f:
                f.write("C\n1\nRGBRY\nRGBRY\nRGBRY\nRGBRY\nok\n")
            out = os.path.join(tmp, 'out')
            self.assertEqual(main([good, '-o', out]), 0)
            self.assertTrue(os.path.exists(os.path.join(out, 'ok.png')))
            self.assertEqual(main([os.path.join(tmp, 'missing.txt'), '-o', out]), 1)


class TestLayout(unittest.TestCase):
    def test_card_size_is_90x80mm_at_300dpi(self):
        import tempfile
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp, patch('builtins.print'):
            card_file = os.path.join(tmp, 'c.txt')
            with open(card_file, 'w') as f:
                f.write("Layout\n3\nRGBRY\nRGBRY\nRGBRY\nRGBRY\nl\n")
            main([card_file, '-o', tmp])
            with Image.open(os.path.join(tmp, 'l.png')) as img:
                self.assertEqual(img.size, (1063, 945))

    def test_grid_and_text_fit_inside_card(self):
        g = CardGenerator
        square, gap = g.mm_to_px(g.SQUARE_SIZE_MM), g.mm_to_px(g.SQUARE_GAP_MM)
        grid_w = g.COLUMNS * square + (g.COLUMNS - 1) * gap
        grid_h = g.ROWS * square + (g.ROWS - 1) * gap
        self.assertLessEqual(grid_w, g.mm_to_px(g.CARD_WIDTH_MM))
        text_top = g.mm_to_px(g.TOP_MARGIN_MM) + grid_h + g.mm_to_px(g.TEXT_TOP_MARGIN_MM)
        self.assertLess(text_top + g.FONT_SIZE, g.mm_to_px(g.CARD_HEIGHT_MM))
