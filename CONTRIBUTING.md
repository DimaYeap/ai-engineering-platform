# Contributing

No open-source license is granted by this repository; do not assume permission to reuse or redistribute it. External patches are not solicited while licensing is undecided.

This repository documents a real, privately operated platform. Content is accepted only when its origin, rights and privacy status have been checked, and claims must distinguish current evidence, historical evidence and planned functionality.

To verify the documentation locally, use Python 3.11 or newer and run the repository's own integrity checks from the repository root:

```bash
python3 -B -m unittest discover -s tests -v
```

These checks verify required documents and case studies, relative links and heading anchors, Mermaid diagram presence and the agreement between embedded and standalone diagrams, the README development-state label and word budget, and the absence of network identifiers, private paths, internal hostnames and key material across every text file in the repository, not only the Markdown. They do not test a product or a demonstration.
