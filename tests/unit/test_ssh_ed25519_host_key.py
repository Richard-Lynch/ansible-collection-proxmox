# Copyright: (c) 2026, Richard Lynch
# GNU General Public License v3.0+ (see https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later
"""ssh_ed25519_host_key: one key and its fingerprint, or nothing."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "plugins", "filter"))

from ssh_ed25519_host_key import ssh_ed25519_host_key  # noqa: E402

# A key made for these tests, and what `ssh-keygen -lf` says of it.
KEY = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIGU0NAD8uPRmnkKPlzIpSnHSCs9KE05Uxwca1+8Sz/FC"
FINGERPRINT = "SHA256:nqqOF24KQwB1xQwj3ergj5GeAw9OqR66BDzYY4XWo60"


class HostKey(unittest.TestCase):
    def test_the_key_loses_its_comment_and_gets_its_fingerprint(self):
        wanted = {"key": KEY, "fingerprint": FINGERPRINT}
        for text in (KEY, KEY + "\n", KEY + " root@guest-a.example\n", KEY + " a b c"):
            with self.subTest(text):
                self.assertEqual(ssh_ed25519_host_key(text), wanted)

    def test_anything_else_is_refused(self):
        blob = KEY.split()[1]
        for text in (
            None,
            "",
            "ssh-ed25519",
            "ssh-ed25519 " + blob[:-1],  # too short
            "ssh-ed25519 " + blob + "A",  # too long
            "ssh-ed25519 " + blob[:-1] + "=",
            "ssh-ed25519 " + blob[:-1] + "\u0663",  # a digit, but not base64's
            "ssh-ed25519 AAAAB3NzaC1yc2EA" + blob[16:],  # another type inside
            "ssh-ed25519 " + blob[:25] + "Q" + blob[26:],  # another length inside
            "ssh-rsa " + blob,
            "ecdsa-sha2-nistp256 " + blob,
            KEY + "\n" + KEY,
            KEY + "\r192.0.2.99 " + KEY,
            "\n" + KEY,
            " " + KEY,
            "@cert-authority * " + KEY,
            'command="id" ' + KEY,
            "192.0.2.99 " + KEY,
        ):
            with self.subTest(text):
                self.assertIsNone(ssh_ed25519_host_key(text))


if __name__ == "__main__":
    unittest.main()
