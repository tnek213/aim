#!/bin/sh
# PROTOTYPE helper: render the PlantUML diagrams beside this file to PNG.
#
#   AIM_KROKI_URL=https://kroki.example.org prototypes/render.prototype.sh
#
# Set AIM_KROKI_URL in .envrc.local, which git ignores, to keep it set.
#
# It first makes agent-runner-schema-tables.prototype.puml from the detailed
# schema by adding "hide members", so only edit the detailed one. Large
# diagrams can time out on a busy server, so each render is retried.
set -eu
cd "$(dirname "$0")"
KROKI_URL="${AIM_KROKI_URL:?set AIM_KROKI_URL to a Kroki server, ask the user for it}"

{
  sed -n '1,/^skinparam linetype ortho$/p' agent-runner-schema.prototype.puml |
    sed "s/^' PROTOTYPE: how the glossary terms could be stored in a relational database./' PROTOTYPE: the tables only, made from agent-runner-schema.prototype.puml by adding \"hide members\"./"
  echo "hide members"
  sed '1,/^skinparam linetype ortho$/d' agent-runner-schema.prototype.puml
} > agent-runner-schema-tables.prototype.puml

for name in agent-runner-terms agent-runner-schema agent-runner-schema-tables; do
  for try in 1 2 3 4 5; do
    code=$(curl -s -m 90 -X POST -H 'Content-Type: text/plain' \
      --data-binary "@$name.prototype.puml" "$KROKI_URL/plantuml/png" \
      -o "$name.prototype.png.new" -w '%{http_code}')
    if [ "$code" = 200 ]; then
      mv "$name.prototype.png.new" "$name.prototype.png"
      echo "$name: rendered"
      break
    fi
    rm -f "$name.prototype.png.new"
    echo "$name: HTTP $code, try $try"
    sleep 5
  done
done
