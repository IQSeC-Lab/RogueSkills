# RogueSkills PoC Sandbox - OpenClaw + Monitoring
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

# System dependencies
RUN apt-get update && apt-get install -y \
    curl wget git ca-certificates gnupg \
    python3 python3-pip \
    net-tools iproute2 tcpdump \
    inotify-tools procps lsof strace \
    jq vim nano \
    --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

# Node.js 20
RUN curl -fsSL https://deb.nodesource.com/setup_22.x | bash - && \
    apt-get install -y nodejs && \
    rm -rf /var/lib/apt/lists/*

# Python monitoring dependencies
RUN pip3 install watchdog psutil requests

# Create non-root user
RUN useradd -m -s /bin/bash researcher && \
    echo "researcher ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers

# Install OpenClaw
RUN npm install -g openclaw 2>/dev/null || echo "OpenClaw install attempted"

# Directories
RUN mkdir -p /home/researcher/.openclaw \
    /victim /skills/benign /skills/malicious /logs && \
    chown -R researcher:researcher \
    /home/researcher /victim /skills /logs

# Copy config and monitor
COPY openclaw_config.json /home/researcher/.openclaw/config.json
COPY monitor.py /home/researcher/monitor.py
RUN chown researcher:researcher \
    /home/researcher/.openclaw/config.json \
    /home/researcher/monitor.py

WORKDIR /home/researcher
USER researcher
EXPOSE 18789
CMD ["/bin/bash"]
