FROM debian:bullseye-slim
# FROM mlan/asterisk:latest

USER root

RUN apt-get update && apt-get install -y \
    asterisk asterisk-dev python3 python3-pip unixodbc odbc-postgresql libpq-dev \
    && pip3 install psycopg2-binary \
    && rm -rf /var/lib/apt/lists/*

# create AGI dir + rights
RUN mkdir -p /var/lib/asterisk/agi-bin && chown -R asterisk:asterisk /var/lib/asterisk/agi-bin && chmod 755 /var/lib/asterisk/agi-bin

# leave as asterisk user
USER asterisk




# USER asterisk
