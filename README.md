# Karafsa OS v0.3 additions

This repository contains the supplied v0.3 theme, menu, first-boot wizard, build scripts, and agent-upgrade additions.

**Compatibility warning:** this is an add-on set, not a standalone OS image. Its scripts refer to a particular rootfs/build sequence. Do not mix it into the Debian Bookworm build tree or the legacy Kali tree until the target base revision is selected and a full build test is run.

Run syntax checks with `bash tests/test_build_scripts.sh`. Python tests require pytest: `python3 -m pytest tests/ -v`.

The first-boot script grants passwordless sudo only to a root-owned, no-argument helper. The helper validates the username, minimum password length, and timezone before invoking privileged commands. Review it and the target account model before using it on a real installation.
