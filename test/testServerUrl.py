"""
Tests for the URL form of the Server() host argument.

They run offline: the URL is parsed and the resulting host, port and ssl
settings are compared with what the URL says.
"""

import unittest

from ldap3 import Server


class TestServerUrl(unittest.TestCase):
    def test_url_without_trailing_slash(self):
        server = Server('ldaps://ldap.example.com')
        self.assertEqual('ldap.example.com', server.host)
        self.assertEqual(636, server.port)
        self.assertTrue(server.ssl)

    def test_url_with_trailing_slash(self):
        server = Server('ldaps://ldap.example.com/')
        self.assertEqual('ldap.example.com', server.host)
        self.assertEqual(636, server.port)
        self.assertTrue(server.ssl)

    def test_url_with_port_and_trailing_slash(self):
        server = Server('ldap://ldap.example.com:10389/')
        self.assertEqual('ldap.example.com', server.host)
        self.assertEqual(10389, server.port)
        self.assertFalse(server.ssl)

    def test_url_with_more_than_one_trailing_slash(self):
        server = Server('ldaps://ldap.example.com//')
        self.assertEqual('ldap.example.com', server.host)

    def test_url_with_trailing_slash_and_ipv6_address(self):
        server = Server('ldap://[::1]:389/')
        self.assertEqual('::1', server.host)
        self.assertEqual(389, server.port)

    def test_plain_host_with_trailing_slash_is_unchanged(self):
        # without a scheme the argument is not a URL, and the host is used as given
        server = Server('ldap.example.com/')
        self.assertEqual('ldap.example.com/', server.host)


if __name__ == '__main__':
    unittest.main()
