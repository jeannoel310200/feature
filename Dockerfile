FROM python:3.11-slim

WORKDIR /back

COPY pyproject.toml ./

COPY . .

RUN pip install --no-cache-dir .


RUN chmod +x entrypoint.sh

EXPOSE 8000

ENTRYPOINT [ "./entrypoint.sh" ]