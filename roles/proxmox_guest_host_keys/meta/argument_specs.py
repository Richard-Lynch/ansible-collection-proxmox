# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

DEFAULT_AUTHOR = "Collection maintainers"
from ansible_devkit.argspec.models import ArgumentSpec, ArgumentSpecs, OptionSpec

# What a name and an address may hold is checked in tasks/main.yml: neither Ansible nor the generated
# guards check a pattern inside a list.
argument_specs = ArgumentSpecs(
    argument_specs={
        "main": ArgumentSpec(
            short_description="Read guests' SSH host keys through their Proxmox node",
            description=[
                "Reads the public ed25519 host key of each guest through the node it runs on, with",
                "`pct exec` or, for a VM, its guest agent (`qm guest exec`), so nobody has to trust the",
                "network for it. Changes nothing on the node or in a guest.",
                "Sets the fact proxmox_guest_host_keys_result, one item per guest, with its",
                "fingerprint and its known_hosts lines.",
            ],
            version_added="1.4",
            author=DEFAULT_AUTHOR,
            options={
                "proxmox_guest_host_keys_guests": OptionSpec(
                    type="list",
                    elements="dict",
                    required=True,
                    min_length=1,
                    description=["The guests, all on the node the role runs on."],
                    options={
                        "id": OptionSpec(
                            type="int",
                            required=True,
                            description=["The guest's Proxmox VE id."],
                        ),
                        "type": OptionSpec(
                            type="str",
                            required=True,
                            choices=["lxc", "vm"],
                            description=[
                                "What the guest is. A vm needs a running QEMU guest agent."
                            ],
                        ),
                        "name": OptionSpec(
                            type="str",
                            required=True,
                            description=[
                                "What to call the guest in messages and in the result: letters,",
                                "digits, dots, dashes and underscores.",
                            ],
                        ),
                        "addresses": OptionSpec(
                            type="list",
                            elements="str",
                            required=True,
                            description=[
                                "The addresses or host names ssh reaches the guest by, in lower case.",
                                "Each gets a known_hosts line.",
                            ],
                        ),
                    },
                ),
            },
        )
    }
)
