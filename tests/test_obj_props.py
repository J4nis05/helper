import json
import unittest

from helper import Util


class ObjPropsTests(unittest.TestCase):
    def test_public_static_api_separates_data_and_methods(self):
        class Example:
            count = 3

            def __init__(self):
                self.name = 'demo'

            def greet(self, who='world'):
                return who

        result = Util.obj_props(Example())
        self.assertEqual(set(result), {'functions', 'variables'})
        self.assertEqual(result['variables']['name'], {'type': 'str', 'value': 'demo'})
        self.assertEqual(result['variables']['count']['value'], 3)
        self.assertIn('who', result['functions']['greet']['signature'])
        json.dumps(result, allow_nan=False)
        self.assertEqual(Util().obj_props(42), Util.obj_props(42))

    def test_arbitrary_values_are_bounded_and_json_safe(self):
        import math
        from types import SimpleNamespace
        cycle = []
        cycle.append(cycle)
        obj = SimpleNamespace(data={'items': [1, b'abc', object(), math.inf]}, cycle=cycle)
        result = Util.obj_props(obj)
        encoded = json.dumps(result, allow_nan=False)
        self.assertIn('cycle', encoded)
        self.assertEqual(result['variables']['data']['value']['items'][0], 1)
        self.assertEqual(result['variables']['cycle']['value'][0], '<cycle>')

    def test_direct_inputs(self):
        from types import ModuleType
        def add(a: int, b=2):
            return a + b
        self.assertIn('add', Util.obj_props(add)['functions'])
        self.assertEqual(Util.obj_props(42)['variables']['value']['value'], 42)
        self.assertEqual(Util.obj_props({'x': 1})['variables']['value']['value'], {'x': 1})
        self.assertIn('append', Util.obj_props(list)['functions'])
        self.assertIn('upper', Util.obj_props('hello')['functions'])
        module = ModuleType('example')
        setattr(module, 'add', add)
        setattr(module, 'answer', 42)
        self.assertIn('add', Util.obj_props(module)['functions'])
        self.assertEqual(Util.obj_props(module)['variables']['answer']['value'], 42)

    def test_properties_are_not_executed(self):
        class Example:
            @property
            def danger(self):
                raise AssertionError('property executed')
            @staticmethod
            def static(x):
                return x
            @classmethod
            def factory(cls):
                return cls()
        result = Util.obj_props(Example())
        self.assertEqual(result['variables']['danger']['value'], '<property>')
        self.assertIn('static', result['functions'])
        self.assertIn('factory', result['functions'])

    def test_options_and_snapshot_limits(self):
        from types import SimpleNamespace
        obj = SimpleNamespace(_hidden=1, nested=[[1]], large=list(range(101)))
        self.assertNotIn('_hidden', Util.obj_props(obj)['variables'])
        self.assertIn('_hidden', Util.obj_props(obj, include_private=True)['variables'])
        variables = Util.obj_props(obj, max_depth=1)['variables']
        self.assertEqual(variables['nested']['value'], ['<max depth>'])
        self.assertEqual(variables['large']['value'][-1], '<truncated>')
        for invalid in (-1, True, '3', 1.5, None):
            with self.subTest(max_depth=invalid), self.assertRaises(ValueError):
                Util.obj_props(obj, max_depth=invalid)  # type: ignore[arg-type]

    def test_non_string_dictionary_keys_do_not_collide(self):
        result = Util.obj_props({1: 'integer', '1': 'string'})
        self.assertEqual(result['variables']['value']['value']['$entries'],
                         [[1, 'integer'], ['1', 'string']])

    def test_unknown_signature_is_null(self):
        class Callable:
            __signature__ = 'invalid signature'

            def __call__(self):
                raise AssertionError('must not be called')

        result = Util.obj_props(Callable())
        self.assertIsNone(result['functions']['Callable']['signature'])
        json.dumps(result, allow_nan=False)


if __name__ == '__main__':
    unittest.main()
