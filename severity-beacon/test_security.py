#!/usr/bin/env python3
"""Security checks for Severity Beacon Lights helpers."""

from __future__ import annotations

import unittest

from features_v7 import is_allowed_notify_service, sanitize_entity_domains
from severity_beacon import ingress_peer_allowed, normalize_zabbix_api


class SecurityHelpersTest(unittest.TestCase):
    def test_ingress_allows_supervisor_and_loopback(self) -> None:
        self.assertTrue(ingress_peer_allowed("172.30.32.2"))
        self.assertTrue(ingress_peer_allowed("127.0.0.1"))
        self.assertTrue(ingress_peer_allowed("::1"))
        self.assertTrue(ingress_peer_allowed("::ffff:172.30.32.2"))
        self.assertTrue(ingress_peer_allowed("::ffff:127.0.0.1"))

    def test_ingress_rejects_other_peers(self) -> None:
        self.assertFalse(ingress_peer_allowed("172.30.32.1"))
        self.assertFalse(ingress_peer_allowed("192.168.1.20"))
        self.assertFalse(ingress_peer_allowed("10.0.0.8"))
        self.assertFalse(ingress_peer_allowed(""))

    def test_zabbix_url_requires_http_or_https(self) -> None:
        self.assertEqual(
            normalize_zabbix_api("https://zabbix.example.com"),
            "https://zabbix.example.com/api_jsonrpc.php",
        )
        self.assertEqual(
            normalize_zabbix_api("http://zabbix.local/api_jsonrpc.php"),
            "http://zabbix.local/api_jsonrpc.php",
        )
        with self.assertRaises(ValueError):
            normalize_zabbix_api("file:///etc/passwd")
        with self.assertRaises(ValueError):
            normalize_zabbix_api("zabbix.example.com")
        with self.assertRaises(ValueError):
            normalize_zabbix_api("")

    def test_notify_service_allow_list(self) -> None:
        self.assertTrue(is_allowed_notify_service("notify.mobile_app_phone"))
        self.assertFalse(is_allowed_notify_service("lock.unlock"))
        self.assertFalse(is_allowed_notify_service("homeassistant.restart"))
        self.assertFalse(is_allowed_notify_service("notify.MobileApp"))
        self.assertFalse(is_allowed_notify_service("notify."))

    def test_entity_domains_are_capped(self) -> None:
        self.assertEqual(
            sanitize_entity_domains(["light", "lock", "media_player", "LIGHT"]),
            ["light", "media_player"],
        )
        self.assertEqual(sanitize_entity_domains(["person", "camera"]), [])


if __name__ == "__main__":
    unittest.main()
