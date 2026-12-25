#!/bin/zsh

# Download Lecture 7 (Agent Memory Architectures) references.
# Run this script from a normal-network terminal:
#   zsh _fetch_l7_memory_refs.sh
#
# The script is deliberately idempotent. Existing non-empty files are kept.
# Papers are stored under readings/papers/03-building-agents/; web pages are
# stored as HTML under readings/blogs/ because the original page layout may be
# useful when a Markdown conversion is lossy.

set -u

root="${0:A:h}"
paper_dir="$root/readings/papers/03-building-agents"
blog_dir="$root/readings/blogs/l7"
assignment_dir="$root/readings/assignments"
mkdir -p "$paper_dir" "$blog_dir"
staging_dir=$(mktemp -d "${TMPDIR:-/tmp}/cs329z-l7-download.XXXXXX")
trap '/bin/rm -rf "$staging_dir"' EXIT

typeset -a papers=(
  "2504.14225-personamem.pdf|https://arxiv.org/pdf/2504.14225"
  "2409.07429-agent-workflow-memory.pdf|https://arxiv.org/pdf/2409.07429"
  "2505.20231-statefulness.pdf|https://arxiv.org/pdf/2505.20231"
  "2501.13956-zep-temporal-knowledge-graph.pdf|https://arxiv.org/pdf/2501.13956"
  "2305.16291-voyager.pdf|https://arxiv.org/pdf/2305.16291"
  "2506.06326-memoryos.pdf|https://arxiv.org/pdf/2506.06326"
  "2303.11366-reflexion.pdf|https://arxiv.org/pdf/2303.11366"
  "2504.13171-sleep-time-compute.pdf|https://arxiv.org/pdf/2504.13171"
  "2502.12110-a-mem.pdf|https://arxiv.org/pdf/2502.12110"
  "2024.acl-long.747-locomo.pdf|https://aclanthology.org/2024.acl-long.747.pdf"
  "2605.12493-longmemeval-v2.pdf|https://arxiv.org/pdf/2605.12493"
  "2602.16313-memoryarena.pdf|https://arxiv.org/pdf/2602.16313"
  "2512.10696-procedural-memory.pdf|https://arxiv.org/pdf/2512.10696"
  "2407.12784-memory-security.pdf|https://arxiv.org/pdf/2407.12784"
  "2601.13722-memory-use.pdf|https://arxiv.org/pdf/2601.13722"
)

typeset -a web_pages=(
  "w4-letta-sleep-time-compute.html|https://www.letta.com/blog/sleep-time-compute/"
  "w4-langchain-agent-builders-memory.html|https://www.langchain.com/blog/how-we-built-agent-builders-memory-system"
  "w4-zep.html|https://www.getzep.com/"
  "w4-dailydose-zep.html|https://blog.dailydoseofds.com/p/hands-on-build-an-ai-agent-with-human"
  "w4-anthropic-skills-introduction.html|https://platform.claude.com/cookbook/skills-notebooks-01-skills-introduction"
  "w4-anthropic-agent-skills.html|https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview"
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
  # Only move a verified PDF into the course papers directory.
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
  if ! curl --fail --location --retry 3 --retry-delay 2 --silent --show-error \
      --connect-timeout 20 --max-time 180 "$url" -o "$part"; then
    failures+=("$name <- $url")
    /bin/rm -f "$part"
    return 0
  fi
  # Move the downloaded web page into the course blogs directory.
  mv "$part" "$dst"
}

fetch_assignment() {
  local dst="$assignment_dir/hw1-harness"
  local archive="$staging_dir/assignment1-harness.tar.gz"
  local url="https://codeload.github.com/cs329z/assignment1-harness/tar.gz/refs/heads/main"

  if [[ -s "$dst/cs329z_assignment1_harness.pdf" ]]; then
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
  # Move the complete verified starter tree into readings/assignments.
  mv "$extracted" "$dst"
  /bin/rm -f "$archive"
}

print "== Lecture 7 papers =="
for job in "${papers[@]}"; do
  fetch_pdf "$job"
done

print "\n== Lecture 7 web pages =="
for job in "${web_pages[@]}"; do
  fetch_page "$job"
done

print "\n== Assignment =="
fetch_assignment

print "\n== Local PDF summary =="
for path in "$paper_dir"/*.pdf(N); do
  pages="unknown"
  if command -v pdfinfo >/dev/null 2>&1; then
    pages=$(pdfinfo "$path" 2>/dev/null | awk '/^Pages:/ {print $2}')
  fi
  print "  ${path:t} (${pages:-unknown} pages)"
done

print "\n== Failures =="
if (( ${#failures[@]} == 0 )); then
  print "none"
else
  printf '  %s\n' "${failures[@]}"
  print "\nRetry this script after restoring network access."
fi

exit 0
