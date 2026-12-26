# Copyright: (c) 2026, Richard Lynch
# GNU General Public License v3.0+ (see https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later
"""ssh_ed25519_host_key: the one ed25519 public key in an untrusted text, and its fingerprint."""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import base64
import hashlib
import re

DOCUMENTATION = r"""
name: ssh_ed25519_host_key
short_description: Read one ed25519 public host key from an untrusted text
version_added: "1.4.0"
author: Richard Lynch (@Richard-Lynch)
description:
  - Takes the text of an C(ssh_host_ed25519_key.pub) that somebody else supplied, and returns the key
    without its comment, with the fingerprint worked out here.
  - Returns V(none) for anything but exactly one line C(ssh-ed25519 <base64>), with or without a
    comment, that holds an ed25519 key of the right length. Two lines, another key type and
    options before the key are all refused.
options:
  _input:
    description: The text.
    type: str
    required: true
"""

EXAMPLES = r"""
host_key: "{{ answer.stdout | richard_lynch.proxmox.ssh_ed25519_host_key }}"
"""

RETURN = r"""
_value:
  description: V(none), or a dict of C(key) (C(ssh-ed25519 <base64>)) and C(fingerprint) (C(SHA256:...), as ssh-keygen shows it).
  type: dict
"""

# The 51 bytes of a key are 68 characters without padding. The first 19 bytes, the type and the
# key's length (32), are the same in every key: they fix the 25 characters here and half of the next.
KEY = re.compile(
    r"(ssh-ed25519 (AAAAC3NzaC1lZDI1NTE5AAAAI[A-P][A-Za-z0-9+/]{42}))(?: [^\r\n]*)?\n?",
    re.ASCII,
)


def ssh_ed25519_host_key(value):
    found = KEY.fullmatch(value) if isinstance(value, str) else None
    if not found:
        return None
    digest = hashlib.sha256(base64.b64decode(found.group(2))).digest()
    fingerprint = "SHA256:" + base64.b64encode(digest).decode("ascii").rstrip("=")
    return {"key": found.group(1), "fingerprint": fingerprint}


class FilterModule(object):
    def filters(self):
        return {"ssh_ed25519_host_key": ssh_ed25519_host_key}
