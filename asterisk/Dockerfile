FROM cloudonix/asterisk:20.8

USER root
RUN apk update && apk add --no-cache \
    python3 py3-pip unixodbc postgresql-odbc postgresql-dev \
    && pip3 install psycopg2-binary \
    && rm -rf /var/cache/apk/*

# create AGI dir + rights
RUN mkdir -p /var/lib/asterisk/agi-bin && chown -R asterisk:asterisk /var/lib/asterisk/agi-bin && chmod 755 /var/lib/asterisk/agi-bin

# leave as asterisk user
USER asterisk