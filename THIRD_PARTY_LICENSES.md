# Third-Party Licenses

SecBridge is released under the [MIT License](LICENSE).

SecBridge uses third-party open-source software for log collection,
event normalization, validation, testing, and documentation.
These components remain subject to their respective licenses.

## Core Dependencies

| Software | Version | License | Purpose |
| --- | --- | --- | --- |
| [Python](https://github.com/python/cpython) | 3.14+ | PSF-2.0 | Core programming language |
| [PyYAML](https://github.com/yaml/pyyaml) | 6.0.4 | MIT | YAML configuration parsing |

## OCSF Components

| Software | Version | License | Purpose |
| --- | --- | --- | --- |
| [OCSF Schema](https://github.com/ocsf/ocsf-schema) | 1.7.0 | Apache-2.0 | Security event normalization |
| [OCSF Toolkit](https://github.com/ocsf/ocsf-toolkit) | 0.9.0 | Apache-2.0 | OCSF event validation |
| [OCSF Schema Compiler](https://pypi.org/project/ocsf-schema-compiler/) | 1.1.1 | Apache-2.0 | OCSF schema compilation |

The OCSF Schema and OCSF Toolkit are developed by OCSF,
a Series of LF Projects, LLC.

The OCSF Schema includes the ICD Schema developed by
Symantec, a division of Broadcom.

The original LICENSE and NOTICE files are provided with
the downloaded OCSF components and should be retained.

### OCSF Toolkit Third-Party Dependencies

The OCSF Toolkit includes third-party code in its
distributed command-line binaries.

| Software | Version | License |
| --- | --- | --- |
| [pflag](https://github.com/spf13/pflag) | 1.0.10 | BSD-3-Clause |
| [golang.org/x/term](https://pkg.go.dev/golang.org/x/term) | 0.45.0 | BSD-3-Clause |
| [golang.org/x/sys](https://pkg.go.dev/golang.org/x/sys) | 0.47.0 | BSD-3-Clause |

Refer to the original THIRD_PARTY_LICENSES.md included
with the OCSF Toolkit release for its complete third-party
license information and copyright notices.

## Log Collection and Security Tools

| Software | License | Purpose |
| --- | --- | --- |
| [Suricata](https://github.com/OISF/suricata) | GPL-2.0 | Network security monitoring and log generation |
| [Zeek](https://github.com/zeek/zeek) | BSD-3-Clause | Network traffic analysis and log generation |
| [Rsyslog](https://github.com/rsyslog/rsyslog) | GPL, LGPL, and Apache-2.0, depending on component | Syslog collection and forwarding |
| [Rsyslog GnuTLS Module](https://github.com/rsyslog/rsyslog) | Component and version dependent | Encrypted syslog transport |
| [GnuTLS](https://www.gnutls.org/) | LGPL-2.1-or-later and GPL-3.0-or-later, depending on component | TLS communication |
| [OpenSSL](https://github.com/openssl/openssl) | Apache-2.0 for versions 3.0 and later | Certificate generation and TLS security |

## Development and Testing Dependencies

| Software | Version | License | Purpose |
| --- | --- | --- | --- |
| [pytest](https://github.com/pytest-dev/pytest) | 9.2.0 | MIT | Automated testing |
| [pytest-cov](https://github.com/pytest-dev/pytest-cov) | 7.0.0 | MIT | Test coverage integration |
| [coverage.py](https://github.com/nedbat/coveragepy) | 7.18.0 | Apache-2.0 | Code coverage measurement |
| [iniconfig](https://github.com/pytest-dev/iniconfig) | 2.3.1 | MIT | Configuration parsing |
| [packaging](https://github.com/pypa/packaging) | 26.4 | Apache-2.0 OR BSD-2-Clause | Package and version handling |
| [pluggy](https://github.com/pytest-dev/pluggy) | 1.7.0 | MIT | Plugin management |
| [Pygments](https://github.com/pygments/pygments) | 2.21.0 | BSD-2-Clause | Syntax highlighting |

## Installation and System Tools

| Software | License | Purpose |
| --- | --- | --- |
| [pip](https://github.com/pypa/pip) | MIT | Python dependency installation |
| [uv](https://github.com/astral-sh/uv) | MIT OR Apache-2.0 | Optional Python environment setup |
| [Git](https://github.com/git/git) | GPL-2.0 | Source control and schema retrieval |
| [curl](https://github.com/curl/curl) | curl License | Downloading external components |
| [GNU tar](https://www.gnu.org/software/tar/) | GPL-3.0-or-later | Archive extraction |
| [GNU Bash](https://www.gnu.org/software/bash/) | GPL-3.0-or-later | Setup and integration scripts |
| [GNU Coreutils](https://www.gnu.org/software/coreutils/) | GPL-3.0-or-later | File and directory operations |
| [APT](https://salsa.debian.org/apt-team/apt) | GPL-2.0-or-later | System package installation |

## Continuous Integration

| Software | Version | License | Purpose |
| --- | --- | --- | --- |
| [GitHub Actions Checkout](https://github.com/actions/checkout) | v7 | MIT | Repository checkout |
| [GitHub Actions Setup Python](https://github.com/actions/setup-python) | v7 | MIT | Python environment configuration |

## Documentation Tools

| Software | License | Purpose |
| --- | --- | --- |
| [Jekyll](https://github.com/jekyll/jekyll) | MIT | Documentation website generation |
| [kramdown](https://github.com/gettalong/kramdown) | MIT | Markdown processing |
| [Rouge](https://github.com/rouge-ruby/rouge) | MIT | Code syntax highlighting |

## Open-Source SIEM Integrations

| Software | License | Purpose |
| --- | --- | --- |
| [Wazuh](https://github.com/wazuh/wazuh) | GPL-2.0 for the core project; other components may differ | Security event ingestion and analysis |

## Other External SIEM Integrations

The following platforms are supported by SecBridge but
are not classified as open-source software in this inventory.

| Software | License | Purpose |
| --- | --- | --- |
| [Splunk](https://www.splunk.com/) | Proprietary | Security event ingestion through HTTP Event Collector |
| [Graylog Open](https://github.com/Graylog2/graylog2-server) | SSPL-1.0 | Security event ingestion and log management |

Graylog Open is source-available under the Server Side
Public License (SSPL), which is not an OSI-approved
open-source license. Other Graylog editions may have
different licensing terms.

## License and Attribution Notes

- SecBridge's MIT License applies to its original source code.
- Third-party software remains subject to its original license.
- External tools and SIEM platforms are installed or operated separately.
- Original third-party copyright, license, and attribution notices
  must be retained where required.
- Unpinned software versions and their applicable licenses may vary
  depending on the installation environment.
- Python dependency versions reflect the development environment
  reviewed in December 2026.
- This inventory should be updated when dependencies or
  integrations are added, removed, or upgraded.
- Redistribution of third-party components must comply with
  their applicable license and notice requirements.

All third-party software, trademarks, and project names
belong to their respective owners.
