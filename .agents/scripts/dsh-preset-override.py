#!/usr/bin/env python3
"""Derive a profile-patch override of the built-in `standard` agent preset.

A profile patch replaces an entry's `config` wholesale and cannot address rows
nested inside a preset, so pinning the subagent route means overriding the
whole `preset-standard` row. This builds that row from the bundled preset
verbatim, adding `agentOptions` to its `tool-subagent`, so the result stays
diffable against upstream.

usage: dsh-preset-override.py <standard.patch.yml> <out.yml> <provider> <model> <effort>

  standard.patch.yml  the preset file shipped inside the desktop app; extract it
                      with asar-extract.py:
                        dsh/node_modules/@deepseek-ai/dsh-web-app/presets/standard.patch.yml
  out.yml             the patch entry to append to the profile's cordis.patch.yml

Re-run it after every dsh upgrade: an override left in place keeps the preset
on the old plugin list. Compare `out.yml` with the previous block before
replacing it, and keep any local edits made to the old block.
"""
import sys


def main():
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    src, out, provider, model, effort = sys.argv[1:6]
    lines = open(src, encoding="utf-8").read().split("\n")

    # The preset file is comments, `- insert:`, then the entry indented by 4.
    start = next((i for i, line in enumerate(lines) if line.strip() == "- insert:"), None)
    if start is None:
        sys.exit("no `- insert:` list found; pass the bundled preset file, not an already-derived override")
    body = [line[4:] if line.startswith("    ") else line for line in lines[start + 1:]]
    while body and body[-1].strip() == "":
        body.pop()
    if body[0] != "- id: preset-standard":
        sys.exit(f"not the standard preset: first row is {body[0]!r}")

    # The row is identified by its shape, not a fixed line number, so upstream
    # reordering the plugin list does not silently redirect the insertion.
    idx = next((i for i in range(len(body) - 6)
                if body[i] == "          - id: tool-subagent"
                and body[i + 1] == "            name: '@deepseek-ai/dsh-tool-subagent'"
                and body[i + 2] == "            config:"
                and body[i + 6] == "              modelDiscovery: true"), None)
    if idx is None:
        sys.exit("tool-subagent row not found in the expected shape; upstream changed the preset — patch it by hand")
    if any(line.strip() == "agentOptions:" for line in body[idx:idx + 7]):
        sys.exit("tool-subagent already declares agentOptions; upstream changed the preset — patch it by hand")

    body[idx + 7:idx + 7] = [
        "              agentOptions:",
        f"                provider: {provider}",
        f"                model: {model}",
        f"                reasoningEffort: {effort}",
    ]

    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(body) + "\n")
    print(f"wrote {out}: {len(body)} lines (tool-subagent row at line {idx + 1})")


if __name__ == "__main__":
    main()
