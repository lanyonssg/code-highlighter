# Vendored libraries

`pygments/` is [Pygments](https://pygments.org) 2.21.1, under the BSD-2-Clause
license in `pygments/LICENSE`. It is copied here because the compiled Lanyon
binary can't install packages.

`update.py` makes the copy, so don't edit it by hand. To move to another
version, run `python3 vendor/update.py <version>`, then the tests, and change
the version above.

Changes from the released version:

- Imports are relative, so this copy doesn't mix with another one.
- Lexers from other installed packages are not looked for, so a site builds the
  same everywhere.
- The command line, formatters and styles are left out.
