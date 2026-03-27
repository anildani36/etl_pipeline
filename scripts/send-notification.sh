#!/usr/bin/env bash

BASEDIR=$(dirname $0)
source ${BASEDIR}/region.properties
source ${BASEDIR}/workflow-run.properties

set -euo pipefail

if curl --head --silent "$GOOGLE_CHAT_WEBHOOK_URL" > /dev/null 2>&1; then
  curl --location --request POST "$GOOGLE_CHAT_WEBHOOK_URL" \
  --header 'Content-Type: application/json' \
  --data-raw "{
    \"cardsV2\": [
      {
        \"card\" : {
          \"header\": {
            \"title\": \"$COMMIT_MESSAGE\",
            \"subtitle\": \"pushed by $PUSH_AUTHOR\",
            \"imageUrl\": \"https://developers.google.com/chat/images/quickstart-app-avatar.png\"
          },
          \"sections\": [
            {
              \"header\":  \"<b>$REPO_NAME</b> branch <font color=\\\"#ff0000\\\"><b>$BRANCH</b></font>\",
              \"widgets\": [
                {
                  \"textParagraph\": {
                    \"text\": \"Build $BUILD_ID\"
                  }
                },
                {
                  \"textParagraph\": {
                    \"text\": \"$JOB_STATUSES\",
                    \"maxLines\": 6
                  }
                }
              ]
            },
            {
              \"widgets\": [
                {
                  \"buttonList\": {
                    \"buttons\": [
                      {
                        \"text\": \"Go to workflow execution\",
                        \"type\": \"FILLED\",
                        \"onClick\": {
                          \"openLink\": {
                            \"url\": \"$WORKFLOW_RUN_URL\"
                          }
                        }
                      },
                      {
                        \"text\": \"Go to commit\",
                        \"type\": \"FILLED_TONAL\",
                        \"onClick\": {
                          \"openLink\": {
                            \"url\": \"$COMMIT_URL\"
                          }
                        }
                      }
                    ]
                  }
                }
              ]
            }
          ]
        }
      }
    ]
    }"
else
    echo "Webhook doesn't exist or isn't reachable"
fi
