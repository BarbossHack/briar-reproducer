FROM debian:buster

ENV LANG=C.UTF-8
ENV DEBIAN_FRONTEND=noninteractive
ENV ANDROID_HOME=/opt/android-sdk
ENV REPO_URL=https://code.briarproject.org/briar/briar.git
ENV HEADLESS_DEB_REPO_URL=../briar-debian

WORKDIR /opt/briar-reproducer

# add required files to WORKDIR
ADD install*.sh ./
ADD *.py ./

RUN ./install.sh

CMD ./reproduce.py
CMD ./reproduce-headless-deb.py
