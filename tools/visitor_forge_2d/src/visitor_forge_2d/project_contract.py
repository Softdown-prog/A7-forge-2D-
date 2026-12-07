"""Project policy contract. No game-specific defaults or global active project."""
import hashlib
import json
import re

from .volume_validation import fields, number, obj, validate_metadata

CONTRACT = "A7_PROJECT_V1"


def project_id(value):
    if not isinstance(value,str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}",value):
        raise ValueError("Invalid project ID")
    return value


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",",":"),
                                    ensure_ascii=True, allow_nan=False).encode()).hexdigest()


def validate_profile(profile):
    data = fields(profile,"project",{"contract","id","repository","revision","camera",
                  "lighting","contracts","export","rules"},set())
    if data["contract"] != CONTRACT:
        raise ValueError("Unsupported project contract")
    project_id(data["id"])
    if not isinstance(data["repository"],str) or not re.fullmatch(
            r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",data["repository"]):
        raise ValueError("Expected repository owner/name (not credentials or URL)")
    if any(s in (".","..") for s in data["repository"].split("/")):
        raise ValueError("Invalid repository name")
    number(data["revision"],"project.revision",1,integer=True)
    camera = fields(data["camera"],"project.camera",{"elevation"},set())
    light = fields(data["lighting"],"project.lighting",
                   {"direction","ambient","diffuse","specular","shadows"},set())
    validate_metadata({"contract":"A7_VOLUMETRIC_V1","materials":{},
                       "camera":{**camera,"span":1,"target":[0,0,0]},
                       "lighting":light},draft=True)
    contracts = obj(data["contracts"],"project.contracts")
    if not contracts or any(not isinstance(k,str) or not k.isidentifier()
                           or not isinstance(v,str) or not re.fullmatch(r"[A-Z][A-Z0-9_]{1,127}",v)
                           for k,v in contracts.items()):
        raise ValueError("Expected named versioned contract identifiers")
    export = fields(data["export"],"project.export",
                    {"directions","referenceHeightsPx","formats","defaultBudgetBytes",
                     "allowBudgetExceptions","requireVisualApproval"},set())
    directions = export["directions"]
    if not isinstance(directions,list) or not directions or any(
            not isinstance(d,str) or d not in ("south","east","north","west") for d in directions
            ) or len(set(directions)) != len(directions):
        raise ValueError("Expected unique supported directions")
    heights = obj(export["referenceHeightsPx"],"project.export.referenceHeightsPx")
    for key,value in heights.items():
        project_id(key)
        number(value,"reference height",1,integer=True)
    formats = export["formats"]
    if not isinstance(formats,list) or not formats or any(
            not isinstance(f,str) or f not in ("indexed256","rgb565","rgba8888") for f in formats
            ) or len(set(formats)) != len(formats):
        raise ValueError("Expected unique supported color formats")
    number(export["defaultBudgetBytes"],"project.export.defaultBudgetBytes",1,integer=True)
    for key in ("allowBudgetExceptions","requireVisualApproval"):
        if type(export[key]) is not bool:
            raise ValueError("Expected boolean export policy")
    rules = data["rules"]
    if not isinstance(rules,list) or any(not isinstance(s,str) or not s.strip() for s in rules):
        raise ValueError("Expected nonempty rule strings")
    return data


def validate_handoff(value, pid):
    data = fields(value,"handoff",{"contract","projectId","profileSha256","agent",
                  "completed","next","references"},set())
    if data["contract"] != "A7_PROJECT_HANDOFF_V1" or data["projectId"] != pid:
        raise ValueError("Handoff project mismatch")
    if not isinstance(data["profileSha256"],str) or not re.fullmatch(r"[0-9a-f]{64}",data["profileSha256"]):
        raise ValueError("Invalid profile fingerprint")
    for key in ("agent","next"):
        if not isinstance(data[key],str) or not data[key].strip():
            raise ValueError("Expected nonempty "+key)
    for key in ("completed","references"):
        if not isinstance(data[key],list) or any(not isinstance(s,str) or not s.strip() for s in data[key]):
            raise ValueError("Expected list of nonempty strings: "+key)
    return data
