#!/bin/bash
REDIS_HOST=${REDIS_HOST:-localhost}
rq worker --url redis://${REDIS_HOST}:6379/0 cyber_tasks
