FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends ibsim-utils opensm infiniband-diags python3 \
        less vim-tiny iputils-ping procps ca-certificates \
 && rm -rf /var/lib/apt/lists/*
COPY gen_net.py /opt/ib/gen_net.py
COPY ib-start ibhost ibsim-cmd /usr/local/bin/
RUN chmod +x /usr/local/bin/ib-start /usr/local/bin/ibhost /usr/local/bin/ibsim-cmd /opt/ib/gen_net.py
COPY partitions.conf /etc/opensm/partitions.conf
WORKDIR /root
CMD ["ib-start"]
