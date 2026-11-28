# One Dockerfile, two targets:
#   switch : FRR + iproute2 + lldpd + nv-lite  (acts like a Cumulus-style leaf/spine)
#   host   : plain Linux with test tools       (acts like a GPU server / client)
# FRR publishes multi-arch images, so this builds natively on Apple Silicon.
ARG FRR_IMAGE=quay.io/frrouting/frr:10.7.1

FROM ${FRR_IMAGE} AS base
RUN apk add --no-cache bash iproute2 iputils tcpdump jq ethtool traceroute mtr iperf3 curl \
        lldpd py3-yaml sudo bridge-utils nmap-ncat iproute2-rdma

FROM base AS switch
COPY rootfs/ /
COPY nvlite /opt/nvlite/nvlite
RUN chmod +x /usr/local/bin/nv /usr/local/bin/nvl /usr/local/bin/ncp-boot \
 && mkdir -p /var/lib/nvlite /etc/nvue.d /var/log/frr \
 && chown -R frr:frr /var/log/frr
ENV PS1='cumulus@\h:mgmt:\w\$ '

FROM base AS host
ENTRYPOINT ["/sbin/tini", "--"]
CMD ["sleep", "infinity"]
