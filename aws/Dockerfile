# One image for all four functions. The command decides which one runs.
FROM public.ecr.aws/lambda/python:3.12

RUN dnf install -y libgomp && dnf clean all

COPY pyproject.toml ${LAMBDA_TASK_ROOT}/
COPY week ${LAMBDA_TASK_ROOT}/week
RUN pip install --no-cache-dir ${LAMBDA_TASK_ROOT}

COPY sql ${LAMBDA_TASK_ROOT}/sql
COPY data/snapshot ${LAMBDA_TASK_ROOT}/data/snapshot
COPY data/official_totals.csv ${LAMBDA_TASK_ROOT}/data/official_totals.csv
COPY aws/functions ${LAMBDA_TASK_ROOT}/functions

CMD ["functions.fetch.handler"]
