"""
Tests for RFC 4515 escapes in search filter assertion values.

They run offline: the filter is parsed and compiled the same way
search_operation() does it, and the bytes that would go on the wire are
compared with the bytes a server expects.
"""

import unittest
import uuid

from ldap3 import OFFLINE_AD_2012_R2, OFFLINE_SLAPD_2_4, Server
from ldap3.operation.search import compile_filter, parse_filter
from ldap3.utils.conv import escape_bytes, escape_filter_chars


class TestAssertionValueEscapes(unittest.TestCase):
    def compile_equality(self, search_filter, schema=None, **kwargs):
        kwargs.setdefault('auto_escape', True)
        kwargs.setdefault('auto_encode', True)
        kwargs.setdefault('validator', None)
        kwargs.setdefault('check_names', True)
        node = parse_filter(search_filter, schema, **kwargs)
        return bytes(compile_filter(node.elements[0])['equalityMatch']['assertionValue'])

    def test_escaped_chars_are_decoded_without_schema(self):
        value = 'jo*hn(x)'
        search_filter = '(cn=' + escape_filter_chars(value) + ')'
        self.assertEqual(value.encode('utf-8'), self.compile_equality(search_filter))

    def test_escaped_chars_are_decoded_with_schema(self):
        value = 'jo*hn(x)'
        search_filter = '(cn=' + escape_filter_chars(value) + ')'
        schema = Server('x', get_info=OFFLINE_SLAPD_2_4).schema
        self.assertEqual(value.encode('utf-8'), self.compile_equality(search_filter, schema=schema))

    def test_escaped_backslash_is_decoded_once(self):
        value = 'back\\slash'
        search_filter = '(cn=' + escape_filter_chars(value) + ')'
        self.assertEqual(value.encode('utf-8'), self.compile_equality(search_filter))

    def test_binary_value_is_decoded(self):
        value = b'\xca\x40\xf2\x6b\x1d\x86\xca\x4c\xb7\xa2'
        search_filter = '(nsUniqueID=' + escape_bytes(value) + ')'
        self.assertEqual(value, self.compile_equality(search_filter, auto_escape=False, auto_encode=False, check_names=False))

    def test_value_decoded_by_a_validator_is_not_decoded_twice(self):
        # the AD objectGUID validator decodes the escaped value itself; it must not be decoded again
        value = uuid.UUID('12345678-1234-5678-1234-567812345678').bytes_le
        search_filter = '(objectGUID=' + escape_bytes(value) + ')'
        schema = Server('x', get_info=OFFLINE_AD_2012_R2).schema
        self.assertEqual(value, self.compile_equality(search_filter, schema=schema, auto_escape=False, auto_encode=False, check_names=False))

    def test_unescaped_value_is_unchanged(self):
        self.assertEqual(b'plain value', self.compile_equality('(cn=plain value)'))


if __name__ == '__main__':
    unittest.main()
