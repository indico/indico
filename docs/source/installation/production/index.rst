.. _install-prod:

Production
==========

.. include:: _intro.rst

The guides have been verified to work on:

- **AlmaLinux 9** and **Rocky Linux 9**. With general Linux knowledge it should be
  straightforward to adapt them to other rpm-based distributions such as RHEL.
- **Debian 12** (Bookworm), **Debian 13** (Trixie), **Ubuntu 22.04 LTS** (Jammy Jellyfish)
  and **Ubuntu 24.04 LTS** (Noble Numbat).

Steps that differ between distributions are shown in tabs; selecting your distribution
in one of them switches all the other tabs on the page as well.

.. include:: _old_distros.rst

.. toctree::
    :maxdepth: 1

    nginx <nginx.rst>
    Apache <apache.rst>

.. include:: _sso_note.rst
