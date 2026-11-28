# Host for the Soft-RoCE lab: Ubuntu (Alpine has no perftest package).
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends perftest rdma-core ibverbs-utils iproute2 iputils-ping tcpdump iperf3 ca-certificates \
 && rm -rf /var/lib/apt/lists/*
CMD ["sleep", "infinity"]
