from pydantic import BaseModel ,Field

"for CISA we need to make our mcp to fecth it"


class repos(BaseModel):
    repo: list[dict[str, str]] = Field(default_factory = lambda : [
            {"NEST": "https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf"},
            {"OWASP": "git@github.com:OWASP/wstg.git"},
            {"CISA": "git@github.com:cisagov/kev-data.git"},
            {"mittre-attack": "git@github.com:mitre-attack/attack-stix-data.git"},
        ]
    )