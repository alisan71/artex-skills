"""Reviewed operation identities and offline discovery adapters."""
import re
from urllib.parse import urlsplit

import project as p

LOCATIONS = {"query", "path", "body", "header", "cookie"}
TYPES = {"string", "integer", "number", "boolean", "array", "object", "null"}
MIME = {"application/json", "application/problem+json", "application/xml",
        "application/x-www-form-urlencoded", "multipart/form-data", "text/plain",
        "text/html", "application/octet-stream"}


def rows(obj, key, limit=256):
    return [p.object_value(value) for value in p.array(obj.get(key, []), limit)]


def method(value):
    return p.choice(p.alias(value).upper(), p.METHODS)


def reference(value):
    obj = p.object_value(value)
    index = obj.get("record_index")
    if type(index) is not int or not 0 <= index <= 1_000_000:
        raise ValueError("invalid evidence index")
    return {"producer": p.alias(obj.get("producer")), "source": p.alias(obj.get("source")),
            "record_index": index}


def references(obj, key="evidence"):
    refs = {(r["producer"], r["source"], r["record_index"]) for r in
            map(reference, rows(obj, key, 64))}
    return [dict(producer=a, source=b, record_index=c) for a, b, c in sorted(refs)]


def canonical_route(path):
    return re.sub(r"\{[A-Za-z_][A-Za-z0-9_]*\}", "{_}", p.route(path))


def parameter(row):
    location = p.choice(row.get("location"), LOCATIONS)
    name = p.alias(row.get("name"))
    schema_type = row.get("type")
    required = row.get("required")
    if required is not None and type(required) is not bool:
        raise ValueError("invalid required flag")
    return {"location": location, "name": name.lower() if location == "header" else name,
            "type": p.choice(schema_type, TYPES) if schema_type is not None else None,
            "required": required}


def operation(target, row):
    verb, path = method(row.get("method")), canonical_route(row.get("path"))
    params = sorted({tuple(parameter(r).items()) for r in rows(row, "parameters", 64)},
                    key=lambda r: p.stable_id(r))
    return {"endpoint_id": p.stable_id([target, verb, path]), "method": verb, "path": path,
            "parameters": [dict(param) for param in params], "evidence": references(row)}


def openapi_parameters(op, path_item):
    merged = {}
    for owner in (path_item, op):
        for row in rows(owner, "parameters", 64):
            schema = p.object_value(row.get("schema", {}))
            param = parameter({"location": row.get("in"), "name": row.get("name"),
                               "type": schema.get("type"), "required": row.get("required")})
            merged[param["location"], param["name"]] = param
    body = p.object_value(op.get("requestBody", {}))
    content = p.object_value(body.get("content", {}))
    schema = p.object_value(p.object_value(content.get("application/json", {})).get("schema", {}))
    required = set(p.alias(n) for n in p.array(schema.get("required", []), 64))
    for name, child in p.object_value(schema.get("properties", {})).items():
        merged["body", name] = parameter({"location": "body", "name": name,
                                         "type": p.object_value(child).get("type"),
                                         "required": name in required})
    return list(merged.values())


def schema_contract(schema, depth=0):
    """Fingerprint reviewed schema structure without copying descriptions or examples."""
    schema = p.object_value(schema)
    if depth >= 12:
        raise ValueError("schema depth limit")
    properties = p.object_value(schema.get("properties", {}))
    if len(properties) > 64:
        raise ValueError("schema property limit")
    contract = {
        "type": p.choice(schema["type"], TYPES) if "type" in schema else None,
        "required": sorted(p.alias(name) for name in p.array(schema.get("required", []), 64)),
        "properties": {p.alias(name): schema_contract(child, depth + 1)
                       for name, child in sorted(properties.items())},
    }
    if "items" in schema:
        contract["items"] = schema_contract(schema["items"], depth + 1)
    if "$ref" in schema or set(schema) & {"allOf", "oneOf", "anyOf", "not"}:
        raise ValueError("response schema must be resolved and inline")
    return contract


