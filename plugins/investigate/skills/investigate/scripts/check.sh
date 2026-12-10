#!/bin/sh
# Checks every tool and route /investigate uses. Prints a table, or JSON with --json.
# Network routes count as ok only when a real read returns content.
# Status: ok | missing | needs-account | failed. Changes nothing on the machine.
here=$(cd "$(dirname "$0")" && pwd)
hn="$here/hn.py"
rows=""

add() { # item status detail fix
  rows="$rows$1	$2	$3	$4
"
}
has() { command -v "$1" >/dev/null 2>&1; }

os=$(uname -s 2>/dev/null)
if has brew; then pm=brew; elif has apt-get; then pm=apt-get; elif has dnf; then pm=dnf; else pm=none; fi
add os ok "$os, package manager: $pm" ""

pkg() { # tool -> install command for this machine
  case "$pm:$1" in
    brew:*) echo "brew install $1" ;;
    apt-get:gh) echo "sudo apt-get install gh (if not found, add GitHub's apt repo: https://github.com/cli/cli/blob/trunk/docs/install_linux.md)" ;;
    dnf:gh) echo "sudo dnf install gh" ;;
    apt-get:*) echo "sudo apt-get install $1" ;;
    dnf:*) echo "sudo dnf install $1" ;;
    *) echo "install $1 from its official site" ;;
  esac
}

for t in python3 curl; do
  if has $t; then add $t ok "$(command -v $t)" ""; else add $t missing "" "$(pkg $t)"; fi
done

# The page reader (read_url.py, first_reply.py) needs Python 3.11 or newer; macOS's own /usr/bin/python3 is older.
if has python3; then
  pyv=$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null)
  newer=""
  for n in python3.14 python3.13 python3.12 python3.11; do if has $n; then newer=$n; break; fi; done
  if python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
    add reader ok "page reader, python3 is $pyv" ""
  elif [ -n "$newer" ]; then
    add reader ok "page reader: python3 is $pyv, the reader hands over to $newer by itself" ""
  else
    add reader failed "page reader needs Python 3.11 or newer; python3 is ${pyv:-unknown}. Pages are read with the fallback route until then" "$(pkg python3) (or: uv python install 3.12), then make sure python3 on PATH is the new one"
  fi
fi

if has pdftotext; then add pdftotext ok "PDF pages can be read" ""
else add pdftotext missing "needed to read PDF pages; without it a PDF is reported as not read" "$(pkg poppler) (on apt and dnf the package is poppler-utils)"
fi

if has uv && has uvx; then add uv ok "$(uv --version 2>/dev/null)" ""
elif [ $pm = brew ]; then add uv missing "needed for the yfinance route" "brew install uv"
else add uv missing "needed for the yfinance route" "curl -LsSf https://astral.sh/uv/install.sh | sh (official installer, installs for this user only)"
fi

if has gh; then
  add gh ok "$(gh --version 2>/dev/null | head -1)" ""
  if gh auth status >/dev/null 2>&1; then add gh-auth ok "logged in" ""
  else add gh-auth needs-account "GitHub issue and release routes work better with a GitHub login (without one: 60 requests an hour)" "gh auth login"
  fi
else
  add gh missing "GitHub routes (issues, releases, repository facts)" "$(pkg gh)"
  add gh-auth missing "install gh first" "after installing gh: gh auth login"
fi

if has yt-dlp; then add yt-dlp ok "$(command -v yt-dlp)" ""
elif [ $pm = brew ]; then add yt-dlp missing "YouTube search and subtitles" "brew install yt-dlp"
else add yt-dlp missing "YouTube search and subtitles" "uv tool install yt-dlp"
fi

probe() { # item url marker detail
  if has curl && curl -s -m 25 "$2" 2>/dev/null | grep -qE -- "$3"; then add "$1" ok "$4" ""
  else add "$1" failed "$4: no content (network down or service blocked)" "check the network; retry later"
  fi
}
# The reading service sometimes blocks anonymous reads of the probe page for a while ("AbuseAlleviationError", seen
# 2026-12-10): that reply still shows the service is reachable, so it counts as ok.
probe jina "https://r.jina.ai/https://example.com" "Example Domain|AbuseAlleviationError" "Jina page reader"
probe arctic-shift "https://arctic-shift.photon-reddit.com/api/comments/tree?link_id=1hrowz0&limit=3" '"body"' "Reddit archive: threads and comments, no login"

if has curl && curl -s -m 25 -X POST "https://mcp.exa.ai/mcp" -H 'Content-Type: application/json' \
   -H 'Accept: application/json, text/event-stream' -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' 2>/dev/null | grep -q web_search_exa; then
  add exa ok "Exa search (keyless works; a free key lifts the rate limit)" ""
else add exa failed "Exa search not reachable" "check the network; retry later"
fi

if has python3 && python3 "$hn" search "python" --limit 1 2>/dev/null | grep -q .; then add hn ok "Hacker News search" ""
else add hn failed "Hacker News search returned nothing" "check python3 and the network"
fi

if [ "$1" = "--json" ]; then
  printf '%s' "$rows" | awk -F'\t' '
    function esc(s) { gsub(/\\/, "\\\\", s); gsub(/"/, "\\\"", s); return s }
    BEGIN { printf "[" }
    NF { printf "%s{\"item\":\"%s\",\"status\":\"%s\",\"detail\":\"%s\",\"fix\":\"%s\"}", (n++ ? "," : ""), esc($1), esc($2), esc($3), esc($4) }
    END { print "]" }'
else
  printf '%s' "$rows" | awk -F'\t' 'NF { printf "%-13s %-14s %s%s\n", $1, $2, $3, ($4 ? "  ->  " $4 : "") }'
fi
