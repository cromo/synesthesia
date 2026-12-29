import re
import runpy
import unittest

script = runpy.run_path('synesthesia')
paint = script['color_pattern_in_string']
sgr = re.compile(r'\033\[[0-9;:]*m')


class PipelineTest(unittest.TestCase):
    def test_escapes_are_not_searchable(self):
        first = paint('[0-9]+', '127.0.0.1 hello\n', True, False)
        second = paint('[a-z]+', first, False, True)
        self.assertEqual(second, first.replace('hello', paint('hello', 'hello', False, True)))
        self.assertEqual(paint('m', first, True, False), first)

    def test_inner_match_restores_the_outer_color(self):
        red = '\033[31m'
        reset = '\033[m'
        text = red + 'abc' + reset
        inner = paint('b', 'b', True, False)
        self.assertEqual(paint('b', text, True, False), red + 'a' + inner + red + 'c' + reset)

    def test_match_crosses_style_changes(self):
        text = 'a\033[1;31mb\033[0mcd'
        result = paint('^abc', text, False, True)
        self.assertEqual(sgr.sub('', result), 'abcd')
        background = sgr.match(paint('abc', 'abc', False, True)).group()
        self.assertEqual(result.count(background), 3)
        self.assertTrue(result.endswith('c\033[md'))

    def test_palette_indices_round_trip(self):
        for index in range(216):
            self.assertEqual(script['rgbTo216Color'](*script['rgbFrom216Color'](index)), index)

    def test_no_color_and_empty_matches(self):
        text = '\033[32mabc\033[m'
        self.assertEqual(paint('.', text, False, False), text)
        self.assertEqual(paint('^|$', text, True, True), text)


if __name__ == '__main__':
    unittest.main()
