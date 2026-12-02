# Этот Dockerfile предназначен для использования только в dev-окружении
# например в vscode или pycharm
FROM harbor.sapient.ru/wizard/python:3.14-deb13-poetry-latest
RUN apt-get update && \
    apt-get install -y --no-install-recommends nodejs npm && \
    rm -rf /var/lib/apt/lists/*
RUN chsh -s /bin/bash app
USER app
ADD .devcontainer/postCreate.sh /
RUN poetry config virtualenvs.in-project true && \
    poetry config http-basic.sape bamboo bamboo
