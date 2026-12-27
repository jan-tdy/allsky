#!/bin/bash

# Manage the read-only API users for the WebUI's "API Users" page.
# It's the only way the web server's user can change the API user database,
# and it never touches users that aren't read-only.

ALLSKY_HOME="$( realpath "$( dirname "${BASH_SOURCE[0]}" )/../.." )"
export ALLSKY_HOME

exec "${ALLSKY_HOME}/venv/bin/python3" "${ALLSKY_HOME}/server/api_user.py" --json --managed-only "$@"
