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
            font = ImageFont.truetype(self.font_path, 42)
        except OSError as e:
            raise CardGenerationError(f"Error loading font '{self.font_path}': {e}")

        img = Image.new('RGB', (1055, 934), color='black')

        try:
            for row, row_line in enumerate(rows):
                for column, tile in enumerate(row_line):
                    with Image.open(self._asset(f'{tile.upper()}.png')) as tile_image:
                        (width, height) = tile_image.size
                        pos = (25 * (column + 1) + width * column, 20 * (row + 1) + height * row)
                        img.paste(tile_image, pos)

            with Image.open(self._asset(self.ball_image)) as ball:
                ball_size = ball.size
                for n_ball in range(total_balls):
                    img.paste(ball, (995 - n_ball * (ball_size[0] + 6), 820))
        except OSError as e:
            raise CardGenerationError(f"Card '{text}': IOError opening tile image: {e}")

        path_card = os.path.join(self.output_path, f'{file_card_name}.png')
        canvas = ImageDraw.Draw(img)
        _, _, text_width, text_height = canvas.textbbox((0, 0), text, font)
        text_position = ((1055 - text_width) / 2, 810)
        canvas.text(text_position, text, font=font, fill='white')

        img = img.resize((1063, 945), Image.LANCZOS)
        img.save(path_card, dpi=(300, 300))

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
