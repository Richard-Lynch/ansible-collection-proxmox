# proxmox_guest_host_keys

Reads the public ed25519 SSH host key of each of a Proxmox VE node's containers
and VMs through the node, and returns its fingerprint and `known_hosts` lines. It
replaces typing `pct exec <id> -- ssh-keygen -lf ...` and comparing by eye.

The node reads the file inside the guest, so nothing on the network between
you and the guest can put its own key in the answer, as it could for
`ssh-keyscan`. What you trust instead is your SSH connection to the node: its
own host key must already be known.

## What it does

On the node, for each guest:

1. `pct status <id>`: the role fails for a guest that is unknown there or not
   running;
2. `pct exec <id> -- cat /etc/ssh/ssh_host_ed25519_key.pub`, and reads at most
   1000 bytes of the answer: what comes after them is never seen. A guest that
   hangs fails after up to 35 seconds, or 40 when it leaves a process behind that
   keeps the output open.

For a VM the same with `qm status` and `qm guest exec`, which asks the QEMU guest
agent: without a running agent the role fails. The 1000 bytes then hold the agent's
JSON, which leaves room for a comment of about 800 characters after the key.

It changes nothing on the node or in a guest, does the same in check mode, and
reads no private key.

**A guest's answer is untrusted.** Exactly one `ssh-ed25519 <base64>` key of the
right length is accepted. Its comment is dropped, and the fingerprint is worked
out by Ansible and not by the guest. Two lines, another key type or anything
before the key fail the role, with the guest's name in the message and nothing of
the answer. A `known_hosts` line is made of your address and that key alone.
Nothing is returned unless every guest passed.

**No secrets in `environment:`.** `pct exec` hands its environment to the command in
the guest, so a guest can read what the play's `environment:` sets.

## Inputs

See [`meta/argument_specs.yml`](meta/argument_specs.yml).

| Option                          | Required | Meaning                                    |
| ------------------------------- | -------- | ------------------------------------------ |
| `proxmox_guest_host_keys_guests` | yes      | The guests, all on the node the role runs on. |

Each guest has:

| Key         | Meaning                                                                                   |
| ----------- | ----------------------------------------------------------------------------------------- |
| `id`        | Its Proxmox VE id, 100 or more.                                                           |
| `type`      | `lxc` or `vm`. A VM needs a running QEMU guest agent.                                     |
| `name`      | What messages and the result call it: letters, digits, `.`, `_` and `-`.                  |
| `addresses` | The addresses or host names ssh reaches it by, in lower case. No pattern, list or port.   |

All of it is checked before the first command runs.

## Facts set

`proxmox_guest_host_keys_result`, one item per guest, in the order given. It is
emptied when the role starts, so a failed call leaves no earlier result, unless
Ansible refused the call for its argument spec before the role started.

```yaml
- id: 101
  name: guest-a
  fingerprint: SHA256:...
  known_hosts:  # a line for each address
    - 192.0.2.11 ssh-ed25519 AAAA...
    - guest-a.example ssh-ed25519 AAAA...
```

## Usage

```yaml
- hosts: pve_node
  become: true
  tasks:
    - name: Read the guests' host keys
      ansible.builtin.include_role:
        name: richard_lynch.proxmox.proxmox_guest_host_keys
      vars:
        proxmox_guest_host_keys_guests:
          - id: 101
            type: lxc
            name: guest-a
            addresses: [192.0.2.11, guest-a.example]

    - name: Show them
      ansible.builtin.debug:
        var: proxmox_guest_host_keys_result
```

The role writes no file. Compare the lines with your `known_hosts` before you
add any: a guest whose key changed needs an explanation, not a new line.

## Testing

`molecule/default/` runs the role offline against a stand-in `pct` and `qm`: good guests,
stopped, unknown and keyless ones, hostile answers, and inputs that must be
refused before anything runs. `tests/unit/test_ssh_ed25519_host_key.py` tests the
filter that reads the answer.
