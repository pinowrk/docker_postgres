FROM python:3.10
USER root

# set environment variables
ENV PYTHONUNBUFFERED 1
RUN apt-get update
RUN apt-get install -y locales && \
    localedef -f UTF-8 -i ja_JP ja_JP.UTF-8
ENV LANG ja_JP.UTF-8
ENV LANGUAGE ja_JP:ja


#RUN apt-get install
RUN apt-get install -y vim less tree lynx curl && \
    apt-get install -y postgresql-contrib && \
    apt-get install -y gcc && \
    apt-get install -y python3-dev && \
    apt-get install -y musl-dev && \
    apt-get install -y libpq-dev

# update python libraries
RUN pip install --upgrade pip  && \
    pip install --upgrade setuptools && \
    pip install pipenv
#RUN pipenv install --dev --system

# create Django directory for the app user
ARG APP_HOME=/usr/src/app
RUN mkdir -p $APP_HOME && \
    mkdir $APP_HOME/staticfiles && \
    mkdir $APP_HOME/mediafiles

# create the app user
ARG USERNAME=app && \
    GROUPNAME=app
#RUN useradd -m -s /bin/bash $USERNAME
RUN addgroup $GROUPNAME
RUN useradd -m -s /bin/bash $USERNAME -g $GROUPNAME
#RUN usermod -aG app app

# set work directory
WORKDIR $APP_HOME

# chown all the files to the app user
RUN chown -R app:app $APP_HOME
RUN ln -s /usr/src/app /home/app/

USER root
ENV PGUSER=postgres
ENV PGPASSWORD=postgres

# python modules
ADD requirements.txt $APP_HOME
RUN pip install -r requirements.txt
ADD . $APP_HOME

