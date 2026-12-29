#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ -x ./runtime/bin/java ]; then
    exec ./runtime/bin/java -jar ij.jar "$@"
elif [ -n "${JAVA_HOME:-}" ] && [ -x "$JAVA_HOME/bin/java" ]; then
    exec "$JAVA_HOME/bin/java" -jar ij.jar "$@"
else
    exec java -jar ij.jar "$@"
fi
