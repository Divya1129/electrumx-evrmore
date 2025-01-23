# example of Dockerfile that builds release of electrumx-ravencoin-1.11.0
# ENV variables can be overrided on the `docker run` command

FROM debian:bookworm-slim

WORKDIR /

RUN apt-get update && \
    apt-get install -y git cmake libleveldb-dev libssl-dev build-essential autoconf libtool pkg-config python3 python3-pip python3-venv

RUN useradd -ms /bin/bash electrumx

RUN mkdir -p /db
RUN chown electrumx /db

USER electrumx
WORKDIR /home/electrumx

ENV VIRTUAL_ENV=/home/electrumx/.venv
RUN python3 -m venv $VIRTUAL_ENV
ENV PATH="$VIRTUAL_ENV/bin:$PATH"

RUN python3 -m pip install --upgrade pip

ARG VERSION=1.12.1

# ADD --chown=electrumx https://github.com/EvrmoreOrg/electrumx-evrmore/archive/v${VERSION}.tar.gz .
ADD --chown=electrumx https://github.com/EvrmoreOrg/electrumx-evrmore/archive/refs/tags/v${VERSION}-evr.tar.gz .
RUN tar zxvf *.tar.gz
RUN rm *.tar.gz
RUN ls

WORKDIR /home/electrumx/electrumx-evrmore-${VERSION}-evr
RUN python3 -m pip install -r requirements.txt
RUN python3 setup.py install
# COPY requirements.txt /mnt
