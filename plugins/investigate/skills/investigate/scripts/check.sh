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
  # The highest python3.N on PATH with N >= 11 that runs, as the reader's guard finds it (no list of releases to keep
  # up to date; a pyenv shim of a version not selected exits 127 and is skipped); of the same N, the first on PATH.
  cands=""; i=0; oldifs=$IFS; IFS=:
  for d in $PATH; do
    i=$((i + 1))
    for f in "${d:-.}"/python3.[0-9]*; do
      n=${f##*/python3.}
      case $n in ''|*[!0-9]*) continue ;; esac
      if [ -f "$f" ] && [ -x "$f" ] && [ "$n" -ge 11 ]; then cands="$cands$n $i $f
"; fi
    done
  done
  IFS=$oldifs
  newer=$(printf '%s' "$cands" | sort -k1,1nr -k2,2n | while read -r n i f; do
    if "$f" -c 'import sys; sys.exit(sys.version_info < (3, 11))' </dev/null >/dev/null 2>&1; then echo "python3.$n"; break; fi
  done)
  case $pm in
    brew) pyfix="brew install python3" ;;
    apt-get|dnf) pyfix="sudo $pm install python3.11 (or a newer python3.N package; the reader finds it by that name), or a user-level Python without sudo: uv python install 3.12, or pyenv install 3.12 && pyenv global 3.12" ;;
    *) pyfix="install Python 3.11 or newer as python3.N (the reader finds it by that name), for example with uv python install 3.12, or pyenv install 3.12 && pyenv global 3.12" ;;
  esac
  if python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
    add reader ok "page reader, python3 is $pyv" ""
  elif [ -n "$newer" ]; then
    add reader ok "page reader: python3 is $pyv, the reader hands over to $newer by itself" ""
  else
    add reader failed "page reader needs Python 3.11 or newer; python3 is ${pyv:-unknown}. Pages are read with the fallback route until then" "$pyfix"
  fi
fi

# The browser fallback (read_browser.py) for a page behind a wall: installed only on the user's yes in setup, into its own
# folder; --status only looks.
if has python3 && bstat=$(python3 "$here/read_browser.py" --status 2>/dev/null); then add browser ok "browser fallback for walled pages, $bstat" ""
else add browser missing "browser fallback for pages behind a bot check: not set up" "/investigate:investigate setup installs it on your yes (one folder, nothing global): python3 $here/browser_setup.py"
fi

if has pdftotext; then add pdftotext ok "PDF pages can be read" ""
else add pdftotext missing "needed to read PDF pages; without it a PDF is reported as not read" "$(pkg poppler) (on apt and dnf the package is poppler-utils)"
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
elif [ $pm = none ]; then add yt-dlp missing "YouTube search and subtitles" "pipx install yt-dlp, or the standalone binary from https://github.com/yt-dlp/yt-dlp#installation"
else add yt-dlp missing "YouTube search and subtitles" "$(pkg yt-dlp) (if the package is missing or old: pipx install yt-dlp, or the standalone binary from https://github.com/yt-dlp/yt-dlp#installation)"
fi

probe() { # item url marker detail
  if has curl && curl -s -m 25 "$2" 2>/dev/null | grep -qE -- "$3"; then add "$1" ok "$4" ""
  else add "$1" failed "$4: no content (network down or service blocked)" "check the network; retry later"
  fi
}
# The reading service sometimes blocks anonymous reads for a while ("AbuseAlleviationError", seen 2026-12-10): no
# content, so not ok; the detail names it so the user knows to wait rather than to fix the network.
jr=""; if has curl; then jr=$(curl -s -m 25 "https://r.jina.ai/https://example.com" 2>/dev/null); else jr="(no curl)"; fi
case $jr in
  "(no curl)") add jina failed "Jina page reader: not checked, curl is missing" "$(pkg curl)" ;;
  *"Example Domain"*) add jina ok "Jina page reader" "" ;;
  *AbuseAlleviationError*) add jina failed "Jina page reader: the service blocks anonymous reads for now (AbuseAlleviationError)" "retry later" ;;
  *) add jina failed "Jina page reader: no content (network down or service blocked)" "check the network; retry later" ;;
esac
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
