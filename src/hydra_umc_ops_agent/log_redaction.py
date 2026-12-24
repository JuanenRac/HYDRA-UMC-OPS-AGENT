# =============================================================================
# HYDRA-UMC-SDK - tools/canonical/redaction.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""One shared, pure redaction of secrets for text and JSON-like values.

This file has a single canonical copy (`tools/canonical/redaction.py` of HYDRA-UMC-SDK) that is vendored,
byte for byte, into the Python projects that send text out of their process (the ops agent and the local
technician); `tools/sync_repo_tools.py` keeps the copies identical. The cases every implementation has to
pass, in any language, are in `contracts/redaction/vectors.json`.

Deliberately a fixed, explicit list of real, well-known secret shapes, never a fuzzy "looks random enough"
heuristic: a heuristic invites both false positives (redacting an innocuous long identifier) and false
negatives (a genuine secret shaped just differently enough to dodge a vague pattern).

The module never decides what to collect; it only narrows what a caller already gathered, so the same
function guards every path data leaves a process on (a saved snapshot, a network transport, an AI request).
"""
from __future__ import annotations

import re

# KEY=VALUE / KEY: VALUE / KEY = "VALUE" - the real .env-file and shell-export
# shape this project's own contract names explicitly. Case-insensitive;
# matches the secret word as a SUBSTRING of the real key token (not
# requiring a \b word boundary immediately before it) because `_` is a
# real \w character - a plain \b(?:password)\b would never match the very
# real "DB_PASSWORD=..." shape, since regex sees no boundary inside
# "DB_PASSWORD" at all. VALUE is greedy up to the real end of that line
# only, never spanning lines (so no other content on the redacted line is
# ever swallowed).
#
# Deliberately excludes "auth"/"authorization" - that generic a key name
# collides with the dedicated Bearer-token shape below (an
# "Authorization: Bearer <token>" line would otherwise get redacted
# twice, corrupting the result into losing the word "Bearer" itself) and
# already-redacted output could then also update-match. The Bearer
# pattern is the real, precise handler for that specific real header
# shape instead.
_SECRET_KEY_NAMES = (
    "password", "passwd", "pwd",
    "secret", "token", "api_key", "apikey", "api-key",
    "private_key", "privatekey", "private-key",
    "credential", "credentials",
    "ssh_key", "sshkey",
    "auth_key", "auth-key", "authkey", "access_key", "access-key", "accesskey",
    # the same words in the languages of the ecosystem
    "contrase\u00f1a", "contrasena", "passwort", "kennwort", "senha", "palavra-passe", "palavra_passe",
    "mot de passe", "mot_de_passe", "motdepasse", "\u30d1\u30b9\u30ef\u30fc\u30c9", "\u5bc6\u7801", "\u5bc6\u78bc",
)
# A secret-named key: one of the words above anywhere in the name, or a short word that only counts as a whole
# part of the name ("clave", "psk", and "pass" after a prefix: "wifi_pass", never "PASS: test" or "enclave").
_KEY = (
    r"(?:[A-Za-z0-9_-]*(?:" + "|".join(_SECRET_KEY_NAMES) + r")[A-Za-z0-9_-]*"
    r"|(?:[A-Za-z0-9_-]*[_-])?(?:clave|psk)(?:[_-][A-Za-z0-9_-]*)?"
    r"|[A-Za-z0-9_-]*[_-]pass(?:[_-][A-Za-z0-9_-]*)?)"
)
#
# Every pattern that begins with an identifier-like run starts with a
# lookbehind that forbids a character of that run right before it: without it
# the engine tries every start inside a long run and rescans the rest of the
# run each time, which is quadratic (a megabyte of letters took days).
# The URL patterns also bound the length of each part, for the same reason (a
# long run of `x://` pieces with no `@`): a password over 1024 characters in a
# URL is the one thing this leaves unredacted.
_KEY_VALUE_RE = re.compile(
    r"(?<![A-Za-z0-9_-])(?P<key>(?P<name>" + _KEY + r")(?P<sep>\s*(?::=|[:=])\s*))"
    # Quoted value: anything up to the matching closing quote, so a real
    # quoted secret containing spaces is still captured whole. Unquoted
    # value: non-whitespace only, so an unquoted KEY=value token stops at
    # the next real word on the same line (e.g. "db=main" right after)
    # instead of a greedy match swallowing the rest of the line.
    r"(?:(?P<quote>[\"'])[^\r\n]*?(?P=quote)|(?P<value>\S+))",
    re.IGNORECASE,
)

# JSON string-key shape: `"password": "value"` / `"password":123` /
# `"password":true`. The generic _KEY_VALUE_RE above requires the secret
# word to be followed directly (after optional identifier chars) by `:`/`=`
# - in real JSON the key itself is wrapped in a closing `"` first, which
# _KEY_VALUE_RE's own assumption never accounts for, so a real
# `{"password": "..."}` snapshot field silently passed through unredacted.
# A separate pattern (not a generalization of the one above) keeps each
# real shape's own assumptions explicit rather than one regex trying to
# match both a shell KEY=VALUE line and a JSON string-key pair at once.
_JSON_KEY_VALUE_RE = re.compile(
    r'(?P<key>"' + _KEY + r'"\s*:\s*)'
    r'(?:"(?:[^"\\]|\\.)*"|-?\d+(?:\.\d+)?|true|false|null)',
    re.IGNORECASE,
)

# "Authorization: Bearer <token>" / a bare "Bearer <token>" - the real HTTP
# auth-header shape, distinct from the generic KEY=VALUE case above (no `=`
# or `:` directly before the secret itself).
# What follows "Bearer " is left alone when it is source code and not a token: the closing quote of
# `"Bearer " + token`, a `{token}`, `$TOKEN`, `%s` or `<token>` placeholder.
_BEARER_RE = re.compile(r"\bBearer\s+(?![\"'](?:\s|[+,)\]};.%]|$))(?![{$<+%])\S+", re.IGNORECASE | re.MULTILINE)

# `scheme://user:password@host` - a real credential embedded in a URL's own
# userinfo component (e.g. a copy-pasted broker/API endpoint). The username
# itself is kept (it is rarely secret on its own and keeping it helps a
# human recognize which credential was in play); only the password half is
# replaced.
_URL_CREDENTIALS_RE = re.compile(
    r"(?<![A-Za-z0-9+.-])(?P<scheme>[A-Za-z][A-Za-z0-9+.-]{0,39}://)(?P<user>[^\s:/@]{1,256}):(?P<password>[^\s/]{1,1024})@"
)

# A real PEM-format private key block (SSH, TLS, GPG all share this real
# envelope) - re.DOTALL so the key MATERIAL between the markers (which is
# exactly what must never leave this process) is captured and dropped too,
# not just the header/footer lines.

_REDACTED = "[REDACTED]"

# Credentials that carry no label at all - a token pasted bare into a log line
# or an error message. Every shape here is a real, published format (GitHub
# personal/OAuth/app tokens, Anthropic and OpenAI keys, AWS access key ids,
# Slack tokens, JWTs). The generic `sk-` shape also requires a digit so an
# ordinary hyphenated phrase that happens to start with those letters stays
# readable.
TOKEN_SHAPES: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bsk-(?:ant-|proj-)?(?=[A-Za-z0-9_-]*\d)[A-Za-z0-9_-]{20,}"),
    re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"),
    re.compile(r"\bAIza[A-Za-z0-9_-]{30,}"),  # Google API key
    re.compile(r"\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{16,}"),  # Stripe
    re.compile(r"\bglpat-[A-Za-z0-9_-]{20,}"),  # GitLab
    re.compile(r"\bhf_[A-Za-z0-9]{30,}"),  # HuggingFace
    re.compile(r"[0-9]{8,10}:AA[A-Za-z0-9_-]{30,}"),  # Telegram bot token
)

# Commands whose secret is the argument of a short flag: only next to the name of the command, so `mkdir -p dir`
# or `ssh -p 22` stay as they are. A `$VARIABLE` or a placeholder is not a secret.
_ARGUMENT = r"(?:\"(?![$<{])[^\"\r\n]*\"|'(?![$<{])[^'\r\n]*'|(?![$<{])[^\s\"']+)"
_COMMAND_SECRET_RES = (
    re.compile(r"(?P<head>\bsshpass[ \t]+-p[ \t]*)" + _ARGUMENT),
    re.compile(r"(?P<head>\bmosquitto_(?:pub|sub|rr)\b[^\r\n]{0,512}?[ \t]-P[ \t]+)" + _ARGUMENT),
    re.compile(r"(?P<head>\bcurl\b[^\r\n]{0,512}?[ \t](?:-u|--user)[ \t]+[\"']?[^\s:\"']{1,256}:)(?![$<{])[^\s\"']+"),
)

# `?key=VALUE` in an address.
_QUERY_SECRET_RE = re.compile(r"(?i)(?P<head>[?&](?:key|apikey|api_key|sig|auth|pass|pwd)=)[^&\s\"'#{}$<>\[]{6,}")

# "the password is Xy12345": a sentence. The value needs a digit, so "the password is wrong" stays readable.
_PROSE_SECRET_RE = re.compile(
    r"(?i)(?P<head>\b(?:password|passphrase|token|secret|api key|contrase\u00f1a|clave|passwort|senha|mot de passe)"
    r"[ \t]+(?:is|es|ist|est|\u00e9|\u00e8)[ \t]+)(?=[^\s,;]{0,64}[0-9])[^\s,;]{6,}"
)

# Source code is not a secret: what an unquoted value after a secret-named key has to look like to be left alone.
_CALL_RE = re.compile(r"(?P<callee>[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*)(?P<open>\((?:\)|[\"'A-Za-z_]|$)|\[[\"'A-Za-z_])")
_TYPE_NAME_RE = re.compile(r"(?:str|bytes|int|bool|float|string|String|Optional\[\w+\])[,)\]:]*$")
_REFERENCE_RE = re.compile(r"(?P<ref>[A-Za-z_]+(?:\.[A-Za-z_]+)*)[,);:]*$")
# the literals a call may carry and still be kept: the name of a variable or of a field, or a file
_NAME_LITERAL_RE = re.compile(r"[A-Z][A-Z0-9_]*|[a-z_-]+|[\w./~-]*\.[a-z]{1,5}|[rwab+]{0,3}|utf-?8|")
_LITERAL_RE = re.compile(r"\"([^\"\r\n]*)\"|'([^'\r\n]*)'")
_MAX_EXPRESSION = 200


def _is_source_code(name: str, sep: str, value: str, rest: str) -> bool:
    """True when the unquoted `value` of `name<sep>value` is an expression of a program and not the secret."""
    if value.startswith("=") or value.rstrip(",);:") in ("None", "True", "False", "null", "nil", "undefined"):
        return True  # a comparison (`token == expected`), or no value at all
    if sep.strip() == ":" and _TYPE_NAME_RE.match(value):
        return True  # `def login(password: str)`
    reference = _REFERENCE_RE.match(value)
    if reference:
        ref = reference["ref"]
        if ref == name.rsplit(".", 1)[-1]:
            return True  # `token=token`
        spaced = sep[:1].isspace()
        if spaced and ("_" in ref or "." in ref) and any(word in ref.lower() for word in _SECRET_KEY_NAMES):
            return True  # `self.token = new_token`
    call = _CALL_RE.match(value)
    if not call or not (sep[:1].isspace() or "." in call["callee"] or call["open"] == "()"):
        return False
    if not (value.endswith("(") and rest == value) and (")" if call["open"][0] == "(" else "]") not in rest:
        return False  # an unclosed bracket on the line is a password with a bracket, not a call
    return all(_NAME_LITERAL_RE.fullmatch(a or b) for a, b in _LITERAL_RE.findall(rest))


def _replace_key_value(match: re.Match[str]) -> str:
    value = match["value"]
    if value is not None:
        start = match.start("value")
        rest = match.string[start:start + _MAX_EXPRESSION].split("\n", 1)[0]
        if _is_source_code(match["name"], match["sep"], value, rest):
            return match.group(0)
    return f"{match['key']}{_REDACTED}"

# `Authorization: Basic dXNlcjpwYXNz` - only in its header form, so the word
# "Basic" in ordinary prose is left alone.
_BASIC_AUTH_RE = re.compile(r"(?i)\b((?:proxy-)?authorization\s*[:=]\s*)basic\s+[A-Za-z0-9+/=]{6,}")

# A command line carries its secrets as `--token VALUE` / `-password VALUE`
# (the value is a separate argument, so the KEY=VALUE shape never sees it).
# Only a flag whose name contains a secret word is matched, and only a value
# that does not itself start with "-" is taken as the secret.
_FLAG_VALUE_RE = re.compile(
    r"(?P<flag>(?<![A-Za-z0-9_-])--?" + _KEY + r")"
    r"(?P<sep>[ \t]+)(?!-)(?P<value>\S+)",
    re.IGNORECASE,
)

# A bare `Basic <base64>` (a header pasted without its name, or a log line that
# prints only the scheme and the credential). The credential must look like
# base64 data (a digit or one of `+/=` in it) so the word "Basic" in prose
# ("Basic configuration") is left alone.
_BASIC_BARE_RE = re.compile(r"\bBasic\s+(?=[A-Za-z0-9+/=_-]*[0-9+/=])[A-Za-z0-9+/=_-]{8,}")

# A cookie header carries session secrets as a whole.
_COOKIE_RE = re.compile(r"(?P<header>\b(?:Set-)?Cookie\s*:\s*)[^\r\n]+", re.IGNORECASE)

# `scheme://TOKEN@host` - a token used as the whole userinfo (no password part).
_URL_TOKEN_USERINFO_RE = re.compile(r"(?<![A-Za-z0-9+.-])(?P<scheme>[A-Za-z][A-Za-z0-9+.-]{0,39}://)(?P<token>[^\s:/@]{16,1024})@")

# A residual outside a few earlier known examples: a
# secret-named key
# whose value is itself a nested JSON object or array
# (`"password": {"value": "FAKE"}`, `"api_key": ["FAKE"]`) matches
# neither _JSON_KEY_VALUE_RE's nor _KEY_VALUE_RE's own value
# alternation (a quoted string, unquoted token, or JSON scalar only) -
# the real secret one level deeper silently passed through unredacted.
# Regex alone can't reliably match balanced/nested brackets, so
# _redact_nested_structured_values() below manually scans forward from
# a matched key, tracking real bracket depth (ignoring brackets inside
# a quoted string) to find the true end of the structure - run BEFORE
# the simple-value patterns, which still own every non-nested case
# unchanged.
_SECRET_KEY_PATTERN = re.compile(
    r'(?<![A-Za-z0-9_-])"?' + _KEY + r'"?\s*[:=]\s*',
    re.IGNORECASE,
)


def _redact_nested_structured_values(text: str) -> str:
    pieces: list[str] = []
    cursor = 0
    for match in _SECRET_KEY_PATTERN.finditer(text):
        if match.start() < cursor:
            continue  # inside a span this loop's own earlier iteration already redacted
        value_start = match.end()
        if value_start >= len(text) or text[value_start] not in "{[":
            continue  # not a nested structure - the caller's simple-value patterns handle this
        opening = text[value_start]
        closing = "}" if opening == "{" else "]"
        depth = 0
        in_string = False
        escape = False
        end = None
        for i in range(value_start, len(text)):
            ch = text[i]
            if in_string:
                if escape:
                    escape = False
                elif ch == "\\":
                    escape = True
                elif ch == '"':
                    in_string = False
                continue
            if ch == '"':
                in_string = True
            elif ch == opening:
                depth += 1
            elif ch == closing:
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break
        if end is None:
            continue  # unbalanced/truncated structure - not this function's real case
        pieces.append(text[cursor:match.start()])
        pieces.append(f"{match.group(0)}{_REDACTED}")
        cursor = end
    pieces.append(text[cursor:])
    return "".join(pieces)


_PEM_BEGIN_RE = re.compile(r"-----BEGIN [A-Z0-9 ]{0,40}PRIVATE KEY-----")


def _redact_truncated_pem(text: str) -> str:
    """Replaces everything from the first private-key BEGIN marker that has no
    END marker after it to the end of the text. Linear in the length of the
    text: one search for the last END marker and one pass over the BEGIN
    markers (a single regular expression with a look-ahead for the END marker
    was quadratic on many BEGIN markers)."""
    last_end = text.rfind("-----END")
    for match in _PEM_BEGIN_RE.finditer(text):
        if last_end < match.end():
            return text[:match.start()] + _REDACTED
    return text


_PEM_END_RE = re.compile(r"-----END [A-Z0-9 ]{0,40}PRIVATE KEY-----")


def _redact_pem_blocks(text: str) -> str:
    """Replaces every complete private-key block (BEGIN marker up to the first END marker after it). One pass:
    the END marker is searched only after the BEGIN marker, and when there is none no later BEGIN marker has one
    either, so the search stops (the lazy pattern it replaces was quadratic on many BEGIN markers and no END)."""
    pieces: list[str] = []
    cursor = 0
    while True:
        begin = _PEM_BEGIN_RE.search(text, cursor)
        if begin is None:
            break
        end = _PEM_END_RE.search(text, begin.end())
        if end is None:
            break
        pieces.append(text[cursor:begin.start()])
        pieces.append(_REDACTED)
        cursor = end.end()
    pieces.append(text[cursor:])
    return "".join(pieces)


def redact_secrets(text: str) -> str:
    """Returns `text` with every real, recognized secret shape replaced by
    a fixed [REDACTED] marker."""
    if not text:
        return text
    # A truncated PEM block (a real BEGIN marker with no
    # matching END - a log excerpt cut off mid-key) used to leave the
    # ENTIRE block, key material included, completely unredacted,
    # because the complete-block match requires both markers.
    # Handled first, and separately from the balanced BEGIN/END case
    # right below it, so a real, complete PEM block still keeps its own
    # more specific match.
    result = _redact_truncated_pem(text)
    result = _redact_pem_blocks(result)
    result = _BEARER_RE.sub(f"Bearer {_REDACTED}", result)
    result = _BASIC_AUTH_RE.sub(lambda m: f"{m.group(1)}Basic {_REDACTED}", result)
    result = _BASIC_BARE_RE.sub(f"Basic {_REDACTED}", result)
    result = _COOKIE_RE.sub(lambda m: f"{m.group('header')}{_REDACTED}", result)
    for shape in TOKEN_SHAPES:
        result = shape.sub(_REDACTED, result)
    for command in _COMMAND_SECRET_RES:
        result = command.sub(lambda m: f"{m.group('head')}{_REDACTED}", result)
    result = _QUERY_SECRET_RE.sub(lambda m: f"{m.group('head')}{_REDACTED}", result)
    result = _PROSE_SECRET_RE.sub(lambda m: f"{m.group('head')}{_REDACTED}", result)
    result = _URL_TOKEN_USERINFO_RE.sub(lambda m: f"{m.group('scheme')}{_REDACTED}@", result)
    result = _URL_CREDENTIALS_RE.sub(lambda m: f"{m.group('scheme')}{m.group('user')}:{_REDACTED}@", result)
    result = _redact_nested_structured_values(result)
    result = _JSON_KEY_VALUE_RE.sub(lambda m: f"{m.group('key')}{_REDACTED}", result)
    result = _KEY_VALUE_RE.sub(_replace_key_value, result)
    result = _FLAG_VALUE_RE.sub(lambda m: f"{m.group('flag')}{m.group('sep')}{_REDACTED}", result)
    return result


def redact_json(value: object) -> object:
    """redact_secrets() applied to every string inside a JSON-like value, and
    to the value of any key whose name is a secret word, so a structured
    result is clean as a whole and not only in the fields somebody remembered
    to redact. This is the single point the CLI, the evidence files and the
    audit journal go through."""
    if isinstance(value, str):
        return redact_secrets(value)
    if isinstance(value, (list, tuple)):
        return [redact_json(item) for item in value]
    if isinstance(value, dict):
        cleaned: dict = {}
        for key, item in value.items():
            if (
                isinstance(key, str) and _SECRET_KEY_PATTERN.fullmatch(key + ":")
                and isinstance(item, (str, int, float)) and not isinstance(item, bool)
            ):
                cleaned[str(key)] = _REDACTED
            else:
                cleaned[str(key)] = redact_json(item)
        return cleaned
    return value


def redact_lines(lines: list[str]) -> list[str]:
    """redact_secrets() applied across the WHOLE joined text, then split
    back into lines - REQUIRED so a real secret shape that spans multiple
    list entries (a PEM block whose own BEGIN/END markers land in two
    different lines of a bounded log excerpt) is still recognized as one
    real shape, instead of two line-local fragments neither of which
    matches `_redact_pem_blocks` on its own. Redacting line-by-line used to miss
    exactly this real case."""
    if not lines:
        return []
    return redact_secrets("\n".join(lines)).split("\n")
