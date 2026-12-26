FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends bash fortune-mod fortunes-min cowsay netcat-openbsd && rm -rf /var/lib/apt/lists/*
ENV PATH="/usr/games:${PATH}"
COPY wisecow.sh /app/wisecow.sh
WORKDIR /tmp
USER 65534:65534
EXPOSE 4499
CMD ["bash", "/app/wisecow.sh"]
