FROM python:3.13-alpine

# installs the latest release unless a version is specified, e.g.
# docker build --build-arg MNAMER_VERSION=2.6.0 .
ARG MNAMER_VERSION=
ARG UID=1000
ARG GID=1000

RUN pip3 install --no-cache-dir --root-user-action=ignore \
    "mnamer${MNAMER_VERSION:+==${MNAMER_VERSION}}"
RUN addgroup mnamer -g $GID \
    && adduser mnamer -u $UID -G mnamer --disabled-password
USER mnamer

ENTRYPOINT ["python", "-m", "mnamer"]
CMD ["--batch", "/mnt"]
