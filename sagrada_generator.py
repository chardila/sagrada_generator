from PIL import Image, ImageDraw, ImageFont
import argparse
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(BASE_DIR, 'assets')
DEFAULT_FONT = os.path.join(ASSET_DIR, 'UncialAntiqua-Regular.ttf')
DEFAULT_CARD_FILE = os.path.join(BASE_DIR, 'card.txt')
VALID_TILES = set('123456rgbpywaRGBPYWA')


class CardGenerationError(Exception):
    """Raised when a card definition is invalid or an asset is missing."""


class CardGenerator:
    DPI = 300

    # Final printed card size
    CARD_WIDTH_MM = 90
    CARD_HEIGHT_MM = 80

    # Grid layout
    ROWS = 4
    COLUMNS = 5
    TOP_MARGIN_MM = 2
    SIDE_MARGIN_MM = 2.5
    SQUARE_GAP_MM = 2
    SQUARE_SIZE_MM = (CARD_WIDTH_MM - (SIDE_MARGIN_MM * 2 + SQUARE_GAP_MM * (COLUMNS - 1))) / COLUMNS

    # Distance between the bottom of the grid and the top of the text
    TEXT_TOP_MARGIN_MM = 3
    FONT_SIZE = 42

    # Gap between difficulty balls, in pixels
    BALL_SPACING = 6

    @classmethod
    def mm_to_px(cls, millimetres):
        return round(millimetres * cls.DPI / 25.4)

    def __init__(self, font_path, output_path, card_file, asset_dir=ASSET_DIR):
        self.font_path = font_path
        self.output_path = output_path
        self.card_file = card_file
        self.asset_dir = asset_dir
        self.ball_image = 'O.png'
        self._used_names = set()

    def _asset(self, name):
        return os.path.join(self.asset_dir, name)

    def create_card(self, label, parameter_file):
        text = label.strip()

        try:
            total_balls = int(parameter_file.readline())
        except ValueError:
            raise CardGenerationError(f"Card '{text}': difficulty must be a number")

        rows = []
        for _ in range(4):
            row_line = parameter_file.readline().strip()
            if len(row_line) != 5 or not set(row_line) <= VALID_TILES:
                raise CardGenerationError(
                    f"Card '{text}': invalid row '{row_line}' "
                    "(expected 5 characters from 1-6, r, g, b, p, y, w, a)")
            rows.append(row_line)

        file_card_name = parameter_file.readline().strip()
        if not file_card_name:
            raise CardGenerationError(f"Card '{text}': missing output filename")

        if file_card_name in self._used_names:
            raise CardGenerationError(
                f"Card '{text}': duplicate output filename '{file_card_name}'")
        self._used_names.add(file_card_name)

        try:
            font = ImageFont.truetype(self.font_path, self.FONT_SIZE)
        except OSError as e:
            raise CardGenerationError(f"Error loading font '{self.font_path}': {e}")

        card_width = self.mm_to_px(self.CARD_WIDTH_MM)
        card_height = self.mm_to_px(self.CARD_HEIGHT_MM)
        square = self.mm_to_px(self.SQUARE_SIZE_MM)
        gap = self.mm_to_px(self.SQUARE_GAP_MM)
        top_margin = self.mm_to_px(self.TOP_MARGIN_MM)
        grid_width = self.COLUMNS * square + (self.COLUMNS - 1) * gap
        grid_height = self.ROWS * square + (self.ROWS - 1) * gap
        left_margin = (card_width - grid_width) // 2

        img = Image.new('RGB', (card_width, card_height), color='black')
        canvas = ImageDraw.Draw(img)

        # Text is positioned by its visible bounding box, so side bearings
        # and ascent offsets do not shift it.
        text_bbox = canvas.textbbox((0, 0), text, font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]
        text_top = top_margin + grid_height + self.mm_to_px(self.TEXT_TOP_MARGIN_MM)
        text_position = ((card_width - text_width) / 2 - text_bbox[0], text_top - text_bbox[1])

        try:
            for row, row_line in enumerate(rows):
                for column, tile in enumerate(row_line):
                    with Image.open(self._asset(f'{tile.upper()}.png')) as tile_image:
                        if tile_image.size != (square, square):
                            tile_image = tile_image.resize((square, square), Image.LANCZOS)
                        pos = (left_margin + column * (square + gap),
                               top_margin + row * (square + gap))
                        img.paste(tile_image, pos)

            with Image.open(self._asset(self.ball_image)) as ball:
                ball_w, ball_h = ball.size
                # Balls are right-aligned to the grid and centred on the text line
                ball_y = round(text_top + text_height / 2 - ball_h / 2)
                ball_x = left_margin + grid_width - ball_w
                for n_ball in range(total_balls):
                    img.paste(ball, (ball_x - n_ball * (ball_w + self.BALL_SPACING), ball_y))
        except OSError as e:
            raise CardGenerationError(f"Card '{text}': IOError opening tile image: {e}")

        path_card = os.path.join(self.output_path, f'{file_card_name}.png')
        canvas.text(text_position, text, font=font, fill='white')
        img.save(path_card, dpi=(self.DPI, self.DPI))

        print("{filename:>16s}:\t{cardname}".format(filename=file_card_name, cardname=text))

    def generate_cards(self):
        with open(self.card_file) as file:
            os.makedirs(self.output_path, exist_ok=True)
            self._used_names.clear()
            label = file.readline()
            while label.strip():
                self.create_card(label, file)
                label = file.readline()
            print("✓ Finished")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Generate Sagrada print-and-play card images from a text file.')
    parser.add_argument('card_file', nargs='?', default=DEFAULT_CARD_FILE,
                        help='card definition file (default: card.txt)')
    parser.add_argument('-o', '--output', default='sagrada_output',
                        help='output directory (default: sagrada_output)')
    parser.add_argument('--font', default=DEFAULT_FONT, help='path to the .ttf font')
    parser.add_argument('--assets', default=ASSET_DIR,
                        help='directory with the tile PNGs (default: assets/)')
    args = parser.parse_args(argv)

    generator = CardGenerator(args.font, args.output, args.card_file, asset_dir=args.assets)
    try:
        generator.generate_cards()
    except (CardGenerationError, OSError) as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
