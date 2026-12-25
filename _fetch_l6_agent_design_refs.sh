#!/bin/zsh

# Download Lecture 6 (Agent Design Patterns and Scaffolds) references.
# Run from a terminal with network access:
#   zsh _fetch_l6_agent_design_refs.sh
#
# Files are staged in a temporary directory and moved only after a successful
# download. Existing non-empty files are kept, so the script is idempotent.

set -u

root="${0:A:h}"
paper_dir="$root/readings/papers/03-building-agents"
blog_dir="$root/readings/blogs/l6"
assignment_dir="$root/readings/assignments"
mkdir -p "$paper_dir" "$blog_dir" "$assignment_dir"

staging_dir=$(mktemp -d "${TMPDIR:-/tmp}/cs329z-l6-download.XXXXXX")
trap '/bin/rm -rf "$staging_dir"' EXIT

# Papers explicitly cited in the deck. ReAct, Reflexion, DSPy and MemGPT are
# included as skipped entries when the course repository already has them.
typeset -a papers=(
  "2402.14207-storm.pdf|https://arxiv.org/pdf/2402.14207"
  "2409.15254-archon.pdf|https://arxiv.org/pdf/2409.15254"
  "2210.03629-react.pdf|https://arxiv.org/pdf/2210.03629"
  "2303.11366-reflexion.pdf|https://arxiv.org/pdf/2303.11366"
  "2310.01798-critic.pdf|https://arxiv.org/pdf/2310.01798"
  "2402.01030-codeact.pdf|https://arxiv.org/pdf/2402.01030"
  "2305.18323-rewoo.pdf|https://arxiv.org/pdf/2305.18323"
  "2312.04511-llmcompiler.pdf|https://arxiv.org/pdf/2312.04511"
  "2407.16741-openhands.pdf|https://arxiv.org/pdf/2407.16741"
  "2310.08560-memgpt.pdf|https://arxiv.org/pdf/2310.08560"
  "2508.21433-observation-masking.pdf|https://arxiv.org/pdf/2508.21433"
)

# HTML is retained because some sites are documentation rather than blogs and
# a later Markdown conversion can otherwise lose diagrams or navigation links.
typeset -a web_pages=(
  "l6-anthropic-building-effective-agents.html|https://www.anthropic.com/engineering/building-effective-agents"
  "l6-anthropic-context-engineering.html|https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents"
  "l6-langchain-agent-frameworks.html|https://www.langchain.com/blog/how-to-think-about-agent-frameworks"
  "l6-langchain-context-engineering.html|https://www.langchain.com/blog/context-engineering-for-agents"
  "l6-anthropic-agent-skills.html|https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills"
  "l6-openhands-events.html|https://docs.openhands.dev/sdk/arch/events"
  "l6-pi-tools.html|https://pi.dev/docs/latest/cli#tools"
  "l6-pi-compaction.html|https://pi.dev/docs/latest/compaction"
  "l6-pi-home.html|https://pi.dev/"
  "l6-storm-repository.html|https://github.com/stanford-oval/storm/tree/NAACL-2024-code-backup"
  "l6-needle-in-a-haystack.html|https://github.com/gkamradt/needle-in-a-haystack"
)

typeset -a failures=()

fetch_pdf() {
  local job="$1"
  local name="${job%%|*}"
  local url="${job#*|}"
  local dst="$paper_dir/$name"
  local part="$staging_dir/$name.part"

  if [[ -s "$dst" ]]; then
    print "exists  $name"
    return 0
  fi

  print "fetch   $name"
  /bin/rm -f "$part"
  if ! curl --fail --location --retry 3 --retry-delay 2 --silent --show-error \
      --connect-timeout 20 --max-time 300 "$url" -o "$part"; then
    failures+=("$name <- $url")
    /bin/rm -f "$part"
    return 0
  fi

  if ! head -c 5 "$part" | LC_ALL=C grep -q '%PDF-'; then
    print -u2 "not a PDF: $url"
    failures+=("$name <- $url (not PDF)")
    /bin/rm -f "$part"
    return 0
  fi
  mv "$part" "$dst"
}

fetch_page() {
  local job="$1"
  local name="${job%%|*}"
  local url="${job#*|}"
  local dst="$blog_dir/$name"
  local part="$staging_dir/$name.part"

  if [[ -s "$dst" ]]; then
    print "exists  $name"
    return 0
  fi

  print "fetch   $name"
  /bin/rm -f "$part"
  if ! curl --fail --location --retry 3 --retry-delay 2 --silent --show-error \
      --connect-timeout 20 --max-time 180 "$url" -o "$part"; then
    failures+=("$name <- $url")
    /bin/rm -f "$part"
    return 0
  fi
  mv "$part" "$dst"
}

fetch_assignment() {
  local dst="$assignment_dir/hw1-harness"
  local archive="$staging_dir/assignment1-harness.tar.gz"
  local url="https://codeload.github.com/cs329z/assignment1-harness/tar.gz/refs/heads/main"

  if [[ -s "$dst/README.md" || -s "$dst/cs329z_assignment1_harness.pdf" ]]; then
    print "exists  HW1 starter: $dst"
    return 0
  fi
  if [[ -e "$dst" ]]; then
    failures+=("HW1 starter target exists but is incomplete: $dst")
    print -u2 "not overwriting incomplete assignment directory: $dst"
    return 0
  fi

  print "fetch   HW1 starter"
  /bin/rm -f "$archive"
  if ! curl --fail --location --retry 3 --retry-delay 2 --silent --show-error \
      --connect-timeout 20 --max-time 300 "$url" -o "$archive"; then
    failures+=("HW1 starter <- $url")
    return 0
  fi
  local extracted="$staging_dir/hw1-harness"
  mkdir -p "$extracted"
  if ! tar -xzf "$archive" --strip-components=1 -C "$extracted"; then
    failures+=("HW1 starter (tar extraction failed)")
    return 0
  fi
  mv "$extracted" "$dst"
}

print "== Lecture 6 papers =="
for job in "${papers[@]}"; do
  fetch_pdf "$job"
done

print "\n== Lecture 6 web pages =="
for job in "${web_pages[@]}"; do
  fetch_page "$job"
done

print "\n== Assignment =="
fetch_assignment

print "\n== Local Lecture 6 PDF summary =="
for job in "${papers[@]}"; do
  name="${job%%|*}"
  path="$paper_dir/$name"
  [[ -s "$path" ]] || continue
  pages="unknown"
  if command -v pdfinfo >/dev/null 2>&1; then
    pages=$(pdfinfo "$path" 2>/dev/null | awk '/^Pages:/ {print $2}')
  fi
  print "  $name (${pages:-unknown} pages)"
done

print "\n== Failures =="
if (( ${#failures[@]} == 0 )); then
  print "none"
else
  printf '  %s\n' "${failures[@]}"
  print "\nRetry this script after restoring network access."
fi

exit 0
