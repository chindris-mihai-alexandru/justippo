#!/usr/bin/env bash
# Shared Notion API helpers (DRY — used by both sync workflows)
# Requires: NOTION_TOKEN env var

NOTION_API="https://api.notion.com/v1"
NOTION_VERSION="2022-06-28"

# Database ID for the EvidenceEU task board
# Extracted from: https://interesting-crawdad-5e0.notion.site/38cbf1cf330681b484d0c68d7fc9505c?v=38cbf1cf330680d3b7db000c67ca4e8d
NOTION_DATABASE_ID="38cbf1cf330681b484d0c68d7fc9505c"

# GitHub API request helper
# Usage: gh_request METHOD /path [json_body]
function gh_request() {
  local method=$1
  local path=$2
  local body=$3

  local curl_args=(
    -s
    -X "$method"
    -H "Authorization: Bearer $GH_TOKEN"
    -H "Accept: application/vnd.github+json"
    -H "X-GitHub-Api-Version: 2022-11-28"
  )

  if [ -n "$body" ]; then
    curl_args+=(-d "$body")
  fi

  curl "${curl_args[@]}" "https://api.github.com/repos/${REPO}${path}"
}

# Generic Notion API request
# Usage: notion_request METHOD /path [json_body]
function notion_request() {
  local method=$1
  local path=$2
  local body=$3

  local curl_args=(
    -s
    -w "\n%{http_code}"
    -X "$method"
    -H "Authorization: Bearer $NOTION_TOKEN"
    -H "Notion-Version: $NOTION_VERSION"
    -H "Content-Type: application/json"
  )

  if [ -n "$body" ]; then
    curl_args+=(-d "$body")
  fi

  local response
  response=$(curl "${curl_args[@]}" "${NOTION_API}${path}")
  local http_code
  http_code=$(echo "$response" | tail -n1)
  local response_body
  response_body=$(echo "$response" | sed '$d')

  echo "$http_code"
  echo "$response_body"
}

# Update a Notion page's Status property (select type)
# Usage: update_page_status PAGE_ID STATUS
function update_page_status() {
  local page_id=$1
  local status=$2

  local body
  body=$(cat <<EOF
{
  "properties": {
    "Status": {
      "select": {
        "name": "$status"
      }
    }
  }
}
EOF
  )

  notion_request "PATCH" "/pages/$page_id" "$body"
}

# Update a Notion page's GitHub property (rich_text type — stores issue URL)
# Usage: update_page_github PAGE_ID ISSUE_URL
function update_page_github() {
  local page_id=$1
  local issue_url=$2

  local body
  body=$(cat <<EOF
{
  "properties": {
    "GitHub": {
      "rich_text": [
        {
          "text": {
            "content": "$issue_url"
          }
        }
      ]
    }
  }
}
EOF
  )

  notion_request "PATCH" "/pages/$page_id" "$body"
}

# Query Notion database for a page by GitHub issue URL in GitHub property
# Usage: query_by_github_url DATABASE_ID ISSUE_URL
function query_by_github_url() {
  local database_id=$1
  local issue_url=$2

  local body
  body=$(cat <<EOF
{
  "filter": {
    "property": "GitHub",
    "rich_text": {
      "contains": "$issue_url"
    }
  }
}
EOF
  )

  notion_request "POST" "/databases/$database_id/query" "$body"
}

# Query Notion database for all pages
# Usage: query_all_pages DATABASE_ID
function query_all_pages() {
  local database_id=$1

  notion_request "POST" "/databases/$database_id/query" "{}"
}

# Get a Notion page by ID
# Usage: get_page PAGE_ID
function get_page() {
  local page_id=$1
  notion_request "GET" "/pages/$page_id"
}

# Create a new Notion page in a database
# Usage: create_page DATABASE_ID TITLE PROPERTIES_JSON
function create_page() {
  local database_id=$1
  local title=$2
  local properties=$3

  local body
  body=$(cat <<EOF
{
  "parent": {
    "database_id": "$database_id"
  },
  "properties": $properties
}
EOF
  )

  notion_request "POST" "/pages" "$body"
}
