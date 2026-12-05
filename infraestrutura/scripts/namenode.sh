#!/bin/bash
set -euo pipefail
mkdir -p /storage/name
if [ ! -f /storage/name/current/VERSION ]; then
  hdfs namenode -format -nonInteractive
fi
exec hdfs namenode
