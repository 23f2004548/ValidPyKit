import unittest
from validpykit import validate


class ValidationTests(unittest.TestCase):
    def test_validators(self):
        cases = [
            (validate.email, 'hello@example.com', 'a..b@example.com'),
            (validate.phone, '+919876543210', '123'),
            (validate.url, 'https://example.com', 'https://example.com:99999'),
            (validate.password, 'Example@123', 'password'),
            (validate.ipv4, '192.168.1.1', '999.1.1.1'),
            (validate.ipv6, '::1', '192.168.1.1'),
            (validate.integer, '-42', True),
            (validate.numeric, '3.14', 'NaN'),
            (validate.alphabetic, 'Hello', 'Hello1'),
            (validate.alphanumeric, 'Hello1', 'Hello!'),
            (validate.empty, [], 0),
            (validate.date, '2024-02-29', '2025-02-29'),
        ]
        for fn, good, bad in cases:
            with self.subTest(validator=fn.__name__):
                self.assertTrue(fn(good))
                self.assertFalse(fn(bad))

if __name__ == '__main__':
    unittest.main()