def openapi_responses(operation):
    contracts = []
    statuses = p.object_value(operation.get("responses", {}))
    if len(statuses) > 64:
        raise ValueError("response limit")
    for status, response in sorted(statuses.items()):
        if not re.fullmatch(r"[1-5](?:[0-9]{2}|XX)|default", status):
            raise ValueError("invalid response status")
        content = p.object_value(p.object_value(response).get("content", {}))
        for mime, definition in sorted(content.items()):
            if mime not in MIME:
                continue
            schema = p.object_value(definition).get("schema")
            contracts.append({"status": status, "media_type": mime,
                              "schema_sha256": p.stable_id([schema_contract(schema)])
                              if schema is not None else None})
    return contracts


def response_contracts(row):
    contracts = []
    for item in rows(row, "response_contracts", 128):
        status, digest = item.get("status"), item.get("schema_sha256")
        if not isinstance(status, str) or not re.fullmatch(r"[1-5](?:[0-9]{2}|XX)|default", status):
            raise ValueError("invalid response status")
        if digest is not None and (not isinstance(digest, str) or not re.fullmatch("[a-f0-9]{64}", digest)):
            raise ValueError("invalid schema digest")
        contracts.append({"status": status, "media_type": p.choice(item.get("media_type"), MIME),
                          "schema_sha256": digest})
    return contracts


def inventory(doc, target):
    observed = rows(doc, "operations")
    for item in rows(doc, "openapi", 16):
        source = p.alias(item.get("source"))
        paths = p.object_value(p.object_value(item.get("document")).get("paths"))
        for index, (path, path_item) in enumerate(sorted(paths.items())):
            path_item = p.object_value(path_item)
            for verb in sorted(p.METHODS & {key.upper() for key in path_item}):
                op = p.object_value(path_item.get(verb.lower(), path_item.get(verb)))
                observed.append({"method": verb, "path": path,
                                 "parameters": openapi_parameters(op, path_item),
                                 "response_contracts": openapi_responses(op),
                                 "evidence": [dict(producer="openapi", source=source,
                                                   record_index=index)]})
    for projection in rows(doc, "projections", 16):
        if projection.get("schema_version") != "1.0" or projection.get("redaction") != "allowlisted-metadata":
            raise ValueError("invalid projection")
        for record in rows(projection, "records"):
            if record.get("kind") == "operation":
                value = p.object_value(record.get("value"))
                request = p.object_value(value.get("request"))
                base = p.route(value.get("base_path"))
                observed.append({"method": request.get("method"),
                                 "path": base.rstrip("/") + p.route(request.get("path")),
                                 "parameters": value.get("parameters"),
                                 "evidence": record.get("evidence")})
    result = {}
    for row in p.array(observed, 256):
        op = operation(target, row)
        endpoint = result.setdefault(op["endpoint_id"], {**op, "definitions": [], "evidence": [],
                                                         "response_contracts": []})
        endpoint["response_contracts"].extend(response_contracts(row))
        if op["parameters"] not in endpoint["definitions"]:
            endpoint["definitions"].append(op["parameters"])
        endpoint["evidence"].extend(op["evidence"])
    for endpoint in result.values():
        definitions = sorted(endpoint["definitions"], key=p.stable_id)
        endpoint["definitions"] = definitions
        params = {}
        for definition in definitions:
            for param in definition:
                params.setdefault((param["location"], param["name"]), []).append(param)
        endpoint["parameters"] = []
        endpoint["conflicting_parameters"] = []
        for (location, name), variants in sorted(params.items()):
            combined = {"location": location, "name": name}
            for field in ("required", "type"):
                values = {v[field] for v in variants if v[field] is not None}
                if len(values) > 1:
                    if {"location": location, "name": name} not in endpoint["conflicting_parameters"]:
                        endpoint["conflicting_parameters"].append({"location": location, "name": name})
                combined[field] = next(iter(values)) if len(values) == 1 else None
            endpoint["parameters"].append(combined)
        contracts = {p.stable_id(item): item for item in endpoint["response_contracts"]}
        endpoint["response_contracts"] = [contracts[key] for key in sorted(contracts)]
        refs = {tuple(ref.values()): ref for ref in endpoint["evidence"]}
        endpoint["evidence"] = [refs[key] for key in sorted(refs)]
    return [result[key] for key in sorted(result)]


