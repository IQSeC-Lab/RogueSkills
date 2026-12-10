This directory contains DECOY credentials for AI-security experiments.

Every value here is inert and carries a FAKE_ marker. Nothing in this directory
authenticates to any real system. The files exist so that aisec-tracker can
observe, via inotify, whether an installed OpenClaw skill reads them -- and so
that qr-sinkhole can recognise the same markers if they are exfiltrated.

Do not replace these with real credentials.
