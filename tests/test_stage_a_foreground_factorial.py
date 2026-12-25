import unittest

from PIL import Image
from scripts.prepare_stage_a_foreground_factorial import translate_foreground


class ForegroundTransformTests(unittest.TestCase):
    def test_foreground_moves_and_background_stays_in_every_tile(self):
        background = Image.new('RGB', (960, 540), 'blue')
        sprite = Image.new('RGBA', (480, 270))
        sprite.putpixel((100, 100), (255, 0, 0, 255))
        moved = translate_foreground(background, sprite)
        unshifted = translate_foreground(background, sprite, 0)
        for x, y in [(0, 0), (480, 0), (0, 270), (480, 270)]:
            self.assertEqual(moved.getpixel((x+148, y+100)), (255,0,0))
            self.assertEqual(moved.getpixel((x+100, y+100)), (0,0,255))
            self.assertNotEqual(unshifted.getpixel((x+148, y+100)), (255,0,0))
        changed = sum(a != b for a,b in zip(moved.get_flattened_data(),
                                             background.get_flattened_data()))
        self.assertEqual(changed, 4)
        self.assertEqual(background.getpixel((148,100)), (0,0,255))

    def test_clipping_and_wrong_geometry_rejected(self):
        background = Image.new('RGB', (960,540))
        sprite = Image.new('RGBA', (480,270))
        sprite.putpixel((470,100), (255,0,0,255))
        with self.assertRaisesRegex(ValueError, 'clip'):
            translate_foreground(background, sprite)
        with self.assertRaisesRegex(ValueError, 'geometry'):
            translate_foreground(background.resize((480,270)), sprite)


if __name__ == '__main__':
    unittest.main()