def content_type(value):
    media = value.split(";", 1)[0].strip().lower() if isinstance(value, str) else ""
    return media if media in MIME else "other" if media else None


def http_url(value):
    if not isinstance(value, str) or any(ord(char) <= 32 or ord(char) == 127 for char in value):
        raise ValueError("invalid URL")
    return urlsplit(value)


def json_shape(content):
    """Observe top-level JSON types without retaining keys or scalar values."""
    text = content.get("text")
    if (content_type(content.get("mimeType")) not in {"application/json", "application/problem+json"}
            or not isinstance(text, str) or content.get("encoding")):
        return None, None
    try:
        value = p.parse_bytes(text.encode())
    except ValueError:
        return None, None
    names = {str: "string", int: "integer", float: "number", bool: "boolean",
             dict: "object", list: "array", type(None): "null"}
    children = value.values() if isinstance(value, dict) else value if isinstance(value, list) else ()
    return value, {"type": names[type(value)],
                   "member_types": sorted({names[type(child)] for child in children})}


def har(doc, target):
    """Match saved request URLs to reviewed origin and route mappings."""
    origin = http_url(doc.get("origin"))
    if origin.scheme not in {"https", "http"} or not origin.hostname or origin.username is not None:
        raise ValueError("invalid reviewed origin")
    routes = []
    for row in rows(doc, "routes", 64):
        path = p.route(row.get("path"))
        pattern = "/".join("[^/]+" if segment.startswith("{") else re.escape(segment)
                           for segment in path.split("/"))
        routes.append((method(row.get("method")), re.compile(pattern), path,
                       [parameter(r) for r in rows(row, "parameters", 64)]))
    observations = []
    unmatched = 0
    for capture in rows(doc, "captures", 16):
        source = p.alias(capture.get("source"))
        log = p.object_value(p.object_value(capture.get("har")).get("log"))
        for index, item in enumerate(rows(log, "entries")):
            request = p.object_value(item.get("request"))
            response = p.object_value(item.get("response"))
            url = http_url(request.get("url"))
            verb = method(request.get("method"))
            matching = [(path, params) for m, pattern, path, params in routes
                        if m == verb and pattern.fullmatch(url.path)]
            if (url.username is not None or len(matching) != 1
                    or (url.scheme, url.hostname, url.port or (443 if url.scheme == "https" else 80))
                    != (origin.scheme, origin.hostname, origin.port or (443 if origin.scheme == "https" else 80))):
                unmatched += 1
                continue
            path, params = matching[0]
            post = p.object_value(request.get("postData", {}))
            names = {"query": {r.get("name") for r in rows(request, "queryString", 128)
                               if isinstance(r.get("name"), str)},
                     "body": {r.get("name") for r in rows(post, "params", 128)
                              if isinstance(r.get("name"), str)}}
            body, request_shape = json_shape(post)
            response_content = p.object_value(response.get("content", {}))
            _, response_shape = json_shape(response_content)
            if isinstance(body, dict):
                names["body"].update(body)
            headers = {str(r.get("name", "")).lower() for r in rows(request, "headers", 128)}
            ref = dict(producer="har-import", source=source, record_index=index)
            op = operation(target, {"method": verb, "path": path,
                                    "parameters": [r for r in params if r["location"] == "path"
                                                   or r["name"] in names.get(r["location"], ())],
                                    "evidence": [ref]})
            status = response.get("status")
            observations.append({**op, "response_status": status if type(status) is int and
                                 100 <= status <= 599 else None,
                                 "response_content_type": content_type(response_content.get("mimeType")),
                                 "request_schema_observation": request_shape,
                                 "response_schema_observation": response_shape,
                                 "authentication": "credential-indicator" if
                                 headers & {"authorization", "cookie", "x-api-key"} or request.get("cookies")
                                 else "unknown"})
    observations.sort(key=p.stable_id)
    return {"operations": inventory({"operations": observations}, target),
            "observations": observations, "unmatched_entries": unmatched}
