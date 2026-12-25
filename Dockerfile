FROM rocker/shiny:4.4.1

RUN apt-get update && apt-get install -y python3 python3-pip && \
    rm -rf /var/lib/apt/lists/*

RUN R -e "options(timeout=600); install.packages(c('reticulate','ggplot2','dplyr','tidyr','scales','DT'), repos='https://cloud.r-project.org')"

WORKDIR /app
COPY requirements.txt .
RUN pip3 install --no-cache-dir --break-system-packages -r requirements.txt
COPY . .

ENV RETICULATE_PYTHON=/usr/bin/python3
EXPOSE 7860

CMD ["R", "-e", "shiny::runApp('/app', host='0.0.0.0', port=7860)"]
